"""Build the seven-route editor draft, preserving the original four Cotrasangil patterns."""
import csv,json,math,zipfile,hashlib
from pathlib import Path
from datetime import date
import holidays
from pyproj import Transformer
from shapely.geometry import LineString,Point
from shapely.ops import transform
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"build"
PROJ=Transformer.from_crs(4326,32618,always_xy=True).transform
def read(p):
    with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def write(p,rows):
    if not rows:raise ValueError(f"No records {p}")
    with p.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def clock(s):
    s=int(s);return f"{s//3600:02d}:{s//60%60:02d}:{s%60:02d}"
def parse(t):
    h,m=map(int,t.split(":"));return h*3600+m*60
def main():
    OUT.mkdir(exist_ok=True);folder=OUT/"gtfs";folder.mkdir(exist_ok=True)
    cfg=json.loads((ROOT/"data/service-profile.json").read_text())
    start=date.fromisoformat(cfg["calendar_start"]);end=date.fromisoformat(cfg["calendar_end"])
    speed=cfg["commercial_speed_kmh"]/3.6
    if speed<=0 or end<start:raise ValueError("Invalid service profile")
    anchors=read(ROOT/"data/endpoint-anchors.csv")
    candidates=read(ROOT/"data/intermediate-stop-candidates.csv")
    raw=(ROOT/"osm-review/source_circuits.geojson").read_bytes()
    shapes={f["properties"]["app_id"]:f for f in json.loads(raw)["features"]}
    if set(shapes)!={"2","3","4","5"} or len(anchors)!=8:raise ValueError("Unexpected source snapshot")
    expansion=json.loads((ROOT/"research/proposed-service-expansion.json").read_text())
    if not expansion["status"].startswith("editor_service_assumptions_approved"):raise ValueError("Unapproved expansion profile")
    selected={r["route_key"]:r for r in expansion["routes"] if r["operation_review"]["decision"].startswith("eligible_for_provisional_editor_expansion")}
    if set(selected)!={"cootraguanenta-galan","cootraguanenta-terminal","cootrafonce-paloblanca"}:raise ValueError("Unexpected active expansion routes")
    geometry_sources=[
        ("cootraguanenta-review/review.geojson","cootraguanenta-galan",lambda p:p.get("route")=="galan-reverse" and p.get("screen_pass") is True,"Calle 4A Sur / Carrera 27 (referencia)"),
        ("cootraguanenta-review/review.geojson","cootraguanenta-terminal",lambda p:p.get("route")=="terminal-reverse" and p.get("screen_pass") is True,"Terminal de Transportes (referencia)"),
        ("cootrafonce-refined-review/review.geojson","cootrafonce-paloblanca",lambda p:p.get("kind")=="composite_review" and p.get("route")=="Paloblanca" and p.get("status")=="editor_review_candidate_not_current_service","Paloblanca (referencia)")
    ]
    extra_hashes={}
    for path,rid,match,anchor_name in geometry_sources:
        blob=(ROOT/path).read_bytes();extra_hashes[path]=hashlib.sha256(blob).hexdigest()
        found=[f for f in json.loads(blob)["features"] if match(f["properties"])]
        if len(found)!=1:raise ValueError(f"Missing or ambiguous reviewed geometry: {rid}")
        f=found[0];pp=f["geometry"]["coordinates"]
        g=transform(PROJ,LineString(pp))
        if abs(g.length-selected[rid]["length_m"])>1 or Point(g.coords[0]).distance(Point(g.coords[-1]))>10:raise ValueError(f"Geometry snapshot mismatch: {rid}")
        if f["properties"].get("reverse_samples")!=0 or f["properties"].get("off_network_samples")!=0:raise ValueError(f"Geometry screen failed: {rid}")
        shapes[rid]={"geometry":f["geometry"],"properties":{"name":selected[rid]["name"],"app_id":rid}}
        # Route anchors are not a physical stop survey. Keep stable IDs, one per circuit.
        for role,xy in (("start",pp[0]),("end",pp[-1])):
            anchors.append({"app_id":rid,"role":role,"stop_id":f"sg-{rid}-terminal","stop_name":anchor_name,"lat":xy[1],"lon":xy[0],"status":"historical_dispatch_reference_unverified_boarding"})
    profiles=cfg["profiles"];cal=[];exc=[];holiday_rows=[]
    days=["monday","tuesday","wednesday","thursday","friday","saturday","sunday"]
    for service,p in profiles.items():
        cal.append({"service_id":service,**dict(zip(days,p["days"])),"start_date":start.strftime("%Y%m%d"),"end_date":end.strftime("%Y%m%d")})
        if parse(p["start"])>=parse(p["end"]) or p["headway_minutes"]<=0:raise ValueError("Invalid time band")
    co=holidays.country_holidays(cfg["holiday_country"],years=range(start.year,end.year+1))
    for day in sorted(co):
        if not start<=day<=end:continue
        holiday_rows.append({"date":day.isoformat(),"name":co[day]})
        if day.weekday()==6:continue
        normal="saturday" if day.weekday()==5 else "weekday"
        exc.extend([{"service_id":normal,"date":day.strftime("%Y%m%d"),"exception_type":2},{"service_id":"sunday_holiday","date":day.strftime("%Y%m%d"),"exception_type":1}])
    stops={};route_rows=[];shape_rows=[];trips=[];times=[];freq=[];qa=[]
    def add_stop(sid,name,lat,lon,desc):
        if sid not in stops:stops[sid]={"stop_id":sid,"stop_name":name,"stop_lat":lat,"stop_lon":lon,"location_type":0,"stop_desc":desc}
    for rid,f in sorted(shapes.items()):
        pp=f["geometry"]["coordinates"]
        g=transform(PROJ,LineString(pp));shape_id=f"sg-{rid}-circuit"
        rr={a["role"]:a for a in anchors if a["app_id"]==rid}
        if set(rr)!={"start","end"}:raise ValueError("Missing endpoints")
        route_rows.append({"route_id":f"sg-{rid}","agency_id":selected[rid]["agency_id"] if rid in selected else "cotrasangil","route_short_name":"","route_long_name":f["properties"]["name"].removeprefix("Ruta "),"route_type":3,"continuous_pickup":cfg["continuous_pickup"],"continuous_drop_off":cfg["continuous_drop_off"],"route_desc":("Borrador: geometría histórica reconstruida; equivalencia con San Martín sin confirmar; horarios estimados." if rid=="cootraguanenta-terminal" else "Borrador: geometría reconstruida y horarios estimados; recorrido actual sin verificar." if rid in selected else "Borrador de revisión; horarios y lugares de ascenso/descenso estimados.")})
        along=0;last=None;seq=0
        for xy,(x,y) in zip(pp,g.coords):
            if last:
                delta=math.hypot(x-last[0],y-last[1])
                if delta<.001:continue
                along+=delta
            last=(x,y);seq+=1
            shape_rows.append({"shape_id":shape_id,"shape_pt_lat":xy[1],"shape_pt_lon":xy[0],"shape_pt_sequence":seq,"shape_dist_traveled":round(along,3)})
        pattern=[]
        for role,s in (("start",0.),("end",along)):
            a=rr[role]
            q=transform(PROJ,Point(float(a["lon"]),float(a["lat"])))
            if q.distance(Point(g.coords[0 if role=="start" else -1]))>0.1:raise ValueError("Endpoint snapshot mismatch")
            add_stop(a["stop_id"],a["stop_name"],a["lat"],a["lon"],"Punto de referencia del recorrido; ubicación de parada no confirmada.")
            pattern.append((s,a["stop_id"]))
        for c in candidates:
            if c["app_id"]!=rid or c["decision"]!="editor_candidate":continue
            s=float(c["source_along_m"])
            q=transform(PROJ,Point(float(c["lon"]),float(c["lat"])))
            if not 0<s<along or abs(q.distance(g.interpolate(s))-float(c["distance_m"]))>.5:raise ValueError("Candidate geometry mismatch")
            sid="osm-4426210354"
            add_stop(sid,c["name"],c["lat"],c["lon"],"Paradero OSM; asignación a rutas pendiente de confirmación.")
            pattern.append((s,sid))
        pattern.sort()
        duration=selected[rid]["runtime_minutes"]*60 if rid in selected else round(along/speed)
        qa.append({"app_id":rid,"length_m":round(along,2),"estimated_runtime_min":round(duration/60,2),"pattern_stops":len(pattern),"geometry_status":"historical_reconstructed_editor_candidate" if rid in selected else "unresolved_direction_conflicts" if rid in ("3","4") else "screened_original","stop_status":"provisional"})
        for service,p in profiles.items():
            tid=f"sg-{rid}-{service}"
            trips.append({"route_id":f"sg-{rid}","service_id":service,"trip_id":tid,"shape_id":shape_id,"direction_id":0})
            for i,(s,sid) in enumerate(pattern):
                t=clock(round(s/along*duration) if rid in selected else round(s/speed))
                times.append({"trip_id":tid,"arrival_time":t,"departure_time":t,"stop_id":sid,"stop_sequence":i+1,"pickup_type":1 if i==len(pattern)-1 else 0,"drop_off_type":1 if i==0 else 0,"shape_dist_traveled":round(s,3),"timepoint":0})
            window=expansion["work_windows"][service] if rid in selected else [p["start"],p["end"]]
            headway=selected[rid]["headway_minutes"][service] if rid in selected else p["headway_minutes"]
            if parse(window[0])>=parse(window[1]) or headway<=0:raise ValueError("Invalid route-specific frequency band")
            freq.append({"trip_id":tid,"start_time":clock(parse(window[0])),"end_time":clock(parse(window[1])),"headway_secs":headway*60,"exact_times":0})
    agency=[{"agency_id":"cotrasangil","agency_name":"Cotrasangil","agency_url":"https://cotrasangil.com/contenido/rutas-san-gil","agency_timezone":cfg["timezone"],"agency_lang":"es"}]
    agency.extend([{"agency_id":"cootraguanenta","agency_name":"Cootraguanentá","agency_url":"https://cootraguanenta.com/servicios/","agency_timezone":cfg["timezone"],"agency_lang":"es"},{"agency_id":"cootrafonce","agency_name":"Cootrafonce","agency_url":"https://cootrafonce.com/","agency_timezone":cfg["timezone"],"agency_lang":"es"}])
    info=[{"feed_publisher_name":"ColombiaTransit - borrador","feed_publisher_url":"https://github.com/ColombiaTransit/gtfs-san-gil","feed_lang":"es","feed_start_date":start.strftime("%Y%m%d"),"feed_end_date":end.strftime("%Y%m%d"),"feed_version":"editor-draft-20261210-seven-routes"}]
    tables={"agency.txt":agency,"routes.txt":route_rows,"stops.txt":list(stops.values()),"shapes.txt":shape_rows,"trips.txt":trips,"stop_times.txt":times,"frequencies.txt":freq,"calendar.txt":cal,"calendar_dates.txt":exc,"feed_info.txt":info}
    if (len(stops),len(trips),len(times),len(freq))!=(9,21,48,21):raise ValueError("Unexpected editor draft counts")
    for n,r in tables.items():write(folder/n,r)
    with zipfile.ZipFile(OUT/"gtfs-san-gil-editor-draft.zip","w",zipfile.ZIP_DEFLATED) as z:
        for n in sorted(tables):z.write(folder/n,n)
    write(OUT/"pattern-review.csv",qa);write(OUT/"colombian-holidays.csv",holiday_rows)
    summary={"status":cfg["status"],"table_counts":{n:len(r) for n,r in tables.items()},"geometry_sha256":hashlib.sha256(raw).hexdigest(),"expansion_geometry_sha256":extra_hashes,"approved_expansion":expansion,"patterns":qa,"holiday_count":len(holiday_rows),"assumptions":cfg,"limitations":"Editor only; seven route candidates, Bella Isla excluded. Historical Terminal/San Martin identity, modern alignments, continuous boarding authorization, terminal positions, service times and source reuse rights unverified. No public release."}
    (OUT/"build-summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2));print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
