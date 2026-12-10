# Cootrafonce and Cootraguanenta geometry review — 2026-12-10

Sources: the existing PMM vector-centerline extraction from the supplied Plan Maestro Movilidad San Gil.pdf (figure 76 p155; table 26 p154 and terminal table/map p157); OSM snapshot from run 48485103229; Cootrafonce reverse routing proposals from run 48495929822 and refined composites from run 48500914016. This is historical route reconstruction, not current timetable confirmation.

## Three remaining Cootrafonce detours

Retest local historic intervals only with an OSM directed road graph. Sample every 100m, allow up to three candidate projections within 40m and absolute tangent agreement >=0.7; require compatible ordinary oneway/bus/psv direction. Compare alternate candidate sequences at stride 1/2, corridor penalties 30/60, weighted graph paths between successive candidates. Evaluate historical coverage and proposal proximity within 50m and bidirectional P95 at 20m sampling. Accept only if both coverage percentages lose no more than 3 points, worst P95 no more than 10m worse, at least 100m shorter, and candidate at least 80% of source interval.

| Route | Historical interval m (reverse) | Existing m | Shortest tested m | Result |
|---|---|---:|---:|---|
| Paloblanca | 4800–3150 | 2128.91 | 1652.60 | rejected: historical coverage 88.1% to 81.0%; even 2081.91m alternative has 84.5% and insufficient savings |
| Bella Isla | 12450–9450 | 4394.87 | 3858.97 | rejected: historical coverage 84.9% to 74.3%, P95 222.36m |
| Bella Isla | 3150–1500 | 3014.69 | 1678.37 | rejected: historical coverage 100% to 81.0% |

Keep both previously screened composite editor candidates unchanged: Paloblanca 23516.83m including the 2026 extension and unconfirmed connectors, Bella Isla 21447.03m. Stop generalized optimization pending new operator evidence. Remaining detours and service identity remain unverified.

## Cootraguanenta
Run the same local corridor matching method on both complete historical candidate centerlines and both orientations, with closure at the projected historical endpoint. Do not equate historical Terminal automatically with modern San Martin / Almendros; table 28 and authorization table 26 differ in names/operator labels. Modern operator PDFs remain unavailable.

| Historical candidate | Order | OSM candidate m | Historic→candidate P95 m | Candidate→historic P95 m | Historic covered within 50m | Candidate within 50m |
|---|---|---:|---:|---:|---:|---:|
| Jose Antonio Galan – Ciudadela (source 13323.12m) | source | 12771.79 | 90.56 | 83.30 | 87.9% | 92.2% |
| same | reverse | 13769.11 | 22.43 | 21.42 | 99.6% | 98.6% |
| Terminal (source 12106.12m) | source | 12234.64 | 79.21 | 89.82 | 83.9% | 84.7% |
| same | reverse | 13188.85 | 28.09 | 67.43 | 99.3% | 93.0% |

Select reverse order as the better research proposal for both; sample each selected OSM candidate at approximately 100m intervals including both endpoints. Store 139 Galan and 133 Terminal via points in data/cootraguanenta-routing-anchors.csv, not stop coordinates. Workflow review-cootraguanenta.yml validates the proposals with the organization GraphHopper bus profile, chunks of at most 10 points, checks joins, closure, sample direction/proximity, distance against the sparse anchor line and length. Thresholds are geometric screens, not current service approval. Source-derived historical centerlines are not redistributed. OSM attribution: OpenStreetMap contributors (ODbL).

No changes to the existing four Cotrasangil shapes, stops, frequencies or GTFS generation. No new operating windows or current route approval established.

## GraphHopper validation completed

Run [48502122223](https://github.com/ColombiaTransit/gtfs-san-gil/actions/runs/48502122223) succeeded. Both routes passed the geometric screen. Galán 13679.66m, Terminal 12985.95m; both have zero closure and chunk join gaps, zero sampled reverse/off-network observations and endpoint snap 0.05m. Bidirectional P95 versus sparse anchor chord reference 12.93/17.80m and 13.34/18.13m respectively; maxima 35.75m and 33.63m. Adopt as historical editor-review candidates, not current-service verification. All eight historic route identities now have working geometry candidates (four existing Cotrasangil, two Cootrafonce, two Cootraguanentá). Historical Terminal identity/current San Martín equivalence and present operation still unresolved. No additional trips, stops, frequencies or release created.
