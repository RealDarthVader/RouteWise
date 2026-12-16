import pytest

from backend.dataset import DATA, load
from backend.scripts.thapar import generate
from backend.search import a_star, dijkstra


def test_campus_connectivity_and_scale():
    graph, data = load(DATA / "thapar.json")
    generated, targets = generate()
    assert graph.safe and graph.nodes == generated.nodes
    assert set(data["diagram"]["targets"]) == set(targets)
    for end in graph.nodes:
        route = dijkstra(graph, "main_gate", end)
        assert route["reachable"], end
        assert a_star(graph, "main_gate", end)["distance_m"] == pytest.approx(
            route["distance_m"]
        )
    assert dijkstra(graph, "main_gate", "auditorium")["distance_m"] == pytest.approx(
        300
    )


def test_campus_detour():
    graph, _ = load(DATA / "thapar.json")
    road = "parking_turn-audi_turn"
    detour = dijkstra(graph, "main_gate", "auditorium", {road})
    assert detour["distance_m"] > 300
    assert road not in detour["edge_ids"]
    assert dijkstra(graph, "main_gate", "auditorium")["distance_m"] == pytest.approx(
        300
    )
