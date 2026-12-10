"""Audit San Gil's four original route circuits against private Overpass. Research only."""
import csv,json,math,os,hashlib
from collections import Counter,defaultdict
from pathlib import Path
from urllib.parse import urlencode,urlsplit
from urllib.request import Request,build_opener,HTTPRedirectHandler
from pyproj import Transformer
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import transform
from shapely.strtree import STRtree
from probe_san_gil import records,coords,distance

OUT=Path("osm-review")
PROJ=Transformer.from_crs("EPSG:4326","EPSG:32618",always_xy=True).transform
INV=Transformer.from_crs("EPSG:32618","EPSG:4326",always_xy=True).transform
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def save(name,v):
    (OUT/name).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding="utf-8")
def write(name,rows,fields):
    with (OUT/name).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def query_osm(bbox):
    base=os.environ.get("API_OVERPASS","").strip().rstrip("/")
    if urlsplit(base).scheme!="https":raise RuntimeError("API_OVERPASS not configured")
    url=base if base.endswith("/interpreter") else base+"/interpreter"
    query=f'''[out:json][timeout:180];
(
 way["highway"]({bbox});
 nwr["highway"="bus_stop"]({bbox});
 nwr["public_transport"~"^(platform|stop_position|station)$"]({bbox});
 nwr["amenity"="bus_station"]({bbox});
 rel["public_transport"="stop_area"]({bbox});
 rel["type"="route"]["route"="bus"]({bbox});
 rel["type"="restriction"]({bbox});
);
out geom;'''
    (OUT/"query.overpass").write_text(query)
    headers={"Accept":"application/json","Content-Type":"application/x-www-form-urlencoded","User-Agent":"ColombiaTransit-SanGil-Research/1.0"}
    for k in ("CF_ACCESS_CLIENT_ID","CF_ACCESS_CLIENT_SECRET"):
        if os.environ.get(k):headers[k.replace("_","-")]=os.environ[k]
    try:
        req=Request(url,data=urlencode({"data":query}).encode(),headers=headers,method="POST")
        with build_opener(NoRedirect()).open(req,timeout=240) as r:raw=r.read(100_000_001)
        if len(raw)>100_000_000:raise ValueError("Oversized response")
        data=json.loads(raw)
        if data.get("remark") or not data.get("elements"):raise ValueError("Incomplete OSM response")
    except Exception as e:
        raise RuntimeError(f"Overpass request failed: {type(e).__name__} HTTP {getattr(e,'code','n/a')}") from None
    (OUT/"osm.json").write_bytes(raw)
    return data
def geom_coords(e):
    return [(v["lon"],v["lat"]) for v in e.get("geometry",[]) if v and "lon" in v and "lat" in v]
def road_index(elements):
    gs=[];meta=[]
    exclude={"footway","path","cycleway","steps","pedestrian","bridleway","construction","proposed","corridor","platform","raceway"}
    for e in elements:
        t=e.get("tags",{})
        if e["type"]!="way" or not t.get("highway") or t["highway"] in exclude:continue
        access=next((t[k] for k in ("bus","psv","motor_vehicle","vehicle","access") if k in t),"yes")
        if access in ("no","private"):continue
        p=geom_coords(e)
        if len(p)<2:continue
        g=transform(PROJ,LineString(p))
        if g.length<2:continue
        one=t.get("oneway:bus",t.get("oneway:psv",t.get("oneway")))
        if one is None and (t.get("junction")=="roundabout" or t.get("highway")=="motorway"):one="yes"
        sign=1 if one in ("yes","1","true") else -1 if one=="-1" else 0
        conditional=one in ("reversible","alternating") or any("conditional" in k or k.startswith(("busway","lanes:bus","lanes:psv")) for k in t)
        gs.append(g);meta.append({"way":e["id"],"name":t.get("name",""),"sign":sign,"conditional":conditional})
    if not gs:raise ValueError("No eligible roads")
    return gs,meta,STRtree(gs)
def vector(g,s,delta=4):
    a=g.interpolate(max(0,s-delta));b=g.interpolate(min(g.length,s+delta))
    x,y=b.x-a.x,b.y-a.y;h=math.hypot(x,y)
    return (x/h,y/h) if h>.1 else None
