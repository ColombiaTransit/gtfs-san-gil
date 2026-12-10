"""Reconstruct the illustrated urban extension only, using explicit OSM way/node references."""
import csv,json,math,hashlib
from pathlib import Path
from shapely.geometry import LineString,Point
from shapely.ops import transform
from audit_osm import PROJ,INV,audit,road_index
from review_local_conflicts import route,compare
OUT=Path("paloblanca-review")
def main():
    OUT.mkdir(exist_ok=True)
    raw=Path("osm-review/osm.json").read_bytes()
    osm=json.loads(raw);ways={e["id"]:e for e in osm["elements"] if e["type"]=="way"}
    roads,meta,tree=road_index(osm["elements"])
    with open("data/paloblanca-extension-segments.csv",encoding="utf-8") as f:segments=list(csv.DictReader(f))
    points=[];anchors=[];lengths=[];features=[];prev=None
    for r in segments:
        way=ways[int(r["way_id"])];tags=way["tags"]
        a,b=int(r["from_node"]),int(r["to_node"])
        if prev is not None and a!=prev:raise ValueError("Disconnected explicit path")
        if tags.get("name")!=r["street"]:raise ValueError("Street name changed")
        i,j=way["nodes"].index(a),way["nodes"].index(b)
        one=tags.get("oneway:bus",tags.get("oneway:psv",tags.get("oneway","no")))
        if (one in ("yes","true","1") and i>j) or (one=="-1" and i<j):raise ValueError("Wrong-way explicit segment")
        if any("conditional" in k for k in tags):raise ValueError("Conditional access requires review")
        if next((tags[k] for k in ("bus","psv","motor_vehicle","vehicle","access") if k in tags),"yes") in ("no","private"):raise ValueError("Restricted road")
        pp=[(p["lon"],p["lat"]) for p in way["geometry"][min(i,j):max(i,j)+1]]
        if i>j:pp.reverse()
        if points and points[-1]!=pp[0]:raise ValueError("Coordinate join mismatch")
        if not anchors:anchors.append(pp[0])
        anchors.append(pp[-1])
        g=transform(PROJ,LineString(pp));lengths.append({**r,"length_m":round(g.length,2)})
        features.append({"type":"Feature","geometry":{"type":"LineString","coordinates":pp},"properties":{"kind":"explicit_segment",**lengths[-1]}})
        points.extend(pp if not points else pp[1:]);prev=b
    original=transform(PROJ,LineString(points))
    samples=audit(original,roads,meta,tree)
    features.append({"type":"Feature","geometry":{"type":"LineString","coordinates":points},"properties":{"kind":"partial_osm_candidate","length_m":round(original.length,2),"complete_route":False}})
    report={"osm_snapshot":osm.get("osm3s",{}).get("timestamp_osm_base"),"osm_sha256":hashlib.sha256(raw).hexdigest(),"segments":lengths,"length_m":round(original.length,2),"osm_reverse_samples":sum(r["status"]=="reverse" for r in samples),"osm_off_network_samples":sum(r["status"]=="off_network" for r in samples),"complete_route":False,"status":"partial_research_candidate","attribution":"OpenStreetMap contributors (ODbL)","limitations":"Photo-derived street sequence, not official GPS data. Stops not inferred. San Gil Plaza to Calle 5 and parish to rural terminal and return itinerary remain missing."}
    try:
        # Force intermediate street anchors; check alternative rather than replacing source.
        gh=route(anchors)
        a,b=compare(original,gh);c,d=compare(gh,original)
        start=Point(original.coords[0]).distance(Point(gh.coords[0]));end=Point(original.coords[-1]).distance(Point(gh.coords[-1]))
        sa=audit(gh,roads,meta,tree)
        gh_report={"length_m":round(gh.length,2),"osm_to_gh_p95_m":a,"gh_to_osm_p95_m":c,"max_deviation_m":max(b,d),"start_snap_m":round(start,2),"end_snap_m":round(end,2),"reverse_samples":sum(x["status"]=="reverse" for x in sa),"off_network_samples":sum(x["status"]=="off_network" for x in sa)}
        gh_report["consistent_with_explicit_path"]=max(a,c)<=15 and max(b,d)<=35 and max(start,end)<=10 and not gh_report["reverse_samples"] and not gh_report["off_network_samples"] and abs(gh.length-original.length)<=original.length*.10
        report["graphhopper"]=gh_report
        features.append({"type":"Feature","geometry":{"type":"LineString","coordinates":[INV(x,y) for x,y in gh.coords]},"properties":{"kind":"graphhopper_comparison",**gh_report}})
    except RuntimeError as e:report["graphhopper"]={"error":str(e)}
    (OUT/"partial-extension.geojson").write_text(json.dumps({"type":"FeatureCollection","features":features},ensure_ascii=False))
    (OUT/"summary.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
