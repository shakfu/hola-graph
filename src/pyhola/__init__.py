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
    # Version info
    __version__,
    version_info,
    # Main classes
    Graph,
    Node,
    Edge,
    BoundingBox,
    # Layout options
    HolaOpts,
    ColaOptions,
    # Layout algorithms
    Tree,
    ACALayout,
    # Constraints
    SepMatrix,
    # Main functions
    do_hola,
    graph_from_tglf_file,
    # Geometric types (libavoid)
    avoid,
)

# Re-export utility functions for convenience
from pyhola.utils import (
    # File I/O
    load_graph,
    save_svg,
    save_tglf,
    load_json,
    save_json,
    to_json,
    from_json,
    # Graph building
    create_node,
    create_graph,
    GraphBuilder,
    # Layout helpers
    apply_hola,
    layout_context,
    compact_layout_opts,
    spacious_layout_opts,
    # Analysis
    graph_stats,
    print_graph_info,
    # Validation
    validate_dimensions,
    validate_path,
    # NetworkX integration
    to_networkx,
    from_networkx,
    layout_networkx,
    # Matplotlib visualization
    plot_graph,
    save_plot,
    plot_comparison,
)

__all__ = [
    # Version
    "__version__",
    "version_info",
    # Core classes
    "Graph",
    "Node",
    "Edge",
    "BoundingBox",
    # Layout options
    "HolaOpts",
    "ColaOptions",
    # Layout algorithms
    "Tree",
    "ACALayout",
    # Constraints
    "SepMatrix",
    # Main functions
    "do_hola",
    "graph_from_tglf_file",
    # Geometric types
    "avoid",
    # Utilities - File I/O
    "load_graph",
    "save_svg",
    "save_tglf",
    "load_json",
    "save_json",
    "to_json",
    "from_json",
    # Utilities - Graph building
    "create_node",
    "create_graph",
    "GraphBuilder",
    # Utilities - Layout helpers
    "apply_hola",
    "layout_context",
    "compact_layout_opts",
    "spacious_layout_opts",
    # Utilities - Analysis
    "graph_stats",
    "print_graph_info",
    # Utilities - Validation
    "validate_dimensions",
    "validate_path",
    # Utilities - NetworkX integration
    "to_networkx",
    "from_networkx",
    "layout_networkx",
    # Utilities - Matplotlib visualization
    "plot_graph",
    "save_plot",
    "plot_comparison",
]
