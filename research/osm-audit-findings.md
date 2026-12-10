# OSM audit — 2026-12-10

Source: [run 48485103229](https://github.com/ColombiaTransit/gtfs-san-gil/actions/runs/48485103229), artifact 16371734400 (expires 2026-12-17). OSM snapshot 2026-12-09T21:19:51Z. Bbox 6.507658,-73.171100,6.578350,-73.107606. 1150 eligible road ways, four bus stop/platform nodes, two station objects, no bus route or turn restriction relations returned. OpenStreetMap contributors (ODbL).

| App ID | Route | Circuit km (projected) | Maximum sampled road distance m | Reverse samples |
|---|---|---:|---:|---:|
| 2 | La Libertad | 14.081 | 8.46 | 0 |
| 3 | Mateguadua | 12.488 | 17.74 | 15 |
| 4 | Tierrero | 15.159 | 8.89 | 8 |
| 5 | Villa Olímpica | 12.190 | 7.68 | 0 |

All 8 legs have P95 road distance below 8 m. No sample over 30 m. Preserve original digitization; local review only. The audit is a sampled geometric/direction screen, not proof of legal connected routing.

## Three localized conflicts

| Route | Leg | Chainage m from leg start | Samples | OSM way | Street |
|---|---|---|---:|---|---|
| 3 | salida | 4130–4310 | 10 | 24723296 | Calle 10 |
| 3 | salida | 4670–4750 | 5 | 1113264856 | Calle 8 |
| 4 | llegada | 1190–1330 | 8 | 429661322 | Calle 11 |

All three OSM ways are residential with oneway=yes; no bus-specific direction override is present. These are potential local wrong-way segments, not justification to reverse whole routes. Check operator street sequence and local GraphHopper bus alternatives before altering geometry. La Libertad and Villa Olímpica need no direction corrections based on this screen.

## Stop inventory

| OSM object | Name | Type |
|---|---|---|
| node/4426210354 | Hoja de Tabaco | bus stop/platform |
| node/6831609385 | Bus a Curiti | bus stop/platform |
| node/8766276595 | Busetas Cotrasangil Inteprovincia | bus stop/platform |
| node/8766318470 | Terminal de Transportes de San Gíl | bus stop/platform |
| node/5018038319 | Terminalito de San Gil | station |
| way/853323042 | Terminal de Transportes de San Gíl | station |

The last named terminal platform and station are potentially part of the same facility; the Terminalito and Bus a Curiti are close but do not establish common urban service. Three named platforms concern regional buses/terminals; only Hoja de Tabaco is an obvious additional urban stop candidate, not confirmed for any route. The same Hoja de Tabaco point is projected within 30 m of all four circuits (8.06–17.84 m) and on two passages of route 5. No assignment has been accepted. Do not equate regional boarding points, station representative points or landmarks with confirmed urban stop locations.

## Next decision

Investigate the three direction zones locally; retain remaining geometry. Seek municipal fixed-stop inventory and actual boarding rules; lack of OSM stops alone does not establish continuous boarding. Consider GTFS continuous pickup/drop-off only where supported by evidence. Scope remains four Cotrasangil routes, not verified complete municipal network. Current service times and data reuse rights remain unresolved.
