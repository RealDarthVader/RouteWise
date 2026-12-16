"""Roads are stored once. Adjacency entries indicate legal travel directions."""

from dataclasses import dataclass
from math import asin, cos, hypot, isfinite, radians, sin, sqrt


@dataclass(frozen=True)
class Node:
    id: str
    name: str
    x: float | None = None
    y: float | None = None
    category: str = "junction"


@dataclass(frozen=True)
class Edge:
    id: str
    source: str
    target: str
    distance_m: float
    name: str = ""
    oneway: bool = False
    geometry: tuple = ()


class RoadGraph:
    """Coordinates are metres or longitude/latitude depending on geographic."""

    def __init__(self, geographic=False):
        self.geographic = geographic
        self.nodes = {}
        self.edges = {}
        self.adj = {}
        self.safe = True

    def add_node(self, node: Node):
        if not node.id or node.id in self.nodes:
            raise ValueError("Invalid or repeated location")
        if any(v is None or not isfinite(v) for v in (node.x, node.y)) or (
            self.geographic and (abs(node.x) > 180 or abs(node.y) > 90)
        ):
            self.safe = False
            node = Node(node.id, node.name, category=node.category)
        self.nodes[node.id] = node
        self.adj[node.id] = []

    def straight(self, a, b):
        if a.x is None or b.x is None:
            return 0
        if not self.geographic:
            return hypot(a.x - b.x, a.y - b.y)
        dx, dy = radians(a.x - b.x), radians(a.y - b.y)
        h = sin(dy / 2) ** 2 + cos(radians(a.y)) * cos(radians(b.y)) * sin(dx / 2) ** 2
        return 12742000 * asin(sqrt(min(1, h)))

    def add_edge(self, e: Edge):
        if (
            not e.id
            or e.id in self.edges
            or e.source not in self.nodes
            or e.target not in self.nodes
        ):
            raise ValueError("Invalid road ID or endpoint")
        if (
            type(e.distance_m) not in (int, float)
            or not isfinite(e.distance_m)
            or e.distance_m < 0
        ):
            raise ValueError("Road lengths must be finite and non-negative")
        if e.distance_m < self.straight(self.nodes[e.source], self.nodes[e.target]):
            self.safe = False
        self.edges[e.id] = e
        self.adj[e.source].append((e.target, e))
        if not e.oneway and e.source != e.target:
            self.adj[e.target].append((e.source, e))

    def neighbors(self, node, blocked=frozenset()):
        return ((v, e) for v, e in self.adj.get(node, []) if e.id not in blocked)

    def weight(self, a, b):
        return min((e.distance_m for v, e in self.neighbors(a) if v == b), default=None)

    def nearest(self, x, y):
        point = Node("click", "", x, y)
        return min(
            (n for n in self.nodes.values() if n.x is not None),
            key=lambda n: self.straight(n, point),
            default=None,
        )
