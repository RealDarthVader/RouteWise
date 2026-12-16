import pytest

from backend.graph import Edge, Node, RoadGraph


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


def test_osm_conversion():
    from types import SimpleNamespace

    import networkx as nx

    from backend.scripts.import_osm import convert

    roads = nx.MultiDiGraph()
    for i in range(3):
        roads.add_node(i, x=i / 1000, y=0)
    points = [(0, 0), (0.0005, 0.0002), (0.001, 0)]
    roads.add_edge(0, 1, length=130, geometry=SimpleNamespace(coords=points))
    roads.add_edge(1, 0, length=130)
    roads.add_edge(1, 2, length=125, oneway=True)
    g = convert(roads)
    assert len(g.edges) == 2 and g.edges["0"].geometry == points
    assert g.weight("1", "0") == 130 and g.weight("2", "1") is None
