# Windows Support Status

**Current Status:** MSVC x64 and MinGW UCRT64 source builds are supported.

Windows wheel CI is still disabled; the local source build paths below are
the tested workflows.

## Requirements

### MSVC x64

- Visual Studio Build Tools 2022 or 2026 with the C++ workload (MSVC).
- Python 3.10+ built with MSVC (for example, a conda environment).
- Git.
- CMake and Ninja, included with the Visual Studio Build Tools.

Open **x64 Native Tools Command Prompt for VS 2026** (or run `vcvars64.bat`)
and activate the Python environment before building.

### MinGW UCRT64

- MSYS2 with the UCRT64 toolchain:
  - `mingw-w64-ucrt-x86_64-gcc`
  - `mingw-w64-ucrt-x86_64-cmake`
  - `mingw-w64-ucrt-x86_64-ninja`
- A standard Windows Python 3.10+ environment (for example, conda).
- Git.

Put `C:\msys64\ucrt64\bin` first on `PATH` before running CMake or pip so
CMake selects the UCRT64 `g++.exe` compiler rather than MSVC. From `cmd.exe`:

```cmd
set "PATH=C:\msys64\ucrt64\bin;%PATH%"
```

## Prepare adaptagrams

Both toolchains use the same patched adaptagrams checkout. Clone a clean
checkout and apply the compatibility patch from hola-graph:

```cmd
git clone https://github.com/shakfu/adaptagrams.git ..\adaptagrams-patched
cd ..\adaptagrams-patched
git apply ..\hola-graph\scripts\patches\0001-libproject-cxx17-compat.patch
cd ..\hola-graph
```

Use the build directory and toolchain that match the compiler you are going
to use for hola-graph. The project consumes the installed prefix from
`thirdparty\adaptagrams`; reinstall that prefix when switching between MSVC
and UCRT64.

### Build adaptagrams with MSVC x64

From an x64 Native Tools Command Prompt:

```cmd
cmake -S ..\adaptagrams-patched -B build\adaptagrams-msvc -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build\adaptagrams-msvc
cmake --install build\adaptagrams-msvc --prefix "%CD%\thirdparty\adaptagrams"
```

This installs MSVC static libraries named `avoid.lib`, `cola.lib`,
`dialect.lib`, `project.lib`, `topology.lib` and `vpsc.lib`. CMake selects the
`.lib` names when `MSVC` is the compiler.

Then build and test hola-graph:

```cmd
python -m pip install pybind11 scikit-build-core pytest networkx matplotlib
python -m pip install -e . --no-build-isolation
python -m pytest tests -q
```

### Build adaptagrams with MinGW UCRT64

Make sure `C:\msys64\ucrt64\bin` is first on `PATH` and run:

```cmd
cmake -S ..\adaptagrams-patched -B build\adaptagrams-ucrt64 -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build\adaptagrams-ucrt64
cmake --install build\adaptagrams-ucrt64 --prefix "%CD%\thirdparty\adaptagrams"
```

This installs static libraries named `libavoid.a`, `libcola.a`,
`libdialect.a`, `libproject.a`, `libtopology.a` and `libvpsc.a`. CMake links
the `.a` names for non-MSVC compilers.

Then build and test hola-graph with the UCRT64 compiler:

```cmd
python -m pip install pybind11 scikit-build-core pytest networkx matplotlib
python -m pip install -e . --no-build-isolation
python -m pytest tests -q
```

#### UCRT64 runtime DLLs

A MinGW/UCRT64-built `_core*.pyd` depends on these runtime DLLs from MSYS2:

- `libgcc_s_seh-1.dll`
- `libstdc++-6.dll`
- `libwinpthread-1.dll`

Python 3.8+ does not search `PATH` for extension module dependencies. Either
add the directory before importing hola-graph:

```python
import os
os.add_dll_directory(r"C:\msys64\ucrt64\bin")
```

or copy the three DLLs next to the installed `_core*.pyd`. `*.dll` is ignored
by git. The extension location can be checked with:

```python
import hola_graph._core
print(hola_graph._core.__file__)
```

## What the compatibility patch fixes

- `libproject/project.cpp`: replaces `std::mem_fun`, `std::bind2nd` and
  `std::unary_function` usage removed in C++17. `libproject` is not used by
  hola-graph at runtime, but keeping it buildable avoids breaking the fork's
  default CMake build.
- `libdialect/constraints.cpp`: qualifies the enum swaps as `std::swap` so
  MSVC's stricter ADL handling does not select `dialect::swap(Graph&, Graph&)`.
- `libdialect/trees.cpp`: replaces ternary expressions between two different
  lambda types with explicit `std::function` assignment.
- `libdialect/io.cpp`: moves TGLF stream reads and state updates out of
  `COLA_ASSERT`, which is compiled out under `NDEBUG` in Release builds, and
  tolerates CRLF line endings. Without this, Release builds mis-parse TGLF
  files (for example `tests/test_graph.tglf` with the wrong node/edge counts).
- `libdialect/CMakeLists.txt`: removes `libdialect` from the build include
  directories (using the shared `cola` include root for the header file set
  and `include` as its install destination). This prevents
  `libdialect/io.h` from shadowing the UCRT system `<io.h>` included by
  `<sys/stat.h>` under MinGW/GCC 16, while keeping the installed header layout
  at `include/libdialect/*.h`.

## Scope and limitations

- Local source builds are supported for MSVC x64 and MinGW UCRT64.
- Windows wheels and Windows CI remain disabled for now.
- Verified with:
  - Visual Studio Build Tools 2026 (MSVC 14.52) + Python 3.11: `103 passed`;
  - MSYS2 UCRT64 (GCC 16.2) + Python 3.11: `103 passed`.
