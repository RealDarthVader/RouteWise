# Follow one request

Choose **Demo / custom map** in the header for the Willow Campus examples in this guide. The web app opens on Thapar Campus.

Use the repository root for all commands. Open browser developer tools on the Network panel if you want to inspect the JSON. In this build a plain JavaScript object plays the role of component state.

1. **frontend/index.html and src/main.js** provide the root and navigation. The initial graph response becomes a dictionary from IDs to display labels. go switches pages and stops playback so a timer cannot draw on a different page.
2. **src/planner.js** creates trip.input through blank. Select Main Gate, then South Gate, Central Library and Hostel A. pick changes stops in order. change discards stale geometry. Without this invalidation a newly blocked edge could still appear blue. Revision numbers prevent older responses replacing a later edit.
3. **src/ui.js** takes an endpoint and optional body. api serializes the plan with Fetch, returns parsed data or downloads a CSV blob. esc protects imported names inserted in HTML. Without the endpoint base rule the separate development server would send requests to itself.
4. **backend/main.py** receives POST /api/routes/optimize. **schemas.py** converts the JSON into Plan and rejects unsupported types, duplicated stops and invalid speed. validate checks membership. Without these checks a typo could look like an unreachable location.
5. **dataset.py** loads the JSON once, builds the graph and fingerprints the bytes. **graph.py** stores immutable Node and Edge records in dictionaries. neighbors takes an ID and blocked set and yields only legal pairs. Two directions share one campus road ID.
6. **search.py** runs weighted for each ordered pair. For Main Gate to Central Library, the bypass reaches the heap at 358.74. The path through j1 replaces it at 236.33. result follows parents and returns the actual road IDs. A parent node alone cannot distinguish parallel roads. bfs uses a separate deque and the same result builder. record supplies snapshots only for visualization.
7. **optimize.py** calls matrix on four locations, producing 12 cached paths and costs. The input is 4,309.32 m. greedy starts at Main Gate, chooses Central Library, then Hostel A, then South Gate. two_opt tries all three reversals without finding a shorter trip. assemble joins legs, keeping just one shared endpoint. Repeated intermediate intersections are allowed.
8. optimize compares eligible orders, returns 2,700.28 m and saves 1,609.04 m. Summary serializes this with timings and alternatives. At 20 km/h, moving time is about 8.10 minutes.
9. **src/map.js** converts graph coordinates to SVG points. roadMap returns draw, which looks up each edge geometry. This preserves bends. The original is grey and the chosen road blue. Zoom changes the viewBox. **style.css** stacks panels at narrow widths and styles points and labels.
10. **history.py** receives the original settings and graph ID on save. prepare recalculates on the server to avoid trusting client totals. Timing can differ from the first calculation. SQLAlchemy commits the record in a transaction. Opening restores its settings and snapshot. Export walks stored legs. Without the fingerprint gate a saved path could point to unrelated roads.

## Read the other paths

- **src/lab.js** accepts the graph and a visualization flag. lab creates a separate closure list. comparison maps three results to rows and proportional bars. playback takes snapshots and a cursor, assigning colours from frontier and settled lists. Removing the timer cleanup would leave old intervals running.
- **scripts/demo.py** builds a connected graph by linking each new point to an earlier one. **scripts/import_osm.py** converts a drive graph into the same schema. Neither script runs inside a request. Without demo.json the default loader cannot start.
- **scripts/benchmark.py** runs searches and orders on seeded inputs, then writes raw records and the report. **frontend/build.js** checks syntax and copies static files. The backend serves the source directly, so checking the build alone cannot prove browser behaviour.
- **backend/tests** separates graph, search, closures, ordering, HTTP and temporary database checks. **frontend/ui.test.js** covers rendering helpers. **frontend/smoke.html** exercises actual controls and the live API against a disposable history file.

The `assemble` function skips the first node of each segment to avoid duplicating shared endpoints.

```python
[order[0]] + [node for segment in segments for node in segment["path"][1:]]
```

For paths [S,X,A] and [A,Y,B], this yields [S,X,A,Y,B]. Removing the slice would double A.
