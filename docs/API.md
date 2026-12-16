# Local HTTP API

Use http://127.0.0.1:8000/thapar/api for the default campus view. For example, POST /thapar/api/routes/shortest with {"start":"main_gate","destination":"auditorium"} returns about 300 m. Graph metadata includes diagram.scale in metres per source pixel and diagram.targets for building selection. Distances are schematic estimates.

The following examples use the Willow demo base URL http://127.0.0.1:8000/api. Health is shared at /api/health. Send application/json for POST. GET and DELETE take no body. Interactive schemas and responses are in /docs when Swagger assets are available. The app itself needs no internet.

## Example bodies

```json
{"start":"main_gate","destination":"central_library","blocked_edges":[]}
```

This is Pair. Search adds an optional algorithm of dijkstra (default), astar or bfs. Plan replaces destination with stops and excludes bfs.

```json
{"start":"main_gate","stops":["south_gate","central_library","hostel_a"],"algorithm":"astar","optimization":"nearest_neighbor_2opt","return_to_start":false,"blocked_edges":[],"average_speed_kmph":20}
```

Plan defaults to dijkstra, nearest_neighbor_2opt, false, no closures and 20. Other modes original and nearest_neighbor restrict which candidates may win. All candidates are returned for comparison. Save wraps a Plan in request. Supply the current graph id as dataset_id.

```powershell
$base = 'http://127.0.0.1:8000/api'
$graph = Invoke-RestMethod "$base/graph"
$plan = @{ start='main_gate'; stops=@('south_gate','central_library','hostel_a') }
Invoke-RestMethod "$base/routes/optimize" -Method Post -ContentType application/json -Body ($plan | ConvertTo-Json)
$save = @{ route_name='Campus run'; dataset_id=$graph.id; request=$plan }
Invoke-RestMethod "$base/history" -Method Post -ContentType application/json -Body ($save | ConvertTo-Json -Depth 5)
```

## Reference

Each example path follows /api. Success returns JSON with 200 unless specified.

Method and example path | Input | Purpose and response
---|---|---
GET /health | none | Readiness, {"status":"ok","application":"RouteWise"}
GET /graph | none | Active id, name, geographic flag, nodes and edges with geometry
GET /locations | none | All nodes with id, name, x, y and category
GET /locations/search?q=library | optional substring | Case-insensitive node list, possibly empty
GET /locations/nearest?x=0&y=0 | two finite numbers | Nearest node or null, no snap threshold on this endpoint
POST /routes/shortest | Search | Path result
POST /routes/compare | Pair | Object keyed by bfs, astar and dijkstra with Path results
POST /routes/visualize | Search | Path with expansion events, networks up to 500 nodes
POST /routes/optimize | Plan | Summary described below
POST /history | Save | 201, recomputed saved record with id, route_name, created_at UTC, dataset_id, request and result
GET /history | none | Records newest first
GET /history/1 | integer ID | One record
DELETE /history/1 | integer ID | Removes record and returns {"deleted":1}
GET /history/1/export | integer ID | CSV attachment for saved original and selected legs
POST /history/export | Save | Recompute and export without saving

Path has path (node IDs), edge_ids, distance_m, hops, nodes_visited, visited_order, reachable, execution_time_ms and events. Events are null except for visualization, where each snapshot contains node, distance and unique frontier IDs. An unreachable search returns 200, false, empty paths and null distance and hops.

Summary has original, greedy, improved and final. Each has order, path, edge_ids, segments (path, edge_ids and distance_m), distance_m and a nullable error. Remaining fields include algorithm, optimization, stop_count, distance_saved_m, percentage_saved, estimated_minutes, runtime_ms and two_opt (attempts, swaps, initial_m, improved_m, runtime_ms). Missing baselines yield null savings.

Unknown history IDs return 404. A changed network on save returns 409. Validation errors return 422 with a detail message. Use valid string IDs, 1–10 distinct stops excluding start, known road IDs, boolean return flag and numeric speed 1–150. Extra plan fields are rejected. Save requires a nonblank name up to 80 characters and a feasible result. CSV columns identify route, UTC timestamp, algorithm, order type, endpoints, metres and road IDs.
