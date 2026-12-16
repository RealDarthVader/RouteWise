# Interview rehearsal

Choose **Demo / custom map** in the header for the Willow Campus examples in this guide. The web app opens on Thapar Campus.

Explain only what you have verified. Credit assistance honestly. Replace personal prompts with your own experience.

## 30 seconds

RouteWise is a local delivery planner for up to ten destinations. It finds paths on a weighted road graph, improves delivery order and lets you simulate a closure. The map shows the actual roads chosen. The interesting distinction is that even perfect shortest paths can produce an inefficient trip if deliveries are scheduled in a poor order.

## 60 seconds

Start with the introduction. Add the following example. Main Gate to Central Library has a winding one-hop road and a shorter two-hop path. BFS takes the bypass while Dijkstra and A* save over 120 metres. For multiple deliveries the server builds a directed matrix, chooses nearby stops and tests reversals. Keeping the input as a candidate protects an already good order. History stores inputs and results in SQLite, so a demonstration can be reopened later.

## Two minutes

Use the first minute, then sketch the heap and matrix. The graph stores each two-way road once with two adjacency entries. Blocking its ID removes both directions for one request. Dijkstra pushes a new heap entry when a distance improves and ignores outdated entries. A* adds straight-line distance only after checking the edge lengths. The ordering code caches actual paths, which lets the UI draw the right geometry even on parallel roads. Test search against an independent library and check small orders by enumerating permutations. In the five seven-stop benchmark cases the mean gap was 0.68%. That is evidence of a limitation as well as a useful measurement.

## Five minutes at the whiteboard

1. Minute one — draw browser, API, graph and SQLite. Explain which data persists and which belongs to one trip.
2. Minute two — draw S,A,T with weights 2,3,8. Dry-run BFS and the two heap entries for T. Cross out the stale one.
3. Minute three — add straight-line h and explain consistency. Block the S–A road and show the new path without erasing any graph records.
4. Minute four — build the four-point matrix from ALGORITHMS.md. Reverse B,C, include the return and compare 15 with 12. Explain the cubic pass.
5. Minute five — contrast 7! with 10!, describe the test oracle and measured gap, then discuss one-way traps and a scaling improvement.

## Questions and answers

**1. What is RouteWise?**

A local single-vehicle delivery planner. It combines custom graph search with delivery ordering and shows the results on an interactive campus map.

**2. Why did you build this project?**

Use your real motivation. State a problem you observed, the skill you wanted to practise and why you chose a small network. Distinguish your own changes from generated code.

**3. What problem does it solve?**

A driver can visit nearby addresses in a very inefficient order. The planner compares actual road distances for several orders.

**4. How is your application different from a navigation platform?**

It uses a bounded graph, assumed speed and simulated closures. It has no turn-by-turn guidance or live sensors.

**5. What part of the project was technically challenging?**

Choose a difficulty you personally investigated. Describe the failing input, what you expected, the cause, the change and the test. A good exercise is the directed greedy failure test.

**6. Explain the architecture.**

Browser modules render SVG and call FastAPI. Python searches a local graph. SQLAlchemy writes saved requests and results to SQLite.

**7. How does a request travel from frontend to backend?**

Fetch sends a JSON Plan. Pydantic checks shape, the endpoint checks IDs, optimize returns candidates and the UI redraws their roads.

**8. Why did you choose Python?**

Python has heapq, deque and readable dictionaries. For this size the implementation stays short enough to trace by hand.

**9. Why did you choose FastAPI?**

Type declarations provide input checks and API schemas. TestClient lets tests call the same handlers without binding a port.

**10. Why did you choose SQLite?**

A file gives persistence with little setup. Single-user history needs few writes, so concurrency is a manageable limitation.

**11. How do you represent a road network?**

Vertices store locations. Edges store endpoints, metres, geometry and direction. Adjacency lists reference those edges.

**12. Why use an adjacency list?**

Intersections usually have few outgoing roads. Scanning neighbours costs O(degree) and storage O(V+E).

**13. What is a weighted graph?**

Each edge carries a cost. Here that cost is road length in metres.

**14. What is the difference between directed and undirected graphs?**

Directed edges allow only source to target. A two-way road contributes both adjacency entries under one ID.

**15. How do you handle disconnected nodes?**

When the frontier empties before the target, return reachable false, null distance and an empty path. A failed ordering names its unreachable legs.

**16. What is a priority queue?**

A collection that removes the item with the smallest priority first in these searches.

**17. How does heapq work?**

Python maintains a binary min heap in a list. Push and pop cost logarithmic time. Tuples compare priority first and use subsequent fields to break ties.

**18. How do you reconstruct a shortest path?**

Store the incoming node and road whenever a path improves. Walk back from the goal and reverse the two lists.

**19. Explain Dijkstra's algorithm.**

Start at zero, repeatedly settle the least-cost unsettled node and relax every open outgoing edge. Stop when the goal is settled.

**20. Why does Dijkstra require non-negative edge weights?**

A negative road could lower a cost after settlement. For example S to T costs 2 but S to A costs 3 and A to T costs −4. Early exit would return 2 instead of −1.

**21. Explain A* search.**

Order the heap by distance already paid plus a lower bound to the goal. Relax using actual metres.

**22. What is a heuristic?**

A practical estimate or decision rule. A* uses a distance estimate. Nearest Neighbour uses a local choice without a global proof.

**23. What is the difference between A* and Dijkstra?**

Dijkstra prioritizes g. A* prioritizes g+h. With h equal to zero they share the same priority rule.

**24. Is A* always faster?**

