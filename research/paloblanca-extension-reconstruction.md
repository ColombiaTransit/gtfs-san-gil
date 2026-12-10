# Paloblanca partial extension — 2026-12-10

The user-supplied operator image was reinspected. The green illustrated segment and ordered landmarks support the following candidate: Carrera 5 from Calle 5 via the school at Calle 8A and the hospital near Calle 10, turn onto Calle 11 by the Coliseo, then Carrera 3 toward the parish near Calle 6A. The illustrated geometry is schematic; the exact connection beyond the parish is not established.

The existing Overpass snapshot (run 48485103229, OSM timestamp 2026-12-09T21:19:51Z) contains a contiguous sequence of four named OSM ways, divided into six anchor-to-anchor segments in data/paloblanca-extension-segments.csv. The explicit OSM path measured locally in UTM 18N is 1251.94 m. Calle 11 is traversed in the mapped one-way direction; Carrera 5 and Carrera 3 have two-way tags. This is a partial reconstruction, not an accepted full trip pattern.

Independent location references:
- School: Calle 8A and Carrera 5 area; municipal report https://sangil.gov.co/loader.php?idFile=25130 (document reports murals on Carrera 5). School anchor is an intersection, not a boarding point.
- Hospital Regional: Carrera 5 #9-102, https://www.sanidadfuerzasmilitares.mil.co/entidad/dependencias/grupo-prestacion-operacion-servicios-salud/portafolio-red-servicios/portafolio-red-servicios-2025/red-externa/fuerza-ejc/s-hospital-regional-san-gil-22
- Coliseo Lorenzo Alcantuz: OSM way 507730979, https://mapcarta.com/W507730979.
- Meme's Helados: OSM node 12539545330, https://mapcarta.com/N12539545330; near Carrera 5 / Calle 5 intersection.
- Parish: Carrera 3 #5A-50, https://diocesisdesocorroysangil.org/ma-aux-sdrafami-sjuandios-1; OSM node 4304765119 https://mapcarta.com/N4304765119. Candidate terminates at the nearby Carrera 3 / Calle 6A intersection, not the building or verified stop.
- San Gil Plaza: Carrera 17 #35-46, https://sangilplaza.co/contacto/.

Historical PMM table of route terminals lists Paloblanca at Vía Bucaramanga km 4 and Bella Isla at Calle 3 / Carrera 12A. Its route overlap matrix reports 71% of Paloblanca shared with Bella Isla and 83% of Bella Isla shared with Paloblanca. https://es.scribd.com/document/521588260/PLAN-MAESTRO-DE-MOVILIDAD-PARA-EL-MUNICIPIO-DE-SAN-GIL . These are historical clues, not enough to reconstruct either complete route. The gas station La Paloblanca is listed at km 5 and is not automatically the route terminal. The operator's extension announcement and August 2026 video announcement are mirrored at https://www.govserv.org/CO/San-Gil/100896592625942/Cootrafonce-LTDA . No complete video or base route recovered in this search.

Workflow reconstruct-paloblanca.yml extracts the explicit OSM path and compares a multi-anchor GraphHopper bus route without replacing it. The approach leaves San Gil Plaza to Calle 5, onward routing from parish to Paloblanca and return journey unmodeled. Do not generate a GTFS trip from this fragment. OSM attribution: OpenStreetMap contributors (ODbL).

## GraphHopper result

Run 48489987396 completed successfully; artifact 16373984048 expires 2026-12-17. Explicit OSM length 1251.94 m, GraphHopper 1251.99 m, bidirectional P95 0.29 m, maximum deviation 0.35 m, start/end snap 0.02/0.04 m, zero sampled reverse and off-network observations in both. Consistency screen passed. Adopt this partial path as working geometry, not an independently confirmed official trip. Remaining connections and return itinerary unresolved; no GTFS trip generated.
