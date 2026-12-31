# Third-party code in the binary wheels

hola-graph's own code is under the MIT License (`LICENSE`). The compiled module
`hola_graph/_core` also contains:

| Component | Licence | Text |
|-|-|-|
| adaptagrams: libdialect, libtopology, libcola, libavoid, libproject, libvpsc (statically linked) | LGPL-2.1-or-later | `adaptagrams-LICENSE`, `adaptagrams-COPYING` |
| pybind11 (headers) | BSD-3-Clause | `pybind11-LICENSE` |

## Source and changes

- adaptagrams source: <https://github.com/shakfu/adaptagrams>, a fork of
  <https://github.com/mjwybrow/adaptagrams>, at the commit in
  `scripts/adaptagrams.commit` in the hola-graph source distribution.
- Changes applied at build time: `scripts/patches/*.patch` in the hola-graph
  source distribution. The patches are under the adaptagrams licence.

## Relinking with a modified adaptagrams

1. Get the hola-graph source: <https://github.com/shakfu/hola-graph>, or the
   source distribution on PyPI.
2. Clone adaptagrams into `build/adaptagrams` and commit your changes there. The
   build discards uncommitted changes, then applies `scripts/patches`. It warns
   that the commit differs from the pinned one, and continues.
3. Delete `thirdparty/adaptagrams` if it exists.
4. Run `pip install .`.

You may modify hola-graph for your own use, and reverse engineer it to debug
those modifications.
