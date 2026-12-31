"""SVG rendering for HolaGraph.to_svg().

Replaces the libdialect writer, which prints node IDs instead of labels.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import TYPE_CHECKING
from xml.sax.saxutils import escape

if TYPE_CHECKING:
    from hola_graph.api import HolaEdge, HolaNode

Point = tuple[float, float]

MARGIN = 10.0
CORNER_RADIUS = 10.0
FONT_SIZE = 12


def render(
    nodes: Sequence[HolaNode],
    edges: Sequence[HolaEdge],
    labels: bool = True,
    corner_radius: float = CORNER_RADIUS,
) -> str:
    """Draw nodes as boxes over their edges. Unrouted edges are straight lines."""
    routes = [e.route or (e.source.position, e.target.position) for e in edges]
    boxes = [n.bounds for n in nodes]
    xs = [x for b in boxes for x in (b[0], b[2])] + [x for r in routes for x, _ in r]
    ys = [y for b in boxes for y in (b[1], b[3])] + [y for r in routes for _, y in r]
    left, top = min(xs, default=0) - MARGIN, min(ys, default=0) - MARGIN
    width = max(xs, default=0) + MARGIN - left
    height = max(ys, default=0) + MARGIN - top

    view = f"{left:.2f} {top:.2f} {width:.2f} {height:.2f}"
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.2f}" '
        f'height="{height:.2f}" viewBox="{view}">',
        f'<rect x="{left:.2f}" y="{top:.2f}" width="100%" height="100%" fill="white"/>',
        '<g fill="none" stroke="#555" stroke-width="1.5">',
        *(f'<path d="{path_data(r, corner_radius)}"/>' for r in routes),
        "</g>",
        '<g fill="#dbe7f3" stroke="#2b5278">',
    ]
    for (x, y, _, _), n in zip(boxes, nodes, strict=True):
        out.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{n.width:.2f}" '
            f'height="{n.height:.2f}" rx="3"/>'
        )
    out.append("</g>")
    if labels:
        out.append(
            f'<g font-family="sans-serif" font-size="{FONT_SIZE}" text-anchor="middle">'
        )
        for n in nodes:
            if n.label:
                y = n.y + FONT_SIZE / 3
                out.append(f'<text x="{n.x:.2f}" y="{y:.2f}">{escape(n.label)}</text>')
        out.append("</g>")
    out.append("</svg>\n")
    return "\n".join(out)


def path_data(route: Sequence[Point], corner_radius: float = CORNER_RADIUS) -> str:
    """Build SVG path data for a route, rounding its right-angle corners."""
    parts = [f"M {_point(route[0])}"]
    for before, corner, after in zip(route, route[1:], route[2:], strict=False):
        a, b = math.dist(before, corner), math.dist(corner, after)
        dot = sum(
            (p - c) * (q - c) for p, c, q in zip(before, corner, after, strict=True)
        )
        # Half a segment at most, so the curves at its two ends cannot overlap.
        radius = min(corner_radius, a / 2, b / 2)
        if radius > 0 and abs(dot) <= 1e-6 * a * b:
            start = _toward(corner, before, radius / a)
            end = _toward(corner, after, radius / b)
            parts.append(f"L {_point(start)} Q {_point(corner)} {_point(end)}")
        else:
            parts.append(f"L {_point(corner)}")
    parts.append(f"L {_point(route[-1])}")
    return " ".join(parts)


def _toward(p: Point, q: Point, t: float) -> Point:
    return p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t


def _point(p: Point) -> str:
    return f"{p[0]:.2f},{p[1]:.2f}"
