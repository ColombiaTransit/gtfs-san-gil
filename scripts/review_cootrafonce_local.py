"""Validate only six local OSM proposals and assemble review circuits.
Current service and 2026 connection paths are not confirmed by geometry alone.
"""
import csv,json,math
from pathlib import Path
from collections import defaultdict
from shapely.geometry import LineString,Point
from shapely.ops import transform,substring
from audit_osm import PROJ,INV,road_index,audit
from review_local_conflicts import route,compare
OUT=Path("cootrafonce-refined-review")
def geom(f):return transform(PROJ,LineString(f["geometry"]["coordinates"]))
def feature(g,props):return {"type":"Feature","geometry":{"type":"LineString","coordinates":[INV(*p) for p in g.coords]},"properties":props}
def joined(parts):
    gaps=[Point(a.coords[-1]).distance(Point(b.coords[0])) for a,b in zip(parts,parts[1:])]
    if max(gaps,default=0)>10:raise ValueError("Unconnected geometry")
    return LineString([p for g in parts for p in g.coords]),max(gaps,default=0)
def main():
    OUT.mkdir(exist_ok=True)
    osm=json.loads(Path("osm-review/osm.json").read_text())
    roads,meta,tree=road_index(osm["elements"])
    previous=json.loads(Path("historical-cootrafonce-review/routing-proposals.geojson").read_text())["features"]
    extension=next(geom(f) for f in json.loads(Path("paloblanca-review/partial-extension.geojson").read_text())["features"] if f["properties"]["kind"]=="partial_osm_candidate")
    rr=defaultdict(list)
    with open("data/cootrafonce-local-review-anchors.csv",encoding="utf-8") as f:
        for r in csv.DictReader(f):rr[r["zone"]].append(r)
    accepted={};results=[];features=[]
    for key,rows in rr.items():
        rows.sort(key=lambda r:int(r["sequence"]))
        pts=[(float(r["lon"]),float(r["lat"])) for r in rows]
        expected=float(rows[0]["expected_length_m"])
        ref=transform(PROJ,LineString(pts))
        try:
            pieces=[route(pts[i:i+10]) for i in range(0,len(pts)-1,9)]
            g,gap=joined(pieces);a,b=compare(ref,g);c,d=compare(g,ref)
            start=Point(ref.coords[0]).distance(Point(g.coords[0]));end=Point(ref.coords[-1]).distance(Point(g.coords[-1]))
            counts=audit(g,roads,meta,tree)
            rev=sum(r["status"]=="reverse" for r in counts);off=sum(r["status"]=="off_network" for r in counts)
            ok=max(start,end)<=10 and max(a,c)<=30 and max(b,d)<=60 and abs(g.length-expected)<=max(25,expected*.05) and rev==0 and off==0
            info={"zone":key,"expected_m":expected,"routed_m":round(g.length,2),"reference_to_gh_p95_m":a,"gh_to_reference_p95_m":c,"max_deviation_m":max(b,d),"start_snap_m":round(start,2),"end_snap_m":round(end,2),"chunk_join_m":round(gap,2),"reverse_samples":rev,"off_network_samples":off,"screen_pass":ok}
            features.append(feature(g,{"kind":"local_graphhopper_proposal",**info}))
            if ok:accepted[key]=g
            results.append(info)
        except Exception as e:results.append({"zone":key,"screen_pass":False,"error":str(e)})
    composites=[]
    for name,key,start_chain,end_chain in [("Paloblanca","1927-14550-12900",14550,12900),("Bella Isla","1930-16950-14400",16950,14400)]:
        base=next(geom(f) for f in previous if f["properties"]["kind"]=="joined_routing_proposal" and f["properties"]["route"]==name and f["properties"]["order"]=="reverse")
        chunks=sorted([f for f in previous if f["properties"]["kind"]=="partial_routed_chunk" and f["properties"]["route"]==name and f["properties"]["order"]=="reverse"],key=lambda f:-f["properties"]["start_chainage"])
        replacements=[];s=0
        for f in chunks:
            g=geom(f);p=f["properties"]
            if p["start_chainage"]==start_chain and p["end_chainage"]==end_chain and key in accepted:replacements.append((s,s+g.length,accepted[key],key))
            s+=g.length
        if abs(s-base.length)>1:raise ValueError("Original chunk lengths mismatch")
        if name=="Paloblanca" and "extension_entry" in accepted:
            for exitkey,finish in [("extension_exit",20400),("extension_exit2",20900)]:
                if exitkey in accepted:
                    replacement,_=joined([accepted["extension_entry"],extension,accepted[exitkey]])
                    replacements.append((20100,finish,replacement,exitkey));break
        parts=[];s=0;used=[]
        for a,b,g,k in sorted(replacements,key=lambda r:r[0]):
            if a<s or b>base.length:raise ValueError("Overlapping replacements")
            if a>s:parts.append(substring(base,s,a))
            parts.append(g);s=b;used.append(k)
        if s<base.length:parts.append(substring(base,s,base.length))
        if name=="Paloblanca" and "terminal_closure" in accepted:
            parts.append(accepted["terminal_closure"]);used.append("terminal_closure")
        try:
            g,gap=joined(parts);closure=Point(g.coords[0]).distance(Point(g.coords[-1]))
            counts=audit(g,roads,meta,tree)
            info={"route":name,"length_m":round(g.length,2),"previous_length_m":round(base.length,2),"closure_m":round(closure,2),"max_join_m":round(gap,2),"replacements":used,"reverse_samples":sum(r["status"]=="reverse" for r in counts),"off_network_samples":sum(r["status"]=="off_network" for r in counts),"status":"editor_review_candidate_not_current_service"}
            composites.append(info);features.append(feature(g,{"kind":"composite_review",**info}))
        except Exception as e:composites.append({"route":name,"error":str(e)})
    result={"local_results":results,"composites":composites,"limitations":"GraphHopper and OSM consistency does not verify current itinerary or precise terminal. Sparse anchor chords approximate the local reference; full reference comparison performed locally. All four Cotrasangil routes unchanged; no GTFS changes."}
    (OUT/"review.geojson").write_text(json.dumps({"type":"FeatureCollection","features":features},ensure_ascii=False))
    (OUT/"summary.json").write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
