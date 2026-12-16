import pytest

from backend.graph import Edge, Node, RoadGraph
from backend.main import data, graph
from backend.optimize import optimize
from backend.search import SEARCH
from backend.tests.test_api import client

plan = {
    "start": "main_gate",
    "stops": ["south_gate", "central_library", "hostel_a", "cafeteria"],
}
url = "/api/routes/"


@pytest.mark.parametrize(
    "patch",
    [
        {"start": ""},
        {"stops": ["bad"]},
        {"stops": []},
        {"stops": ["main_gate"]},
        {"stops": ["j1", "j1"]},
        {"stops": list(graph.nodes)[1:12]},
        {"algorithm": "bfs"},
        {"blocked_edges": ["invalid"]},
        {"average_speed_kmph": 0},
        {"average_speed_kmph": 151},
        {"average_speed_kmph": "20"},
        {"return_to_start": 1},
    ],
)
def test_reject(patch):
    assert client.post(url + "optimize", json=plan | patch).status_code == 422


def test_graph_api():
    assert (
        len(client.get("/api/graph").json()["nodes"])
        == len(client.get("/api/locations").json())
        == 120
    )
    assert (
        client.get("/api/locations/search?q=LIB").json()[0]["id"] == "central_library"
    )
    assert client.get("/api/locations/nearest?x=0&y=0").json()["id"] == "main_gate"
    assert data["id"]


def test_demo():
    a, b = [
        client.post(url + "optimize", json=plan | {"algorithm": algo}).json()
        for algo in ["dijkstra", "astar"]
    ]
    assert a["final"]["distance_m"] == pytest.approx(b["final"]["distance_m"])
    assert a["distance_saved_m"] > 0
    road = a["final"]["edge_ids"][0]
    detour = client.post(url + "optimize", json=plan | {"blocked_edges": [road]}).json()
    assert detour["final"]["path"]
    assert road not in detour["final"]["edge_ids"]


@pytest.mark.parametrize("algo", SEARCH)
def test_trace(algo):
    pair = dict(start="main_gate", destination="south_gate")
    ref = client.post(url + "compare", json=pair).json()[algo]
    assert ref["events"] is None
    payload = pair | dict(algorithm=algo)
    assert client.post(url + "shortest", json=payload).json()["path"] == ref["path"]
    trace = client.post(url + "visualize", json=payload).json()
    assert [e["node"] for e in trace["events"]] == ref["visited_order"]
    for i, e in enumerate(trace["events"]):
        assert not set(e["frontier"]).intersection(trace["visited_order"][: i + 1])


def test_directed_failure():
    g = RoadGraph()
    for n in "sab":
        g.add_node(Node(n, n))
    for a, b, d in [("s", "a", 1), ("s", "b", 2), ("b", "a", 2)]:
        g.add_edge(Edge(a + b, a, b, d, oneway=True))
    r = optimize(g, "s", ["b", "a"])
    assert r["greedy"]["error"] and r["final"]["distance_m"] == 4


def test_zero():
    g = RoadGraph()
    for n in "ab":
        g.add_node(Node(n, n))
    g.add_edge(Edge("r", "a", "b", 0))
    assert optimize(g, "a", ["b"])["percentage_saved"] == 0


def test_empty():
    for fn in SEARCH.values():
        assert not fn(RoadGraph(), "a", "a")["reachable"]
