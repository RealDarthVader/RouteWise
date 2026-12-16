# Scope and limitations

- One vehicle, one start, one to ten distinct deliveries. A stop counts when scheduled. Passing its intersection earlier does not complete the delivery.
- Distance is the objective. Estimated moving minutes equal metres × 0.06 / km/h. No live traffic, parking, unloading time, road safety advice or commercial navigation guarantees.
- Nearest Neighbour can make a poor early choice. A 50-pass reversal search can settle at a local minimum. The original order remains eligible. Failure of every tested order does not prove impossibility on directed roads.
- Thapar uses a schematic map and a single approximate 300 m reference. All road lengths and moving times are estimates. Willow Campus is synthetic, with five dead ends. Clicks snap within 75 m. No addresses, buildings outside the graph, turn restrictions or lane-level routing. Imported data may be incomplete or have one-way traps. Overlapping roads can be hard to select. The drawing uses a local projection. See dataset notes for attribution.
- Visualization is limited to 500 vertices. Its snapshots can consume quadratic space. Full directed pair searches, in-memory rendering and unpaginated JSON history target small networks.
- Local mode uses single-user SQLite. Bind it to loopback only. The hosted demo uses browser storage. Clearing site data removes saved trips. Optional PostgreSQL history uses a browser cookie for access. Dataset bytes identify versions, so even JSON formatting changes can disable reopening. CSV export still works.
- Native browser controls and SVG replace React, Vite, Leaflet, Tailwind, Lucide and Recharts under the no-install constraint. Node's built-in test runner replaces Vitest. Live OSMnx importing remains unverified.
