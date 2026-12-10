# Cootrafonce local refinement — 2026-12-10

Inputs: uploaded PMM PDF-derived historical centerlines, OSM audit artifact 16371734400 (run 48485103229), historical GraphHopper proposals artifact 16376287837 (run 48495929822), validated 2026 extension artifact 16373984048 (run 48489987396). Existing reverse-order proposals remain working references, not verified current service.

## Directed OSM graph local review
Build a directed graph from OSM way nodes and geometry, split edges at reference anchor projections, honor ordinary oneway/bus/psv and access tags, exclude footpaths and conditional roads. For each of five high-excess chunks, try thinned existing anchor sequences and minimize edge length weighted by proximity to the corresponding historic interval. Compare candidates with the historical line at 20 m samples in both directions. Require historical coverage within 50m no more than 3 percentage points below baseline, proposal coverage likewise, length at least 80% of historical interval and at least 100m shorter than previous proposal, maximum bidirectional P95 no more than 10m worse. No explicit turn restriction audit; OSM data may be incomplete.

| Route | Historic chainage m (reverse order) | Previous length m | Selected OSM candidate m |
|---|---|---:|---:|
| Paloblanca | 14550–12900 | 2472.71 | 1892.54 |
| Paloblanca | 4800–3150 | 2128.91 | none |
| Bella Isla | 16950–14400 | 3662.68 | 2581.41 |
| Bella Isla | 12450–9450 | 4394.87 | none |
| Bella Isla | 3150–1500 | 3014.69 | none |

Paloblanca selected: historic coverage within 50m remains 100%; candidate within 50m improves 95.2%→96.9%, candidate-to-historic P95 47.52→29.50m. Bella Isla selected: historic coverage 91.5%→92.2%; candidate coverage 69.2%→92.4%, candidate-to-historic P95 180.57→53.77m. These are geometric comparisons only.

## Paloblanca closure and extension
Existing reverse proposal starts near the historic terminal and ends roughly 600m short in historic chainage. Directed OSM closure candidate measures 910.82m. The earlier full-road reconstruction had multiple passes near the extension start; choose the later passage of the reverse candidate near chainage 20100m (Carrera 5, heading toward the illustrated starting intersection) for review. Entry connector 115.74m; exact accepted extension 1251.94m; exit via local road to original proposal at 20400m measures 240.21m, alternative rejoin at 20900m measures 657.60m. The shorter exit is the first review candidate, not an operator-confirmed connection. Composite with closure and extension, before applying detour correction, is 24116.80m with maximum join gap 0.29m. The 580m local correction may reduce this further.

## Next action
Store sparse OSM-derived via points at approximately 80m spacing in data/cootrafonce-local-review-anchors.csv. Workflow review-cootrafonce-local.yml tests six local alternatives using GraphHopper bus, without recalculating other sections. Any passing candidate remains editor-only. Exact historic terminal boarding position, extension attachment to actual current service, current Bella Isla operation, and three unresolved detour zones remain unconfirmed. Keep all existing Cotrasangil shapes and stop associations unchanged. No GTFS expansion or public release yet. OSM attribution: OpenStreetMap contributors (ODbL).

## GraphHopper validation completed

Run 48500914016 completed successfully; artifact 16379697776 (cootrafonce-refined-review). All six local alternatives passed the declared geometric screen against sparse OSM reference anchors, with zero reverse/off-network samples. Selected shorter replacements 1872.61 m and 2597.13 m respectively. Closure 910.91 m, extension entry 115.77 m, selected exit 240.17 m (longer alternative 657.59 m). Composites: Paloblanca 23516.83 m, closure 0.00 m, max join 0.30 m; Bella Isla 21447.03 m, closure 0.35 m, max join 0.00 m. Both have zero sampled reverse/off-network observations. Bella Isla still 3.26 km (18%) longer than historical centerline. Paloblanca includes the exact 2026 extension fragment and proposed connectors, which are not independently confirmed. Adopt both as editor review candidates only, no production or GTFS modification. Next review the two substantial Bella Isla detours and one Paloblanca detour; then Cootraguanentá.
