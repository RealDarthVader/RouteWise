# Algorithms by hand

Let V count locations, E count directed adjacency entries and k count deliveries. Costs below exclude the graph and optional playback. A visit means removing a distinct vertex for processing, including the goal. Relaxation replaces a tentative distance when a cheaper route is discovered.

Use S → A (2), A → T (3), S → T (8). Assume S, A and T lie along a line at 0, 2 and 5 metres. A longer direct road can wind around a park.

## BFS

For minimum road count, process a queue in layers. Enqueue S, then discover A and T from S. When A comes out, T is already discovered. Pop T with parent S. One hop costs 8. The campus equivalent is Main Gate to Central Library, 358.74 m in one hop versus 236.33 m in two.

```
put S in deque, mark discovered
while queue has entries
  remove leftmost u, stop if goal
  for each accessible unseen neighbour
    mark discovered, store parent road and physical cost, append
```

The deque and dictionaries use O(V) auxiliary space. Each vertex enters once and each outgoing list is scanned at most once, O(V + E). Simple and useful for connectivity or equal weights. Discovery does not guarantee least metres.

## Dijkstra

For least distance, always expand the cheapest known approach. Pop S at 0. Push A at 2 and T at 8. Pop A and improve T to 5. Pop T, follow parents T → A → S and reverse both the node and road lists. The old 8 entry would be stale. No later path via a more expensive unsettled vertex could lower a settled cost when all weights are non-negative.

```
distance[S] = 0, heap = [(0,S)]
while heap
  pop minimum cost and vertex
  skip stale or settled entries
  settle vertex, stop if goal
  for every open road to v
    if cost + weight improves distance[v]
      update distance and parent, push a new entry
```

Dictionaries store distances, parents and ordered settled keys. A binary heap avoids scanning all vertices per step. Lazy updates can store O(E) entries and take O(V + E log(E+1)) time, commonly bounded by O((V+E) log V) on ordinary simple graphs. Auxiliary space O(V+E). This is the reference weighted search. It may explore widely in the wrong direction.

## A*

Use the same relaxation with a different priority. g is the known cost so far, h estimates remaining cost, f = g + h. After S, A has f = 2 + 3 = 5. T has f = 8 + 0. Pop A, improve T to 5, then pop T. Add a dead end B behind S at cost 1 with h = 6. Dijkstra visits B before A, while A* can skip it.

```
start with S alone
pop smallest f, reject stale g
settle, stop on goal
on improvement push (new g + h(v), new g, v)
```

An admissible estimate never exceeds remaining optimum. Consistency means h(u) ≤ road(u,v) + h(v). Euclidean straight lines and spherical great-circle distances satisfy this by the triangle inequality when every road covers at least its endpoint separation. Haversine computes a = sin²(Δlat/2) + cos(lat1) cos(lat2) sin²(Δlon/2), then 2R asin(√a) using radians and R = 6,371,000 m. If any coordinate is missing or an edge is too short, use zero throughout. Closures preserve the bound.

Same heap and worst-case bounds as Dijkstra here. Detours can make h weak, zero makes priorities identical, and computing h may outweigh savings on small graphs. Tracing any search snapshots discovered unsettled vertices after each expansion. This can add O(V²) time and space.

## Matrix preparation

Run the chosen weighted search once for every ordered pair of distinct selected locations. With k+1 locations there are k(k+1) searches, costing that factor times search time. The distance dictionary takes O(k²), cached paths up to O(k² V), plus one search workspace. Never infer a return cost from a forward cost. Infeasible legs have infinite internal cost, converted to null at the API.

Use symmetric example roads S–A 2, S–B 3, S–C 6, A–B 4, A–C 4, B–C 3. These are also shortest distances. An open input S,C,A,B costs 14.

## Nearest Neighbour

```
order = [S], remaining = set(stops)
while remaining
  choose minimum (matrix[last,v], v)
  append v and remove it from remaining
append S if returning
```

Pick A for 2, then B wins the tie at 4 by ID, then C for 3. Total 9. Returning adds 6. Scanning a shrinking set costs O(k²) time and O(k) extra space. This supplies a quick feasible starting order on connected two-way roads. It ignores future legs and may strand a directed trip.

## 2-opt

```
repeat at most 50 times
  try each reversal of two or more deliveries
  score every resulting leg, including any fixed return
  adopt the cheapest strict improvement or stop
```

For the open example, reversing A,B gives S,B,A,C for 11. Reversing all gives S,C,B,A for 13. Reversing B,C gives S,A,C,B for 9, a tie, so stay at 9. With a return, S,A,B,C,S costs 15 while S,A,C,B,S costs 12. The latter wins and another pass finds no strict improvement.

There are O(k²) candidates per pass. Rebuilding a list and adding every directed leg takes O(k) per candidate. Total O(p k³) with p ≤ 50 and O(k) working space. Full rescoring handles reversed one-way legs. A local minimum can miss the best permutation. Compare all enabled candidates including the input to protect an already efficient order.

## Exact check

```
for each permutation of deliveries
  prepend S and optionally append S
  keep the least matrix sum
```

Open ABC, ACB, BAC, BCA, CAB and CBA cost 9, 9, 11, 10, 14 and 13. The optimum is 9. A permutations iterator plus one order needs O(k) working space. Time O(k × k!) limits this useful independent ordering check to seven stops in tests and benchmarks. It verifies ordering given the matrix. NetworkX separately checks shortest paths.
