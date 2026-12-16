import hashlib
import json
import os
from dataclasses import asdict
from pathlib import Path

from backend.graph import Edge, Node, RoadGraph

DATA = Path(__file__).parent / "data"


def save(g, name, path, **metadata):
    data = dict(
        name=name,
        **metadata,
        geographic=g.geographic,
        nodes=list(map(asdict, g.nodes.values())),
        edges=list(map(asdict, g.edges.values())),
    )
    path.write_text(json.dumps(data, sort_keys=True), encoding="utf8")
    print(name, len(g.nodes), "locations,", len(g.edges), "roads")


def load(path=None):
    raw = Path(path or os.getenv("ROUTEWISE_GRAPH", DATA / "demo.json")).read_bytes()
    data = json.loads(raw)
    g = RoadGraph(data["geographic"])
    for node in data["nodes"]:
        g.add_node(Node(**node))
    for edge in data["edges"]:
        g.add_edge(Edge(**edge))
    data["id"] = hashlib.sha256(raw).hexdigest()[:20]
    return g, data
