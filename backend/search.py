from collections import deque

"""Shortest paths with optional, bounded expansion snapshots."""
from heapq import heappush, heappop
from time import perf_counter
from math import inf


def result(start, end, parents, cost, visited, begin, events):
    path = []
    edges = []
    if end in visited:
        node = end
        # Walk the winning predecessor chain backwards, including exact road IDs.
        while node != start:
            path.append(node)
            node, edge = parents[node]
            edges.append(edge)
        path.append(start)
    return dict(
        reachable=bool(path),
        path=path[::-1],
        edge_ids=edges[::-1],
        hops=len(edges) if path else None,
        distance_m=cost.get(end) if path else None,
        nodes_visited=len(visited),
        visited_order=list(visited),
        events=events,
        execution_time_ms=(perf_counter() - begin) * 1000,
    )


def record(events, node, cost, visited):
    if events is not None and len(events) < 500:
        events.append(
            dict(
                node=node,
                distance=cost[node],
                frontier=[v for v in cost if v not in visited],
            )
        )


def weighted(graph, start, end, blocked, trace, estimate):
    begin = perf_counter()
    events = [] if trace else None
    parents = {}
    cost = {start: 0}
    visited = {}
    # A min heap expands the smallest estimated total first.
    heap = [(0, 0, start)] if start in graph.nodes and end in graph.nodes else []
    while heap:
        _, distance, u = heappop(heap)
        # Improvements leave older, more expensive entries in the heap.
        if distance != cost[u] or u in visited:
            continue
        visited[u] = True
        if u != end:
            for v, e in graph.neighbors(u, blocked):
                candidate = distance + e.distance_m
                # Relaxation replaces a longer known route with this cheaper one.
                if candidate < cost.get(v, inf):
                    cost[v] = candidate
                    parents[v] = (u, e.id)
                    heappush(heap, (candidate + estimate(v), candidate, v))
        record(events, u, cost, visited)
        if u == end:
            break
    return result(start, end, parents, cost, visited, begin, events)


def dijkstra(graph, start, destination, blocked_edges=frozenset(), trace=False):
    return weighted(graph, start, destination, blocked_edges, trace, lambda _: 0)


def a_star(graph, start, destination, blocked_edges=frozenset(), trace=False):
    """Use a consistent straight-line bound only on verified networks."""

    def estimate(v):
        return (
            graph.straight(graph.nodes[v], graph.nodes[destination])
            if graph.safe
            else 0
        )

    return weighted(graph, start, destination, blocked_edges, trace, estimate)


def bfs(graph, start, destination, blocked_edges=frozenset(), trace=False):
    """Discover each location once in increasing hop count."""
    begin = perf_counter()
    events = [] if trace else None
    queue = deque(
        [start] if start in graph.nodes and destination in graph.nodes else []
    )
    parents = {}
    visited = {}
    cost = {start: 0}
    while queue:
        u = queue.popleft()
        visited[u] = True
        if u != destination:
            for v, e in graph.neighbors(u, blocked_edges):
                if v not in cost:
                    cost[v] = cost[u] + e.distance_m
                    parents[v] = (u, e.id)
                    queue.append(v)
        record(events, u, cost, visited)
        if u == destination:
            break
    return result(start, destination, parents, cost, visited, begin, events)


SEARCH = {"bfs": bfs, "astar": a_star, "dijkstra": dijkstra}