def audit(g,roads,meta,tree):
    rows=[]
    for s in range(10,int(g.length),20):
        p=g.interpolate(s);v=vector(g,s)
        nearest=int(tree.nearest(p));dist=p.distance(roads[nearest])
        choices=[]
        for i in tree.query(p,predicate="dwithin",distance=12):
            i=int(i);road=roads[i];rv=vector(road,road.project(p))
            if not v or not rv:continue
            dot=v[0]*rv[0]+v[1]*rv[1]
            if abs(dot)<.85:continue
            t=meta[i];status="conditional" if t["conditional"] else "two_way_or_unknown" if not t["sign"] else "forward" if dot*t["sign"]>0 else "reverse"
            choices.append((p.distance(road),i,status))
        choices.sort()
        status="off_network" if dist>30 else "no_aligned_match"
        idx=nearest;matchdist=dist
        if choices and choices[0][0]<=8:
            matchdist,idx,status=choices[0]
            if any(c[0]<=matchdist+4 and c[2]!=status for c in choices[1:]):status="ambiguous"
        lon,lat=INV(p.x,p.y)
        rows.append({"along_m":s,"lon":round(lon,8),"lat":round(lat,8),"nearest_road_m":round(dist,2),"matched_road_m":round(matchdist,2),"osm_way":meta[idx]["way"],"street":meta[idx]["name"],"status":status})
    return rows
def stop_candidates(elements):
    stops=[]
    for e in elements:
        t=e.get("tags",{})
        if not (t.get("highway")=="bus_stop" or t.get("public_transport") in ("platform","stop_position","station") or t.get("amenity")=="bus_station"):continue
        if e["type"]=="node" and "lon" in e and "lat" in e:p=Point(e["lon"],e["lat"]);method="node"
        elif e["type"]=="way":
            pp=geom_coords(e)
            if len(pp)<2:continue
            p=Polygon(pp).representative_point() if len(pp)>=4 and pp[0]==pp[-1] and Polygon(pp).is_valid else LineString(pp).interpolate(.5,normalized=True)
            method="way_representative_point"
        else:continue
        if t.get("amenity")=="bus_station" or t.get("public_transport")=="station":kind="station"
        elif t.get("public_transport")=="stop_position":kind="vehicle_stop_position"
        else:kind="platform_or_bus_stop"
        stops.append(({"osm_id":f'{e["type"]}/{e["id"]}',"name":t.get("name",""),"ref":t.get("ref",""),"kind":kind,"coordinate_method":method,"lon":p.x,"lat":p.y},transform(PROJ,p)))
    return stops
