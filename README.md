# hola-graph

A Python wrapper for the HOLA (Human-like Orthogonal Layout Algorithm) from the [adaptagrams](https://github.com/mjwybrow/adaptagrams) C++ library. HOLA produces graph layouts that approximate what a human would create - clean, orthogonal, and aesthetically pleasing.

Based on the research paper: [HOLA: Human-like Orthogonal Network Layout](https://skieffer.info/publications/kieffer2016hola.pdf) (Kieffer, Dwyer, Marriott, Wybrow - IEEE TVCG 2016).

## Features

- **HOLA Layout Algorithm**: Produces human-like orthogonal graph layouts

- **Incremental Editing**: `LayoutSession` keeps existing positions stable across edits

- **High-Level API**: `HolaGraph`, `HolaNode`, `HolaEdge` classes with Pythonic interface

- **Low-Level Bindings**: Direct access to C++ classes via `hola_graph._core`

- **File I/O**: Load/save graphs in TGLF format, export to SVG and JSON

- **NetworkX Integration**: Convert between hola-graph and NetworkX graphs

- **Matplotlib Visualization**: Plot graphs directly with customizable styling

- **Layout Options**: Configurable via HolaOpts and ColaOptions classes, including one shared line per node side

- **Geometric Types**: Point, Box, Polygon, Rectangle from libavoid

## Gallery

Nodes at random positions, then the same graph after `layout()`:

| Before | After |
|-|-|
| ![Service map, random positions](https://raw.githubusercontent.com/shakfu/hola-graph/main/docs/images/services_before.svg) | ![Service map after layout](https://raw.githubusercontent.com/shakfu/hola-graph/main/docs/images/services.svg) |
| ![40-node network, random positions](https://raw.githubusercontent.com/shakfu/hola-graph/main/docs/images/network_before.svg) | ![40-node network after layout](https://raw.githubusercontent.com/shakfu/hola-graph/main/docs/images/network.svg) |

More layouts:

| 4 x 4 grid | Binary tree | Disconnected graph |
|-|-|-|
| ![Grid](https://raw.githubusercontent.com/shakfu/hola-graph/main/docs/images/grid.svg) | ![Binary tree](https://raw.githubusercontent.com/shakfu/hola-graph/main/docs/images/tree.svg) | ![Disconnected graph](https://raw.githubusercontent.com/shakfu/hola-graph/main/docs/images/disconnected.svg) |

`make demos` regenerates these with `scripts/demos.py`.

## Installation

Note that currently wheels are only available for linux and macos for python versions 3.10-3.15:

```sh
pip install hola-graph
```

or

```sh
uv add hola-graph
```

### Building

Requirements:

- Python 3.10+

- C++14 compatible compiler

- CMake 3.18+

On Windows, MSVC x64 source builds are tested in CI. MinGW UCRT64 is known to build locally. See [docs/windows_support.md](docs/windows_support.md). There are no Windows wheels yet.

```bash
# Clone the repository
git clone https://github.com/shakfu/hola-graph.git
cd hola-graph

# Build (downloads and compiles adaptagrams automatically)
make
# or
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

### Basic Usage (High-Level API)

```python
from hola_graph import HolaGraph

# Create a graph
g = HolaGraph()

# Add nodes (width, height) - returns the created node
a = g.add_node(30, 20, label="A")
b = g.add_node(30, 20, label="B")
c = g.add_node(30, 20, label="C")

# Connect nodes
g.connect(a, b)
g.connect(b, c)

# Apply HOLA layout
g.layout()

# Export to SVG
g.to_svg("graph.svg")

# Access node properties
print(f"Node A position: ({a.x}, {a.y})")
print(f"Node A size: {a.width} x {a.height}")
```

### Layout and Drawing Options

`HolaOpts` controls the layout. `to_svg()` arguments control only the drawing.

```python
from hola_graph._core import HolaOpts

opts = HolaOpts()
opts.singleLinePerSide = True
g.layout(opts)

g.to_svg("graph.svg", labels=False, corner_radius=0)
```

- `singleLinePerSide`: edges that leave a node by the same side share one line, then branch. By default they run in parallel. Shared lines suit trees and hubs; in dense graphs they may not show which pairs of nodes are linked. `g.route()` needs the options passed to it: `g.route(opts=opts)`.

- `nodePaddingScalar`: space around nodes, as a multiple of the ideal edge length. 0.25 by default. Below 0.125, nodes of mixed sizes can overlap.

- `labels`: draw node labels. On by default. Labels are not wrapped or clipped, so size nodes to fit them.

- `corner_radius`: radius of edge corners, 10 by default. 0 draws square corners.

### Loading from File

```python
from hola_graph import HolaGraph

# Load, layout, and export
g = HolaGraph.from_tglf("input.tglf")
g.layout()
g.to_svg("output.svg")

# Iterate over nodes and edges
for node in g.nodes:
    print(f"{node.label}: ({node.x}, {node.y})")

for edge in g.edges:
    print(f"Edge {edge.id}: {edge.source} -> {edge.target} via {edge.route}")
```

### Low-Level API (Direct C++ Bindings)

For advanced use cases, access the C++ bindings directly:

```python
from hola_graph._core import Graph, Node, Edge, do_hola, HolaOpts

# Create a graph
g = Graph()

# Add nodes (width, height)
n1 = Node.allocate(30, 20)
n2 = Node.allocate(30, 20)
g.add_node(n1)
g.add_node(n2)
g.add_edge(n1, n2)

# Apply layout with options
opts = HolaOpts()
opts.nodePaddingScalar = 1.5
do_hola(g, opts)

# Export
with open("graph.svg", "w") as f:
    f.write(g.to_svg())
```

`Graph.to_svg()` is the C++ writer. It draws node IDs, because `Graph` has no labels.

### Incremental Editing

`LayoutSession` is a stateful editor. The first `layout()` runs full HOLA by default; later calls keep existing positions, place new nodes near their neighbours, and route affected edges. Use `relayout()` to run full HOLA again.

```python
from hola_graph import LayoutSession

session = LayoutSession()
a = session.add_node(30, 20, label="A")
b = session.add_node(30, 20, label="B")
c = session.add_node(30, 20, label="C")
session.connect(a, b)
session.connect(b, c)
session.layout()                  # full HOLA

d = session.add_node(30, 20, label="D", near=b)
session.connect(b, d)
session.layout()                  # incremental: existing nodes keep positions
session.disconnect(a, b)
session.remove_node(c)
session.layout()                  # incremental routing on the edited graph

session.relayout()                # optional: full HOLA again
session.to_svg("edited.svg")
```

For a graph that already has a layout, pass `has_layout=True` so the first call is incremental; otherwise the explicit default `has_layout=False` runs HOLA:

```python
session = LayoutSession(existing_graph, has_layout=True)
```

`LayoutSession(..., orthogonal=False)` selects polyline routing for incremental updates. Incremental layout is not a partial HOLA pass: new-node placement is a local heuristic (it expands offsets when all candidates overlap, but does not optimize the global layout), and existing nodes are not re-optimized. Each incremental `layout()` routes affected edges when `auto_route` is enabled, including after direct `node.position` changes, and an edgeless first layout keeps `has_layout` false until HOLA runs on a graph with edges. Node and edge IDs remain stable across edits and layouts.

An incremental `layout()` routes new edges, edges of moved nodes and edges that now cross a node. Other edges keep their route, so a detour around a removed node stays until `relayout()`. Polyline routing re-routes every edge.

### NetworkX Integration

```python
import networkx as nx
from hola_graph import utils as pu

# Create from NetworkX graph
nx_graph = nx.karate_club_graph()
g = pu.from_networkx(nx_graph, node_width=25, node_height=25)
pu.apply_hola(g)

# Or get positions for NetworkX visualization
pos = pu.layout_networkx(nx_graph)
nx.draw(nx_graph, pos=pos)
```

### Matplotlib Visualization

```python
from hola_graph import utils as pu
import matplotlib.pyplot as plt

g = pu.load_graph("graph.tglf")
pu.apply_hola(g)

# Display
pu.plot_graph(g, title="My Graph", node_color="lightgreen")
plt.show()

# Or save to file
pu.save_plot(g, "graph.png", dpi=150)
```

### JSON Serialization

```python
from hola_graph import utils as pu

# Export to JSON
json_str = pu.to_json(g)
pu.save_json(g, "graph.json")

# Import from JSON
g = pu.from_json(json_str)
g = pu.load_json("graph.json")
```

## API Reference

### High-Level API (hola_graph)

| Class | Description |
|-------|-------------|
| `HolaGraph` | Main graph class with Pythonic interface |
| `HolaNode` | Node with position, size, and label properties |
| `HolaEdge` | Frozen dataclass representing an edge |
| `LayoutSession` | Stateful editor with position-preserving incremental layout |

#### HolaGraph Methods

```python
# Construction
g = HolaGraph()                     # Create empty graph
g = HolaGraph.from_tglf(path)       # Load from TGLF file
g = HolaGraph.from_json(data)       # Load from JSON string, dict or file

# Adding nodes and edges
node = g.add_node(w, h)             # Add node, returns HolaNode
node = g.add_node(w, h, label="A")  # Add node with label
g.connect(node1, node2)             # Connect two nodes
g.disconnect(node1, node2)          # Remove matching directed edge
g.disconnect(node1, node2, directed=False)  # Remove edge in either direction

# Layout and export
g.layout()                          # Apply HOLA layout
g.layout(opts)                      # Apply with HolaOpts
g.route()                           # Re-route edges without moving nodes
g.route(opts=opts)                  # Same, in the edge style of layout(opts)
g.route(keep_routes=True)           # Only edges whose route is missing or blocked
g.to_svg(path)                      # Export to SVG file
svg_str = g.to_svg()                # Get SVG as string
g.to_svg(path, labels=False)        # Omit node labels
g.to_svg(path, corner_radius=0)     # Square edge corners
tglf_str = g.to_tglf()              # Get TGLF as string
json_str = g.to_json()              # Get JSON as string, with routes

# Properties
g.nodes                             # List of HolaNode objects
g.edges                             # List of HolaEdge objects
len(g)                              # Number of nodes
```

#### LayoutSession Methods

```python
s = LayoutSession()                 # Or LayoutSession(graph)
s = LayoutSession(graph, has_layout=True)  # Preserve an existing layout

node = s.add_node(w, h, label="A", near=other)  # near= is a placement hint
s.connect(node1, node2)
s.disconnect(node1, node2)          # Returns True if an edge was removed
s.remove_node(node)                 # Removes incident edges too

s.layout()                          # Full on first call, incremental afterwards
s.layout(full=True)                 # Force a full HOLA layout
s.relayout()                        # Full HOLA on the current graph
s.positions                         # {label: (x, y)}
s.dirty / s.has_layout
s.to_svg(path)                      # Same options as HolaGraph.to_svg
s.to_tglf(path)
```

#### HolaNode Properties

```python
node.id                             # Unique node ID
node.label                          # Node label (auto-generated if not set)
node.x, node.y                      # Center position
node.position                       # (x, y) tuple
node.width, node.height             # Dimensions
node.size                           # (width, height) tuple
```

#### HolaEdge Attributes

```python
edge.id                             # C++ edge ID (unique per process)
edge.source                         # Source HolaNode
edge.target                         # Target HolaNode
edge.route                          # ((x, y), ...) points; empty until routed
```

### Low-Level API (hola_graph._core)

| Class | Description |
|-------|-------------|
| `Graph` | C++ graph container |
| `Node` | C++ graph vertex |
| `Edge` | C++ connection between nodes |
| `HolaOpts` | Configuration for HOLA algorithm |
| `ColaOptions` | Configuration for constraint-based layout |

| Function | Description |
|----------|-------------|
| `do_hola(graph, opts=None)` | Apply HOLA layout algorithm |
| `graph_from_tglf_file(path)` | Load graph from TGLF file |

### Utility Functions (hola_graph.utils)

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
compact_layout_opts()               # Preset with half the default node padding
spacious_layout_opts()              # Preset with 8x the default node padding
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

## Known Limitations

- Dense graphs can fail an assertion in libavoid, which aborts the Python process and cannot be caught. Run `layout()` in a child process for untrusted input.

- `layout()` raises `RuntimeError` on a few graphs, when libdialect finds no feasible placement for a tree.

- HOLA ignores edge direction, so it does not produce top-down flowcharts.

## Optional Dependencies

Install with pip for additional features:

```bash
pip install networkx    # For NetworkX integration
pip install matplotlib  # For visualization
```

Or install all optional dependencies:

```bash
pip install hola-graph[all]
```

## SWIG Wrapper

The adaptagrams library also provides a comprehensive SWIG-based Python wrapper. If `swig` is available, build it with:

```bash
make swig-python
```

The extension will be in `build/adaptagrams/build`.

## Credits

HOLA algorithm authors:
> Steve Kieffer, Tim Dwyer, Kim Marriott, and Michael Wybrow. HOLA: Human-like Orthogonal Network Layout. IEEE Transactions on Visualization and Computer Graphics, Volume 22, Issue 1, pages 349-358. IEEE, 2016.

This project builds against a [fork of adaptagrams](https://github.com/shakfu/adaptagrams) with CMake support.

Thanks to [Wenzel Jakob](https://github.com/wjakob) for pybind11.

Thanks to [geo-y](https://github.com/geo-y) for `LayoutSession` ([#7](https://github.com/shakfu/hola-graph/pull/7)), edge routing and `disconnect()` ([#4](https://github.com/shakfu/hola-graph/pull/4)), a repeat-layout test ([#6](https://github.com/shakfu/hola-graph/pull/6)) and CI fixes ([#8](https://github.com/shakfu/hola-graph/pull/8)).

## License

hola-graph's own code is under the MIT License. See [LICENSE](LICENSE).

Binary wheels statically link adaptagrams, which is LGPL-2.1-or-later. If you redistribute a wheel or bundle it in an application, the LGPL terms apply to that part. See [licenses/THIRD_PARTY.md](licenses/THIRD_PARTY.md) for licence texts, source and relinking steps.
