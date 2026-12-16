# Architecture

A graph links vertices (locations) by edges (roads). RoadGraph.nodes and edges index records by ID. Use len for counts, in for membership and .get for optional lookups. Each adjacency list holds outgoing (neighbour, road) pairs. Reading the list costs expected O(1), scanning it O(degree). Parallel roads retain distinct IDs. weight returns the minimum length, while searches record the actual edge taken. Sparse roads use O(V + E) space compared with O(V²) cells for a matrix, which offers constant-time pair lookup.

## Request lifecycle

FastAPI serves native ES modules and the JSON API. On startup the dataset loader creates two read-only road networks per process. The network_api function binds a separate routing handler set to each graph. The client chooses a URL prefix so one tab cannot change the other tab’s network. The browser owns unfinished trips, temporary closures, selected chart and playback cursor. The backend owns all route costs and calculations.

1. Optimize route snapshots the form via JSON and disables duplicate submission.
2. Pydantic validates the plan. The endpoint verifies all IDs and passes ordinary arguments to optimize.
3. The matrix runs the selected heap search for each ordered pair. Every neighbour iteration filters the same request-local blocked set. A two-way edge ID blocks both directions.
4. Original, greedy and reversal candidates reuse those paths. Infeasible legs are labelled. The shortest feasible enabled candidate wins, preferring the original in ties.
5. The browser checks the request revision, displays the summary and renders the actual road geometry. Closing another road clears the result but remembers the previous length for comparison.
6. A separate save request recalculates and writes saved_routes. Columns are integer primary key id, route_name, created_at (UTC ISO string), dataset_id (truncated SHA-256), request JSON and result JSON. This denormalization keeps historical costs and paths together. The UI disables reopening against a different dataset. SQLite is local to the server working directory by default.