def main():
    OUT.mkdir(exist_ok=True)
    raw=Path("san-gil-research/routes.raw.json").read_bytes()
    rr=records(json.loads(raw))
    if {k for k,r in rr}!={"2","3","4","5"} or len(rr)!=4:raise ValueError("Unexpected route set")
    paths={};allpoints=[]
    for key,r in rr:
        legs={}
        for d in ("salida","llegada"):
            v=r[d]
            if not isinstance(v,list):raise ValueError("Unexpected geometry")
            pp=[coords(x) for x in v]
            first=next(i for i,p in enumerate(pp) if p is not None)
            pp=pp[first:]
            if any(p is None for p in pp) or len(pp)<2:raise ValueError("Internal geometry gap")
            legs[d]=pp;allpoints.extend(pp)
        paths[key]=(r.get("nameRoute"),legs)
    # Derive coverage from every source vertex; include approximately 1.5 km buffer.
    bbox=",".join(f"{v:.6f}" for v in (min(p[1] for p in allpoints)-.015,min(p[0] for p in allpoints)-.015,max(p[1] for p in allpoints)+.015,max(p[0] for p in allpoints)+.015))
    osm=query_osm(bbox);elements=osm["elements"];roads,meta,tree=road_index(elements)
    stops=stop_candidates(elements)
    stoprows=[r for r,p in stops]
    fields=["osm_id","name","ref","kind","coordinate_method","lon","lat"]
    write("osm_stops.csv",stoprows,fields)
    stop_features=[{"type":"Feature","geometry":{"type":"Point","coordinates":[r["lon"],r["lat"]]},"properties":r} for r in stoprows]
    save("osm_stops.geojson",{"type":"FeatureCollection","features":stop_features})
    relations=[{"osm_id":e["id"],"tags":e.get("tags",{}),"members":len(e.get("members",[]))} for e in elements if e["type"]=="relation" and e.get("tags",{}).get("route")=="bus"]
    save("osm_bus_routes.json",relations)
    features=[];samples=[];matches=[];coverage=[];conflicts=[]
    for key,(name,legs) in paths.items():
        pp=legs["salida"]+legs["llegada"];g=transform(PROJ,LineString(pp))
        features.append({"type":"Feature","geometry":{"type":"LineString","coordinates":pp},"properties":{"app_id":key,"name":name,"status":"original_circuit_candidate"}})
        legstats={}
        for d,pts in legs.items():
            h=transform(PROJ,LineString(pts));rows=audit(h,roads,meta,tree)
            samples.extend({"app_id":key,"leg":d,**r} for r in rows)
            # Consecutive reverse/off-network observations are review zones.
            groups=[]
            for row in rows:
                if row["status"] not in ("reverse","off_network"):continue
                if groups and groups[-1][-1]["status"]==row["status"] and row["along_m"]-groups[-1][-1]["along_m"]<=40:groups[-1].append(row)
                else:groups.append([row])
            for group in groups:
                conflicts.append({"app_id":key,"leg":d,"status":group[0]["status"],"from_m":group[0]["along_m"],"to_m":group[-1]["along_m"],"samples":len(group),"osm_ways":"|".join(map(str,sorted({r["osm_way"] for r in group}))),"streets":"|".join(sorted({r["street"] for r in group if r["street"]}))})
            distances=sorted(r["nearest_road_m"] for r in rows)
            legstats[d]={"length_m":round(h.length,2),"sample_counts":dict(Counter(r["status"] for r in rows)),"nearest_road_p95_m":distances[math.ceil(.95*len(distances))-1],"nearest_road_max_m":distances[-1]}
        nearcount=Counter()
        for row,p in stops:
            dist=p.distance(g)
            if dist>100:continue
            # Find multiple distinct passes before assuming a single sequence.
            along=0;hits=[]
            for a,b in zip(g.coords,list(g.coords)[1:]):
                seg=LineString([a,b])
                if seg.length<.01:continue
                dd=p.distance(seg)
                if dd<=min(30,dist+5):hits.append((along+seg.project(p),dd))
                along+=seg.length
            clusters=[]
            for s,dd in hits:
                if clusters and s-clusters[-1][-1][0]<=75:clusters[-1].append((s,dd))
                else:clusters.append([(s,dd)])
            passes=[min(c,key=lambda x:x[1]) for c in clusters] or [(g.project(p),dist)]
            for s,dd in passes:
                q=g.interpolate(s);v=vector(g,s)
                cross=v[0]*(p.y-q.y)-v[1]*(p.x-q.x) if v else 0
                side="indeterminate" if abs(cross)<1 or row["kind"]=="vehicle_stop_position" else "left" if cross>0 else "right"
                matches.append({"app_id":key,**row,"distance_m":round(dd,2),"along_m":round(s,2),"side_hint":side,"multiple_passes":len(passes)>1,"status":"candidate_only"})
            nearcount["within_100m"]+=1
            if dist<=30:nearcount["within_30m"]+=1
        coverage.append({"app_id":key,"name":name,"circuit_length_m":round(g.length,2),"join_m":round(distance(legs["salida"][-1],legs["llegada"][0]),2),"closure_m":round(distance(pp[0],pp[-1]),2),"legs":legstats,"osm_stop_proximity":dict(nearcount)})
    save("source_circuits.geojson",{"type":"FeatureCollection","features":features})
    write("road_samples.csv",samples,["app_id","leg","along_m","lon","lat","nearest_road_m","matched_road_m","osm_way","street","status"])
    write("conflict_zones.csv",conflicts,["app_id","leg","status","from_m","to_m","samples","osm_ways","streets"])
    write("route_stop_candidates.csv",sorted(matches,key=lambda r:(r["app_id"],r["along_m"])),["app_id",*fields,"distance_m","along_m","side_hint","multiple_passes","status"])
    report={"bbox_south_west_north_east":bbox,"osm_timestamp":osm.get("osm3s",{}).get("timestamp_osm_base"),"road_ways":len(roads),"osm_stop_elements":len(stops),"stop_kinds":dict(Counter(r["kind"] for r in stoprows)),"bus_route_relations":len(relations),"turn_restriction_relations":sum(e["type"]=="relation" and e.get("tags",{}).get("type")=="restriction" for e in elements),"conflict_zones":len(conflicts),"routes":coverage,"source_sha256":hashlib.sha256(raw).hexdigest(),"attribution":"OpenStreetMap contributors (ODbL); InfoBusetas source snapshot","limitations":"Sampled direction/proximity heuristics, not a connected legal path or turn restriction audit. Stations and platforms may duplicate stop positions. Relation-only stops not projected. Stop proximity is not boarding authorization; no GTFS or geometry modifications."}
    save("summary.json",report);print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
