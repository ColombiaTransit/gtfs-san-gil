# GTFS San Gil

Research and provisional GTFS for urban public transport in San Gil, Santander, Colombia.

## Editor draft

The seven-route, three-operator editor draft was built and checked successfully in [run 48546002522](https://github.com/ColombiaTransit/gtfs-san-gil/actions/runs/48546002522). Download `gtfs-san-gil-editor-draft.zip` from its `san-gil-editor-gtfs` artifact (expires 2026-12-17).

- Cotrasangil: La Libertad, Mateguadua, Tierrero and Villa Olímpica — original geometry, stops and timetable retained.
- Cootraguanentá: José Antonio Galán and historical Terminal candidate (correspondence with current San Martín–Almendros unverified).
- Cootrafonce: Paloblanca, including the 2026 extension candidate. Bella Isla remains outside the draft pending contemporary operation evidence.

Seven shapes, nine provisional stops, 21 trip templates and 21 frequency rows. Original four-route rows and calendar were checked against the initial editor draft. MobilityData 9.0.1: zero errors and 22 warnings (21 missing trip_headsign, one missing feed contact information); no system errors.

The new route service assumptions in [proposed-service-expansion.json](research/proposed-service-expansion.json) are consumed by the generator; the file records the approval-stage decisions. Frequencies are 15 minutes for Cotrasangil and 10 minutes for the three additions. Inherited working windows and historical scaled runtimes remain estimates. Colombian holidays are generated with python-holidays. Continuous boarding and dispatch anchor positions remain unverified. This is not a public passenger timetable or a release.

## Sources and research

- InfoBusetas public Firebase route endpoint `features/san_gil/rutas.json`.
- [Cotrasangil route maps](https://cotrasangil.com/contenido/rutas-san-gil).
- Historical municipal mobility plan, 2014 assessment, supplied PDF; reconstructed route candidates checked against OSM and GraphHopper.
- [Current operation review](research/current-operation-review.md).
- [Historical stop-sign inventory](research/pmm-stop-sign-inventory.csv): georeferencing postponed.

The build currently depends on source and baseline Actions artifacts expiring in December 2026; archive or replace these dependencies before expiration to maintain repeatability. Source reuse clearance, current route alignments and boarding rules are unresolved. OpenStreetMap contributors (ODbL).
