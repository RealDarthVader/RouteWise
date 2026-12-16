# Seven days to explain RouteWise

Choose **Demo / custom map** in the header for the Willow Campus examples in this guide. The web app opens on Thapar Campus.

Work from the repository root. Spend 15 minutes reading, 30 minutes writing code and 15 minutes explaining it without notes. Make practice changes in a separate copy. Use a disposable database and reset the demo after experiments. Attempt each exercise before reading the check.

## Day 1 · Trace the application

Read README, backend/main.py, frontend/src/main.js and ui.js. Find lifespan, health, go and api. Revise virtual environments, modules, HTTP verbs and JSON. Start Uvicorn using the existing environment, open the app and inspect /api/health and /api/graph. Sketch browser → API → graph and API → SQLite.

Exercise — send the example Plan in API.md, then remove stops. Explain both status codes.

Check — a valid plan returns 200 with four candidates. A missing list returns 422 before optimization. A virtual environment picks an interpreter and library search path. This workspace reuses available packages.

Self-test — Which process serves the map? What survives refresh? FastAPI serves static modules and JSON. Unsaved browser state resets. Saved history remains in SQLite.

## Day 2 · Build a graph and queue

Read graph.py, dataset.py, scripts/demo.py and bfs in search.py. Revise directed adjacency, sets and FIFO queues. Trace add_node, add_edge, neighbors and load.

Exercise — in a practice script load campus and add a location and road.

```python
from backend.dataset import load
from backend.graph import Node, Edge
g, _ = load()
g.add_node(Node("lab", "Robotics Lab", -40, 0, "place"))
g.add_edge(Edge("lab_link", "main_gate", "lab", 70))
```

Use dataset.save with a separate filename and set ROUTEWISE_GRAPH to that path for the server. Check both directions. Write BFS independently from a blank file. Mark on enqueue, remember incoming roads and stop on removal of the goal.

Check — there are 121 locations and 180 roads. The lab needs one hop from the gate. A queue on the unmodified gate-to-library query chooses the one-hop bypass.

Self-test — why mark early? Multiple parents could enqueue the same node. Why use lists? Most possible road pairs do not exist.

## Day 3 · Rebuild Dijkstra

Read weighted and result in search.py and test_search.py. Revise tuple ordering, heapq, distance dictionaries and predecessor chains. Close the source and write your own function taking a graph, two IDs and a blocked set. Start with zero, skip stale pops, relax and reverse the parent chain. Compare outputs on at least three pairs.

Exercise — change the r0 length in a copy of the JSON to 500 before loading, then try blocking r0 instead. In the UI use Close roads and click between Main Gate and Junction 1.

Check — originally 236.33 m to Central Library. The 358.74 m bypass wins under either modification. A closure affects just that request.

Self-test — why can discovery be premature? The bypass is discovered before the two-hop improvement. What if the target is disconnected? The heap empties and distance is null.

## Day 4 · A* and distance bounds

Read RoadGraph.straight, add_edge, a_star and src/lab.js. Revise Pythagoras, radians, Haversine and g+h. Draw a 3-by-4 triangle. Compare searches on the same pair with the same blocked set. Replay each at slow speed.

Exercise — make a custom road of length 2 between (0,0) and (3,4). Print graph.safe and compare both weighted searches. Try one degree along the equator in geographic mode.

Check — straight distance is 5, so the graph disables the estimate. The geographic result is about 111,195 m. Optimal distances agree even if visits differ.

Self-test — can A* be slower? Yes, calculating h costs work. What keeps a settled node final? The verified consistent bound and non-negative weights.

## Day 5 · Order the deliveries

Read optimize.py, test_optimize.py and orders in scripts/benchmark.py. Revise pair caching, greedy choices, segment reversal and permutations. Manually fill the S,A,B,C matrix from ALGORITHMS.md.

Exercise — implement greedy and a full reversal pass from memory. Compare closed ABC and ACB. Then change the stop cap in a practice copy, updating Plan.stops, optimize, planner.js checks and counts, docs and boundary tests. Try reducing it to five before increasing it.

Check — the closed costs are 15 and 12. Five deliveries plus the start require 30 searches. Ten require 110. Keep exact checks capped at seven.

Self-test — why rescore all legs? Reversal changes internal directions. Why compare the input again? Greedy can worsen an efficient order.

## Day 6 · Connect the UI and storage

Read schemas.py, history.py, planner.js, map.js and ui.js. Trace prepare, save, render and draw. Revise SQLAlchemy transactions, JSON columns, Fetch, SVG viewBox and event handlers. Compare trip.input with React component state conceptually. Here a change explicitly calls render. Compare SVG pan and zoom with the role of a Leaflet layer.

Exercise — change speed from 20 to 40. Add a delivery note by introducing a bounded string with an empty default in Plan. Add a matching input and update blank and restoration code. In main.plan remove the note from the arguments sent to optimize, leaving the original Plan intact for history.prepare. Display the escaped note in history and test round trips.

Check — estimated moving time halves, metres stay fixed. Storing a note in request JSON avoids changing the SQLite table. Older records need a default when displayed.

Self-test — why check the graph ID? A saved edge may refer to a different road after regeneration. What prevents stale lines? change clears trip.result.

## Day 7 · Measure and defend

Read scripts/benchmark.py, tests/test_integration.py, BENCHMARKS.md, LIMITATIONS.md and INTERVIEW_PREPARATION.md. Revise independent oracles, medians, p95 and complexity. Run tests and benchmark commands in README.

Exercise — add a successful relaxation counter to weighted, increment only when candidate improves, and include it in result and PathResult. For BFS count first discoveries separately or expose null. Add a comparison column and a test on S,A,T. Keep timings separate from visualization.

Check — when S first discovers both A and T, then A improves T, Dijkstra performs three successful relaxations. One stale heap entry remains when the goal is popped.

Self-test — explain why a seven-stop mean gap cannot prove global optimality. Describe how timing excludes HTTP. Redraw the architecture, implement BFS and Dijkstra on paper, then explain the four-stop browser demonstration without notes.
