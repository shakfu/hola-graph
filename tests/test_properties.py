"""Property tests: layout() invariants on seeded random graphs.

libdialect reports some failures with abort(), so seeds run in a child process
that prints each seed before using it. To search beyond the seeds in the suite:

    uv run python tests/test_properties.py KIND START COUNT

KIND is a key of GENERATORS.
"""

import json
import math
import random
import subprocess
import sys
from itertools import pairwise

import pytest

from hola_graph import HolaGraph, LayoutSession
from hola_graph import utils as pu
from hola_graph._core import HolaOpts

TOL = 1e-3

MIN_DIM, MAX_DIM = 10.0, 120.0
MAX_NODES = 10
# Denser graphs can abort in libavoid. See "dense_abort" in KNOWN_FAILURES.
MAX_EXTRA_EDGES = 3

BATCH = 100
BATCHES = 6


def random_graph(seed: int) -> HolaGraph:
    """Build a graph that may be disconnected, cyclic or hold A->B and B->A."""
    rng = random.Random(seed)
    n = rng.randint(1, MAX_NODES)
    sizes = [
        (rng.uniform(MIN_DIM, MAX_DIM), rng.uniform(MIN_DIM, MAX_DIM)) for _ in range(n)
    ]
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    edges = rng.sample(pairs, rng.randint(0, min(len(pairs), n + MAX_EXTRA_EDGES)))
    if edges and rng.random() < 0.2:
        i, j = rng.choice(edges)
        edges.append((j, i))
    return build(sizes, edges)


def random_mixed_tree(seed: int) -> HolaGraph:
    """Build a tree, or a near-tree for odd seeds, of small and large nodes."""
    rng = random.Random(seed)
    n = rng.randint(3, 12)

    def dim() -> float:
        return rng.uniform(80, 120) if rng.random() < 0.3 else rng.uniform(10, 30)

    edges = [(rng.randrange(i), i) for i in range(1, n)]
    if seed % 2:
        unused = {(i, j) for i in range(n) for j in range(i + 1, n)} - set(edges)
        edges.append(rng.choice(sorted(unused)))
    return build([(dim(), dim()) for _ in range(n)], edges)


GENERATORS = {"graph": random_graph, "mixed_tree": random_mixed_tree}


def build(sizes, edges) -> HolaGraph:
    g = HolaGraph()
    nodes = [g.add_node(w, h) for w, h in sizes]
    for i, j in edges:
        g.connect(nodes[i], nodes[j])
    return g


def assert_invariants(g: HolaGraph, edges_before: list) -> None:
    nodes = g.nodes
    for n in nodes:
        assert math.isfinite(n.x) and math.isfinite(n.y), n
    for i, a in enumerate(nodes):
        for b in nodes[i + 1 :]:
            dx = (a.width + b.width) / 2 - abs(a.x - b.x)
            dy = (a.height + b.height) / 2 - abs(a.y - b.y)
            assert min(dx, dy) <= TOL, f"{a} overlaps {b}"

    assert g.edges == edges_before
    for n in nodes:
        ends = [e for e in g.edges for end in (e.source, e.target) if end is n]
        assert n.degree == len(ends), n
    assert_routes(g)


def assert_routes(g: HolaGraph) -> None:
    nodes = g.nodes
    for e in g.edges:
        assert len(e.route) >= 2, f"{e} has no route"
        assert inside(e.source, *e.route[0]), (e, e.route)
        assert inside(e.target, *e.route[-1]), (e, e.route)
        for (x1, y1), (x2, y2) in zip(e.route, e.route[1:], strict=False):
            assert abs(x1 - x2) <= TOL or abs(y1 - y2) <= TOL, (e, e.route)
            for n in nodes:
                if n is not e.source and n is not e.target:
                    assert not crosses(n, x1, y1, x2, y2), f"{e} {e.route} hits {n}"


def assert_single_line_per_side(g: HolaGraph) -> None:
    """Check that all edges leaving a node by one side cross it at one point."""
    exits: dict = {}
    for e in g.edges:
        for n, route in ((e.source, e.route), (e.target, e.route[::-1])):
            side, at = leaves(n, route)
            first = exits.setdefault((n.id, side), at)
            assert abs(at - first) <= TOL, f"{side} side of {n}: {first}, {at}"


def leaves(n, route) -> tuple[str, float]:
    """Return the side of node n that an orthogonal route leaves by, and where."""
    left, _, right, bottom = n.bounds
    x, y = next(p for p in route if not inside(n, *p))
    if x > right + TOL or x < left - TOL:
        return ("right" if x > right else "left"), y
    return ("bottom" if y > bottom else "top"), x


def inside(n, x: float, y: float) -> bool:
    return abs(x - n.x) <= n.width / 2 + TOL and abs(y - n.y) <= n.height / 2 + TOL


def crosses(n, x1: float, y1: float, x2: float, y2: float) -> bool:
    """Whether an axis-aligned segment enters the interior of node n."""
    return (
        max(x1, x2) > n.x - n.width / 2 + TOL
        and min(x1, x2) < n.x + n.width / 2 - TOL
        and max(y1, y2) > n.y - n.height / 2 + TOL
        and min(y1, y2) < n.y + n.height / 2 - TOL
    )


def assert_json_keeps_routes(g: HolaGraph) -> None:
    routes = [e.route for e in g.edges]
    assert [e.route for e in HolaGraph.from_json(g.to_json()).edges] == routes
    low = json.loads(pu.to_json(pu.from_json(pu.to_json(g._raw))))
    assert [tuple(map(tuple, e["route"])) for e in low["edges"]] == routes


