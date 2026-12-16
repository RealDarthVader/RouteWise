import pytest
import networkx as nx
from backend.scripts.demo import generate
from backend.search import dijkstra, bfs


@pytest.mark.parametrize("seed", range(4))
def test_reference(seed):
    g = generate(50, 10, seed, False)
    ref = nx.Graph()
    ref.add_weighted_edges_from(
        (e.source, e.target, e.distance_m) for e in g.edges.values()
    )
    for a, b in [("j0", "j49"), ("j3", "j28"), ("j2", "j2")]:
        assert bfs(g, a, b)["hops"] == nx.shortest_path_length(ref, a, b)
        answer = dijkstra(g, a, b)
        assert answer["distance_m"] == pytest.approx(
            nx.shortest_path_length(ref, a, b, weight="weight")
        )
        assert answer["path"][0] == a and answer["path"][-1] == b
        assert len(set(answer["visited_order"])) == answer["nodes_visited"]


from backend.search import a_star
from backend.graph import RoadGraph, Node, Edge


@pytest.mark.parametrize("seed", range(3))
def test_astar(seed):
    g = generate(seed=seed)
    assert g.safe
    for blocked in [set(), {"r0"}, set(g.edges)]:
        for end in ["main_gate", "central_library", "south_gate"]:
            assert a_star(g, "main_gate", end, blocked)["distance_m"] == pytest.approx(
                dijkstra(g, "main_gate", end, blocked)["distance_m"]
            )


def test_geo():
    g = RoadGraph(True)
    assert g.straight(Node("a", "", 0, 0), Node("b", "", 1, 0)) == pytest.approx(
        111195, abs=1
    )


def test_fallback():
    g = RoadGraph()
    g.add_node(Node("s", ""))
    g.add_node(Node("t", "", 0, 1))
    g.add_edge(Edge("r", "s", "t", 1))
    assert not g.safe and a_star(g, "s", "t")["distance_m"] == 1


def test_bypass():
    g = generate()
    args = g, "main_gate", "central_library"
    assert bfs(*args)["hops"] == 1
    assert (
        bfs(*args)["distance_m"]
        > a_star(*args)["distance_m"]
        == dijkstra(*args)["distance_m"]
    )