No. A weak bound can save few expansions and computing it adds overhead. Compare repeated measurements and visited counts.

**25. Why can't BFS always find the minimum-distance route?**

Its queue orders by hop count. The campus bypass costs 358.74 m in one hop, versus 236.33 m in two.

**26. What is edge relaxation?**

If reaching v via u costs less than the recorded value, replace that value and remember u and the road.

**27. What is the Haversine formula?**

It converts two latitude/longitude pairs to a spherical great-circle distance using half-angle sines. Inputs use radians and the radius determines units.

**28. What is the time complexity of your algorithms?**

BFS is O(V+E). Heap search on simple graphs is O((V+E) log V). After matrix creation greedy is O(k²) and each full reversal pass O(k³).

**29. What is the Travelling Salesman Problem?**

Find the cheapest tour visiting every required point and returning to the origin. Disabling return creates an open variant.

**30. Why did you use a greedy algorithm?**

It gives a quick initial order using the existing matrix. The baseline and reversal search compensate for some poor choices.

**31. How does Nearest Neighbour work?**

From the last scheduled point choose the closest unscheduled stop by road distance. Break equal costs by ID.

**32. What are its limitations?**

It ignores later legs. On a one-way graph it can choose a sink too early.

**33. Explain 2-opt with an example.**

Reverse a contiguous block and rescore. For S,A,B,C,S try S,A,C,B,S. On the example in ALGORITHMS.md the cost falls from 15 to 12.

**34. Can your solution guarantee the shortest possible delivery route?**

The weighted searches minimize each feasible leg. The delivery order is heuristic, so a different permutation can win.

**35. Why is brute force expensive?**

Ten stops yield 3,628,800 permutations. Each complete score scans up to eleven legs.

**36. What is a distance matrix?**

A lookup from ordered endpoint pairs to road distances. A to B can differ from B to A.

**37. How did you verify your optimization results?**

Tests compare shortest distances against NetworkX and small orders against permutations. They also verify road totals, stops, closures and baseline protection.

**38. How do you prevent optimization from producing a worse route?**

Keep the input among the candidates. Choose the smallest feasible cost among enabled methods, with input winning ties.

**39. How does the application handle road closures?**

The client sends blocked IDs. The neighbour iterator skips matching edges, and the planner clears stale polylines.

**40. Why do you avoid permanently modifying the graph?**

A shared mutation would affect other requests. Local sets make reopening as simple as omitting an ID.

**41. How do you validate user inputs?**

Pydantic checks ranges, lists, literals and duplicates. FastAPI handlers verify IDs against the current graph.

**42. How did you test the application?**

Point to actual tests you ran yourself. The suite includes small graphs, random seeded comparisons, HTTP errors, temporary SQLite and a browser exercise.

**43. How would you support one million road nodes?**

Profile first. Use compact integer adjacency arrays, serve map areas on demand and investigate preprocessing for repeated queries. Avoid sending a million points to a browser.

**44. How would you add live traffic?**

Model expected seconds as edge costs with timestamped observations. For A* divide straight-line distance by a reliable maximum speed or use zero.

**45. How would you support multiple delivery vehicles?**

Add a vehicle assignment stage with capacities and time windows, then improve individual orders and exchange stops across vehicles.

**46. How would you improve performance?**

For Dijkstra run one search per source until all selected targets settle. Compare distances and timing against the existing pairwise implementation.

**47. How would you handle multiple users?**

Authenticate requests, associate rows with owners, enforce ownership on every read and write, and consider a server database under concurrent writes.

**48. What are the current limitations?**

Ten deliveries, one vehicle, bounded graph, constant speed and no guaranteed global optimum.

**49. What would you change if rebuilding the project?**

Pick a trade-off you understand. For example, split the large planner render function into smaller views and rerun the browser checks.

**50. Which feature would you implement next?**

Choose a feature you would actually pursue. Service time per stop is a small extension with an easily checked ETA change.

## Common follow-ups

- Why stop on pop rather than discovery? A later relaxation can still improve a discovered target.
- Can identical distances yield different polylines? Yes. Distinct roads can have equal costs.
- Can closing a road improve a heuristic answer? It can change greedy choices even though fixed-pair shortest distances cannot decrease.
- Does a saved time represent network latency? No. The server measures computation separately and recalculates when saving.

## Five coding drills

1. Write path reconstruction from a parent dictionary and test S = T.
2. Implement queue search on a four-node cycle and count visits.
3. Implement a lazy heap and show that stale entries do not increase the visit count.
4. Compute an asymmetric matrix score for a fixed tour and its reverse.
5. Enumerate four stops and return every order tied for first place.

## Five change requests

1. Add a service-time field and keep it separate from moving time.
2. Return the maximum frontier size, distinguishing unique nodes from heap entries.
3. Restrict closures to one direction by splitting a road into two IDs.
4. Add a history filter by algorithm with a query parameter and a UI selector.
5. Replace pairwise Dijkstra calls with one multi-target search per source and verify equivalence.

## Glossary

**Vertex** — location. **Edge** — road connection. **Weight** — numerical cost. **Hop** — one traversed edge. **Frontier** — discovered but unsettled vertices. **Settled** — removed for processing. **Relaxation** — improve a tentative cost. **Admissible** — never overestimates. **Consistent** — obeys the edge-wise triangle inequality. **Permutation** — one complete ordering. **Local minimum** — no allowed single change improves cost. **Gap** — percentage excess over the exact solution. **p95** — 95th percentile. **JSON** — structured text exchanged with the API. **Transaction** — database operations committed or rolled back together.
