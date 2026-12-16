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
- [x] 17 Interview preparation
- [x] 18 Seven-day learning guide
- [x] 19 Final QA and CI

## Verification notes

- 60 Python tests and 3 Node tests passed. No failures or skips. Ruff and static build passed.
- The four-stop browser test passed twice, including CSV blob contents and 375 px planner width. Direct map selection was checked separately.
- The native JavaScript, CSS and SVG frontend replaces the requested package-based UI under the no-install instruction. Phase 0 startup and browser integration were verified during later integration work.
- Optional importer conversion passed on a local fixture. Live OSMnx download, fresh dependency installation and hosted GitHub Actions were not run. No deployment or push.
