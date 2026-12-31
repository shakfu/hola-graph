"""Write the README gallery: an SVG per demo graph, and some before layout.

uv run python scripts/demos.py [OUTPUT_DIR]
"""

import random
import sys
from pathlib import Path

from hola_graph import HolaGraph

IMAGES = Path(__file__).resolve().parent.parent / "docs" / "images"


def build(sizes, edges) -> HolaGraph:
    g = HolaGraph()
    nodes = [g.add_node(w, h) for w, h in sizes]
    for i, j in edges:
        g.connect(nodes[i], nodes[j])
    return g


def services() -> HolaGraph:
    links = {
        "Browser": ["CDN", "Gateway"],
        "CDN": ["Gateway"],
        "Gateway": ["Auth", "Orders", "Search", "Cache"],
        "Auth": ["Users DB", "Cache"],
        "Orders": ["Orders DB", "Queue", "Metrics"],
        "Queue": ["Billing", "Email"],
        "Search": ["Index"],
        "Billing": ["Metrics"],
    }
    g = HolaGraph()
    names = dict.fromkeys([*links, *(t for ts in links.values() for t in ts)])
    nodes = {n: g.add_node(max(50, len(n) * 8 + 16), 30, label=n) for n in names}
    for source, targets in links.items():
        for target in targets:
            g.connect(nodes[source], nodes[target])
    return g


def tree() -> HolaGraph:
    return build([(40, 24)] * 15, [((i - 1) // 2, i) for i in range(1, 15)])


def grid() -> HolaGraph:
    across = [(i, i + 1) for i in range(16) if i % 4 < 3]
    down = [(i, i + 4) for i in range(12)]
    return build([(30, 30)] * 16, across + down)


def network() -> HolaGraph:
    rng = random.Random(4)
    n = 40
    edges = {(rng.randrange(max(0, i - 12), i), i) for i in range(1, n)}
    while len(edges) < n + 7:
        i, j = sorted(rng.sample(range(n), 2))
        if j - i < 15:
            edges.add((i, j))
    sizes = [(rng.choice([24, 30, 44]), rng.choice([20, 26])) for _ in range(n)]
    return build(sizes, sorted(edges))


def disconnected() -> HolaGraph:
    square = [(0, 1), (1, 2), (2, 3), (3, 0), (3, 4)]
    small_tree = [(5, 6), (5, 7), (5, 8), (6, 9), (6, 10)]
    triangle = [(11, 12), (12, 13), (13, 11)]
    return build([(34, 24)] * 17, [*square, *small_tree, *triangle, (14, 15)])


DEMOS = {f.__name__: f for f in (services, tree, grid, network, disconnected)}


# Demos also drawn before layout: (width, height) of the area to scatter over.
SCATTERED = {"services": (640, 480), "network": (960, 560)}


def scatter(g: HolaGraph, width: float, height: float) -> None:
    """Move nodes to random positions where none overlap."""
    rng = random.Random(1)
    placed: list = []
    for n in g.nodes:
        while True:
            n.position = rng.uniform(0, width), rng.uniform(0, height)
            if not any(
                abs(n.x - m.x) < (n.width + m.width) / 2 + 8
                and abs(n.y - m.y) < (n.height + m.height) / 2 + 8
                for m in placed
            ):
                break
        placed.append(n)


def main(directory: Path = IMAGES) -> None:
    for name, make in DEMOS.items():
        g = make()
        labels = name == "services"
        if name in SCATTERED:
            scatter(g, *SCATTERED[name])
            g.to_svg(directory / f"{name}_before.svg", labels=labels)
        g.layout()
        g.to_svg(directory / f"{name}.svg", labels=labels)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:2]))
