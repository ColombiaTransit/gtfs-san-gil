"""Validate two historical Cootraguanenta circuit proposals with the bus router."""
import csv,json
from pathlib import Path
from collections import defaultdict
from shapely.geometry import LineString,Point
from shapely.ops import transform
from audit_osm import PROJ,INV,audit,road_index
from review_local_conflicts import route,compare
OUT=Path("cootraguanenta-review")
def main():
    OUT.mkdir(exist_ok=True)
    osm=json.loads(Path("osm-review/osm.json").read_text())
    roads,meta,tree=road_index(osm["elements"])
    groups=defaultdict(list)
    with open("data/cootraguanenta-routing-anchors.csv",encoding="utf-8") as f:
        for r in csv.DictReader(f):groups[r["zone"]].append(r)
    if {k:len(v) for k,v in groups.items()}!={"galan-reverse":139,"terminal-reverse":133}:raise ValueError("Unexpected anchor snapshot")
    features=[];report=[]
    for key,rr in groups.items():
        rr.sort(key=lambda r:int(r["sequence"]))
        pts=[(float(r["lon"]),float(r["lat"])) for r in rr]
        expected=float(rr[0]["expected_length_m"])
        ref=transform(PROJ,LineString(pts))
        parts=[];errors=[]
        for i in range(0,len(pts)-1,9):
            try:parts.append(route(pts[i:i+10]))
            except Exception as e:errors.append({"from":i,"to":min(i+9,len(pts)-1),"error":str(e)})
        if errors:
            report.append({"route":key,"status":"routing_failed","errors":errors})
            continue
        joins=[Point(a.coords[-1]).distance(Point(b.coords[0])) for a,b in zip(parts,parts[1:])]
        g=LineString([p for part in parts for p in part.coords])
        a,b=compare(ref,g);c,d=compare(g,ref)
        counts=audit(g,roads,meta,tree)
        closure=Point(g.coords[0]).distance(Point(g.coords[-1]))
        start=Point(ref.coords[0]).distance(Point(g.coords[0]));end=Point(ref.coords[-1]).distance(Point(g.coords[-1]))
        rev=sum(r["status"]=="reverse" for r in counts);off=sum(r["status"]=="off_network" for r in counts)
        ok=max(joins,default=0)<=10 and closure<=10 and max(start,end)<=10 and max(a,c)<=35 and max(b,d)<=120 and abs(g.length-expected)<=expected*.08 and rev==0 and off==0
        info={"route":key,"reference_osm_m":expected,"routed_m":round(g.length,2),"closure_m":round(closure,2),"max_join_m":round(max(joins,default=0),2),"start_snap_m":round(start,2),"end_snap_m":round(end,2),"anchor_reference_to_gh_p95_m":a,"gh_to_anchor_reference_p95_m":c,"max_deviation_m":max(b,d),"reverse_samples":rev,"off_network_samples":off,"screen_pass":ok,"status":"historical_editor_candidate_only" if ok else "manual_review"}
        features.append({"type":"Feature","geometry":{"type":"LineString","coordinates":[INV(*p) for p in g.coords]},"properties":info})
        report.append(info)
    (OUT/"review.geojson").write_text(json.dumps({"type":"FeatureCollection","features":features},ensure_ascii=False))
    result={"routes":report,"limitations":"Sparse 100m anchors derived from historical PMM vector line and directed OSM path; chord distance is not an independent current-itinerary check. Terminal historical route identity not confirmed as San Martin. No stop, GTFS or other operator geometry changes."}
    (OUT/"summary.json").write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
