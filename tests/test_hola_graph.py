"""Comprehensive test suite for hola-graph."""

import math
import os
import sys
from itertools import pairwise
from os.path import exists, join
from pathlib import Path

import pytest

PARENT_DIR = os.path.dirname(__file__)
BUILD_DIR = join(os.path.dirname(PARENT_DIR), "build")
OUTPUTS_DIR = join(BUILD_DIR, "test-outputs")

try:
    import hola_graph  # noqa: F401
except ImportError:
    # assumes hola_graph has just been built in the project directory
    sys.path.insert(0, BUILD_DIR)

from hola_graph._core import (  # noqa: E402
    Edge,
    Graph,
    Node,
    do_hola,
    graph_from_tglf_file,
)


def output(g, name):
    """Helper to write graph outputs for visual inspection."""
    os.makedirs(OUTPUTS_DIR, exist_ok=True)
    tglf = f"{OUTPUTS_DIR}/{name}.tglf"
    svg = f"{OUTPUTS_DIR}/{name}.svg"
    with open(tglf, "w") as f:
        f.write(g.to_tglf())
    assert exists(tglf)
    with open(svg, "w") as f:
        f.write(g.to_svg())
    assert exists(svg)


def get_test_graph():
    """Load the standard test graph."""
    return graph_from_tglf_file(os.path.join(PARENT_DIR, "test_graph.tglf"))


def _create_two_node_graph(x2: float, y2: float):
    """Create a simple two-node graph with second node at (x2, y2)."""
    g = Graph()
    n1 = Node.allocate(0.0, 0.0, 20.0, 20.0)
    n2 = Node.allocate(x2, y2, 20.0, 20.0)
    g.add_node(n1)
    g.add_node(n2)
    g.add_edge(n1, n2)
    return g


# =============================================================================
# Basic Graph Tests
# =============================================================================


class TestGraph:
    """Tests for Graph class."""

    def test_empty_graph(self):
        """Test empty graph creation."""
        g = Graph()
        assert g.get_num_nodes() == 0, "empty graph should have 0 nodes"
        assert g.get_num_edges() == 0, "empty graph should have 0 edges"
        assert g.is_empty(), "empty graph should return is_empty() True"

    def test_graph_from_tglf_file(self):
        """Test loading graph from TGLF file."""
        g = get_test_graph()
        assert g.get_num_nodes() == 30, "test graph should have 30 nodes"
        assert g.get_num_edges() == 33, "test graph should have 33 edges"
        assert not g.is_empty(), "loaded graph should not be empty"

    def test_graph_repr(self):
        """Test Graph.__repr__ method."""
        g = Graph()
        repr_str = repr(g)
        assert "hola_graph.Graph" in repr_str, "repr should contain class name"
        assert "0 nodes" in repr_str, "empty graph repr should show 0 nodes"
        assert "0 edges" in repr_str, "empty graph repr should show 0 edges"

        g = get_test_graph()
        repr_str = repr(g)
        assert "30 nodes" in repr_str, "loaded graph repr should show 30 nodes"
        assert "33 edges" in repr_str, "loaded graph repr should show 33 edges"

    def test_graph_to_tglf(self):
        """Test TGLF serialization."""
        g = Graph()
        n1 = Node.allocate(10.0, 10.0)
        n2 = Node.allocate(20.0, 20.0)
        g.add_node(n1)
        g.add_node(n2)
        g.add_edge(n1, n2)

        tglf = g.to_tglf()
        assert isinstance(tglf, str), "to_tglf should return a string"
        assert len(tglf) > 0, "to_tglf output should not be empty"

    def test_graph_to_svg(self):
        """Test SVG serialization."""
        g = get_test_graph()
        svg = g.to_svg()
        assert isinstance(svg, str), "to_svg should return a string"
        assert "<svg" in svg or "svg" in svg.lower(), (
            "to_svg output should contain svg tag"
        )

    def test_graph_is_tree(self):
        """Test tree detection."""
        # Create a simple tree: A -> B -> C
        g = Graph()
        n1 = Node.allocate(10.0, 10.0)
        n2 = Node.allocate(10.0, 10.0)
        n3 = Node.allocate(10.0, 10.0)
        g.add_node(n1)
        g.add_node(n2)
        g.add_node(n3)
        g.add_edge(n1, n2)
        g.add_edge(n2, n3)
        assert g.is_tree(), "linear graph A->B->C should be a tree"

        # Add a cycle - no longer a tree
        g.add_edge(n3, n1)
        assert not g.is_tree(), "graph with cycle should not be a tree"


# =============================================================================
# Node Tests
# =============================================================================


class TestNode:
    """Tests for Node class."""

    def test_node_allocate_dimensions(self):
        """Test Node allocation with width and height."""
        n = Node.allocate(10.2, 3.4)
        dims = n.get_dimensions()
        assert dims == (10.2, 3.4)

    def test_node_allocate_position(self):
        """Test Node allocation with position and dimensions."""
        n = Node.allocate(5.0, 10.0, 20.0, 30.0)  # x, y, w, h
        dims = n.get_dimensions()
        assert dims == (20.0, 30.0)

    def test_node_repr(self):
        """Test Node.__repr__ method."""
        n = Node.allocate(15.5, 25.5)
        repr_str = repr(n)
        assert "hola_graph.Node" in repr_str, "repr should contain class name"
        assert "id=" in repr_str, "repr should contain node id"
        assert "w=" in repr_str, "repr should contain width"
        assert "h=" in repr_str, "repr should contain height"

    def test_node_id(self):
        """Test that each node gets a unique ID."""
        n1 = Node.allocate(10.0, 10.0)
        n2 = Node.allocate(10.0, 10.0)
        assert n1.id != n2.id

    def test_node_set_centre(self):
        """Test setting node centre position."""
        g = Graph()
        n = Node.allocate(10.0, 10.0)
        g.add_node(n)
        n.set_centre(100.0, 200.0)
        centre = n.get_centre()
        assert centre.x == 100.0, "centre x should be 100.0"
        assert centre.y == 200.0, "centre y should be 200.0"

    def test_node_translate(self):
        """Test translating node position."""
        g = Graph()
        n = Node.allocate(10.0, 10.0)
        g.add_node(n)
        n.set_centre(0.0, 0.0)
        n.translate(50.0, 75.0)
        centre = n.get_centre()
        assert centre.x == 50.0, "translated x should be 50.0"
        assert centre.y == 75.0, "translated y should be 75.0"

    def test_node_set_dims(self):
        """Test setting node dimensions."""
        n = Node.allocate(10.0, 10.0)
        n.set_dims(30.0, 40.0)
        dims = n.get_dimensions()
        assert dims == (30.0, 40.0)

    def test_node_add_padding(self):
        """Test adding padding to node dimensions."""
        n = Node.allocate(10.0, 20.0)
        n.add_padding(5.0, 10.0)
        dims = n.get_dimensions()
        assert dims == (15.0, 30.0)

    def test_node_degree(self):
        """Test node degree (number of edges)."""
        g = Graph()
        n1 = Node.allocate(10.0, 10.0)
        n2 = Node.allocate(10.0, 10.0)
        n3 = Node.allocate(10.0, 10.0)
        g.add_node(n1)
        g.add_node(n2)
        g.add_node(n3)

        assert n1.get_degree() == 0, "isolated node should have degree 0"
        g.add_edge(n1, n2)
        assert n1.get_degree() == 1, "node with one edge should have degree 1"
        g.add_edge(n1, n3)
        assert n1.get_degree() == 2, "node with two edges should have degree 2"

    def test_node_is_root(self):
        """Test root node marking."""
        n = Node.allocate(10.0, 10.0)
        assert not n.is_root(), "node should not be root by default"
        n.set_is_root(True)
        assert n.is_root(), "node should be root after set_is_root(True)"
        n.set_is_root(False)
        assert not n.is_root(), "node should not be root after set_is_root(False)"


# =============================================================================
# Edge Tests
# =============================================================================


class TestEdge:
    """Tests for Edge class."""

    def test_edge_creation(self):
        """Test edge creation between nodes."""
        g = Graph()
        n1 = Node.allocate(10.0, 10.0)
        n2 = Node.allocate(20.0, 20.0)
        g.add_node(n1)
        g.add_node(n2)

        e = Edge.allocate(n1, n2)
        g.add_edge(e)

        assert g.get_num_edges() == 1

    def test_edge_add_directly(self):
        """Test adding edge directly from nodes."""
        g = Graph()
        n1 = Node.allocate(10.0, 10.0)
        n2 = Node.allocate(20.0, 20.0)
        g.add_node(n1)
        g.add_node(n2)
        g.add_edge(n1, n2)

        assert g.get_num_edges() == 1

    def test_edge_repr(self):
        """Test Edge.__repr__ method."""
        n1 = Node.allocate(10.0, 10.0)
        n2 = Node.allocate(20.0, 20.0)
        e = Edge.allocate(n1, n2)
        repr_str = repr(e)
        assert "hola_graph.Edge" in repr_str, "repr should contain class name"
        assert "id=" in repr_str, "repr should contain edge id"

    def test_edge_id(self):
        """Test that each edge gets a unique ID."""
        n1 = Node.allocate(10.0, 10.0)
        n2 = Node.allocate(20.0, 20.0)
        n3 = Node.allocate(30.0, 30.0)

        e1 = Edge.allocate(n1, n2)
        e2 = Edge.allocate(n2, n3)

        assert e1.id() != e2.id()