def check_incremental(g: HolaGraph, opts: HolaOpts, seed: int) -> None:
    """Check that incremental layouts change only the edges that an edit affects."""
    rng = random.Random(seed)
    session = LayoutSession(g, opts, has_layout=True)
    before = {e.id: e.route for e in g.edges}
    session.layout()
    assert {e.id: e.route for e in g.edges} == before

    anchor = rng.choice(g.nodes)
    new = session.add_node(rng.uniform(10, 120), rng.uniform(10, 120), near=anchor)
    session.connect(anchor, new)
    session.layout()
    assert_routes(g)
    for e in g.edges:
        old = before.get(e.id, ())
        blocked = any(crosses(new, *p, *q) for p, q in pairwise(old))
        assert e.id not in before or blocked or e.route == old, e


def check_seed(kind: str, seed: int) -> None:
    g = GENERATORS[kind](seed)
    edges = g.edges
    for _ in range(2):
        g.layout()
        assert_invariants(g, edges)
    assert_json_keeps_routes(g)

    opts = HolaOpts()
    opts.singleLinePerSide = True
    g.layout(opts)
    assert_invariants(g, edges)
    assert_single_line_per_side(g)

    for options in (HolaOpts(), opts):
        g = GENERATORS[kind](seed)
        g.layout(options)
        check_incremental(g, options, seed)


def run_child(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, __file__, *args], capture_output=True, text=True, timeout=120
    )


@pytest.mark.parametrize("kind", GENERATORS)
@pytest.mark.parametrize("start", range(0, BATCH * BATCHES, BATCH))
def test_layout_invariants(kind, start):
    result = run_child(kind, str(start), str(BATCH))
    last = result.stdout.split()[-1:]
    assert result.returncode == 0, f"seed {last}: {result.stderr[-2000:]}"


@pytest.mark.parametrize(
    ("kind", "seed"),
    [("graph", 1252), ("graph", 21793), ("mixed_tree", 609), ("mixed_tree", 997)],
)
def test_routes_end_inside_thin_nodes(kind, seed):
    """Nudging once moved route ends into the node padding, outside the node."""
    result = run_child(kind, str(seed), "1")
    assert result.returncode == 0, result.stderr[-2000:]


def test_tree_edges_are_not_diagonal():
    """Padded boxes on consecutive ranks once blocked the router (patch 0003)."""
    g = build(
        [(100, 80), (30, 10), (30, 100), (80, 30), (20, 10), (90, 110), (30, 90)],
        [(0, 1), (1, 2), (2, 3), (1, 4), (2, 5), (3, 6)],
    )
    edges = g.edges
    g.layout()
    assert_invariants(g, edges)


def test_sparse_graph_does_not_fail():
    """Short planarisation segments once caused spurious crossings (patch 0005)."""
    g = build(
        [(37, 35), (21, 27), (33, 36), (30, 37), (22, 37), (33, 32)],
        [(2, 4), (0, 4), (4, 5), (2, 5), (0, 1), (3, 5), (0, 3), (2, 3)],
    )
    edges = g.edges
    g.layout()
    assert_invariants(g, edges)


def test_new_route_is_not_pushed_into_a_node_by_kept_routes():
    """n4 blocks n2 -> n3, whose new route runs beside two kept routes."""
    nodes = [
        ("n1", 43.434, 71.406, 63.968, 119.913),
        ("n2", 191.815, 71.406, 54.613, 16.553),
        ("n3", 43.434, 202.632, 13.246, 73.84),
        ("n4", 102.04, 202.632, 63.968, 119.913),
    ]
    blocked = [(187.819, 71.406), (187.819, 148.538), (47.43, 148.538)]
    edges = [
        ("n2", "n3", [*blocked, (47.43, 202.632)]),
        ("n1", "n2", [(43.434, 71.402), (191.815, 71.402)]),
        ("n1", "n3", [(43.43, 71.406), (43.43, 202.632)]),
    ]
    node_keys = ("label", "x", "y", "width", "height")
    edge_keys = ("source", "target", "route")
    g = HolaGraph.from_json(
        {
            "nodes": [dict(zip(node_keys, n, strict=True)) for n in nodes],
            "edges": [dict(zip(edge_keys, e, strict=True)) for e in edges],
        }
    )
    g.route(keep_routes=True)
    assert_routes(g)


# Upstream failures found by seed search, reduced: (node sizes, edges).
KNOWN_FAILURES = {
    # K9. Assertion in nudgeOrthogonalRoutes, libavoid/orthogonal.cpp.
    "dense_abort": (
        [
            *[(110, 30), (20, 110), (40, 80), (20, 60), (70, 60)],
            *[(115, 10), (105, 50), (60, 10), (30, 70)],
        ],
        [(i, j) for i in range(9) for j in range(i + 1, 9)],
    ),
}


# Not strict: the outcome can depend on platform floating point.
@pytest.mark.xfail(reason="upstream libdialect/libavoid failure", strict=False)
@pytest.mark.parametrize("name", KNOWN_FAILURES)
def test_known_upstream_failure(name):
    result = run_child(name)
    assert result.returncode == 0, result.stderr[-2000:]


if __name__ == "__main__":
    if sys.argv[1] in KNOWN_FAILURES:
        graph = build(*KNOWN_FAILURES[sys.argv[1]])
        original = graph.edges
        graph.layout()
        assert_invariants(graph, original)
        sys.exit()
    first, count = int(sys.argv[2]), int(sys.argv[3])
    for current in range(first, first + count):
        print(current, flush=True)
        check_seed(sys.argv[1], current)
