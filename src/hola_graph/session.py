"""Stateful, incremental layout sessions.

HOLA is a global layout algorithm: there is no incremental entry point in
adaptagrams.  A ``LayoutSession`` therefore keeps the existing layout stable
while the graph is edited and only re-routes the edges that an edit affects.
When a new full layout is wanted, :meth:`LayoutSession.relayout` runs full HOLA again.

Example:
    >>> session = LayoutSession()
    >>> a = session.add_node(30, 20, label="A")
    >>> b = session.add_node(30, 20, label="B")
    >>> session.connect(a, b)
    >>> session.layout()          # first layout: full HOLA
    >>> c = session.add_node(30, 20, label="C", near=b)
    >>> session.connect(b, c)
    >>> session.layout()          # incremental: A and B keep their positions
    >>> session.relayout()        # optional: full HOLA again
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterator
from math import hypot
from pathlib import Path

from hola_graph import _svg
from hola_graph._core import HolaOpts
from hola_graph.api import HolaGraph, HolaNode

NodeRef = str | HolaNode


class LayoutSession:
    """Incrementally edit and lay out a graph.

    The session owns a :class:`HolaGraph`.  Edits are made through the session
    (``add_node``, ``connect``, ``remove_node``, ``disconnect``) so that it can
    track which nodes still need a position and when a re-layout is required.

    The first :meth:`layout` call runs full HOLA unless ``has_layout=True`` was
    given at construction.  Later calls preserve the existing node positions and
    place new nodes next to their neighbours.  They route new edges, edges of
    moved nodes and edges that now cross a node, in the style of ``opts``.  Call
    :meth:`relayout` to run full HOLA again (for example after a batch of
    editing).

    Incremental layout is not a partial HOLA pass.  It combines placement of
    new nodes with libavoid routing of the current layout.  The placement
    heuristic evaluates candidate positions around positioned anchors and
    enlarges the offsets when all candidates overlap; it remains a local
    heuristic and does not optimize the whole layout.  Node IDs remain stable
    across edits and layouts.

    Args:
        graph: Optional graph to edit.  A new empty graph is created if omitted.
        opts: Optional HOLA options for full layouts and orthogonal routing.
        has_layout: Explicit starting state.  Set to True when ``graph`` already
            has a layout whose positions should be preserved by the first
            :meth:`layout` call.  The default False means the first layout is a
            full HOLA pass, even if the graph already contains positioned nodes.
        gap: Minimum gap used when placing new nodes next to existing ones.
        auto_route: Route affected edges after incremental layouts.
        orthogonal: Use orthogonal (True) or polyline (False) routing for
            incremental edge routing. Polyline re-routes every edge.
    """

    def __init__(
        self,
        graph: HolaGraph | None = None,
        opts: HolaOpts | None = None,
        *,
        has_layout: bool = False,
        gap: float = 20.0,
        auto_route: bool = True,
        orthogonal: bool = True,
    ) -> None:
        if gap < 0:
            raise ValueError(f"gap must be non-negative, got {gap}")

        self.graph = graph if graph is not None else HolaGraph()
        self.opts = opts
        self.gap = float(gap)
        self.auto_route = bool(auto_route)
        self.orthogonal = bool(orthogonal)

        self._unplaced: set[int] = set()
        self._near: dict[int, HolaNode] = {}
        self._dirty = False
        self._has_layout = bool(has_layout)
        # Node bounds when edges were last routed, by node ID.
        self._routed_bounds: dict[int, tuple[float, float, float, float]] = {}

    # -------------------------------------------------------------------------
    # Graph editing
    # -------------------------------------------------------------------------

    def add_node(
        self,
        width: float,
        height: float,
        label: str | None = None,
        *,
        x: float | None = None,
        y: float | None = None,
        near: NodeRef | None = None,
    ) -> HolaNode:
        """Add a node.

        Args:
            width: Node width.
            height: Node height.
            label: Optional unique label.
            x: Optional explicit centre x coordinate.
            y: Optional explicit centre y coordinate.
            near: Optional node to place the new node next to.  Ignored when
                ``x`` and ``y`` are both given, or before the first layout.
                If the target is not positioned yet, placement is deferred
                until it has a position.

        Returns:
            The created node. A position assigned to it before the next layout
            is kept, except (0, 0), which is the unplaced default: pass
            ``x=0, y=0`` instead.

        Raises:
            KeyError: If ``near`` is a label that is not in the graph.
        """
        if (x is None) != (y is None):
            raise ValueError("x and y must be provided together")

        # Resolve before adding the node so an invalid near reference leaves
        # the graph and session state untouched.
        anchor = self.graph._resolve_node(near) if near is not None else None
        if not self._has_layout:
            anchor = None

        if x is not None and y is not None:
            node = self.graph.add_node(width, height, x=x, y=y, label=label)
        else:
            node = self.graph.add_node(width, height, label=label)
            if anchor is not None:
                self._keep_assigned_positions()
                if anchor.id in self._unplaced:
                    self._unplaced.add(node.id)
                    self._near[node.id] = anchor
                else:
                    others = [
                        other
                        for other in self.graph.nodes
                        if other is not node and other.id not in self._unplaced
                    ]
                    node.position = self._choose_position(node, [anchor], others)
            else:
                self._unplaced.add(node.id)

        self._dirty = True
        return node

    def connect(self, source: NodeRef, target: NodeRef) -> None:
        """Connect two nodes with an edge."""
        self.graph.connect(
            self.graph._resolve_node(source),
            self.graph._resolve_node(target),
        )
        self._dirty = True

    def remove_node(self, node: NodeRef) -> None:
        """Remove a node and its incident edges."""
        hola_node = self.graph._resolve_node(node)
        self.graph.remove_node(hola_node)
        self._unplaced.discard(hola_node.id)
        self._near.pop(hola_node.id, None)
        for node_id, anchor in list(self._near.items()):
            if anchor is hola_node or anchor.id == hola_node.id:
                self._near.pop(node_id, None)
        if self.graph.num_nodes == 0:
            self._has_layout = False
        self._dirty = True

    def disconnect(self, source: NodeRef, target: NodeRef) -> bool:
        """Remove an edge between two nodes.

        Returns:
            True if an edge was removed, False if they were not connected.
        """
        removed = self.graph.disconnect(
            self.graph._resolve_node(source),
            self.graph._resolve_node(target),
        )
        if removed:
            self._dirty = True
        return removed

    # -------------------------------------------------------------------------
    # Layout
    # -------------------------------------------------------------------------

    def layout(self, *, full: bool = False) -> LayoutSession:
        """Update the layout.

        Args:
            full: Force a full HOLA layout even when the session already has a
                layout state.

        Returns:
            This session, for chaining.
        """
        if full or not self._has_layout:
            self.relayout()
        else:
            self._place_unplaced()
            if self.auto_route and self.graph.num_edges:
                # Route on every incremental layout because a caller may have
                # changed a node position directly since the last layout.
                self._route()
            self._has_layout = True
            self._dirty = False

        return self

    def relayout(self) -> LayoutSession:
        """Run a full HOLA layout on the current graph.

        Existing positions are used as the starting coordinates.  HOLA is
        global, so nodes may move; use :meth:`layout` for position-preserving
        incremental updates.  If the graph has no edges, nodes are still
        positioned but ``has_layout`` stays unchanged until HOLA has run.
        """
        # Give every node a distinct starting position so the global layout
        # has a better starting point.
        self._place_unplaced()
        self._separate_coincident_nodes()
        if self.graph.num_edges != 0:
            self.graph.layout(self.opts)
            self._save_bounds()
            self._unplaced.clear()
            self._near.clear()
            self._has_layout = True
        self._dirty = False
        return self

    def _route(self) -> None:
        """Route new edges and edges affected by changes since the last routing."""
        if not self.orthogonal:
            self.graph.route(orthogonal=False)
            return
        bounds = {node.id: node.bounds for node in self.graph.nodes}
        moved = {i for i, old in self._routed_bounds.items() if bounds.get(i) != old}
        for edge in self.graph._graph.get_edge_lookup().values():
            if not moved.isdisjoint(edge.get_end_ids()):
                edge.clear_route_and_bends()
        self.graph.route(opts=self.opts, keep_routes=True)
        self._routed_bounds = bounds

    def _save_bounds(self) -> None:
        self._routed_bounds = {node.id: node.bounds for node in self.graph.nodes}

    # -------------------------------------------------------------------------
    # New-node placement
    # -------------------------------------------------------------------------

    def _keep_assigned_positions(self) -> None:
        """Treat unplaced nodes that the caller has since positioned as placed."""
        for node in self.graph.nodes:
            if node.id in self._unplaced and node.position != (0.0, 0.0):
                self._unplaced.discard(node.id)
                self._near.pop(node.id, None)

    def _place_unplaced(self) -> None:
        """Give every node that was added without coordinates a position.

        Only already-positioned nodes are used as anchors.  Nodes adjacent to
        a positioned node are placed first, so a new chain grows outward even
        when its attached end was added last.  A new component with no
        positioned neighbour gets one free placement outward from the current
        layout before its remaining nodes grow around it.  Deferred ``near``
        hints are honoured once their target has a position.
        """
        self._keep_assigned_positions()
        if not self._unplaced:
            return

        nodes = list(self.graph.nodes)
        placed = [node for node in nodes if node.id not in self._unplaced]
        placed_ids = {node.id for node in placed}
        adjacency = self._adjacency()

        def place(node: HolaNode, position: tuple[float, float]) -> None:
            node.position = position
            placed.append(node)
            placed_ids.add(node.id)
            self._unplaced.discard(node.id)
            self._near.pop(node.id, None)

        while self._unplaced:
            progress = False
            for node in nodes:
                if node.id not in self._unplaced:
                    continue

                near = self._near.get(node.id)
                if near is not None:
                    if near.id not in placed_ids:
                        continue
                    place(node, self._choose_position(node, [near], placed))
                    progress = True
                    continue

                anchors = [
                    other
                    for other in adjacency.get(node.id, [])
                    if other.id in placed_ids
                ]
                if anchors:
                    place(node, self._choose_position(node, anchors, placed))
                    progress = True

            if progress:
                continue

            remaining = [node for node in nodes if node.id in self._unplaced]
            if not remaining:
                break

            seed = next(
                (
                    node
                    for node in remaining
                    if self._near.get(node.id) is None
                    or self._near[node.id].id not in self._unplaced
                ),
                remaining[0],
            )
            place(seed, self._free_position(seed, placed))

    def _separate_coincident_nodes(self) -> None:
        """Nudge nodes that share the exact same position.

        HOLA is sensitive to degenerate starting coordinates, and distinct
        positions give the global layout a better starting point.  Positions
        are recomputed by the full layout anyway, so a tiny deterministic
        offset is harmless.
        """
        seen: set[tuple[float, float]] = set()
        for node in self.graph.nodes:
            x, y = node.position
            step = max(1.0, min(node.width, node.height) * 0.05)
            while (x, y) in seen:
                x += step
                y += step
            seen.add((x, y))
            if (x, y) != node.position:
                node.position = (x, y)

    def _adjacency(self) -> dict[int, list[HolaNode]]:
        """Build a node-id -> neighbours map from the current edges."""
        adjacency: dict[int, list[HolaNode]] = defaultdict(list)
        for edge in self.graph.edges:
            adjacency[edge.source.id].append(edge.target)
            adjacency[edge.target.id].append(edge.source)
        return adjacency

    def _choose_position(
        self,
        node: HolaNode,
        anchors: list[HolaNode],
        others: list[HolaNode],
    ) -> tuple[float, float]:
        """Choose the least-overlapping candidate position next to anchors.

        This is a local heuristic: it evaluates cardinal positions per anchor
        (plus positions around the centroid for several anchors) and picks the
        one with the fewest overlapping nodes, then least overlap area and
        shortest distance to the anchors.  When every candidate overlaps, the
        offsets are enlarged until a non-overlapping position is found or the
        search limit is reached.  It does not optimize the global layout.
        """
        if not anchors:
            return self._free_position(node, others)

        def candidates_at(scale: float) -> list[tuple[float, float]]:
            candidates: list[tuple[float, float]] = []
            for anchor in anchors:
                dx = (anchor.width / 2 + node.width / 2 + self.gap) * scale
                dy = (anchor.height / 2 + node.height / 2 + self.gap) * scale
                ax, ay = anchor.position
                candidates.extend(
                    [
                        (ax + dx, ay),
                        (ax - dx, ay),
                        (ax, ay + dy),
                        (ax, ay - dy),
                    ]
                )

            if len(anchors) > 1:
                # Also try around the centroid of all anchors.
                cx = sum(anchor.x for anchor in anchors) / len(anchors)
                cy = sum(anchor.y for anchor in anchors) / len(anchors)
                avg_w = sum(anchor.width for anchor in anchors) / len(anchors)
                avg_h = sum(anchor.height for anchor in anchors) / len(anchors)
                dx = (avg_w / 2 + node.width / 2 + self.gap) * scale
                dy = (avg_h / 2 + node.height / 2 + self.gap) * scale
                candidates.extend(
                    [
                        (cx + dx, cy),
                        (cx - dx, cy),
                        (cx, cy + dy),
                        (cx, cy - dy),
                    ]
                )

            return candidates

        def score(position: tuple[float, float]) -> tuple[int, float, float]:
            x, y = position
            overlap_count = 0
            overlap_area = 0.0
            for other in others:
                ox, oy = other.position
                overlap_x = min(x + node.width / 2, ox + other.width / 2) - max(
                    x - node.width / 2, ox - other.width / 2
                )
                overlap_y = min(y + node.height / 2, oy + other.height / 2) - max(
                    y - node.height / 2, oy - other.height / 2
                )
                if overlap_x > 0 and overlap_y > 0:
                    overlap_count += 1
                    overlap_area += overlap_x * overlap_y

            distance = sum(hypot(x - anchor.x, y - anchor.y) for anchor in anchors)
            return overlap_count, round(overlap_area, 6), distance

        best_candidate: tuple[float, float] | None = None
        best_score: tuple[int, float, float] | None = None
        for scale in range(1, 65):
            candidates = candidates_at(float(scale))
            candidate = min(candidates, key=score)
            candidate_score = score(candidate)
            if best_score is None or candidate_score < best_score:
                best_candidate = candidate
                best_score = candidate_score
            if candidate_score[0] == 0:
                return candidate

        if best_candidate is not None:
            return best_candidate
        return self._free_position(node, others)

    def _free_position(
        self,
        node: HolaNode,
        placed: list[HolaNode],
    ) -> tuple[float, float]:
        """Place a node to the right of the current layout."""
        if not placed:
            return (0.0, 0.0)

        right = max(other.x + other.width / 2 for other in placed)
        centre_y = sum(other.y for other in placed) / len(placed)
        return (right + self.gap + node.width / 2, centre_y)

    # -------------------------------------------------------------------------
    # Convenience
    # -------------------------------------------------------------------------

    @property
    def dirty(self) -> bool:
        """Whether there are edits that have not been laid out yet."""
        return self._dirty

    @property
    def has_layout(self) -> bool:
        """Whether the session has produced a layout."""
        return self._has_layout

    @property
    def positions(self) -> dict[str, tuple[float, float]]:
        """Current node positions keyed by label."""
        return {node.label: node.position for node in self.graph.nodes if node.label}

    @property
    def num_nodes(self) -> int:
        """Number of nodes."""
        return self.graph.num_nodes

    @property
    def num_edges(self) -> int:
        """Number of edges."""
        return self.graph.num_edges

    def to_svg(
        self,
        path: str | Path | None = None,
        *,
        labels: bool = True,
        corner_radius: float = _svg.CORNER_RADIUS,
    ) -> str:
        """Export the graph to SVG. See :meth:`HolaGraph.to_svg`."""
        return self.graph.to_svg(path, labels=labels, corner_radius=corner_radius)

    def to_tglf(self, path: str | Path | None = None) -> str:
        """Export the graph to TGLF."""
        return self.graph.to_tglf(path)

    def __len__(self) -> int:
        return self.num_nodes

    def __iter__(self) -> Iterator[HolaNode]:
        return iter(self.graph)

    def __repr__(self) -> str:
        return (
            f"LayoutSession({self.num_nodes} nodes, {self.num_edges} edges, "
            f"has_layout={self._has_layout}, dirty={self._dirty})"
        )


__all__ = ["LayoutSession"]
