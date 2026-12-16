# RouteWise

- [x] 0 Project setup
- [x] 1 Adjacency list
- [x] 2 Demo network and OSM importer
- [x] 3 Dijkstra
- [x] 4 A-star
- [x] 5 Breadth-first search
- [x] 6 Delivery optimization
- [x] 7 Temporary closures
- [x] 8 Routing API
- [x] 9 SQLite history and CSV
- [x] 10 Responsive navigation
- [x] 11 Interactive planner
- [x] 12 Comparison charts
- [x] 13 Search playback
- [x] 14 Integration and edge tests
- [x] 15 Measured benchmarks
- [x] 16 Technical documentation
- [x] 19 Final QA and CI
- [x] 20 Trace the Thapar diagram and calibrate the auditorium road
- [x] 21 Integrate campus routing and interactive map selection
- [x] 22 Document the two networks and verify campus routing
- [x] 23 Rewrite the README around architecture and a verified delivery example
- [x] 24 Keep repository documentation focused on the application

Campus checks covered all 103 vertices from Main Entrance, detours, API comparisons, visualization events, history and CSV. Browser checks confirmed the 300 m route, the approximately 373 m detour and the original demo workflow. The campus measurements remain estimates.

## Original verification notes

- 60 Python tests and 3 Node tests passed. No failures or skips. Ruff and static build passed.
- The four-stop browser test passed twice, including CSV blob contents and 375 px planner width. Direct map selection was checked separately.
- The native JavaScript, CSS and SVG frontend replaces the requested package-based UI under the no-install instruction. Phase 0 startup and browser integration were verified during later integration work.
- Optional importer conversion passed on a local fixture. Live OSMnx download, fresh dependency installation and hosted GitHub Actions were not run. No deployment or push.

- [x] 25 Add PostgreSQL support and isolate visitor history
- [x] 26 Prepare Vercel entry point, public schematic and deployment guide
- [x] 27 Deploy the root FastAPI application on Vercel
- [x] 28 Verify the public auditorium route and link the deployment in the README
- [x] 29 Keep live demo history in browser storage without a database connection