# =============================================================================
# Layout Tests
# =============================================================================


class TestLayout:
    """Tests for layout operations."""

    def test_do_hola_layout_algorithm(self):
        """Test HOLA layout algorithm."""
        g = get_test_graph()
        output(g, "before")
        do_hola(g)
        output(g, "after")
        # Verify graph is still valid after layout
        assert g.get_num_nodes() == 30, "node count should be unchanged after layout"
        assert g.get_num_edges() == 33, "edge count should be unchanged after layout"

    def test_graph_translate(self):
        """Test translating entire graph."""
        g = Graph()
        n = Node.allocate(10.0, 10.0)
        g.add_node(n)
        n.set_centre(0.0, 0.0)

        g.translate(100.0, 200.0)

        centre = n.get_centre()
        assert centre.x == 100.0, "translated graph x should be 100.0"
        assert centre.y == 200.0, "translated graph y should be 200.0"

    def test_graph_destress(self):
        """Test destress layout operation."""
        g = get_test_graph()
        # Should not raise
        g.destress()
        assert g.get_num_nodes() == 30


# =============================================================================
# Options Tests
# =============================================================================


class TestOptions:
    """Tests for layout options."""

    def test_hola_opts_creation(self):
        """Test HolaOpts creation."""
        from hola_graph._core import HolaOpts

        opts = HolaOpts()
        # Verify default values exist
        assert hasattr(opts, "preferConvexTrees"), (
            "HolaOpts should have preferConvexTrees"
        )
        assert hasattr(opts, "nodePaddingScalar"), (
            "HolaOpts should have nodePaddingScalar"
        )

    def test_hola_opts_modification(self):
        """Test modifying HolaOpts."""
        from hola_graph._core import HolaOpts

        opts = HolaOpts()
        opts.nodePaddingScalar = 2.0
        assert opts.nodePaddingScalar == 2.0

    def test_cola_options_creation(self):
        """Test ColaOptions creation."""
        from hola_graph._core import ColaOptions

        opts = ColaOptions()
        assert hasattr(opts, "idealEdgeLength"), (
            "ColaOptions should have idealEdgeLength"
        )
        assert hasattr(opts, "preventOverlaps"), (
            "ColaOptions should have preventOverlaps"
        )

    def test_do_hola_with_opts(self):
        """Test HOLA with custom options."""
        from hola_graph._core import HolaOpts

        g = get_test_graph()
        opts = HolaOpts()
        opts.nodePaddingScalar = 1.5
        do_hola(g, opts)
        assert g.get_num_nodes() == 30


# =============================================================================
# BoundingBox Tests
# =============================================================================


class TestBoundingBox:
    """Tests for BoundingBox class."""

    def test_bounding_box_creation(self):
        """Test BoundingBox creation."""
        from hola_graph._core import BoundingBox

        bb = BoundingBox(0.0, 100.0, 0.0, 50.0)
        assert bb.x == 0.0, "BoundingBox x (min x) should be 0.0"
        assert bb.X == 100.0, "BoundingBox X (max x) should be 100.0"
        assert bb.y == 0.0, "BoundingBox y (min y) should be 0.0"
        assert bb.Y == 50.0, "BoundingBox Y (max y) should be 50.0"

    def test_bounding_box_dimensions(self):
        """Test BoundingBox width and height."""
        from hola_graph._core import BoundingBox

        bb = BoundingBox(0.0, 100.0, 0.0, 50.0)
        assert bb.w() == 100.0, "BoundingBox width should be 100.0"
        assert bb.h() == 50.0, "BoundingBox height should be 50.0"

    def test_node_bounding_box(self):
        """Test getting bounding box from node."""
        n = Node.allocate(20.0, 30.0)
        bb = n.get_bounding_box()
        assert bb.w() == 20.0, "node bounding box width should match node width"
        assert bb.h() == 30.0, "node bounding box height should match node height"


# =============================================================================
# Avoid Submodule Tests
# =============================================================================


class TestAvoidSubmodule:
    """Tests for the avoid submodule."""

    def test_point_creation(self):
        """Test Point creation."""
        from hola_graph._core import avoid

        p = avoid.Point(10.0, 20.0)
        assert p.x == 10.0, "Point x should be 10.0"
        assert p.y == 20.0, "Point y should be 20.0"

    def test_point_default(self):
        """Test Point default constructor."""
        from hola_graph._core import avoid

        p = avoid.Point()
        assert p.x == 0.0, "default Point x should be 0.0"
        assert p.y == 0.0, "default Point y should be 0.0"

    def test_point_equality(self):
        """Test Point equality comparison."""
        from hola_graph._core import avoid

        p1 = avoid.Point(10.0, 20.0)
        p2 = avoid.Point(10.0, 20.0)
        p3 = avoid.Point(10.0, 30.0)
        assert p1 == p2, "equal points should compare equal"
        assert p1 != p3, "different points should compare not equal"

    def test_point_arithmetic(self):
        """Test Point arithmetic operations."""
        from hola_graph._core import avoid

        p1 = avoid.Point(10.0, 20.0)
        p2 = avoid.Point(5.0, 10.0)

        p_add = p1 + p2
        assert p_add.x == 15.0, "point addition x should be 15.0"
        assert p_add.y == 30.0, "point addition y should be 30.0"

        p_sub = p1 - p2
        assert p_sub.x == 5.0, "point subtraction x should be 5.0"
        assert p_sub.y == 10.0, "point subtraction y should be 10.0"

    def test_box_creation(self):
        """Test Box creation."""
        from hola_graph._core import avoid

        b = avoid.Box()
        assert hasattr(b, "min"), "Box should have min attribute"
        assert hasattr(b, "max"), "Box should have max attribute"

    def test_rectangle_creation(self):
        """Test Rectangle creation."""
        from hola_graph._core import avoid

        tl = avoid.Point(0.0, 0.0)
        br = avoid.Point(100.0, 50.0)
        rect = avoid.Rectangle(tl, br)
        assert rect.size() == 4  # Rectangle has 4 corners


# =============================================================================
# Error Handling Tests
# =============================================================================


class TestErrorHandling:
    """Tests for error handling."""

    def test_invalid_tglf_file(self):
        """Test that loading non-existent file raises error."""
        with pytest.raises(Exception):  # noqa: B017
            graph_from_tglf_file("/nonexistent/path/file.tglf")

    def test_has_node_false(self):
        """Test has_node returns False for non-existent node."""
        g = Graph()
        assert not g.has_node(9999)

    def test_has_edge_false(self):
        """Test has_edge returns False for non-existent edge."""
        g = Graph()
        assert not g.has_edge(9999)


# =============================================================================
# Graph Operations Tests
# =============================================================================


class TestGraphOperations:
    """Tests for graph operations."""

    def test_graph_max_degree(self):
        """Test getting maximum degree."""
        g = Graph()
        n1 = Node.allocate(10.0, 10.0)
        n2 = Node.allocate(10.0, 10.0)
        n3 = Node.allocate(10.0, 10.0)
        g.add_node(n1)
        g.add_node(n2)
        g.add_node(n3)
        g.add_edge(n1, n2)
        g.add_edge(n1, n3)

        assert g.get_max_degree() == 2  # n1 has degree 2

    def test_graph_iel(self):
        """Test ideal edge length."""
        g = get_test_graph()
        iel = g.get_iel()
        assert iel > 0

    def test_graph_avg_node_dim(self):
        """Test average node dimension."""
        g = Graph()
        n1 = Node.allocate(10.0, 20.0)
        n2 = Node.allocate(30.0, 40.0)
        g.add_node(n1)
        g.add_node(n2)

        avg = g.compute_avg_node_dim()
        # Average of (10+20+30+40)/4 = 25
        assert avg == 25.0

    def test_push_pop_positions(self):
        """Test saving and restoring node positions."""
        g = Graph()
        n = Node.allocate(10.0, 10.0)
        g.add_node(n)
        n.set_centre(0.0, 0.0)

        g.push_node_positions()
        n.set_centre(100.0, 100.0)
        centre = n.get_centre()
        assert centre.x == 100.0, "after set_centre x should be 100.0"
        assert centre.y == 100.0, "after set_centre y should be 100.0"

        g.pop_node_positions()
        centre = n.get_centre()
        assert centre.x == 0.0, "after pop x should be restored to 0.0"
        assert centre.y == 0.0, "after pop y should be restored to 0.0"

    def test_edge_thickness(self):
        """Test edge thickness property."""
        g = Graph()
        g.set_edge_thickness(2.5)
        assert g.get_edge_thickness() == 2.5


# =============================================================================
# New Pythonic API Tests
# =============================================================================


