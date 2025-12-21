# pyhola

A Python wrapper for the HOLA (Human-like Orthogonal Layout Algorithm) from the [adaptagrams](https://github.com/mjwybrow/adaptagrams) C++ library. HOLA produces graph layouts that approximate what a human would create - clean, orthogonal, and aesthetically pleasing.

Based on the research paper: [HOLA: Human-like Orthogonal Network Layout](https://skieffer.info/publications/kieffer2016hola.pdf) (Kieffer, Dwyer, Marriott, Wybrow - IEEE TVCG 2016).

## Features

- **HOLA Layout Algorithm**: Produces human-like orthogonal graph layouts
- **Pythonic API**: Graph, Node, and Edge classes with intuitive methods
- **GraphBuilder**: Fluent API for constructing graphs
- **File I/O**: Load/save graphs in TGLF format, export to SVG and JSON
- **NetworkX Integration**: Convert between pyhola and NetworkX graphs
- **Matplotlib Visualization**: Plot graphs directly with customizable styling
- **Layout Options**: Configurable via HolaOpts and ColaOptions classes
- **Geometric Types**: Point, Box, Polygon, Rectangle from libavoid

## Installation

### Requirements

- Python 3.9+
- C++14 compatible compiler
- CMake 3.18+

### Building

```bash
# Clone the repository
git clone https://github.com/shakfu/pyhola.git
cd pyhola

# Build (downloads and compiles adaptagrams automatically)
make build

# Run tests to verify installation
make test
```

Or build directly with uv/pip:

```bash
uv build   # Creates wheel and sdist in dist/
pip install .
```

## Quick Start

### Basic Usage

```python
from pyhola import Graph, Node, do_hola

# Create a graph
g = Graph()

# Add nodes (width, height)
n1 = Node.allocate(30, 20)
n2 = Node.allocate(30, 20)
n3 = Node.allocate(30, 20)

g.add_node(n1)
g.add_node(n2)
g.add_node(n3)

# Add edges
g.add_edge(n1, n2)
g.add_edge(n2, n3)

# Apply HOLA layout
do_hola(g)

# Export to SVG
with open("graph.svg", "w") as f:
    f.write(g.to_svg())
```

### Using GraphBuilder

```python
from pyhola import GraphBuilder, apply_hola

g = (GraphBuilder()
    .add_node(30, 20, name='A')
    .add_node(30, 20, name='B')
    .add_node(30, 20, name='C')
    .add_edge('A', 'B')
    .add_edge('B', 'C')
    .layout()
    .build())
```

### Loading from File

```python
from pyhola import graph_from_tglf_file, do_hola
from pyhola import save_svg

g = graph_from_tglf_file("input.tglf")
do_hola(g)
save_svg(g, "output.svg")
```

### With Layout Options

```python
from pyhola import Graph, Node, HolaOpts, do_hola

g = Graph()
# ... add nodes and edges ...

opts = HolaOpts()
opts.nodePaddingScalar = 1.5  # More spacing between nodes
opts.preferConvexTrees = True

do_hola(g, opts)
```

### NetworkX Integration

```python
import networkx as nx
from pyhola import from_networkx, to_networkx, layout_networkx
from pyhola import do_hola

# Create from NetworkX graph
nx_graph = nx.karate_club_graph()
g = from_networkx(nx_graph, node_width=25, node_height=25)
do_hola(g)

# Or get positions for NetworkX visualization
pos = layout_networkx(nx_graph)
nx.draw(nx_graph, pos=pos)
```

### Matplotlib Visualization

```python
from pyhola import load_graph, plot_graph, save_plot
from pyhola import do_hola
import matplotlib.pyplot as plt

g = load_graph("graph.tglf")
do_hola(g)

# Display
plot_graph(g, title="My Graph", node_color="lightgreen")
plt.show()

# Or save to file
save_plot(g, "graph.png", dpi=150)
```

### JSON Serialization

```python
from pyhola import to_json, from_json, save_json, load_json

# Export to JSON
json_str = to_json(g)
save_json(g, "graph.json")

# Import from JSON
g = from_json(json_str)
g = load_json("graph.json")
```

## API Reference

### Core Classes

| Class | Description |
|-------|-------------|
| `Graph` | Container for nodes and edges |
| `Node` | Graph vertex with position and dimensions |
| `Edge` | Connection between two nodes |
| `HolaOpts` | Configuration for HOLA algorithm |
| `ColaOptions` | Configuration for constraint-based layout |
| `Tree` | Hierarchical tree structure |
| `ACALayout` | Adaptive Constrained Alignment layout |

### Key Functions

| Function | Description |
|----------|-------------|
| `do_hola(graph, opts=None)` | Apply HOLA layout algorithm |
| `graph_from_tglf_file(path)` | Load graph from TGLF file |

### Graph Methods

```python
g.add_node(node)           # Add a node
g.add_node(w, h)           # Create and add node with dimensions
g.add_nodes(nodes)         # Add multiple nodes at once
g.add_edge(src, dst)       # Add edge between nodes
g.get_nodes()              # Get list of all nodes
g.get_num_nodes()          # Count nodes
g.get_num_edges()          # Count edges
g.clear()                  # Remove all nodes and edges
g.to_svg()                 # Export as SVG string
g.to_tglf()                # Export as TGLF string
g.translate(dx, dy)        # Move entire graph
g.rotate_90cw()            # Rotate 90 degrees clockwise
g.push_node_positions()    # Save current positions
g.pop_node_positions()     # Restore saved positions

# Iteration
for node in g:             # Iterate over all nodes
    print(node)
```

### Node Methods

```python
Node.allocate(w, h)        # Create node with dimensions
Node.allocate(x, y, w, h)  # Create node with position and dimensions
node.get_centre()          # Get center point
node.set_centre(x, y)      # Set center position
node.get_dimensions()      # Get (width, height)
node.set_dims(w, h)        # Set dimensions
node.translate(dx, dy)     # Move node
node.get_degree()          # Count connected edges
```

### Utility Functions (pyhola.utils)

```python
# File I/O
load_graph(path)                    # Load from TGLF
save_svg(graph, path)               # Save as SVG
save_tglf(graph, path)              # Save as TGLF
load_json(path) / save_json(g, p)   # JSON I/O

# Graph building
create_node(w, h, x=None, y=None)   # Create validated node
GraphBuilder()                       # Fluent graph construction

# Layout helpers
apply_hola(graph, opts=None)        # Apply layout, return graph
compact_layout_opts()               # Preset for dense layouts
spacious_layout_opts()              # Preset for spread-out layouts
layout_context(graph)               # Context manager for temporary layout

# Analysis
graph_stats(graph)                  # Get statistics dict
print_graph_info(graph)             # Print summary

# NetworkX
to_networkx(graph)                  # Convert to NetworkX
from_networkx(nx_graph)             # Convert from NetworkX
layout_networkx(nx_graph)           # Get HOLA positions for NetworkX

# Visualization
plot_graph(graph, ax=None, ...)     # Plot with matplotlib
save_plot(graph, path, ...)         # Save visualization
plot_comparison(g1, g2, ...)        # Side-by-side comparison
```

## Optional Dependencies

Install with pip for additional features:

```bash
pip install networkx    # For NetworkX integration
pip install matplotlib  # For visualization
```

Or install all optional dependencies:

```bash
pip install pyhola[all]
```

## SWIG Wrapper

The adaptagrams library also provides a comprehensive SWIG-based Python wrapper. If `swig` is available, build it with:

```bash
make swig-python
```

The extension will be in `build/adaptagrams/build`.

## Credits

HOLA algorithm authors:
> Steve Kieffer, Tim Dwyer, Kim Marriott, and Michael Wybrow.
> HOLA: Human-like Orthogonal Network Layout.
> IEEE Transactions on Visualization and Computer Graphics, Volume 22, Issue 1, pages 349-358. IEEE, 2016.

This project builds against a [fork of adaptagrams](https://github.com/shakfu/adaptagrams) with CMake support.

Thanks to [Wenzel Jakob](https://github.com/wjakob) for pybind11.

## License

MIT License. See [LICENSE](LICENSE) for details.
