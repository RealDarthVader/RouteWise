# Measured performance

Windows-11-10.0.26300-SP0 · Intel64 Family 6 Model 170 Stepping 4, GenuineIntel · Python 3.13.2

Run python -m backend.scripts.benchmark from the root. Seed 41. See benchmarks/results for all raw rows in CSV and JSON. Times are milliseconds on one machine. No HTTP, rendering, tracing or loading in the timed searches.

## Point to point

Seeded jittered grids with gaps, separate from campus. Each size uses ten random pairs shared across algorithms and five runs per pair. The table pools 50 runs and uses inclusive p95. Visited is the mean number settled. See search.csv for hops, reachability and metres.

Nodes | Search | Median | Mean | p95 | Visited
---|---|---:|---:|---:|---:
50 | bfs | 0.0380 | 0.0368 | 0.0494 | 25.5
50 | astar | 0.0242 | 0.0277 | 0.0504 | 8.9
50 | dijkstra | 0.0584 | 0.0596 | 0.0845 | 25.4
100 | bfs | 0.0792 | 0.0852 | 0.1481 | 56.5
100 | astar | 0.0428 | 0.0765 | 0.2122 | 21.6
100 | dijkstra | 0.0969 | 0.1117 | 0.2116 | 53.7
250 | bfs | 0.2023 | 0.2064 | 0.3477 | 126.4
250 | astar | 0.1318 | 0.1316 | 0.2112 | 27.4
250 | dijkstra | 0.3739 | 0.4003 | 0.6979 | 127.7
500 | bfs | 0.3365 | 0.4375 | 1.0302 | 201.2
500 | astar | 0.1531 | 0.1680 | 0.4129 | 49.1
500 | dijkstra | 0.3746 | 0.3910 | 0.6686 | 191.3
1000 | bfs | 0.3732 | 0.5937 | 1.6089 | 408.5
1000 | astar | 0.1899 | 0.4528 | 2.3464 | 144.0
1000 | dijkstra | 0.7433 | 0.9652 | 2.2942 | 413.9

At 1,000 nodes Dijkstra settled 413.9 vertices on average and A* settled 144.0. Heuristic computation costs time too. BFS targets hops, so compare its metres separately.

## Open campus trips

Five sampled orders per size, one run each. Means include all cases. Planning time includes building the directed path matrix. Exact checks reuse a prepared matrix for both methods and time ordering only. Gap is excess over optimum divided by optimum. Ten stops have 3,628,800 permutations versus 5,040 at seven, so enumeration stops at seven.

**3 stops** · original 2234.26, greedy 1618.25, improved 1618.25, best 1618.25, saved_pct 23.34, ms 1.41. Distances in metres. Mean gap 0.00%. Mean heuristic 0.0312 ms vs exact 0.0111 ms.

**5 stops** · original 4078.26, greedy 2810.73, improved 2506.81, best 2506.81, saved_pct 36.56, ms 3.56. Distances in metres. Mean gap 0.00%. Mean heuristic 0.1067 ms vs exact 0.1735 ms.

**7 stops** · original 4967.27, greedy 3374.49, improved 3117.86, best 3117.86, saved_pct 36.85, ms 6.80. Distances in metres. Mean gap 0.68%. Mean heuristic 0.1515 ms vs exact 8.7440 ms.

**10 stops** · original 7297.39, greedy 4543.69, improved 4173.42, best 4173.42, saved_pct 42.55, ms 15.72. Distances in metres.

## Closures

One Dijkstra rerun per destination from Main Gate, closing the first road taken. These five cases cannot predict traffic or arbitrary failures.

- central_library via closure r0 · 236.33 → 358.74 m (+122.41), 6 settled in 0.0201 ms
- south_gate via closure r0 · 1941.20 → 1973.60 m (+32.40), 120 settled in 0.3412 ms
- cafeteria via closure r0 · 1137.13 → 1266.51 m (+129.38), 81 settled in 0.1617 ms
- hostel_a via closure r11 · 390.35 → 1399.93 m (+1009.58), 97 settled in 0.1742 ms
- sports_complex via closure r0 · 1656.12 → 1688.52 m (+32.40), 112 settled in 0.1902 ms

Small samples, fixed algorithm order, OS scheduling and interpreter warmup affect these observations. Do not extrapolate to real courier fleets.