class TestPythonicAPI:
    """Tests for new Pythonic API features."""

    def test_graph_node_count(self):
        """Test Graph.__len__ method."""
        g = Graph()
        assert len(g) == 0, "empty graph should have length 0"

        n1 = Node.allocate(10.0, 10.0)
        g.add_node(n1)
        assert len(g) == 1, "graph with 1 node should have length 1"

        n2 = Node.allocate(20.0, 20.0)
        g.add_node(n2)
        assert len(g) == 2, "graph with 2 nodes should have length 2"

    def test_graph_get_nodes(self):
        """Test Graph.get_nodes() method."""
        g = Graph()
        n1 = Node.allocate(10.0, 10.0)
        n2 = Node.allocate(20.0, 20.0)
        n3 = Node.allocate(30.0, 30.0)
        g.add_node(n1)
        g.add_node(n2)
        g.add_node(n3)

        nodes = g.get_nodes()
        assert len(nodes) == 3, "get_nodes should return 3 nodes"
        # Check that we got Node objects
        for node in nodes:
            assert hasattr(node, "id"), "each node should have id attribute"
            assert hasattr(node, "get_dimensions"), (
                "each node should have get_dimensions"
            )

    def test_graph_contains(self):
        """Test Graph.__contains__ method."""
        g = Graph()
        n1 = Node.allocate(10.0, 10.0)
        g.add_node(n1)

        assert n1.id in g, "graph should contain added node id"
        assert 99999 not in g, "graph should not contain non-existent node id"

    def test_get_nodes_after_layout(self):
        """Test that get_nodes() works after layout."""
        g = get_test_graph()
        do_hola(g)

        nodes = g.get_nodes()
        assert len(nodes) == 30, "should return all 30 nodes after layout"
        # Verify positions are set
        for node in nodes:
            centre = node.get_centre()
            # After layout, positions should be defined
            assert hasattr(centre, "x"), "node centre should have x coordinate"
            assert hasattr(centre, "y"), "node centre should have y coordinate"


# =============================================================================
# Utilities Module Tests
# =============================================================================


class TestHolaGraphUtils:
    """Tests for hola_graph.utils module."""

    def test_load_graph(self):
        """Test load_graph function."""
        from hola_graph import utils as pu

        g = pu.load_graph(os.path.join(PARENT_DIR, "test_graph.tglf"))
        assert g.get_num_nodes() == 30

    def test_load_graph_file_not_found(self):
        """Test load_graph with missing file."""
        from hola_graph import utils as pu

        with pytest.raises(FileNotFoundError):
            pu.load_graph("/nonexistent/path.tglf")

    def test_load_graph_wrong_extension(self):
        """Test load_graph with wrong file extension."""
        import tempfile

        from hola_graph import utils as pu

        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            f.write(b"test")
            temp_path = f.name
        try:
            with pytest.raises(ValueError):
                pu.load_graph(temp_path)
        finally:
            os.unlink(temp_path)

    def test_graph_stats(self):
        """Test graph_stats function."""
        from hola_graph import utils as pu

        g = get_test_graph()
        stats = pu.graph_stats(g)

        assert stats["num_nodes"] == 30, "stats should show 30 nodes"
        assert stats["num_edges"] == 33, "stats should show 33 edges"
        assert stats["is_empty"] is False, "stats should show graph is not empty"
        assert "is_tree" in stats, "stats should include is_tree"
        assert "max_degree" in stats, "stats should include max_degree"
        assert "avg_node_dim" in stats, "stats should include avg_node_dim"

    def test_apply_hola_chaining(self):
        """Test apply_hola returns graph for chaining."""
        from hola_graph import utils as pu

        g = get_test_graph()
        result = pu.apply_hola(g)
        assert result is g

    def test_layout_context(self):
        """Test layout_context context manager."""
        from hola_graph import utils as pu

        g = Graph()
        n = Node.allocate(10.0, 10.0)
        g.add_node(n)
        n.set_centre(50.0, 50.0)

        original_x = n.get_centre().x
        original_y = n.get_centre().y

        with pu.layout_context(g):
            n.set_centre(100.0, 100.0)
            assert n.get_centre().x == 100.0, (
                "position should be changed inside context"
            )

        # Position should be restored
        assert n.get_centre().x == original_x, "x should be restored after context"
        assert n.get_centre().y == original_y, "y should be restored after context"

    def test_graph_builder(self):
        """Test GraphBuilder class."""
        from hola_graph import utils as pu

        g = (
            pu.GraphBuilder()
            .add_node(10, 10, name="A")
            .add_node(20, 20, name="B")
            .add_node(15, 15, name="C")
            .add_edge("A", "B")
            .add_edge("B", "C")
            .build()
        )

        assert g.get_num_nodes() == 3, "graph should have 3 nodes"
        assert g.get_num_edges() == 2, "graph should have 2 edges"

    def test_compact_layout_opts(self):
        """Test compact_layout_opts preset."""
        from hola_graph import utils as pu

        opts = pu.compact_layout_opts()
        assert opts.nodePaddingScalar == 0.125

    def test_spacious_layout_opts(self):
        """Test spacious_layout_opts preset."""
        from hola_graph import utils as pu

        opts = pu.spacious_layout_opts()
        assert opts.nodePaddingScalar == 2.0


# =============================================================================
# JSON Import/Export Tests
# =============================================================================


class TestJSONImportExport:
    """Tests for JSON import/export functionality."""

    def test_to_json_basic(self):
        """Test basic JSON export."""
        import json

        from hola_graph import utils as pu

        g = Graph()
        n1 = Node.allocate(10.0, 20.0)
        n2 = Node.allocate(15.0, 25.0)
        g.add_node(n1)
        g.add_node(n2)
        g.add_edge(n1, n2)

        json_str = pu.to_json(g)
        data = json.loads(json_str)

        assert "nodes" in data, "JSON should contain nodes key"
        assert "edges" in data, "JSON should contain edges key"
        assert "metadata" in data, "JSON should contain metadata key"
        assert len(data["nodes"]) == 2, "JSON should contain 2 nodes"
        assert len(data["edges"]) == 1, "JSON should contain 1 edge"

    def test_to_json_node_data(self):
        """Test that JSON export includes correct node data."""
        import json

        from hola_graph import utils as pu

        g = Graph()
        n = Node.allocate(100.0, 200.0, 30.0, 40.0)  # x, y, w, h
        g.add_node(n)

        json_str = pu.to_json(g)
        data = json.loads(json_str)

        node_data = data["nodes"][0]
        assert node_data["width"] == 30.0, "node width should be 30.0"
        assert node_data["height"] == 40.0, "node height should be 40.0"
        assert "x" in node_data, "node should have x coordinate"
        assert "y" in node_data, "node should have y coordinate"

    def test_from_json_basic(self):
        """Test basic JSON import."""
        from hola_graph import utils as pu

        json_str = """{
            "nodes": [
                {"id": 0, "x": 10, "y": 20, "width": 30, "height": 40},
                {"id": 1, "x": 50, "y": 60, "width": 30, "height": 40}
            ],
            "edges": [
                {"source": 0, "target": 1}
            ]
        }"""

        g = pu.from_json(json_str)
        assert g.get_num_nodes() == 2, "imported graph should have 2 nodes"
        assert g.get_num_edges() == 1, "imported graph should have 1 edge"

    def test_from_json_positions(self):
        """Test that JSON import sets positions correctly."""
        from hola_graph import utils as pu

        json_str = """{
            "nodes": [
                {"id": 0, "x": 100.0, "y": 200.0, "width": 30, "height": 40}
            ],
            "edges": []
        }"""

        g = pu.from_json(json_str, apply_positions=True)
        nodes = g.get_nodes()
        assert len(nodes) == 1, "should import 1 node"
        centre = nodes[0].get_centre()
        assert centre.x == 100.0, "imported node x should be 100.0"
        assert centre.y == 200.0, "imported node y should be 200.0"

    def test_json_roundtrip(self):
        """Test JSON export/import roundtrip."""
        from hola_graph import utils as pu

        # Create original graph
        g1 = Graph()
        n1 = Node.allocate(0.0, 0.0, 10.0, 20.0)
        n2 = Node.allocate(100.0, 100.0, 15.0, 25.0)
        g1.add_node(n1)
        g1.add_node(n2)
        g1.add_edge(n1, n2)

        # Export and re-import
        json_str = pu.to_json(g1)
        g2 = pu.from_json(json_str)

        assert g2.get_num_nodes() == g1.get_num_nodes(), (
            "node count should match after roundtrip"
        )
        assert g2.get_num_edges() == g1.get_num_edges(), (
            "edge count should match after roundtrip"
        )

    def test_save_and_load_json(self):
        """Test save_json and load_json functions."""
        import tempfile

        from hola_graph import utils as pu

        g1 = Graph()
        n1 = Node.allocate(10.0, 20.0)
        n2 = Node.allocate(15.0, 25.0)
        g1.add_node(n1)
        g1.add_node(n2)
        g1.add_edge(n1, n2)

        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            temp_path = f.name

        try:
            pu.save_json(g1, temp_path)
            g2 = pu.load_json(temp_path)
            assert g2.get_num_nodes() == 2, "loaded graph should have 2 nodes"
            assert g2.get_num_edges() == 1, "loaded graph should have 1 edge"
        finally:
            os.unlink(temp_path)

    def test_from_json_missing_nodes_field(self):
        """Test from_json with invalid JSON data."""
        from hola_graph import utils as pu

        with pytest.raises(ValueError):
            pu.from_json('{"edges": []}')


