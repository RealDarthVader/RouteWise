"""Run as python -m backend.scripts.demo."""

from random import Random

from backend.dataset import DATA, save
from backend.graph import Edge, Node, RoadGraph

PLACES = {
    0: "Main Gate",
    2: "Central Library",
    5: "Arts Centre",
    9: "North Hall",
    23: "Auditorium",
    37: "Hostel A",
    40: "Academic Block A",
    44: "Cafeteria",
    47: "Hostel B",
    63: "Student Centre",
    68: "Medical Centre",
    84: "Parking Area",
    89: "Research Centre",
    94: "Sports Complex",
    110: "Hostel C",
    115: "Academic Block B",
    119: "South Gate",
}


def generate(n=120, width=12, seed=41, campus=True):
    rng = Random(seed)
    g = RoadGraph()
    ids = []
    for i in range(n):
        name = PLACES.get(i) if campus else None
        key = name.lower().replace(" ", "_") if name else f"j{i}"
        ids.append(key)
        x, y = i % width * 110, i // width * 90
        g.add_node(
            Node(
                key,
                name or f"Junction {i}",
                x + rng.randint(-15, 15),
                y + rng.randint(-12, 12),
                "place" if name else "junction",
            )
        )

    def road(i, j, via=None):
        a, b = g.nodes[ids[i]], g.nodes[ids[j]]
        points = [(a.x, a.y), *(via or []), (b.x, b.y)]
        from math import dist

        length = sum(dist(p, q) for p, q in zip(points, points[1:]))
        g.add_edge(
            Edge(
                f"r{len(g.edges)}",
                a.id,
                b.id,
                round(length + 0.01, 2),
                f"Academic Way {i}" if j == i + 1 else f"Campus Drive {i}",
                geometry=points,
            )
        )

    for i in range(1, n):
        # Keep a connected backbone, with occasional gaps and cul-de-sacs.
        if i % width and (i < width or rng.random() > 0.13):
            road(i - 1, i)
        if i >= width and (not g.adj[ids[i]] or rng.random() > 0.28):
            road(i - width, i)
    if campus:
        road(0, 2, [(45, -105), (165, -105)])
    return g


if __name__ == "__main__":
    save(generate(), "Willow Campus", DATA / "demo.json")
