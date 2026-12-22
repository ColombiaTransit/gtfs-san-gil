# GTFS San Gil

GTFS feed for the urban buses of San Gil, Santander, Colombia: seven loop routes of Cotrasangil, Cootraguanentá and Cootrafonce.

**Download:** https://github.com/ColombiaTransit/gtfs-san-gil/releases/latest/download/gtfs-san-gil.zip

This feed is unofficial and largely based on estimates. San Gil publishes no stops or timetable, and three of the seven routes follow a mobility plan of 2014. The [release notes](https://github.com/ColombiaTransit/gtfs-san-gil/releases/latest) list all assumptions.

## Building and releasing

```sh
pip install 'holidays>=0.60,<1'
python scripts/build_gtfs.py
```

This writes `build/gtfs-san-gil.zip` from the tables in `data/`. The calendar covers three months from the build date; use `--start` for another date. [PROVENANCE.md](data/PROVENANCE.md) describes every table and how it was made.

*Build and validate GTFS* does the same with tests and the MobilityData validator. *Release GTFS* publishes the feed when the data or scripts change on `main`, and every month to extend the calendar. The download address stays the same.

## Research

- [Evidence that the routes run](research/current-operation-review.md) and [service values from the plan of 2014](research/service-expansion-findings.md)
- [Operators other than Cotrasangil](research/other-operators.md) and [the Paloblanca change of 2026](research/cootrafonce-paloblanca.md)
- [Boarding rules](research/boarding-rules.md), [leads for stops](research/stop-inventory-leads.md) and [stop signs in the plan of 2014](research/pmm-stop-sign-inventory.csv)

These notes describe workflows, scripts and data that are no longer in the repository. They are in the history, up to commit `95989a7`.

## Next steps

- Get the current route maps of Cootraguanentá when its website works again, or ask the operator.
- Ask the Secretaría de Tránsito for authorised routes, hours, stops and the current fare.
- Ask Cootrafonce whether Bella Isla still runs.
