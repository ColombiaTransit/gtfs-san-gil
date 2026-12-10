"""Regression test: compare original four-route draft and check expansion assumptions."""
import csv,io,json,zipfile
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
def tables(path):
    with zipfile.ZipFile(path) as z:
        return {n:list(csv.DictReader(io.StringIO(z.read(n).decode("utf-8-sig")))) for n in z.namelist() if n.endswith(".txt")}
def same(old,new,key):
    ids={r[key] for r in old}
    if old!=[r for r in new if r[key] in ids]:raise AssertionError(f"Original rows changed: {key}")
def main():
    before=tables(ROOT/"baseline-editor/gtfs-san-gil-editor-draft.zip")
    after=tables(ROOT/"build/gtfs-san-gil-editor-draft.zip")
    for t,k in (("agency.txt","agency_id"),("routes.txt","route_id"),("stops.txt","stop_id"),("shapes.txt","shape_id"),("trips.txt","trip_id"),("stop_times.txt","trip_id"),("frequencies.txt","trip_id")):
        same(before[t],after[t],k)
    for t in ("calendar.txt","calendar_dates.txt"):
        if before[t]!=after[t]:raise AssertionError(f"Calendar changed: {t}")
    assert len(after["routes.txt"])==7
    assert len(after["agency.txt"])==3
    assert len(after["stops.txt"])==9
    assert len(after["trips.txt"])==21
    assert len(after["stop_times.txt"])==48
    assert len(after["frequencies.txt"])==21
    assert Counter(r["agency_id"] for r in after["routes.txt"])=={"cotrasangil":4,"cootraguanenta":2,"cootrafonce":1}
    additions={"sg-cootraguanenta-galan":74,"sg-cootraguanenta-terminal":49,"sg-cootrafonce-paloblanca":62}
    assert {r["route_id"] for r in after["routes.txt"]}-{r["route_id"] for r in before["routes.txt"]}==set(additions)
    def seconds(t):
        h,m,s=map(int,t.split(":"));return 3600*h+60*m+s
    for rid,duration in additions.items():
        trips=[r for r in after["trips.txt"] if r["route_id"]==rid]
        assert {r["service_id"] for r in trips}=={"weekday","saturday","sunday_holiday"}
        for t in trips:
            tid=t["trip_id"]
            tt=[r for r in after["stop_times.txt"] if r["trip_id"]==tid]
            assert len(tt)==2 and tt[0]["stop_id"]==tt[1]["stop_id"]
            assert seconds(tt[-1]["arrival_time"])-seconds(tt[0]["departure_time"])==duration*60
            ff=[r for r in after["frequencies.txt"] if r["trip_id"]==tid]
            assert len(ff)==1 and ff[0]["headway_secs"]=="600" and ff[0]["exact_times"]=="0"
            assert ff[0]["start_time"]=="06:00:00"
            assert ff[0]["end_time"]==("18:00:00" if t["service_id"]=="saturday" else "19:00:00")
    assert not any("bella" in r["route_id"].lower() for r in after["routes.txt"])
    result={"original_cottrasangil_tables_unchanged":True,"calendar_unchanged":True,"approved_additions":additions,"route_count":7,"agency_count":3,"stop_count":9,"trip_count":21,"frequency_count":21,"bella_isla_excluded":True,"status":"passed"}
    (ROOT/"build/expansion-check.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
