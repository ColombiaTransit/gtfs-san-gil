# Historical centerlines — 2026-12-10

Source: user-provided 265-page municipal PMM PDF, p155 figure 76; p157 table 28 confirms circular service, p154 table 26 reports authorized routes. The two black outline strokes following each filled ribbon in the PDF vector stack are separately continuous. Resampled at 0.4 PDF points, monotonic banded dynamic time warping (100 samples), averaged paired strokes, projected using the previous similarity transform and simplified at 1 m. All eight reconstructed routes close within 14 m. Direction is unverified. Local output historical-centerlines.geojson, extraction code scripts/extract_pmm_centerlines.py. Raw extracted PDF-derived lines are not republished here.

| Layer | Historical label candidate | Length m | Closure m | OSM median m | P95 m |
|---|---|---:|---:|---:|---:|
| 1909 | José Antonio Galán – Ciudadela | 13323.12 | 13.09 | 4.62 | 16.90 |
| 1912 | Mateguadua | 9578.05 | 7.94 | 8.35 | 18.10 |
| 1915 | Terminal | 12106.12 | 0.72 | 5.12 | 20.92 |
| 1918 | Carrera 10 – Almendros | 14104.37 | 8.11 | 9.14 | 26.97 |
| 1921 | Libertad – Bosque | 12218.95 | 8.02 | 11.34 | 34.35 |
| 1924 | Villa Olímpica | 11793.18 | 7.86 | 7.93 | 32.06 |
| 1927 | Paloblanca | 21315.21 | 7.82 | 10.56 | 33.10 |
| 1930 | Bella Isla | 18182.59 | 7.94 | 13.48 | 37.20 |

OSM proximity sampled every 20 m within prior bbox, same snapshot as run 48485103229. All P95 paired-edge gaps are 8.39–8.57 m, consistent with outline separation, not ground-position accuracy. Source order gives conflicting one-way votes on all circuits; no blanket reversal selected. Historical authorization lengths differ from reconstructed geometry, e.g. Galán 10.2 km vs 13.32 km, Paloblanca 22.3 km vs 21.32 km. Historical terminal labels and authorized operator labels differ; do not silently equate Terminal with modern San Martín. Overlap check at 30 m (1001 evenly spaced samples each): 71.03% of Paloblanca within Bella Isla, 84.12% converse; PMM table 25 gives 71%/83%. Supports layer identification but not current operation.

## Georeference test
An affine robust nearest-road fit with checkerboard spatial holdout improved median 5.83→4.09 m and 6.89→5.35 m, but worsened P95 47.01→50.13 and 46.23→46.80 m. Full fit median 6.33→4.70, P95 46.63→47.71. Retain the previous similarity fit rather than optimize local discrepancies without independent control points.

## 2026 extension
The validated 1251.94 m extension starts within 5.74 m of the historical Paloblanca line at 18989.61 m; there are also nearby passages at 2336.43 m (10.57 m) and 10557.74 m (22.28 m). The end at Carrera 3/Calle 6A is 104.16 m from the historical centerline, closest chainage 10434.71 m. Median extension-to-old-route distance 59.56 m, max 211.72 m. Do not splice automatically: multiple passes and no direct historical endpoint match. Preserve extension and old circuit separately.

## Next routing review
Sampled every 150 m, select nearest eligible OSM road within 25 m with absolute tangent dot >=0.8; retain way ID and projected offset in data/cootrafonce-historical-anchor-candidates.csv. Paloblanca 107 anchors, 37 missed samples, max interval 900 m, first source anchor at 600 m; Bella Isla 83 anchors, 40 missed, max interval 1200 m. Test source and reverse sequences via GraphHopper bus, 10 anchors per request, shared endpoint between chunks. This is proposal generation only. Missing terminal and gaps, routing deviations and 2026 insertion remain open. No existing Cotrasangil shape or GTFS changed.

Annex p262 is an example bus bay design, not an installed stop inventory. Latest municipal download attempt 48490825477 reached a validation HTML page, no PDF; original uploaded PDF remains the reproducible input. No current legal boarding or service evidence added.

## GraphHopper routing results

Run 48495929822 succeeded, artifact 16376287837. Four joined proposals, no failed requests, zero measured chunk endpoint gaps and zero sampled reverse/off-network observations. Compare bidirectional nearest distances every 20 m to the extracted historical centerline, cropped to covered chainages (Paloblanca 600–21315 m; Bella Isla 0–18182.59 m).

| Route | Order | Routed length m | Historic→proposal P95 m | Proposal→historic P95 m | Chunks outside length ratio | Historic→proposal within 50m | Proposal→historic within 50m |
|---|---|---:|---:|---:|---:|---:|---:|
| Paloblanca | source | 25763.01 | 46.83 | 79.54 | 2 | 97.1% | 89.6% |
| Paloblanca | reverse | 21897.75 | 70.62 | 43.96 | 0 | 92.1% | 95.9% |
| Bella Isla | source | 23694.76 | 53.58 | 73.67 | 2 | 93.6% | 87.8% |
| Bella Isla | reverse | 22512.58 | 54.83 | 72.51 | 1 | 93.3% | 89.2% |

Paloblanca reverse is the more economical working candidate (5.7% longer than the covered historical interval), but misses some historical corridors and 600 m near the terminal. Bella Isla reverse is shorter but still 23.8% longer than the historical centerline. Neither is accepted as a current trip. Investigate substantive detours and extension attachment only. Keep the four Cotrasangil shapes unchanged.
