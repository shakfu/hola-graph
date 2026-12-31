"""Generate example outputs for matplotlib and NetworkX visualization."""

import os

import pytest

PARENT_DIR = os.path.dirname(__file__)
BUILD_DIR = os.path.join(os.path.dirname(PARENT_DIR), "build")
OUTPUTS_DIR = os.path.join(BUILD_DIR, "test-outputs")


def ensure_outputs_dir():
    """Create outputs directory if it doesn't exist."""
    os.makedirs(OUTPUTS_DIR, exist_ok=True)


def _create_tree_graph():
    """Create a tree-like graph for testing."""
    from hola_graph._core import Graph, Node

    g = Graph()
    root = Node.allocate(0, 0, 40, 25)
    g.add_node(root)

    children = []
    for i in range(3):
        child = Node.allocate(i * 60, 80, 35, 20)
        g.add_node(child)
        g.add_edge(root, child)
        children.append(child)

    for i, parent in enumerate(children):
        for j in range(2):
            gc = Node.allocate(i * 60 + j * 30, 160, 30, 18)
            g.add_node(gc)
            g.add_edge(parent, gc)

    return g


def _create_simple_hola_graph(apply_layout: bool = True):
    """Create a simple 4-node graph for testing.

    Args:
        apply_layout: If True, apply HOLA layout to the graph.
    """
    from hola_graph import utils as pu

    builder = (
        pu.GraphBuilder()
        .add_node(30, 20, name="A")
        .add_node(30, 20, name="B")
        .add_node(30, 20, name="C")
        .add_node(30, 20, name="D")
        .add_edge("A", "B")
        .add_edge("B", "C")
        .add_edge("C", "D")
    )
    if apply_layout:
        builder = builder.layout()
    return builder.build()


