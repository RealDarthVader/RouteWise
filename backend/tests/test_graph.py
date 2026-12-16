import pytest
from backend.graph import Node, Edge, RoadGraph


@pytest.fixture
def graph():
    g = RoadGraph()
    for i, k in enumerate("ABC"):
        g.add_node(Node(k, k, i, 0))
    return g


def test_two_way(graph):
    graph.add_edge(Edge("r", "A", "B", 4))
    assert graph.weight("B", "A") == 4 and not list(graph.neighbors("C"))


def test_directed(graph):
    graph.add_edge(Edge("r", "A", "B", 4, oneway=True))
    assert graph.weight("B", "A") is None


@pytest.mark.parametrize("length", [-1, float("nan"), float("inf"), True, "4", None])
def test_invalid(graph, length):
    with pytest.raises(ValueError):
        graph.add_edge(Edge("r", "A", "B", length))


def test_missing(graph):
    with pytest.raises(ValueError):
        graph.add_edge(Edge("r", "A", "X", 2))


def test_nearest(graph):
    assert graph.nearest(1.9, 0).id == "C"
