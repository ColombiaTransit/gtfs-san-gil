# PMM vector extraction — 2026-12-10

User supplied the complete municipal Plan Maestro de Movilidad San Gil 2015–2025, Informe 2 Fase 1, 265 pages, SHA256 fd3e6d726c94f84b28e9e1a0a28ab024c553f6a91bd127f1c52821cb75ee3401. Source PDF remains with the maintainer; do not redistribute the complete report in the public repo. Earlier page numbering was off by one: table 26 is on PDF/printed p154, figure 76 route map p155, table 28 and figure 78 terminal map p157, table 29 p160. Annex 1 pp258–265 contains vector signage drawings; p262 explicitly includes bus bay design (SEÑALIZACIÓN – BAHÍAS PARADA DE BUSES), not proof of installed or currently served stops. No stop coordinates accepted from these drawings yet.

## Vector layers

Figure 76 p155 has 2850 drawing objects, including 8 colored, filled route ribbons with black boundary paths. Each route ribbon is a continuous vector boundary, NOT an ordered trip polyline. Coordinates extend beyond the visible map clip, including the Paloblanca layer. Color labels below are inferred by matching route ribbon ends to the historical terminals in figure 78, not a published route color legend.

| PyMuPDF drawing index (zero-based) | RGB hex | vertices | inferred route |
|---|---|---:|---|
| 1909 | BF00FF | 1404 | José Antonio Galán – Ciudadela |
| 1912 | 00C700 | 723 | Mateguadua |
| 1915 | FFB300 | 695 | Terminal (historical Cootraguanentá label) |
| 1918 | 00BFFF | 1063 | Carrera 10 – Almendros (historical terminal map label) |
| 1921 | F0F000 | 802 | Libertad – Bosque |
| 1924 | ABABAB | 851 | Villa Olímpica |
| 1927 | 66FFFF | 1900 | Paloblanca |
| 1930 | A3FF33 | 1256 | Bella Isla |

Terminal map and table 26 use differing route/operator labels, particularly Terminal and Carrera 10–Almendros. Do not silently reconcile them with modern routes. Paloblanca and Bella Isla have distinctive terminal matches (approximate ribbon-to-marker distances 8.5 and 4.7 m respectively), though shared route portions can pass other terminals. Historical route geometry and current status are different questions.

## Preliminary georeference

Matched corresponding historic grey road strokes across pp155 and 157. Panel transformation (PDF points, y downward): p157 = 0.7478891605708953 * p155 + [31.44807193068314,283.90221870559907]. Approximate terminal control points on p157 and OSM intersections: Bella Isla Calle 3/Carrera 12A at (362.64,614.52) -> (-73.1250111,6.5445332); Libertad Calle 27/Carrera 14 (164.14,493.78) -> (-73.1466432,6.5570658); Terminal Calle 30/Av Santander (153.13,523.16) -> (-73.1484687,6.5547531). Historical terminal symbols are approximate; control residuals after road fit are 28.42, 87.29, 35.58 m.

Robust similarity fit against the OSM road samples from run 48485103229 (OSM snapshot 2026-12-09T21:19:51Z) yielded transformation from p155 into UTM 18N (EPSG:32618):
- center in PDF points: [260.98599234542706,347.5351629591673]
- UTM center: [705659.4561433494,724618.4646089929]
- a=9.111903434338124; b=0.035395304038322355; tx=-19.673018642825788; ty=8.605932127223443
- u=x-center_x; v=-(y-center_y); easting=center_E+tx+a*u-b*v; northing=center_N+ty+b*u+a*v.
- Historic road sample nearest current road sample distances: median 6.33 m, P75 12.84 m, P90 24.11 m, P95 46.63 m. These are in-sample fit distances, not independent accuracy certification.

Local extraction produced san-gil-pmm-route-bands.geojson (8 MultiLineString boundary features, WGS84) and san-gil-pmm-georeference.json. The extracted historic route objects are not redistributed in the repo pending source reuse review. Extraction script accepts the maintainer's original PDF and recreates the approximate output.

Next: improve georeference with distributed identifiable intersections, recover centerlines/road corridor candidates, determine ordered traversal using historical dispatch points and OSM/GraphHopper, then compare the Paloblanca 2026 extension. Avoid interpreting the two sides of the drawn ribbon as separate directions or arbitrary closure as valid travel. No new trip pattern or accepted GTFS geometry yet. Retain all four existing Cotrasangil editor shapes.
