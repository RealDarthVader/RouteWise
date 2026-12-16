"""Optional only, requires an existing OSMnx environment."""

import argparse

from backend.dataset import DATA, save
from backend.graph import Edge, Node, RoadGraph


def convert(source):
    g = RoadGraph(True)
    for i, d in source.nodes(data=True):
        g.add_node(Node(str(i), str(d.get("name", f"Junction {i}")), d["x"], d["y"]))
    seen = set()
    for u, v, d in source.edges(data=True):
        geometry = list(d["geometry"].coords) if "geometry" in d else []
        directed = bool(d.get("oneway", False))
        key = (frozenset((u, v)), str(d.get("osmid")), round(d["length"], 4))
        if not directed and key in seen:
            continue
        if not directed:
            seen.add(key)
        g.add_edge(
            Edge(
                str(len(g.edges)),
                str(u),
                str(v),
                float(d["length"]),
                str(d.get("name", "Road")),
                directed,
                geometry,
            )
        )
    return g


if __name__ == "__main__":
    import osmnx as ox

    parser = argparse.ArgumentParser()
    parser.add_argument("--center", type=float, nargs=2, default=[30.356, 76.364])
    parser.add_argument("--radius", type=int, default=600)
    args = parser.parse_args()
    save(
        convert(
            ox.graph_from_point(
                tuple(args.center), dist=args.radius, network_type="drive"
            )
        ),
        "OpenStreetMap",
        DATA / "osm.json",
    )
