"""Regenerate measured tables and raw results from the project root."""

import csv, json, platform
from pathlib import Path
from itertools import permutations
from random import Random
from statistics import mean, median, quantiles
from time import perf_counter
from backend.scripts.demo import generate
from backend.search import SEARCH, dijkstra
from backend.optimize import cost, matrix, optimize, greedy, two_opt
from backend.dataset import load, DATA

ROOT = DATA.parents[1]
OUT = ROOT / "benchmarks" / "results"
SEED = 41
rng = Random(SEED)


def write(name, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(rows, indent=2), encoding="utf8")
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def searches():
    raw = []
    stats = []
    for n in (50, 100, 250, 500, 1000):
        g = generate(n, int(n**0.5), SEED, False)
        pairs = [rng.sample(list(g.nodes), 2) for _ in range(10)]
        for name, fn in SEARCH.items():
            sample = []
            for a, b in pairs:
                for rep in range(5):
                    r = fn(g, a, b)
                    sample.append(
                        dict(
                            size=n,
                            algorithm=name,
                            start=a,
                            end=b,
                            repeat=rep,
                            ms=r["execution_time_ms"],
                            visited=r["nodes_visited"],
                            metres=r["distance_m"],
                            hops=r["hops"],
                            reachable=r["reachable"],
                        )
                    )
            times = [r["ms"] for r in sample]
            stats.append(
                dict(
                    size=n,
                    algorithm=name,
                    median=median(times),
                    mean=mean(times),
                    p95=quantiles(times, n=100, method="inclusive")[94],
                    visited=mean(r["visited"] for r in sample),
                )
            )
            raw.extend(sample)
    write("search", raw)
    write("summary", stats)
    return stats


def orders(g):
    rows = []
    exact = []
    for k in (3, 5, 7, 10):
        for trial in range(5):
            start, *stops = rng.sample(list(g.nodes), k + 1)
            r = optimize(g, start, stops)
            rows.append(
                dict(
                    k=k,
                    trial=trial,
                    points=" ".join([start, *stops]),
                    original=r["original"]["distance_m"],
                    greedy=r["greedy"]["distance_m"],
                    improved=r["improved"]["distance_m"],
                    best=r["final"]["distance_m"],
                    saved_pct=r["percentage_saved"],
                    ms=r["runtime_ms"],
                )
            )
            if k > 7:
                continue
            d, _ = matrix(g, [start, *stops], "dijkstra", set())
            begin = perf_counter()
            order, _ = two_opt(greedy(start, stops, d, False), d, False)
            h = min(cost(order, d), cost([start, *stops], d))
            mid = perf_counter()
            optimum = min(cost([start, *p], d) for p in permutations(stops))
            end = perf_counter()
            assert h >= optimum - 1e-8
            exact.append(
                dict(
                    k=k,
                    trial=trial,
                    optimal_m=optimum,
                    heuristic_m=h,
                    gap_pct=100 * (h - optimum) / optimum,
                    heuristic_ms=(mid - begin) * 1000,
                    exact_ms=(end - mid) * 1000,
                )
            )
    write("ordering", rows)
    write("exact", exact)
    return rows, exact


def closures(g):
    rows = []
    for end in [
        "central_library",
        "south_gate",
        "cafeteria",
        "hostel_a",
        "sports_complex",
    ]:
        args = g, "main_gate", end
        old = dijkstra(*args)
        road = old["edge_ids"][0]
        new = dijkstra(*args, {road})
        rows.append(
            dict(
                end=end,
                blocked=road,
                original=old["distance_m"],
                detour=new["distance_m"],
                added=new["distance_m"] - old["distance_m"],
                visited=new["nodes_visited"],
                ms=new["execution_time_ms"],
            )
        )
    write("closures", rows)
    return rows


def report():
    stats = searches()
    largest = {r["algorithm"]: r["visited"] for r in stats if r["size"] == 1000}
    g, _ = load(DATA / "demo.json")
    rows, exact = orders(g)
    reroutes = closures(g)
    lines = [
        "# Measured performance",
        f"{platform.platform()} · {platform.processor() or platform.machine()} · Python {platform.python_version()}",
        "Run python -m backend.scripts.benchmark from the root. Seed 41. See benchmarks/results for all raw rows in CSV and JSON. Times are milliseconds on one machine. No HTTP, rendering, tracing or loading in the timed searches.",
        "## Point to point",
        "Seeded jittered grids with gaps, separate from campus. Each size uses ten random pairs shared across algorithms and five runs per pair. The table pools 50 runs and uses inclusive p95. Visited is the mean number settled. See search.csv for hops, reachability and metres.",
        "Nodes | Search | Median | Mean | p95 | Visited\n---|---|---:|---:|---:|---:\n"
        + "\n".join(
            "{size} | {algorithm} | {median:.4f} | {mean:.4f} | {p95:.4f} | {visited:.1f}".format(
                **r
            )
            for r in stats
        ),
        f"At 1,000 nodes Dijkstra settled {largest['dijkstra']:.1f} vertices on average and A* settled {largest['astar']:.1f}. Heuristic computation costs time too. BFS targets hops, so compare its metres separately.",
        "## Open campus trips",
        "Five sampled orders per size, one run each. Means include all cases. Planning time includes building the directed path matrix. Exact checks reuse a prepared matrix for both methods and time ordering only. Gap is excess over optimum divided by optimum. Ten stops have 3,628,800 permutations versus 5,040 at seven, so enumeration stops at seven.",
    ]
    for k in (3, 5, 7, 10):
        group = [r for r in rows if r["k"] == k]
        checks = [r for r in exact if r["k"] == k]
        line = (
            f"**{k} stops** · "
            + ", ".join(
                f"{key} {mean(r[key] for r in group):.2f}"
                for key in ["original", "greedy", "improved", "best", "saved_pct", "ms"]
            )
            + ". Distances in metres."
        )
        if checks:
            line += f" Mean gap {mean(r['gap_pct'] for r in checks):.2f}%. Mean heuristic {mean(r['heuristic_ms'] for r in checks):.4f} ms vs exact {mean(r['exact_ms'] for r in checks):.4f} ms."
        lines.append(line)
    lines += [
        "## Closures",
        "One Dijkstra rerun per destination from Main Gate, closing the first road taken. These five cases cannot predict traffic or arbitrary failures.",
        "\n".join(
            "- {end} via closure {blocked} · {original:.2f} → {detour:.2f} m (+{added:.2f}), {visited} settled in {ms:.4f} ms".format(
                **r
            )
            for r in reroutes
        ),
        "Small samples, fixed algorithm order, OS scheduling and interpreter warmup affect these observations. Do not extrapolate to real courier fleets.",
    ]
    (ROOT / "docs/BENCHMARKS.md").write_text("\n\n".join(lines) + "\n", encoding="utf8")


if __name__ == "__main__":
    report()