class TestMatplotlibExamples:
    """Generate matplotlib visualization examples."""

    def test_basic_graph_plot(self):
        """Generate a basic graph visualization."""
        pytest.importorskip("matplotlib")
        import matplotlib

        matplotlib.use("Agg")

        from hola_graph import utils as pu
        from hola_graph._core import Graph, Node, do_hola

        ensure_outputs_dir()

        # Create a simple graph
        g = Graph()
        nodes = [Node.allocate(30, 20) for _ in range(5)]
        for n in nodes:
            g.add_node(n)

        # Create edges: 0-1, 1-2, 2-3, 3-4, 4-0 (cycle)
        for i in range(5):
            g.add_edge(nodes[i], nodes[(i + 1) % 5])

        # Apply layout
        do_hola(g)

        # Save visualization
        output_path = os.path.join(OUTPUTS_DIR, "basic_graph.png")
        pu.save_plot(g, output_path, title="Basic Graph (5-node cycle)", dpi=150)

        assert os.path.exists(output_path), "basic graph plot should be created"
        assert os.path.getsize(output_path) > 0, "plot file should have content"

    def test_tree_before_layout(self):
        """Test saving tree visualization before HOLA layout."""
        pytest.importorskip("matplotlib")
        import matplotlib

        matplotlib.use("Agg")

        from hola_graph import utils as pu

        ensure_outputs_dir()
        g = _create_tree_graph()

        before_path = os.path.join(OUTPUTS_DIR, "tree_before_layout.png")
        pu.save_plot(g, before_path, title="Tree Graph - Before HOLA", dpi=150)
        assert os.path.exists(before_path), "before layout image should be created"

    def test_tree_after_layout(self):
        """Test saving tree visualization after HOLA layout."""
        pytest.importorskip("matplotlib")
        import matplotlib

        matplotlib.use("Agg")

        from hola_graph import utils as pu
        from hola_graph._core import do_hola

        ensure_outputs_dir()
        g = _create_tree_graph()
        do_hola(g)

        after_path = os.path.join(OUTPUTS_DIR, "tree_after_layout.png")
        pu.save_plot(g, after_path, title="Tree Graph - After HOLA", dpi=150)
        assert os.path.exists(after_path), "after layout image should be created"

    def test_tree_layout_comparison(self):
        """Test generating before/after comparison plot."""
        pytest.importorskip("matplotlib")
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        from hola_graph import utils as pu
        from hola_graph._core import do_hola

        ensure_outputs_dir()
        g_before = _create_tree_graph()
        g_after = _create_tree_graph()
        do_hola(g_after)

        fig, (_ax1, _ax2) = pu.plot_comparison(
            g_before, g_after, titles=("Before HOLA", "After HOLA"), figsize=(14, 6)
        )
        comparison_path = os.path.join(OUTPUTS_DIR, "tree_comparison.png")
        fig.savefig(comparison_path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        assert os.path.exists(comparison_path), "comparison image should be created"

    def test_graph_builder_plot(self):
        """Generate visualization using GraphBuilder."""
        pytest.importorskip("matplotlib")
        import matplotlib

        matplotlib.use("Agg")

        from hola_graph import utils as pu

        ensure_outputs_dir()

        # Use GraphBuilder to create a graph
        g = (
            pu.GraphBuilder()
            .add_node(40, 25, name="A")
            .add_node(40, 25, name="B")
            .add_node(40, 25, name="C")
            .add_node(40, 25, name="D")
            .add_node(40, 25, name="E")
            .add_edge("A", "B")
            .add_edge("A", "C")
            .add_edge("B", "D")
            .add_edge("C", "D")
            .add_edge("D", "E")
            .layout()
            .build()
        )

        output_path = os.path.join(OUTPUTS_DIR, "graph_builder_example.png")
        pu.save_plot(
            g,
            output_path,
            title="Graph Built with GraphBuilder",
            node_color="lightgreen",
            dpi=150,
        )

        assert os.path.exists(output_path)


class TestNetworkXExamples:
    """Generate NetworkX integration examples."""

    def test_networkx_to_hola_graph(self):
        """Convert NetworkX graph to hola_graph and visualize."""
        pytest.importorskip("matplotlib")
        pytest.importorskip("networkx")
        import matplotlib

        matplotlib.use("Agg")
        import networkx as nx

        from hola_graph import utils as pu
        from hola_graph._core import do_hola

        ensure_outputs_dir()

        # Create a NetworkX graph (Petersen graph - a classic example)
        nx_graph = nx.petersen_graph()

        # Convert to hola_graph
        g = pu.from_networkx(nx_graph, node_width=25, node_height=25)

        # Apply HOLA layout
        do_hola(g)

        # Save hola_graph visualization
        output_path = os.path.join(OUTPUTS_DIR, "networkx_petersen_hola_graph.png")
        pu.save_plot(
            g,
            output_path,
            title="Petersen Graph (NetworkX -> hola_graph -> HOLA)",
            node_color="lightyellow",
            dpi=150,
        )

        assert os.path.exists(output_path)

    def test_networkx_hola_layout_positions(self):
        """Test HOLA layout positions for NetworkX graphs."""
        pytest.importorskip("matplotlib")
        pytest.importorskip("networkx")
        import matplotlib

        matplotlib.use("Agg")
        import networkx as nx

        from hola_graph import utils as pu

        # Use smaller graph for faster test
        nx_graph = nx.cycle_graph(8)
        pos = pu.layout_networkx(nx_graph, node_width=20, node_height=20)

        assert len(pos) == 8, "should have position for each node"
        for node_id, coords in pos.items():
            assert len(coords) == 2, f"position for node {node_id} should be (x, y)"

    def test_networkx_layout_comparison_plot(self):
        """Generate comparison of spring vs HOLA layout."""
        pytest.importorskip("matplotlib")
        pytest.importorskip("networkx")
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import networkx as nx

        from hola_graph import utils as pu

        ensure_outputs_dir()

        # Use smaller graph for faster test
        nx_graph = nx.cycle_graph(10)
        hola_pos = pu.layout_networkx(nx_graph, node_width=20, node_height=20)
        spring_pos = nx.spring_layout(nx_graph, seed=42)

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
        ax1.set_title("Spring Layout")
        nx.draw(nx_graph, pos=spring_pos, ax=ax1, node_color="lightblue")
        ax2.set_title("HOLA Layout")
        nx.draw(nx_graph, pos=hola_pos, ax=ax2, node_color="lightgreen")

        output_path = os.path.join(OUTPUTS_DIR, "networkx_layout_comparison.png")
        fig.savefig(output_path, dpi=100, bbox_inches="tight")
        plt.close(fig)
        assert os.path.exists(output_path), "comparison plot should be created"

    def test_hola_graph_to_networkx_conversion(self):
        """Test converting hola_graph to NetworkX preserves structure."""
        pytest.importorskip("networkx")
        import networkx as nx

        from hola_graph import utils as pu

        # Use graph without layout to preserve original edge count
        g = _create_simple_hola_graph(apply_layout=False)
        nx_graph = pu.to_networkx(g, include_positions=True)

        assert nx_graph.number_of_nodes() == 4, "should have 4 nodes"
        assert nx_graph.number_of_edges() == 3, "should have 3 edges"
        pos = nx.get_node_attributes(nx_graph, "pos")
        assert len(pos) == 4, "all nodes should have positions"

    def test_hola_graph_networkx_comparison_plot(self):
        """Generate side-by-side hola_graph and NetworkX visualizations."""
        pytest.importorskip("matplotlib")
        pytest.importorskip("networkx")
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import networkx as nx

        from hola_graph import utils as pu

        ensure_outputs_dir()
        g = _create_simple_hola_graph()
        nx_graph = pu.to_networkx(g, include_positions=True)
        pos = nx.get_node_attributes(nx_graph, "pos")

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
        pu.plot_graph(g, ax=ax1, node_color="lightcoral")
        ax1.set_title("hola_graph")
        nx.draw(nx_graph, pos=pos, ax=ax2, node_color="lightcoral", with_labels=True)
        ax2.set_title("NetworkX")

        output_path = os.path.join(OUTPUTS_DIR, "hola_graph_to_networkx.png")
        fig.savefig(output_path, dpi=100, bbox_inches="tight")
        plt.close(fig)
        assert os.path.exists(output_path), "comparison plot should be created"

    @pytest.mark.parametrize(
        "graph_type,graph_func",
        [
            ("complete_k5", lambda nx: nx.complete_graph(5)),
            ("cycle_c8", lambda nx: nx.cycle_graph(8)),
            ("star_s6", lambda nx: nx.star_graph(6)),
            ("binary_tree", lambda nx: nx.balanced_tree(2, 3)),
        ],
    )
    def test_networkx_graph_type_layout(self, graph_type, graph_func):
        """Test HOLA layout for different NetworkX graph types."""
        pytest.importorskip("networkx")
        import networkx as nx

        from hola_graph import utils as pu

        nx_graph = graph_func(nx)
        pos = pu.layout_networkx(nx_graph, node_width=25, node_height=25)

        assert len(pos) == nx_graph.number_of_nodes(), (
            f"{graph_type}: positions for all nodes"
        )
        for node_id, coords in pos.items():
            assert len(coords) == 2, f"{graph_type}: node {node_id} should have (x, y)"

    def test_networkx_graph_types_combined_plot(self):
        """Generate combined visualization of different graph types."""
        pytest.importorskip("matplotlib")
        pytest.importorskip("networkx")
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import networkx as nx

        from hola_graph import utils as pu

        ensure_outputs_dir()
        graphs = [
            ("Complete", nx.complete_graph(5)),
            ("Cycle", nx.cycle_graph(8)),
        ]

        fig, axes = plt.subplots(1, 2, figsize=(10, 5))
        for ax, (name, nx_graph) in zip(axes, graphs, strict=True):
            pos = pu.layout_networkx(nx_graph, node_width=25, node_height=25)
            ax.set_title(f"{name} - HOLA")
            nx.draw(nx_graph, pos=pos, ax=ax, node_color="lightskyblue")

        output_path = os.path.join(OUTPUTS_DIR, "networkx_graph_types.png")
        fig.savefig(output_path, dpi=100, bbox_inches="tight")
        plt.close(fig)
        assert os.path.exists(output_path), "graph types plot should be created"


def test_readme_demos(tmp_path):
    """scripts/demos.py writes one well-formed SVG for each README image."""
    import re
    import subprocess
    import sys
    from pathlib import Path
    from xml.etree import ElementTree

    root = Path(PARENT_DIR).parent
    subprocess.run([sys.executable, root / "scripts/demos.py", tmp_path], check=True)
    written = {p.name for p in tmp_path.glob("*.svg")}
    readme = (root / "README.md").read_text(encoding="utf-8")
    assert written == set(re.findall(r"docs/images/([\w.]+)", readme))
    for path in tmp_path.glob("*.svg"):
        assert ElementTree.parse(path).findall(".//{*}path"), path
