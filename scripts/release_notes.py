"""Check the built feed and print the release notes in Markdown."""
import csv
import io
import json
import sys
import zipfile
from collections import defaultdict
from pathlib import Path


def main(directory):
    notices = json.loads((directory / "validation/report.json").read_text())["notices"]
    count = lambda level: sum(n.get("totalNotices", 0) for n in notices if n.get("severity") == level)
    if count("ERROR"):
        raise SystemExit("Validator errors; refusing release")
    with zipfile.ZipFile(directory / "gtfs-san-gil.zip") as z:
        rows = lambda name: list(csv.DictReader(io.StringIO(z.read(name + ".txt").decode())))
        routes, stops, info, trips, bands = rows("routes"), rows("stops"), rows("feed_info")[0], rows("trips"), rows("frequencies")
        agency = {a["agency_id"]: a["agency_name"] for a in rows("agency")}
    day = lambda d: f"{d[:4]}-{d[4:6]}-{d[6:]}"
    trip = {t["trip_id"]: t for t in trips}
    minutes = defaultdict(set)
    for f in bands:
        t = trip[f["trip_id"]]
        minutes[t["route_id"], t["service_id"]].add(int(f["headway_secs"]) // 60)
    cell = lambda v: "/".join(map(str, sorted(v))) + " min" if v else "no service"
    print("""GTFS feed for the urban buses of San Gil, Santander: seven loop routes of Cotrasangil, Cootraguanentá and Cootrafonce. Unofficial: made by ColombiaTransit, not by the city or the operators.

**This feed is less certain than our feeds for larger cities.** San Gil publishes no stops or timetable. Bus stops and passing times are estimates, and three of the seven routes are based on a mobility plan of 2014.

**Download:** https://github.com/ColombiaTransit/gtfs-san-gil/releases/latest/download/gtfs-san-gil.zip

| Operator | Route | Weekdays | Saturday | Sunday and public holidays |
|---|---|---|---|---|""")
    for r in routes:
        cells = " | ".join(cell(minutes[r["route_id"], s]) for s in ("weekday", "saturday", "sunday"))
        print(f"| {agency[r['agency_id']]} | {(r['route_short_name'] + ' ' + r['route_long_name']).strip()} | {cells} |")
    print(f"""
Valid from {day(info['feed_start_date'])} to {day(info['feed_end_date'])}. {len(stops)} stops. MobilityData validator: errors 0, warnings {count('WARNING')}.

## From published sources

- **The four Cotrasangil routes:** the course on the [route maps of the operator](https://cotrasangil.com/contenido/rutas-san-gil), and a bus every 15 minutes according to the InfoBusetas app.
- **The routes of Cootraguanentá and Cootrafonce:** the operators name these routes in 2026. Cootrafonce announced a new course for Paloblanca in August 2026: via Colegio La Presentación, the hospital and Carrera 3.

## Assumptions

- **Three older courses:** the lines of José Antonio Galán, San Martín - Almendros and Paloblanca come from the municipal mobility plan of 2014. Paloblanca includes the change of 2026. The current maps of Cootraguanentá could not be opened.
- **San Martín - Almendros:** the plan calls this route *Terminal*. It passes both neighbourhoods, along the same streets as Tierrero, so the feed treats it as the current Ruta 2 of Cootraguanentá.
- **Headway of those three routes:** every 10 minutes, the longer end of the 5 to 10 minutes in the plan. The same headway is used on all days.
- **Service hours:** 06:00 to 19:00, and to 18:00 on Saturdays, for the start of a loop. They are based on unclear times in the app for Cotrasangil. Buses may run earlier or later.
- **Bus stops:** one stop comes from OpenStreetMap. The others were placed near street crossings, about every 270 metres in town and 500 metres on the main roads. In practice buses often stop where passengers ask.
- **Travel times:** 18 km/h on average for Cotrasangil. For the other routes, the time in the plan was scaled to the current length.

**Not included:**
- **Bella Isla** (Cootrafonce). It is in the plan of 2014, but no sign was found that it still runs.
- **Fares.** No fare for 2026 was found.

Corrections are welcome as an [issue](https://github.com/ColombiaTransit/gtfs-san-gil/issues), in Spanish or English. [PROVENANCE.md](https://github.com/ColombiaTransit/gtfs-san-gil/blob/main/data/PROVENANCE.md) describes how the data was made.

Lines, stops and stop names contain data © OpenStreetMap contributors, available under the [ODbL](https://www.openstreetmap.org/copyright).

> **En español:** feed no oficial de siete rutas urbanas circulares. San Gil no publica paraderos ni horarios. Los paraderos, las frecuencias y las horas de paso son aproximados, y tres recorridos se basan en el plan de movilidad de 2014.""")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
