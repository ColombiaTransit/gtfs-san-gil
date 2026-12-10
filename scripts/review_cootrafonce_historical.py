"""Route the historical OSM anchor chains in both orders; proposals only."""
import csv,json,hashlib
from pathlib import Path
from shapely.geometry import LineString,Point
from shapely.ops import transform
from audit_osm import PROJ,INV,road_index,audit
from review_local_conflicts import route
OUT=Path("historical-cootrafonce-review")
def main():
    OUT.mkdir(exist_ok=True)
    raw=Path("osm-review/osm.json").read_bytes()
    if hashlib.sha256(raw).hexdigest()!="02f45c45a19dfaea52f52956e95f9fcad9eba130d3a73736161402ec73bf86ea":raise ValueError("OSM snapshot mismatch")
    osm=json.loads(raw);roads,meta,tree=road_index(osm["elements"])
    byway={t["way"]:g for g,t in zip(roads,meta)}
    with open("data/cootrafonce-historical-anchor-candidates.csv",encoding="utf-8") as f:rows=list(csv.DictReader(f))
    features=[];report=[]
    for name,length,expected in [("Paloblanca",21315.21,107),("Bella Isla",18182.59,83)]:
        rr=sorted([r for r in rows if r["route"]==name],key=lambda r:int(r["source_chainage_m"]))
        if len(rr)!=expected:raise ValueError(f"Unexpected anchor count {name}: {len(rr)}")
        anchors=[]
        for r in rr:
            g=byway[int(r["osm_way"])]
            s=float(r["way_offset_m"])
            if s<0 or s>g.length+.02:raise ValueError("OSM way offset out of range")
            p=g.interpolate(min(s,g.length))
            anchors.append((int(r["source_chainage_m"]),INV(p.x,p.y)))
        for order,aa in [("source",anchors),("reverse",anchors[::-1])]:
            parts=[];details=[];errors=0
            # 10 via points per call; preserve one shared endpoint between chunks.
            for i in range(0,len(aa)-1,9):
                chunk=aa[i:i+10];chain=abs(chunk[-1][0]-chunk[0][0])
                try:
                    g=route([p for _,p in chunk])
                    start=Point(transform(PROJ,Point(chunk[0][1]))).distance(Point(g.coords[0]))
                    end=Point(transform(PROJ,Point(chunk[-1][1]))).distance(Point(g.coords[-1]))
                    checks=audit(g,roads,meta,tree)
                    info={"route":name,"order":order,"start_chainage":chunk[0][0],"end_chainage":chunk[-1][0],"source_interval_m":chain,"routed_m":round(g.length,2),"start_snap_m":round(start,2),"end_snap_m":round(end,2),"reverse_samples":sum(r["status"]=="reverse" for r in checks),"off_network_samples":sum(r["status"]=="off_network" for r in checks)}
                    info["length_review"]=not (.65<=g.length/max(chain,1)<=1.5)
                    details.append(info)
                    parts.append(g)
                    features.append({"type":"Feature","geometry":{"type":"LineString","coordinates":[INV(x,y) for x,y in g.coords]},"properties":{"kind":"partial_routed_chunk",**info}})
                except Exception as e:
                    errors+=1;details.append({"route":name,"order":order,"start_chainage":chunk[0][0],"end_chainage":chunk[-1][0],"error":str(e)})
            joins=[Point(a.coords[-1]).distance(Point(b.coords[0])) for a,b in zip(parts,parts[1:])] if not errors else []
            if not errors and parts and max(joins,default=0)<=10:
                coords=list(parts[0].coords)
                for g in parts[1:]:coords.extend(list(g.coords)[1:] if coords[-1]==g.coords[0] else list(g.coords))
                candidate=LineString(coords)
                features.append({"type":"Feature","geometry":{"type":"LineString","coordinates":[INV(x,y) for x,y in candidate.coords]},"properties":{"kind":"joined_routing_proposal","route":name,"order":order,"historical_only":True}})
            report.append({"route":name,"order":order,"anchor_count":len(aa),"historical_centerline_m":length,"first_source_chainage_m":anchors[0][0],"last_source_chainage_m":anchors[-1][0],"routed_length_m":round(sum(g.length for g in parts),2),"errors":errors,"max_join_m":round(max(joins,default=0),2) if not errors else None,"chunks":details,"status":"proposal_not_accepted"})
    (OUT/"routing-proposals.geojson").write_text(json.dumps({"type":"FeatureCollection","features":features},ensure_ascii=False))
    result={"proposals":report,"limitations":"Historical source anchors sampled every 150m, some unaligned or missing. Paloblanca starts 600m after the historical terminal. No proof of contemporary service, travel direction, complete circuit, or 2026 extension insertion. No GTFS changes."}
    (OUT/"summary.json").write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