# =============================================================================
# Input Validation Tests
# =============================================================================


class TestInputValidation:
    """Tests for input validation functions."""

    def test_validate_dimensions_positive(self):
        """Test validate_dimensions accepts positive values."""
        from hola_graph import utils as pu

        # These calls should not raise - verify they complete successfully
        result1 = pu.validate_dimensions(10.0, 20.0)
        result2 = pu.validate_dimensions(0.001, 0.001)
        result3 = pu.validate_dimensions(1000.0, 1000.0)
        # validate_dimensions returns None on success
        assert result1 is None, "validate_dimensions should return None for valid input"
        assert result2 is None, (
            "validate_dimensions should accept small positive values"
        )
        assert result3 is None, (
            "validate_dimensions should accept large positive values"
        )

    def test_validate_dimensions_zero_width(self):
        """Test validate_dimensions rejects zero width."""
        from hola_graph import utils as pu

        with pytest.raises(ValueError, match="width must be positive"):
            pu.validate_dimensions(0.0, 10.0)

    def test_validate_dimensions_zero_height(self):
        """Test validate_dimensions rejects zero height."""
        from hola_graph import utils as pu

        with pytest.raises(ValueError, match="height must be positive"):
            pu.validate_dimensions(10.0, 0.0)

    def test_validate_dimensions_negative_width(self):
        """Test validate_dimensions rejects negative width."""
        from hola_graph import utils as pu

        with pytest.raises(ValueError, match="width must be positive"):
            pu.validate_dimensions(-5.0, 10.0)

    def test_validate_dimensions_negative_height(self):
        """Test validate_dimensions rejects negative height."""
        from hola_graph import utils as pu

        with pytest.raises(ValueError, match="height must be positive"):
            pu.validate_dimensions(10.0, -5.0)

    def test_validate_dimensions_with_context(self):
        """Test validate_dimensions includes context in error."""
        from hola_graph import utils as pu

        with pytest.raises(ValueError, match="my_context"):
            pu.validate_dimensions(-5.0, 10.0, context="my_context")

    def test_validate_path_exists(self):
        """Test validate_path with existing file."""
        from hola_graph import utils as pu

        path = pu.validate_path(os.path.join(PARENT_DIR, "test_graph.tglf"))
        assert path.exists()

    def test_validate_path_not_found(self):
        """Test validate_path with non-existent file."""
        from hola_graph import utils as pu

        with pytest.raises(FileNotFoundError, match="File not found"):
            pu.validate_path("/nonexistent/path.txt")

    def test_validate_path_wrong_suffix(self):
        """Test validate_path with wrong file extension."""
        import tempfile

        from hola_graph import utils as pu

        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            temp_path = f.name

        try:
            with pytest.raises(ValueError, match=r"Expected \.json file"):
                pu.validate_path(temp_path, expected_suffix=".json")
        finally:
            os.unlink(temp_path)

    def test_validate_path_no_existence_check(self):
        """Test validate_path with must_exist=False."""
        from hola_graph import utils as pu

        # Should not raise even though file doesn't exist
        path = pu.validate_path("/nonexistent/path.txt", must_exist=False)
        assert Path(path) == Path("/nonexistent/path.txt")

    def test_create_node_valid(self):
        """Test create_node with valid dimensions."""
        from hola_graph import utils as pu

        node = pu.create_node(10.0, 20.0)
        dims = node.get_dimensions()
        assert dims == (10.0, 20.0)

    def test_create_node_with_position(self):
        """Test create_node with position."""
        from hola_graph import utils as pu

        node = pu.create_node(10.0, 20.0, x=50.0, y=100.0)
        dims = node.get_dimensions()
        centre = node.get_centre()
        assert dims == (10.0, 20.0), "node dimensions should be (10.0, 20.0)"
        assert centre.x == 50.0, "node centre x should be 50.0"
        assert centre.y == 100.0, "node centre y should be 100.0"

    def test_create_node_invalid_width(self):
        """Test create_node rejects invalid width."""
        from hola_graph import utils as pu

        with pytest.raises(ValueError, match="width must be positive"):
            pu.create_node(0.0, 10.0)

    def test_create_node_invalid_height(self):
        """Test create_node rejects invalid height."""
        from hola_graph import utils as pu

        with pytest.raises(ValueError, match="height must be positive"):
            pu.create_node(10.0, -5.0)

    def test_graph_builder_validates_dimensions(self):
        """Test GraphBuilder validates node dimensions."""
        from hola_graph import utils as pu

        builder = pu.GraphBuilder()
        with pytest.raises(ValueError, match="width must be positive"):
            builder.add_node(0.0, 10.0, name="A")

    def test_create_graph_validates_dimensions(self):
        """Test create_graph validates node dimensions."""
        from hola_graph import utils as pu

        with pytest.raises(ValueError, match="width must be positive"):
            pu.create_graph(((0.0, 10.0), (20.0, 20.0)))

    def test_from_json_validates_dimensions(self):
        """Test from_json validates node dimensions."""
        from hola_graph import utils as pu

        json_str = """{
            "nodes": [
                {"id": 0, "x": 10, "y": 20, "width": 0, "height": 40}
            ],
            "edges": []
        }"""

        with pytest.raises(ValueError, match="width must be positive"):
            pu.from_json(json_str)

    def test_load_json_validates_extension(self):
        """Test load_json validates file extension."""
        import tempfile

        from hola_graph import utils as pu

        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            f.write(b'{"nodes": [], "edges": []}')
            temp_path = f.name

        try:
            with pytest.raises(ValueError, match=r"Expected \.json file"):
                pu.load_json(temp_path)
        finally:
            os.unlink(temp_path)


# =============================================================================
# Matplotlib Visualization Tests
# =============================================================================


class TestMatplotlibVisualization:
    """Tests for Matplotlib visualization functionality."""

    def test_plot_graph_import(self):
        """Test that plot_graph can be imported."""
        from hola_graph import utils as pu

        assert hasattr(pu, "plot_graph"), "utils should have plot_graph function"
        assert hasattr(pu, "save_plot"), "utils should have save_plot function"
        assert hasattr(pu, "plot_comparison"), (
            "utils should have plot_comparison function"
        )

    def test_plot_graph_basic(self):
        """Test basic plot_graph functionality."""
        pytest.importorskip("matplotlib")
        import matplotlib

        from hola_graph import utils as pu

        matplotlib.use("Agg")  # Use non-interactive backend

        g = get_test_graph()
        do_hola(g)

        ax = pu.plot_graph(g, title="Test Graph")
        assert ax is not None

    def test_plot_graph_empty(self):
        """Test plot_graph with empty graph."""
        pytest.importorskip("matplotlib")
        import matplotlib

        from hola_graph import utils as pu

        matplotlib.use("Agg")

        g = Graph()
        ax = pu.plot_graph(g, title="Empty Graph")
        assert ax is not None

    def test_plot_graph_custom_options(self):
        """Test plot_graph with custom styling options."""
        pytest.importorskip("matplotlib")
        import matplotlib

        from hola_graph import utils as pu

        matplotlib.use("Agg")

        g = Graph()
        n1 = Node.allocate(0.0, 0.0, 20.0, 20.0)
        n2 = Node.allocate(50.0, 50.0, 20.0, 20.0)
        g.add_node(n1)
        g.add_node(n2)
        g.add_edge(n1, n2)

        ax = pu.plot_graph(
            g,
            show_node_ids=False,
            node_color="red",
            edge_color="blue",
            node_alpha=0.5,
            edge_alpha=0.3,
        )
        assert ax is not None

    def test_save_plot_to_file(self):
        """Test save_plot function writes file correctly."""
        pytest.importorskip("matplotlib")
        import matplotlib

        from hola_graph import utils as pu

        matplotlib.use("Agg")
        import tempfile

        g = Graph()
        n1 = Node.allocate(0.0, 0.0, 20.0, 20.0)
        n2 = Node.allocate(50.0, 50.0, 20.0, 20.0)
        g.add_node(n1)
        g.add_node(n2)
        g.add_edge(n1, n2)

        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            temp_path = f.name

        try:
            pu.save_plot(g, temp_path, title="Test Save")
            assert os.path.exists(temp_path), "save_plot should create the file"
            assert os.path.getsize(temp_path) > 0, "saved file should have content"
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)

    def test_plot_comparison(self):
        """Test plot_comparison function returns figure and axes."""
        pytest.importorskip("matplotlib")
        import matplotlib

        matplotlib.use("Agg")

        from hola_graph import utils as pu

        g1 = _create_two_node_graph(50.0, 0.0)
        g2 = _create_two_node_graph(0.0, 50.0)

        fig, (ax1, ax2) = pu.plot_comparison(g1, g2, titles=("Graph 1", "Graph 2"))
        assert fig is not None, "plot_comparison should return a figure"
        assert ax1 is not None, "plot_comparison should return first axes"
        assert ax2 is not None, "plot_comparison should return second axes"


