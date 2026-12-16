import pytest
import networkx as nx
from backend.scripts.demo import generate
from backend.search import dijkstra


@pytest.mark.parametrize("seed", range(4))
def test_reference(seed):
    g = generate(50, 10, seed, False)
    ref = nx.Graph()
    ref.add_weighted_edges_from(
        (e.source, e.target, e.distance_m) for e in g.edges.values()
    )
    for a, b in [("j0", "j49"), ("j3", "j28"), ("j2", "j2")]:
        answer = dijkstra(g, a, b)
        assert answer["distance_m"] == pytest.approx(
            nx.shortest_path_length(ref, a, b, weight="weight")
        )
        assert answer["path"][0] == a and answer["path"][-1] == b
        assert len(set(answer["visited_order"])) == answer["nodes_visited"]
