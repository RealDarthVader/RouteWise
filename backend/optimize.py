"""Small single-vehicle plans with a per-request directed path cache."""

from math import inf, isfinite
from time import perf_counter

from backend.search import SEARCH


def matrix(graph, points, algorithm, blocked):
    paths = {}
    distances = {}
    for a in points:
        for b in points:
            if a == b:
                continue
            route = SEARCH[algorithm](graph, a, b, blocked)
            paths[a, b] = {
                key: route[key] for key in ("path", "edge_ids", "distance_m")
            }
            distances[a, b] = route["distance_m"] if route["reachable"] else inf
    return distances, paths


def cost(order, d):
    return sum(d[a, b] for a, b in zip(order, order[1:]))


def greedy(start, stops, d, back):
    remaining = set(stops)
    order = [start]
    while remaining:
        # An infinite leg marks this candidate infeasible. A reversal may still fix it.
        node = min(remaining, key=lambda v: (d[order[-1], v], v))
        remaining.remove(node)
        order.append(node)
    return order + [start] if back else order


def two_opt(order, d, back):
    """Accept the best strict improvement per pass, including directed legs."""
    begin = perf_counter()
    initial = best = cost(order, d)
    attempts = swaps = 0
    for _ in range(50):
        winner = order
        for i in range(1, len(order) - int(back)):
            for j in range(i + 2, len(order) - int(back) + 1):
                candidate = order[:i] + order[i:j][::-1] + order[j:]
                attempts += 1
                length = cost(candidate, d)
                if length < best:
                    best = length
                    winner = candidate
        if winner is order:
            break
        order = winner
        swaps += 1
    return order, dict(
        attempts=attempts,
        swaps=swaps,
        initial_m=initial if isfinite(initial) else None,
        improved_m=best if isfinite(best) else None,
        runtime_ms=(perf_counter() - begin) * 1000,
    )


def assemble(order, paths):
    segments = [paths[a, b] for a, b in zip(order, order[1:])]
    missing = [
        f"{a} to {b}" for a, b in zip(order, order[1:]) if not paths[a, b]["path"]
    ]
    if missing:
        return dict(
            order=order,
            distance_m=None,
            error="Unreachable leg(s) in this order — " + ", ".join(missing),
            path=[],
            edge_ids=[],
            segments=[],
        )
    return dict(
        order=order,
        distance_m=sum(s["distance_m"] for s in segments),
        path=[order[0]] + [n for s in segments for n in s["path"][1:]],
        edge_ids=[e for s in segments for e in s["edge_ids"]],
        segments=segments,
        error=None,
    )


def optimize(
    graph,
    start,
    stops,
    algorithm="dijkstra",
    optimization="nearest_neighbor_2opt",
    return_to_start=False,
    blocked_edges=(),
    average_speed_kmph=20,
):
    begin = perf_counter()
    points = [start, *stops]
    if not 1 <= len(stops) <= 10 or len(set(points)) != len(points):
        raise ValueError("Choose 1–10 distinct stops excluding the start")
    d, paths = matrix(graph, points, algorithm, set(blocked_edges))
    original = points + [start] if return_to_start else points
    nearest = greedy(start, stops, d, return_to_start)
    improved, stats = two_opt(nearest, d, return_to_start)
    choices = [assemble(order, paths) for order in (original, nearest, improved)]
    limit = ["original", "nearest_neighbor", "nearest_neighbor_2opt"].index(
        optimization
    ) + 1
    final = min(choices[:limit], key=lambda r: inf if r["error"] else r["distance_m"])
    base = choices[0]["distance_m"]
    length = final["distance_m"]
    saved = base - length if base is not None and length is not None else None
    return dict(
        original=choices[0],
        greedy=choices[1],
        improved=choices[2],
        final=final,
        algorithm=algorithm,
        optimization=optimization,
        stop_count=len(stops),
        two_opt=stats,
        distance_saved_m=saved,
        percentage_saved=(100 * saved / base if base else saved),
        estimated_minutes=length * 0.06 / average_speed_kmph
        if length is not None
        else None,
        runtime_ms=(perf_counter() - begin) * 1000,
    )
