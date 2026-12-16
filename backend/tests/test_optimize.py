from itertools import permutations

import pytest

from backend.dataset import load
from backend.optimize import cost, matrix, optimize, two_opt

g, _ = load()
start = "main_gate"
stops = [
    "south_gate",
    "central_library",
    "hostel_a",
    "j20",
    "j90",
    "j30",
    "academic_block_a",
    "j50",
    "j80",
    "j21",
]


@pytest.mark.parametrize(
    "n,back", [(1, False), (3, True), (5, False), (7, True), (10, False)]
)
def test_order(n, back):
    selected = stops[:n]
    r = optimize(g, start, selected, return_to_start=back)
    final = r["final"]
    assert final["distance_m"] <= r["original"]["distance_m"]
    assert sorted(final["order"]) == sorted([start] + selected + [start] * back)
    assert final["order"][0] == start
    if back:
        assert final["order"][-1] == start
    assert sum(g.edges[e].distance_m for e in final["edge_ids"]) == pytest.approx(
        final["distance_m"]
    )
    if n <= 7:
        d, _ = matrix(g, [start, *selected], "dijkstra", set())
        exact = min(
            cost([start, *p] + [start] * back, d) for p in permutations(selected)
        )
        assert exact <= final["distance_m"] + 1e-8
    if n == 3:
        assert r["distance_saved_m"] > 0


@pytest.mark.parametrize("bad", [[], ["j1", "j1"], [start], stops + ["j89"]])
def test_bad(bad):
    with pytest.raises(ValueError):
        optimize(g, start, bad)


def test_asymmetric():
    d = {("s", "a"): 1, ("s", "b"): 2, ("a", "b"): 8, ("b", "a"): 1}
    order, stats = two_opt(["s", "a", "b"], d, False)
    assert order == ["s", "b", "a"] and stats["swaps"] == 1
