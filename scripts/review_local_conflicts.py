"""Review only the three known wrong-way zones; preserve source outside them."""
import csv,json,math,os
from collections import Counter
from urllib.parse import urlencode,urlsplit
from urllib.request import Request,build_opener
from shapely.geometry import LineString,Point
from shapely.ops import transform,substring
from audit_osm import PROJ,INV,NoRedirect,road_index,audit,records,coords,write
from pathlib import Path
OUT=Path("local-review")
def route(points):
    base=os.environ.get("GRAPHHOPPER_URL","").strip().rstrip("/")
    if urlsplit(base).scheme!="https":raise RuntimeError("GRAPHHOPPER_URL not configured")
    url=base if base.endswith("/route") else base+"/route"
    params=[("point",f"{lat:.8f},{lon:.8f}") for lon,lat in points]+[("profile","bus"),("points_encoded","false"),("instructions","false"),("calc_points","true")]
    try:
        req=Request(url+"?"+urlencode(params),headers={"User-Agent":"ColombiaTransit-SanGil/1.0"})
        with build_opener(NoRedirect()).open(req,timeout=60) as r:d=json.load(r)
        p=d["paths"][0]["points"]["coordinates"]
        return transform(PROJ,LineString([x[:2] for x in p]))
    except Exception as e:raise RuntimeError(f"GraphHopper {type(e).__name__} HTTP {getattr(e,'code','n/a')}") from None
def sample(g):
    n=max(1,math.ceil(g.length/10))
    return [g.interpolate(i/n,normalized=True) for i in range(n+1)]
def compare(a,b):
    v=sorted(p.distance(b) for p in sample(a))
    return round(v[math.ceil(.95*len(v))-1],2),round(v[-1],2)
def geo(g,props):return {"type":"Feature","geometry":{"type":"LineString","coordinates":[INV(x,y) for x,y in g.coords]},"properties":props}
def main():
    OUT.mkdir(exist_ok=True)
    data=json.loads(Path("san-gil-research/routes.raw.json").read_text())
    osm=json.loads(Path("osm-review/osm.json").read_text())
    roads,meta,tree=road_index(osm["elements"])
    with open("osm-review/conflict_zones.csv") as f:zones=list(csv.DictReader(f))
    if len(zones)!=3 or {(z["app_id"],z["leg"]) for z in zones}!={("3","salida"),("4","llegada")}:raise ValueError("Unexpected audit zones")
    by={}
    for z in zones:by.setdefault((z["app_id"],z["leg"]),[]).append(z)
    features=[];report=[]
    for key,r in records(data):
        for leg in ("salida","llegada"):
            pts=[p for x in r[leg] if (p:=coords(x)) is not None]
            g=transform(PROJ,LineString(pts))
            previous=0;parts=[];accepted=0
            zz=sorted(by.get((key,leg),[]),key=lambda z:float(z["from_m"]))
            for i,z in enumerate(zz):
                center_a=float(z["from_m"]);center_b=float(z["to_m"])
                candidates=[]
                # Keep fixes local, try 40, 70, 100 m context at either end.
                for pad in (40,70,100):
                    a=max(previous,center_a-pad);b=min(g.length,center_b+pad)
                    if i+1<len(zz):b=min(b,(center_b+float(zz[i+1]["from_m"]))/2)
                    old=substring(g,a,b)
                    try:
                        new=route([INV(*old.coords[0]),INV(*old.coords[-1])])
                        sa,sb=compare(old,new);sc,sd=compare(new,old)
                        start=Point(old.coords[0]).distance(Point(new.coords[0]));end=Point(old.coords[-1]).distance(Point(new.coords[-1]))
                        before=Counter(x["status"] for x in audit(old,roads,meta,tree));after=Counter(x["status"] for x in audit(new,roads,meta,tree))
                        ok=start<=10 and end<=10 and after["reverse"]==0 and after["off_network"]==0 and max(sa,sc)<=45 and max(sb,sd)<=100 and new.length<=old.length*1.6 and new.length>=old.length*.7
                        row={"app_id":key,"leg":leg,"street":z["streets"],"pad_m":pad,"from_m":round(a,2),"to_m":round(b,2),"old_length_m":round(old.length,2),"new_length_m":round(new.length,2),"p95_old_to_new_m":sa,"p95_new_to_old_m":sc,"max_old_to_new_m":sb,"max_new_to_old_m":sd,"start_snap_m":round(start,2),"end_snap_m":round(end,2),"reverse_before":before["reverse"],"reverse_after":after["reverse"],"off_network_after":after["off_network"],"screen_pass":ok}
                        report.append(row)
                        features.append(geo(new,{"kind":"alternative",**row}))
                        if ok:candidates.append((max(sa,sc),abs(new.length-old.length),a,b,new,row))
                    except RuntimeError as e:
                        report.append({"app_id":key,"leg":leg,"street":z["streets"],"pad_m":pad,"from_m":a,"to_m":b,"screen_pass":False,"error":str(e)})
                if not candidates:continue
                _,_,a,b,new,row=min(candidates,key=lambda x:(x[0],x[1]))
                parts.extend(list(substring(g,previous,a).coords));parts.extend(list(new.coords))
                previous=b;accepted+=1;row["selected"]=True
            if previous<g.length:parts.extend(list(substring(g,previous,g.length).coords))
            composite=LineString(parts) if parts else g
            full_before=Counter(x["status"] for x in audit(g,roads,meta,tree))
            full_after=Counter(x["status"] for x in audit(composite,roads,meta,tree))
            features.append(geo(composite,{"kind":"composite_candidate","app_id":key,"leg":leg,"zones":len(zz),"selected_zones":accepted,"reverse_before":full_before["reverse"],"reverse_after":full_after["reverse"],"off_network_after":full_after["off_network"],"status":"screened" if accepted==len(zz) and full_after["reverse"]==0 and full_after["off_network"]==0 else "manual_review"}))
    if not any("new_length_m" in r for r in report):raise RuntimeError("No GraphHopper alternatives received")
    (OUT/"review.geojson").write_text(json.dumps({"type":"FeatureCollection","features":features},ensure_ascii=False))
    fields=list(dict.fromkeys(k for r in report for k in r));oldout=OUT
    with (OUT/"alternatives.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(report)
    result={"attempts":report,"legs":[f["properties"] for f in features if f["properties"]["kind"]=="composite_candidate"],"limitations":"Local endpoint routing proposals only. Screening thresholds are review criteria, not verified legal itinerary; no production geometry changes."}
    (OUT/"summary.json").write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