# =============================================================================
# Routing and Disconnect Tests
# =============================================================================


class TestRouteAndDisconnect:
    """Tests for low-level routing bindings and HolaGraph edge removal."""

    def test_core_edge_lookup_and_endpoints(self):
        g = Graph()
        a = Node.allocate(0.0, 0.0, 20.0, 20.0)
        b = Node.allocate(100.0, 0.0, 20.0, 20.0)
        g.add_node(a)
        g.add_node(b)
        edge = g.add_edge(a, b)

        lookup = g.get_edge_lookup()
        assert edge.id() in lookup
        bound = lookup[edge.id()]
        assert bound.get_end_ids() == (a.id, b.id)
        assert bound.get_source_end().id == a.id
        assert bound.get_target_end().id == b.id

    def test_router_flag_route(self):
        from hola_graph._core import RouterFlag

        g = Graph()
        a = Node.allocate(0.0, 0.0, 20.0, 20.0)
        b = Node.allocate(100.0, 0.0, 20.0, 20.0)
        g.add_node(a)
        g.add_node(b)
        g.add_edge(a, b)

        g.route(RouterFlag.OrthogonalRouting)
        assert len(g.to_svg()) > 0

    def test_hola_graph_route_preserves_positions(self):
        from hola_graph import HolaGraph

        g = HolaGraph()
        a = g.add_node(30, 20, label="A")
        b = g.add_node(30, 20, label="B")
        g.connect(a, b)
        g.layout()
        before = (a.position, b.position)

        g.route()
        assert (a.position, b.position) == before
        assert len(g.to_svg()) > 0

    def test_disconnect_respects_direction(self):
        from hola_graph import HolaGraph

        g = HolaGraph()
        a = g.add_node(30, 20, label="A")
        b = g.add_node(30, 20, label="B")
        g.connect(a, b)

        assert g.disconnect(b, a) is False
        assert g.num_edges == 1
        assert g.disconnect(a, b) is True
        assert g.num_edges == 0

    def test_disconnect_undirected_keyword(self):
        from hola_graph import HolaGraph

        g = HolaGraph()
        a = g.add_node(30, 20, label="A")
        b = g.add_node(30, 20, label="B")
        g.connect(a, b)

        assert g.disconnect(b, a, directed=False) is True
        assert g.num_edges == 0

    def test_disconnect_bidirectional_edges(self):
        from hola_graph import HolaGraph

        g = HolaGraph()
        a = g.add_node(30, 20, label="A")
        b = g.add_node(30, 20, label="B")
        g.connect(a, b)
        g.connect(b, a)
        assert g.num_edges == 2

        assert g.disconnect(a, b) is True
        assert g.num_edges == 1
        remaining = [edge.get_end_ids() for edge in g._graph.get_edge_lookup().values()]
        assert remaining == [(b.id, a.id)]


# =============================================================================
# Repeated Layout Regression Tests
# =============================================================================

# Crashing layouts kill the interpreter (abort or segfault in libdialect), so
# each case runs in a subprocess and pytest survives.
_CRASH_PREAMBLE = """
from hola_graph import HolaGraph
g = HolaGraph()
for label in "ABCD":
    g.add_node(30, 20, label=label)
"""


