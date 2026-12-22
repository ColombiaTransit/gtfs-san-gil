# Where the data comes from

Made on 22 December 2026 from:

- **Cotrasangil:** the lines and headway in the InfoBusetas app, compared with the route maps of the operator.
- **Plan Maestro de Movilidad San Gil (2014):** the lines, run times and headways of José Antonio Galán, Terminal and Paloblanca.
- **Cootrafonce:** the announcement of the new course of Paloblanca (2026).
- **OpenStreetMap:** streets, crossings, landmarks and one bus stop.

| File | Contents |
|---|---|
| `routes.csv` | Route names, operator, start of the loop and the headsign for the first half |
| `stops.csv` | Stops. Estimated stops have an id starting with `e-`; `osm-…` is a bus stop in OpenStreetMap |
| `patterns.csv` | Stop order per route, with the distance along the line in metres, the run time in seconds and the headsign from that stop |
| `shapes.csv` | Route lines |
| `service.csv` | Service hours and headway per route and day type |

## How it was made

- **Lines:** the lines of prerelease `v0.1.0`, matched to the streets with respect for one-way streets. On Mateguadua this moves the bus from Calle 10 to Calle 11 and Carrera 7 for a few blocks. Two short dead ends on the San Martín line and some on Paloblanca were removed.
- **Loops:** every route is one round trip from its first stop. The headsign changes at the far end: near the hospital, at Almendros, or on Avenida Santander for Paloblanca.
- **San Martín - Almendros:** this is *Terminal* in the plan. The line runs along Transversal 21 in San Martín and on the road to the airport at Almendros, like the Tierrero route of Cotrasangil.
- **Stops:** placed just before a street crossing: 190 to 400 metres apart in town, 350 to 750 metres on main roads. Routes on the same street share their stops.
- **Names:** the crossing or the nearest street, with a landmark in brackets when it is within 75 metres.
- **Run times:** Cotrasangil at 18 km/h on average. The other routes use the time in the plan, scaled to the length of the line: 74, 49 and 62 minutes. Main roads count as 1.5 times faster than city streets.

Older scripts and data are in the repository history up to commit `95989a7`.
