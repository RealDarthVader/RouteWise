import pytest

from backend.dataset import load
from backend.optimize import optimize
from backend.search import SEARCH


@pytest.mark.parametrize("search", SEARCH.values())
def test_closures(search):
    g, _ = load()
    args = g, "main_gate", "central_library"
    before = search(*args)
    blocked = set(before["edge_ids"])
    assert search(*args, {"r100"})["path"] == before["path"]
    alternate = search(*args, blocked)
    assert alternate["reachable"] and blocked.isdisjoint(alternate["edge_ids"])
    isolated = {e.id for _, e in g.neighbors("main_gate")}
    assert search(*args, isolated)["distance_m"] is None
    assert search(*args)["path"] == before["path"]


def test_order_closures():
    g, _ = load()
    r = optimize(g, "main_gate", ["central_library", "j3"], blocked_edges=["r0"])
    assert r["final"]["path"] and "r0" not in r["final"]["edge_ids"]
    assert optimize(g, "main_gate", ["central_library"], blocked_edges=set(g.edges))[
        "final"
    ]["error"]
