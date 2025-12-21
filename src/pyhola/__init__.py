"""pyhola: Python bindings for HOLA (Human-like Orthogonal Layout Algorithm).

This package provides Python bindings for the HOLA algorithm from the
adaptagrams C++ library, along with utility functions for graph manipulation,
visualization, and interoperability with NetworkX.

Example:
    >>> from pyhola import Graph, Node, do_hola
    >>> g = Graph()
    >>> n1 = Node.allocate(30, 20)
    >>> n2 = Node.allocate(30, 20)
    >>> g.add_node(n1)
    >>> g.add_node(n2)
    >>> g.add_edge(n1, n2)
    >>> do_hola(g)
"""

from pyhola._core import (
    ACALayout,
    BoundingBox,
    ColaOptions,
    Edge,
    Graph,
    HolaOpts,
    Node,
    SepMatrix,
    Tree,
    avoid,
    do_hola,
    graph_from_tglf_file,
)
from pyhola.utils import (
    GraphBuilder,
    apply_hola,
    compact_layout_opts,
    create_graph,
    create_node,
    from_json,
    from_networkx,
    graph_stats,
    layout_context,
    layout_networkx,
    load_graph,
    load_json,
    plot_comparison,
    plot_graph,
    print_graph_info,
    save_json,
    save_plot,
    save_svg,
    save_tglf,
    spacious_layout_opts,
    to_json,
    to_networkx,
    validate_dimensions,
    validate_path,
)

__version__ = "0.1.2"

__all__ = [
    "ACALayout",
    "BoundingBox",
    "ColaOptions",
    "Edge",
    "Graph",
    "GraphBuilder",
    "HolaOpts",
    "Node",
    "SepMatrix",
    "Tree",
    "apply_hola",
    "avoid",
    "compact_layout_opts",
    "create_graph",
    "create_node",
    "do_hola",
    "from_json",
    "from_networkx",
    "graph_from_tglf_file",
    "graph_stats",
    "layout_context",
    "layout_networkx",
    "load_graph",
    "load_json",
    "plot_comparison",
    "plot_graph",
    "print_graph_info",
    "save_json",
    "save_plot",
    "save_svg",
    "save_tglf",
    "spacious_layout_opts",
    "to_json",
    "to_networkx",
    "validate_dimensions",
    "validate_path",
]
