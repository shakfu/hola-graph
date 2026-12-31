# TODO

## High Priority

- [ ] Incremental layout support (LayoutSession class for interactive editing)

- [ ] `trees.cpp:306` seeds a maximum with `numeric_limits<double>::min()`. It cannot crash, but tree roots cannot be placed below about 0. Patching it may change layout output.

- [ ] Upstream layout failures, reproduced by `KNOWN_FAILURES` in `tests/test_properties.py`: libavoid abort on dense graphs and `No feasible expansions` on some sparse graphs.

- [ ] Some routes end outside their node: about 1 in 2000 random graphs, such as `test_properties.py graph 1252 1`. Not yet traced. None in 12000 graphs with `HolaOpts.singleLinePerSide`, so nudging of the final segments is the likely cause.

## Completed

- [x] Lay out disconnected graphs per component (`doHOLAByComponent` in `_core.cpp`)

- [x] Fix cyclic-graph abort in `faces.cpp` (patch 0002)

- [x] Fix node degree after layout (`restoreNodeEdges` in `_core.cpp`)

- [x] Add CI/CD pipeline (GitHub Actions for build/test on multiple platforms)

- [x] Add `__iter__` for Graph (yield nodes/edges for Pythonic iteration)

- [x] Create Python wrapper layer (`src/hola_graph/api.py` with enhanced API)

- [x] Layout algorithm options presets (compact, readable, etc.)

- [x] Fix mixed build outputs (`.so` files in `src/` should go to `build/`)

- [x] Fix typos in _core.cpp

- [x] Fix empty docstrings in _core.cpp (HolaOpts, OrderedAlignment, ACAFlag, ACASepFlag)

- [x] Fix avoid submodule description

- [x] Replace deprecated `<string.h>` with `<cstring>` in _core.cpp

- [x] Type stubs (.pyi file)

- [x] `__repr__` methods for Graph, Node, Edge

- [x] `__len__` and `__contains__` for Graph

- [x] `version_info` tuple

- [x] CHANGELOG.md

- [x] CONTRIBUTING.md

- [x] Dead code cleanup (removed tests/test_node/)

- [x] NetworkX interoperability

- [x] JSON import/export

- [x] Matplotlib integration

- [x] Build system improvements (Makefile, setup.sh, CMake, pyproject.toml)

- [x] Expanded test coverage (89 tests)

- [x] Lint clean (ruff)

- [x] Type check clean (mypy)

- [x] Input validation (file paths, dimensions > 0)
