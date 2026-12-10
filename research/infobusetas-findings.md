# InfoBusetas and Cotrasangil comparison — 2026-12-10

Source: [run 48484572232](https://github.com/ColombiaTransit/gtfs-san-gil/actions/runs/48484572232), artifact 16371419741, expires 2026-12-17. Public endpoint `https://rutas-busetas-yopal-default-rtdb.firebaseio.com/features/san_gil/rutas.json` returned four enabled records, keys 2–5. Raw SHA-256 cd9746be9d6dbc4d6e8f42991be06174599c5cc85a9cbff121e868101a5382d8. All four original Cotrasangil maps received and visually inspected.

| App ID | Published route | Salida km | Llegada km | Valid points | Intermediate join m | Circuit closure m |
|---|---|---:|---:|---:|---:|---:|
| 2 | La Libertad – Hospital | 8.221 | 5.869 | 321 | 3.49 | 2.86 |
| 3 | Mateguadua | 7.458 | 5.066 | 195 | 4.52 | 3.24 |
| 4 | Tierrero | 7.285 | 7.885 | 408 | 2.68 | 2.91 |
| 5 | Villa Olímpica – Hospital | 6.918 | 5.282 | 221 | 1.68 | 8.77 |

Distances are haversine; 10 nulls are leading array items, none internal. Maximum consecutive source point distances respectively 224.4, 250.7, 167.1, 165.9 m; road following not verified. Combined length approximately 54 km. Candidate circuits should concatenate salida then llegada, not automatically generate two independent services. Operator descriptions explicitly return to La Libertad, Mateguadua and Jovito respectively. Tierrero starts at Mesón del Cuchicute and ends at Comfenalco; verify whether these are separate boarding points even though app geometry nearly closes. No geometry changes yet.

## Operator map comparison

- La Libertad: Villa del Prado, terminal, Avenida Santander, Puente de la 15, Parque Principal, SENA, Ciudad Futuro, Hospital, Avenida Ragonessi, Puente de la 10, terminal, La Libertad.
- Mateguadua: UNISANGIL, La Floresta, Puente Rojas Pinilla, Parque Principal, Fátima, Pablo Sexto, Hospital, Colegio San José de Guanentá, Ciudad Futuro, SENA, Parque Principal, UNISANGIL, Mateguadua.
- Tierrero: Mesón del Cuchicute, San Gil Plaza, San Martín, Puente Nuevo de la 15, Avenida Ragonessi, Hospital, Almendros, Colegio San José, SENA, Casa de Mercado, Puente Rojas Pinilla, Avenida Santander, San Martín, terminal, San Gil Plaza, Comfenalco.
- Villa Olímpica: Jovito, terminal, Calle 26, Carrera 18, Comité Municipal de Tejo, Carrera 19, Clínica Foscal, Puente Rojas Pinilla, Malecón, Parque Principal, Calle 21, Antiguo Cementerio, Colegio San José, Hospital, Pablo Sexto, Parque Principal, Puente Rojas Pinilla, Calle 16A, Carrera 19, Comité de Tejo, Jovito.

Descriptions closely match Firebase sitiosExtend, with small omissions/wording differences. They likely share a source; not independent proof of shape accuracy. Maps lack a georeferenced stop inventory and exact service schedules. Landmarks are not verified stops.

## Service

Every record has `Cada 15 minutos` for all three day types. Raw hours Mon–Fri and Sun/holiday `[06:00,07:00]`, Saturday `[06:00,06:00]`. Possible 12-hour notation (19:00 and 18:00), unverified; do not silently assume. Historical 2014 plan indicates eight circular routes and different frequencies. Four app records cover Cotrasangil only; no claim of complete municipal network. Research other operators and contemporary operating rules.

Next: private Overpass road direction and stop inventory audit, review source shapes and terminal names, investigate fixed stops vs flexible boarding; then compare other operators and historical route allocations. No production feed, no raw third-party data committed; source reuse rights not confirmed.
