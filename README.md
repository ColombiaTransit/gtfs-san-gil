# GTFS San Gil

Research towards a GTFS feed for urban public transport in San Gil, Santander, Colombia.

## Sources and scope

- InfoBusetas: public Firebase route endpoint (`features/san_gil/rutas.json`), schema and availability to be checked.
- [Cotrasangil urban route maps](https://cotrasangil.com/contenido/rutas-san-gil): La Libertad–Hospital, Mateguadua, Tierrero, Villa Olímpica–Hospital.
- Historical municipal mobility plan (2014): eight circular routes; route-level travel times and headways. Current service must be verified before adopting these values.
- Operators to investigate: Cotrasangil, Cootraguanentá, Cootrafonce.

## Research workflow

The San Gil InfoBusetas workflow retrieves the public route collection and four operator maps, inventories route labels, geometry, service fields and possible stop fields, and retains results as an Actions artifact. No published GTFS, no verified current operating hours, no confirmed stop assignments or source reuse clearance yet. Do not assume that `salida` and `llegada` are independent services; first compare them to the published circular itineraries.