def _run_layout_script(body: str) -> None:
    import subprocess

    result = subprocess.run(
        [sys.executable, "-c", _CRASH_PREAMBLE + body],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stderr


class TestRepeatedLayout:
    """Regression tests for calling layout() more than once."""

    def test_relayout_tree_with_antiparallel_edges(self):
        _run_layout_script(
            'g.connect("A", "B")\n'
            'g.connect("B", "A")\n'
            'g.connect("B", "C")\n'
            'g.connect("C", "D")\n'
            "g.layout()\n"
            "g.layout()\n"
        )

    def test_degree_preserved_after_layout(self):
        _run_layout_script(
            'g.connect("A", "B")\n'
            'g.connect("B", "C")\n'
            'g.connect("C", "D")\n'
            "g.layout()\n"
            "degrees = {n.label: n.degree for n in g.nodes}\n"
            'assert degrees == {"A": 1, "B": 2, "C": 2, "D": 1}, degrees\n'
        )

    def test_disconnect_after_layout(self):
        _run_layout_script(
            'g.connect("A", "B")\n'
            'g.connect("B", "C")\n'
            'g.connect("B", "A")\n'
            'g.connect("C", "D")\n'
            "g.layout()\n"
            'g.disconnect("B", "A")\n'
            "degrees = {n.label: n.degree for n in g.nodes}\n"
            'assert degrees == {"A": 1, "B": 2, "C": 2, "D": 1}, degrees\n'
            "assert g.max_degree == 2, g.max_degree\n"
            "g.layout()\n"
        )

    def test_remove_node_after_layout(self):
        _run_layout_script(
            'g.connect("A", "B")\n'
            'g.connect("B", "C")\n'
            'g.connect("C", "D")\n'
            "g.layout()\n"
            'g.remove_node("D")\n'
            "assert g.num_edges == 2, g.num_edges\n"
            "g.layout()\n"
        )

    def test_add_node_after_layout(self):
        _run_layout_script(
            'g.connect("A", "B")\n'
            'g.connect("B", "C")\n'
            'g.connect("C", "D")\n'
            "g.layout()\n"
            'g.add_node(30, 20, label="E")\n'
            'g.connect("D", "E")\n'
            "g.layout()\n"
            'assert g["D"].degree == 2\n'
        )


class TestRepeatableLayout:
    """Regression test for calling layout() more than once on a larger graph."""

    def test_layout_twice_preserves_nontrivial_graph(self):
        path = os.path.join(PARENT_DIR, "test_graph.tglf")
        _run_layout_script(
            f"g = HolaGraph.from_tglf({path!r})\n"
            "before_nodes = g.num_nodes\n"
            "before_edges = g.num_edges\n"
            "g.layout()\n"
            "g.layout()\n"
            "assert g.num_nodes == before_nodes\n"
            "assert g.num_edges == before_edges\n"
            "assert sum(n.degree for n in g.nodes) == 2 * g.num_edges\n"
        )


class TestEdges:
    """HolaGraph.edges lists every C++ edge under its C++ ID."""

    def test_antiparallel_and_parallel_edges_listed(self):
        from hola_graph import HolaGraph

        g = HolaGraph()
        a = g.add_node(30, 20, label="A")
        b = g.add_node(30, 20, label="B")
        g.connect(a, b)
        g.connect(b, a)
        g.connect(a, b)

        ends = sorted((e.source.label, e.target.label) for e in g.edges)
        assert ends == [("A", "B"), ("A", "B"), ("B", "A")]
        assert len(g.edges) == g.num_edges
        assert len({e.id for e in g.edges}) == 3

    def test_id_maps_to_cpp_edge(self):
        from hola_graph import HolaGraph

        g = HolaGraph()
        a = g.add_node(30, 20, label="A")
        b = g.add_node(30, 20, label="B")
        g.connect(a, b)

        (edge,) = g.edges
        lookup = g._graph.get_edge_lookup()
        assert lookup[edge.id].get_end_ids() == (a.id, b.id)

    def test_ids_stable_across_layouts(self):
        path = os.path.join(PARENT_DIR, "test_graph.tglf")
        _run_layout_script(
            f"g = HolaGraph.from_tglf({path!r})\n"
            "before = [(e.id, e.source.id, e.target.id) for e in g.edges]\n"
            "assert len(before) == g.num_edges\n"
            "g.layout()\n"
            "g.layout()\n"
            "after = [(e.id, e.source.id, e.target.id) for e in g.edges]\n"
            "assert after == before, (before, after)\n"
        )


class TestLayoutSession:
    """Tests for incremental LayoutSession editing."""

    @staticmethod
    def _path_session(length: int, **kwargs):
        from hola_graph import LayoutSession

        session = LayoutSession(**kwargs)
        nodes = [session.add_node(30, 20, label=f"N{i}") for i in range(length)]
        for source, target in pairwise(nodes):
            session.connect(source, target)
        return session, nodes

    @staticmethod
    def _overlap(a, b) -> bool:
        ax, ay = a.position
        bx, by = b.position
        return (
            abs(ax - bx) < (a.width + b.width) / 2
            and abs(ay - by) < (a.height + b.height) / 2
        )

    @staticmethod
    def _routes_inside_nodes(session) -> bool:
        boxes = {node.id: node.bounds for node in session.graph.nodes}
        _, edge_section, _ = session.to_tglf().split("#")[:3]
        found_edge = False
        for line in edge_section.splitlines():
            parts = line.split()
            if len(parts) < 6:
                continue
            found_edge = True
            source, target = int(parts[0]), int(parts[1])
            coords = [float(value) for value in parts[2:]]
            points = list(zip(coords[0::2], coords[1::2], strict=True))
            if not points:
                return False
            for node_id, point in ((source, points[0]), (target, points[-1])):
                x0, y0, x1, y1 = boxes[node_id]
                if not (x0 <= point[0] <= x1 and y0 <= point[1] <= y1):
                    return False
        return found_edge

    def test_first_layout_is_full(self):
        session, nodes = self._path_session(4)
        assert session.dirty
        assert not session.has_layout

        session.layout()

        assert session.has_layout
        assert not session.dirty
        assert all(math.isfinite(value) for node in nodes for value in node.position)
        assert len({node.position for node in nodes}) == len(nodes)

    def test_incremental_layout_preserves_positions(self):
        session, nodes = self._path_session(4)
        session.layout()
        before = session.positions

        new_node = session.add_node(30, 20, label="NEW", near=nodes[1])
        session.connect(nodes[1], new_node)
        session.layout()

        after = session.positions
        for label, position in before.items():
            assert after[label] == position, f"{label} moved in incremental layout"
        assert not self._overlap(new_node, nodes[1])
        assert not session.dirty

    def test_explicit_position_is_not_overwritten(self):
        session, nodes = self._path_session(3)
        session.layout()

        node = session.add_node(30, 20, label="FIXED", x=250.0, y=125.0)
        session.connect(nodes[2], node)
        session.layout()
        assert node.position == (250.0, 125.0)

    def test_remove_node_with_remaining_edges_incremental(self):
        from hola_graph import LayoutSession

        session = LayoutSession()
        a = session.add_node(30, 20, label="A")
        b = session.add_node(30, 20, label="B")
        c = session.add_node(30, 20, label="C")
        session.connect(a, b)
        session.connect(b, c)
        session.connect(a, c)
        session.layout()
        before = {a.label: a.position, b.label: b.position}

        session.remove_node("C")
        assert session.num_nodes == 2
        assert session.num_edges == 1

        session.layout()
        assert session.has_layout
        assert not session.dirty
        assert {a.label: a.position, b.label: b.position} == before

    def test_relayout_is_repeatable(self):
        session, nodes = self._path_session(3)
        session.layout()

        extra = session.add_node(30, 20, label="X")
        session.connect(nodes[0], extra)
        session.relayout()
        first = session.positions
        session.relayout()

        assert set(session.positions) == set(first)
        for label, position in first.items():
            assert session.positions[label] == pytest.approx(position, abs=1e-6)
        assert all(
            math.isfinite(value)
            for position in session.positions.values()
            for value in position
        )

    def test_relayout_after_disconnect_splits_graph(self):
        from hola_graph import LayoutSession

        session = LayoutSession()
        for label in "ABCD":
            session.add_node(30, 20, label=label)
        session.connect("A", "B")
        session.connect("B", "C")
        session.connect("C", "D")
        session.layout()

        assert session.disconnect("B", "C") is True
        assert session.num_edges == 2
        session.relayout()
        assert session.has_layout
        assert all(
            math.isfinite(value)
            for node in session.graph.nodes
            for value in node.position
        )

    def test_edgeless_session_places_nodes(self):
        from hola_graph import LayoutSession

        session = LayoutSession()
        a = session.add_node(30, 20, label="A")
        b = session.add_node(30, 20, label="B")
        session.layout()

        assert not session.has_layout
        assert not session.dirty
        assert a.position != b.position
        assert b.x > a.x

        session.connect(a, b)
        session.layout()

        assert session.has_layout
        assert not session.dirty
        assert all(math.isfinite(value) for node in (a, b) for value in node.position)
        assert a.position != b.position

    def test_degenerate_coincident_triangle(self):
        from hola_graph import LayoutSession

        session = LayoutSession()
        nodes = [
            session.add_node(30, 20, label=label, x=0.0, y=0.0)
            for label in ("A", "B", "C")
        ]
        session.connect(nodes[0], nodes[1])
        session.connect(nodes[1], nodes[2])
        session.connect(nodes[0], nodes[2])

        session.layout()
        assert session.has_layout
        assert all(math.isfinite(value) for node in nodes for value in node.position)

    def test_start_state_is_explicit_for_positioned_graph(self):
        from hola_graph import HolaGraph, LayoutSession

        g = HolaGraph()
        a = g.add_node(30, 20, label="A", x=0.0, y=0.0)
        b = g.add_node(30, 20, label="B", x=200.0, y=100.0)
        g.connect(a, b)

        session = LayoutSession(g)
        assert session.has_layout is False
        session.layout()
        assert session.has_layout is True

    def test_has_layout_true_preserves_positions_on_first_call(self):
        from hola_graph import HolaGraph, LayoutSession

        g = HolaGraph()
        a = g.add_node(30, 20, label="A", x=0.0, y=0.0)
        b = g.add_node(30, 20, label="B", x=200.0, y=100.0)
        g.connect(a, b)

        session = LayoutSession(g, has_layout=True)
        before = (a.position, b.position)
        session.layout()
        assert (a.position, b.position) == before

    def test_incremental_non_orthogonal_route(self):
        session, nodes = self._path_session(2, orthogonal=False)
        session.layout()

        extra = session.add_node(30, 20, label="X", near=nodes[1])
        session.connect(nodes[1], extra)
        session.layout()
        assert session.has_layout
        assert len(session.to_svg()) > 0

    def test_add_node_invalid_near_leaves_graph_unchanged(self):
        session, nodes = self._path_session(2)
        session.layout()
        assert not session.dirty

        with pytest.raises(KeyError):
            session.add_node(30, 20, label="C", near="typo")

        assert session.num_nodes == 2
        assert session.num_edges == 1
        assert not session.dirty
        node = session.add_node(30, 20, label="C", near=nodes[1])
        assert node.label == "C"
        assert session.num_nodes == 3

    def test_invalid_near_before_first_layout_raises(self):
        from hola_graph import LayoutSession

        session = LayoutSession()
        with pytest.raises(KeyError):
            session.add_node(30, 20, label="A", near="typo")
        assert session.num_nodes == 0
        assert not session.dirty

    def test_position_set_after_add_node_is_kept(self):
        session, nodes = self._path_session(2)
        session.layout()

        node = session.add_node(30, 20, label="M")
        node.position = (500.0, 500.0)
        session.connect(nodes[1], node)
        child = session.add_node(30, 20, label="C", near=node)
        session.layout()

        assert node.position == (500.0, 500.0)
        assert math.hypot(child.x - node.x, child.y - node.y) < 80.0
        assert not self._overlap(child, node)

    def test_new_node_avoids_node_positioned_by_hand(self):
        session, nodes = self._path_session(2)
        session.layout()
        first = session.add_node(30, 20, label="C", near=nodes[1])
        spot = first.position
        session.remove_node(first)

        by_hand = session.add_node(30, 20, label="M")
        by_hand.position = spot
        second = session.add_node(30, 20, label="D", near=nodes[1])

        assert not self._overlap(second, by_hand)

    def test_to_svg_forwards_drawing_options(self):
        session, _ = self._path_session(3)
        session.layout()
        options = {"labels": False, "corner_radius": 0}
        assert session.to_svg(**options) == session.graph.to_svg(**options)
        assert session.to_svg(**options) != session.to_svg()

    def test_fifth_neighbour_around_one_anchor_does_not_overlap(self):
        session, nodes = self._path_session(2)
        session.layout()
        anchor = nodes[1]
        extra_nodes = []
        for index in range(5):
            new_node = session.add_node(30, 20, label=f"NEW{index}", near=anchor)
            session.connect(anchor, new_node)
            extra_nodes.append(new_node)
        before = {node.label: node.position for node in extra_nodes}

        session.layout()

        all_nodes = [*nodes, *extra_nodes]
        assert len({node.position for node in all_nodes}) == len(all_nodes)
        for node in extra_nodes:
            assert node.position == before[node.label]
        for index, first in enumerate(all_nodes):
            for second in all_nodes[index + 1 :]:
                assert not self._overlap(first, second), (
                    first.label,
                    second.label,
                    first.position,
                    second.position,
                )

    def test_incremental_layout_reroutes_after_position_change(self):
        session, nodes = self._path_session(3)
        session.layout()
        assert self._routes_inside_nodes(session)

        moved = nodes[1]
        moved.position = (moved.x + 160.0, moved.y + 90.0)
        assert not session.dirty

        session.layout()

        assert self._routes_inside_nodes(session)

    def test_moved_node_reroutes_only_its_edges(self):
        from hola_graph import HolaGraph, LayoutSession

        g = HolaGraph()
        a, b, c, d = (
            g.add_node(30, 20, label=label, x=i * 100.0, y=0.0)
            for i, label in enumerate("ABCD")
        )
        g.connect(a, b)
        g.connect(c, d)
        session = LayoutSession(g, has_layout=True)
        session.layout()
        before = [e.route for e in g.edges]

        # The old route still ends inside B, so only the move can trigger this.
        b.y += 5.0
        session.layout()

        after = [e.route for e in g.edges]
        assert after[0] != before[0]
        assert after[1] == before[1]

    def test_route_keep_routes_replaces_only_blocked_routes(self):
        from hola_graph import HolaGraph

        g = HolaGraph()
        a = g.add_node(30, 20, x=0.0, y=0.0)
        b = g.add_node(30, 20, x=200.0, y=0.0)
        c = g.add_node(30, 20, x=0.0, y=100.0)
        d = g.add_node(30, 20, x=200.0, y=100.0)
        g.connect(a, b)
        g.connect(c, d)
        g.route(keep_routes=True)
        before = [e.route for e in g.edges]
        assert all(len(route) >= 2 for route in before)

        g.add_node(30, 20, x=100.0, y=0.0)
        g.route(keep_routes=True)

        after = [e.route for e in g.edges]
        assert len(after[0]) > len(before[0])
        assert after[1] == before[1]

    def test_route_uses_single_line_per_side(self):
        from hola_graph import HolaGraph
        from hola_graph._core import HolaOpts

        def routes(single: bool) -> set:
            g = HolaGraph()
            a = g.add_node(30, 60, x=0.0, y=0.0)
            b = g.add_node(30, 60, x=200.0, y=0.0)
            g.connect(a, b)
            g.connect(a, b)
            opts = HolaOpts()
            opts.singleLinePerSide = single
            g.route(opts=opts)
            return {edge.route for edge in g.edges}

        assert len(routes(True)) == 1
        assert len(routes(False)) == 2

    def test_new_component_is_placed_outward(self):
        from hola_graph import HolaGraph, LayoutSession

        graph = HolaGraph()
        a = graph.add_node(30, 20, label="A", x=0.0, y=0.0)
        b = graph.add_node(30, 20, label="B", x=100.0, y=0.0)
        graph.connect(a, b)
        session = LayoutSession(graph, has_layout=True)
        existing_right = max(a.bounds[2], b.bounds[2])
        c = session.add_node(30, 20, label="C")
        d = session.add_node(30, 20, label="D")
        session.connect(c, d)

        session.layout()

        assert not self._overlap(c, d)
        assert c.bounds[0] > existing_right
        assert d.bounds[0] > existing_right

    def test_new_chain_grows_outward_from_positioned_anchor(self):
        from hola_graph import HolaGraph, LayoutSession

        graph = HolaGraph()
        anchor = graph.add_node(30, 20, label="A", x=200.0, y=100.0)
        session = LayoutSession(graph, has_layout=True)
        leaf = session.add_node(30, 20, label="LEAF")
        middle = session.add_node(30, 20, label="MID")
        attached = session.add_node(30, 20, label="ATT")
        session.connect(leaf, middle)
        session.connect(middle, attached)
        session.connect(attached, anchor)

        session.layout()

        new_nodes = (leaf, middle, attached)
        assert all(
            math.isfinite(value) for node in new_nodes for value in node.position
        )
        for node in new_nodes:
            assert math.hypot(node.x - anchor.x, node.y - anchor.y) < 180.0
        placed_nodes = [anchor, *new_nodes]
        for index, first in enumerate(placed_nodes):
            for second in placed_nodes[index + 1 :]:
                assert not self._overlap(first, second), (
                    first.label,
                    second.label,
                )

    def test_near_unplaced_node_is_deferred_until_positioned(self):
        from hola_graph import HolaGraph, LayoutSession

        graph = HolaGraph()
        anchor = graph.add_node(30, 20, label="A", x=200.0, y=100.0)
        session = LayoutSession(graph, has_layout=True)
        target = session.add_node(30, 20, label="T")
        session.connect(anchor, target)
        child = session.add_node(30, 20, label="C", near=target)

        session.layout()

        assert not self._overlap(child, target)
        assert math.hypot(child.x - target.x, child.y - target.y) < 80.0
        assert math.hypot(child.x - anchor.x, child.y - anchor.y) < 150.0


class TestCyclicLayout:
    """Regression tests for layout() on graphs with a cycle."""

    @pytest.mark.parametrize(
        "positions",
        [
            [(0, 0)] * 4,  # default positions
            [(-300, 0), (-200, 0), (-250, -80), (-150, -80)],
        ],
        ids=["coincident_origin", "negative_x"],
    )
    def test_first_layout_cycle(self, positions):
        body = "".join(
            f"g.nodes[{i}].position = ({x}, {y})\n"
            for i, (x, y) in enumerate(positions)
        )
        _run_layout_script(
            body + 'g.connect("A", "B")\n'
            'g.connect("B", "C")\n'
            'g.connect("C", "A")\n'
            'g.connect("C", "D")\n'
            "g.layout()\n"
            "g.layout()\n"
        )


class TestDisconnectedLayout:
    """Regression tests for layout() on graphs with more than one component."""

    # Checks node degrees, node overlap, edge routes and copied constraints.
    _CHECKS = (
        "degrees = {n.label: n.degree for n in g.nodes}\n"
        "assert degrees == expected, degrees\n"
        "boxes = {n.id: n.bounds for n in g.nodes}\n"
        "ids = sorted(boxes)\n"
        "for i in ids:\n"
        "    for j in ids:\n"
        "        if i < j:\n"
        "            a, b = boxes[i], boxes[j]\n"
        "            apart = a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]\n"
        "            assert apart, (i, j, a, b)\n"
        "_, edge_sec, cons_sec = g._graph.to_tglf().split('#')[:3]\n"
        "def inside(box, x, y):\n"
        "    return box[0] <= x <= box[2] and box[1] <= y <= box[3]\n"
        "for line in edge_sec.split(chr(10)):\n"
        "    f = line.split()\n"
        "    if not f:\n"
        "        continue\n"
        "    s, t, pts = int(f[0]), int(f[1]), [float(v) for v in f[2:]]\n"
        "    assert inside(boxes[s], pts[0], pts[1]), (line, boxes[s])\n"
        "    assert inside(boxes[t], pts[-2], pts[-1]), (line, boxes[t])\n"
        "assert cons_sec.strip(), 'constraints not copied back'\n"
    )

    @staticmethod
    def _expected(edges):
        degrees = dict.fromkeys("ABCD", 0)
        for s, t in edges:
            degrees[s] += 1
            degrees[t] += 1
        return f"expected = {degrees!r}\n"

    @pytest.mark.parametrize(
        "edges",
        [
            [("A", "B"), ("B", "C")],  # D isolated
            [("A", "B"), ("C", "D")],  # two components
            [("A", "B"), ("B", "A"), ("B", "C")],  # D isolated, antiparallel
        ],
        ids=["isolated_node", "two_components", "isolated_antiparallel"],
    )
    def test_layout_disconnected_twice(self, edges):
        body = "".join(f"g.connect({s!r}, {t!r})\n" for s, t in edges)
        _run_layout_script(
            body
            + self._expected(edges)
            + "g.layout()\n"
            + self._CHECKS
            + "g.layout()\n"
            + self._CHECKS
            + "g.destress()\n"
        )

    def test_layout_after_disconnect_splits_graph(self):
        _run_layout_script(
            'g.connect("A", "B")\n'
            'g.connect("B", "C")\n'
            'g.connect("C", "D")\n'
            "g.layout()\n"
            'g.disconnect("B", "C")\n'
            + self._expected([("A", "B"), ("C", "D")])
            + "g.layout()\n"
            + self._CHECKS
        )

    def test_layout_after_remove_node_splits_graph(self):
        _run_layout_script(
            'g.connect("A", "B")\n'
            'g.connect("B", "C")\n'
            'g.connect("C", "D")\n'
            "g.layout()\n"
            'g.remove_node("B")\n'
            "expected = {'A': 0, 'C': 1, 'D': 1}\n"
            "g.layout()\n" + self._CHECKS
        )


class TestTreeRankSeparation:
    """Tall nodes on consecutive tree ranks once overlapped (patch 0003)."""

    @pytest.mark.parametrize("node_sep", [0.25, 1.0])
    @pytest.mark.parametrize("padding", [0.0, 0.25])
    def test_tall_parent_and_child_do_not_overlap(self, node_sep, padding):
        from hola_graph import HolaGraph
        from hola_graph._core import HolaOpts

        g = HolaGraph()
        sizes = [(20, 70), (20, 100), (10, 40), (10, 30)]
        nodes = [g.add_node(w, h) for w, h in sizes]
        for i, j in [(0, 1), (2, 3), (0, 2)]:
            g.connect(nodes[i], nodes[j])
        opts = HolaOpts()
        opts.treeLayoutScalar_nodeSep = node_sep
        opts.nodePaddingScalar = padding
        g.layout(opts)
        for i, a in enumerate(nodes):
            for b in nodes[i + 1 :]:
                dx = abs(a.x - b.x) - (a.width + b.width) / 2
                dy = abs(a.y - b.y) - (a.height + b.height) / 2
                assert max(dx, dy) >= -1e-6, (a, b)


class TestEdgeRoutes:
    """Tests for edge routes, and for edge lists read after a layout."""

    @staticmethod
    def _star():
        from hola_graph import HolaGraph

        g = HolaGraph()
        a, b, c, d = (g.add_node(30, 20) for _ in range(4))
        for other in (b, c, d):
            g.connect(a, other)
        return g

    def test_route_empty_until_layout(self):
        g = self._star()
        assert all(e.route == () for e in g.edges)
        g.layout()
        assert all(len(e.route) >= 2 for e in g.edges)

    def test_route_matches_tglf(self):
        g = self._star()
        g.layout()
        lines = g.to_tglf().split("#")[1].split("\n")
        tglf = {tuple(f[:2]): f[2:] for f in map(str.split, lines) if f}
        for e in g.edges:
            expected = [float(v) for v in tglf[str(e.source.id), str(e.target.id)]]
            flat = [v for point in e.route for v in point]
            assert flat == pytest.approx(expected, rel=1e-4)

    def test_route_does_not_affect_edge_equality(self):
        g = self._star()
        before = g.edges
        g.layout()
        assert g.edges == before

    def test_exports_list_only_real_edges_after_layout(self):
        """TGLF constraint lines were once read as edges."""
        import json

        from hola_graph import utils as pu

        pytest.importorskip("networkx")
        g = self._star()
        g.layout()
        ends = [(e.source.id, e.target.id) for e in g.edges]
        data = json.loads(pu.to_json(g._raw))
        assert [(e["source"], e["target"]) for e in data["edges"]] == ends
        assert sorted(pu.to_networkx(g._raw).edges()) == sorted(ends)

    def test_low_level_json_drops_routes_without_positions(self):
        from hola_graph import utils as pu

        g = self._star()
        g.layout()
        loaded = pu.from_json(pu.to_json(g._raw), apply_positions=False)
        assert all(e.get_route() == [] for e in loaded.get_edge_lookup().values())

    def test_from_json_accepts_long_string_and_path(self, tmp_path):
        """A JSON string longer than a file name once raised OSError."""
        from hola_graph import HolaGraph

        g = self._star()
        g.layout()
        path = tmp_path / "g.json"
        text = g.to_json(path)
        assert len(text) > 255
        routes = [e.route for e in g.edges]
        for source in (text, path, str(path)):
            assert [e.route for e in HolaGraph.from_json(source).edges] == routes

    def test_plot_draws_routes(self):
        matplotlib = pytest.importorskip("matplotlib")
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        from hola_graph import utils as pu

        g = self._star()
        g.layout()
        ax = pu.plot_graph(g._raw)
        drawn = [tuple(map(tuple, s)) for s in ax.collections[0].get_segments()]
        plt.close(ax.figure)
        assert drawn == [e.route for e in g.edges]


class TestSvgExport:
    """HolaGraph.to_svg(), drawn by hola_graph._svg."""

    @staticmethod
    def _parse(svg):
        from xml.etree import ElementTree

        return ElementTree.fromstring(svg)

    def _texts(self, svg):
        return [t.text for t in self._parse(svg).findall(".//{*}text")]

    def test_labels_are_drawn_and_escaped(self, tmp_path):
        from hola_graph import HolaGraph

        g = HolaGraph()
        names = ["Gateway", "a < b & c", "caf\u00e9"]
        nodes = [g.add_node(80, 30, label=n) for n in names]
        g.connect(nodes[0], nodes[1])
        g.connect(nodes[0], nodes[2])
        g.layout()

        path = tmp_path / "out" / "g.svg"
        svg = g.to_svg(path)
        assert path.read_text(encoding="utf-8") == svg
        assert sorted(self._texts(svg)) == sorted(names)
        assert self._texts(g.to_svg(labels=False)) == []

    def test_view_box_holds_nodes_and_routes(self):
        from hola_graph import HolaGraph

        g = HolaGraph()
        nodes = [g.add_node(30, 30) for _ in range(10)]
        for i in range(5):  # Petersen graph: some routes leave the nodes' extent
            g.connect(nodes[i], nodes[(i + 1) % 5])
            g.connect(nodes[i], nodes[i + 5])
            g.connect(nodes[i + 5], nodes[(i + 2) % 5 + 5])
        g.layout()

        root = self._parse(g.to_svg())
        x, y, w, h = map(float, root.get("viewBox").split())
        points = [p for e in g.edges for p in e.route]
        points += [p for n in nodes for p in (n.bounds[:2], n.bounds[2:])]
        assert all(x < px < x + w and y < py < y + h for px, py in points)
        assert len(root.findall(".//{*}path")) == 15

    def test_unrouted_and_empty_graphs(self):
        from hola_graph import HolaGraph

        g = HolaGraph()
        self._parse(g.to_svg())
        g.connect(g.add_node(10, 10, 0, 0), g.add_node(10, 10, 50, 40))
        (path,) = self._parse(g.to_svg()).findall(".//{*}path")
        assert path.get("d") == "M 0.00,0.00 L 50.00,40.00"

    @pytest.mark.parametrize(
        "route, expected",
        [
            (
                [(0, 0), (40, 0), (40, 40)],
                "M 0.00,0.00 L 30.00,0.00 Q 40.00,0.00 40.00,10.00 L 40.00,40.00",
            ),
            (  # A short middle segment halves the radius it leaves each corner.
                [(0, 0), (40, 0), (40, 8), (80, 8)],
                "M 0.00,0.00 L 36.00,0.00 Q 40.00,0.00 40.00,4.00 "
                "L 40.00,4.00 Q 40.00,8.00 44.00,8.00 L 80.00,8.00",
            ),
            (  # Collinear, repeated and oblique points stay as they are.
                [(0, 0), (5, 0), (5, 0), (9, 0), (20, 9)],
                "M 0.00,0.00 L 5.00,0.00 L 5.00,0.00 L 9.00,0.00 L 20.00,9.00",
            ),
        ],
    )
    def test_only_right_angles_are_rounded(self, route, expected):
        from hola_graph._svg import path_data

        assert path_data(route) == expected

    def test_corner_radius(self):
        from hola_graph import HolaGraph

        g = HolaGraph()
        hub = g.add_node(30, 30)
        for _ in range(3):
            g.connect(hub, g.add_node(30, 30))
        g.layout()

        assert " Q " in g.to_svg()
        square = self._parse(g.to_svg(corner_radius=0)).findall(".//{*}path")
        points = [" L ".join(f"{x:.2f},{y:.2f}" for x, y in e.route) for e in g.edges]
        assert [p.get("d") for p in square] == [f"M {p}" for p in points]
        with pytest.raises(ValueError, match="corner_radius"):
            g.to_svg(corner_radius=-1)


class TestSingleLinePerSide:
    """HolaOpts.singleLinePerSide (patch 0004)."""

    @pytest.mark.parametrize("aca", [True, False])
    @pytest.mark.parametrize("rim", [[], [(1, 2), (3, 4)]], ids=["tree", "cyclic"])
    def test_hub_edges_share_lines(self, rim, aca):
        """Six edges leave a hub by six lines, or by at most one per side."""
        from test_properties import leaves

        from hola_graph import HolaGraph
        from hola_graph._core import HolaOpts

        opts = HolaOpts()
        opts.useACAforLinks = aca
        assert opts.singleLinePerSide is False
        lines, positions = {}, {}
        for single in (False, True):
            opts.singleLinePerSide = single
            # A new graph each time: a layout starts from the current positions.
            g = HolaGraph()
            nodes = [g.add_node(60, 60)] + [g.add_node(30, 30) for _ in range(6)]
            for i, j in [*((0, i) for i in range(1, 7)), *rim]:
                g.connect(nodes[i], nodes[j])
            g.layout(opts)
            hub = [leaves(nodes[0], e.route) for e in g.edges if e.source is nodes[0]]
            lines[single] = {(side, round(at, 3)) for side, at in hub}
            positions[single] = [c for n in nodes for c in n.position]

        assert len(lines[False]) == 6
        assert len(lines[True]) == len({side for side, _ in lines[True]})
        assert positions[True] == pytest.approx(positions[False], abs=1e-3)


@pytest.mark.parametrize("rim", [[], [(3, 4), (4, 5)]], ids=["tree", "cyclic"])
def test_layout_presets_order_by_area(rim):
    """compact_layout_opts() once gave larger layouts than the default."""
    from hola_graph import HolaGraph
    from hola_graph import utils as pu
    from hola_graph._core import HolaOpts

    areas = []
    for opts in (pu.compact_layout_opts(), HolaOpts(), pu.spacious_layout_opts()):
        g = HolaGraph()
        nodes = [g.add_node(40, 24) for _ in range(15)]
        for i, j in [*(((i - 1) // 2, i) for i in range(1, 15)), *rim]:
            g.connect(nodes[i], nodes[j])
        g.layout(opts)
        left, top, right, bottom = zip(*(n.bounds for n in nodes), strict=True)
        areas.append((max(right) - min(left)) * (max(bottom) - min(top)))
    assert areas[0] < 0.95 * areas[1] < areas[2]
