# Local conflict review — 2026-12-10

Source: [run 48485566394](https://github.com/ColombiaTransit/gtfs-san-gil/actions/runs/48485566394), artifact 16373205172, expires 2026-12-17. All nine GraphHopper bus alternatives returned; all have zero sampled reverse and off-network observations. None passed all geometric screens; no composite changes selected.

| App ID | Street | Padding m | Original m | Alternative m | Max bidirectional P95 m | Max deviation m |
|---|---|---:|---:|---:|---:|---:|
| 3 | Calle 10 | 40 | 260 | 777.52 | 113.20 | 121.65 |
| 3 | Calle 10 | 70 | 320 | 558.12 | 149.67 | 150.10 |
| 3 | Calle 10 | 100 | 380 | 348.56 | 99.78 | 100.86 |
| 3 | Calle 8 | 40 | 160 | 180.60 | 54.33 | 54.33 |
| 3 | Calle 8 | 70 | 220 | 209.51 | 54.47 | 54.63 |
| 3 | Calle 8 | 100 | 280 | 269.40 | 54.34 | 54.49 |
| 4 | Calle 11 | 40 | 220 | 807.11 | 288.55 | 290.14 |
| 4 | Calle 11 | 70 | 280 | 751.29 | 268.94 | 283.75 |
| 4 | Calle 11 | 100 | 340 | 691.29 | 242.04 | 256.31 |

Endpoint snap distances all <=7.44 m. Six unaffected legs screened with zero reverse observations. Mateguadua salida retains 15 reverse observations, Tierrero llegada retains 8. P95 threshold 45 m, maximum 100 m, length ratio 0.7–1.6. Calle 8 is close to a plausible adjacent-street alternative; Calle 10 and especially Calle 11 require checking actual operator street sequences and current one-way rules, not simply relaxing thresholds. Operator maps and Firebase may share provenance. Preserve all original geometries as research candidates until evidence supports changes. No further generalized reconstruction. 
