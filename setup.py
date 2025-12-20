# Available at setup time due to pyproject.toml
import os
import platform
import re
import subprocess

from pybind11.setup_helpers import Pybind11Extension
from setuptools import setup


# Read version from pyproject.toml (single source of truth)
def get_version():
    with open("pyproject.toml") as f:
        content = f.read()
    match = re.search(r'^version\s*=\s*"([^"]+)"', content, re.MULTILINE)
    if match:
        return match.group(1)
    raise RuntimeError("Version not found in pyproject.toml")


__version__ = get_version()

PLATFORM = platform.system()

CWD = os.getcwd()

if not os.path.exists("thirdparty/adaptagrams"):
    subprocess.run(["bash", "scripts/setup.sh"], check=True)

ADAPTAGRAMS_INCLUDE = os.path.join(CWD, "thirdparty/adaptagrams/include")
ADAPTAGRAMS_LIBS_DIR = os.path.join(CWD, "thirdparty/adaptagrams/lib")

DEFINE_MACROS = []
EXTRA_COMPILE_ARGS = ["-std=c++14"]
EXTRA_LINK_ARGS = []

EXTRA_OBJECTS = [
    f"{ADAPTAGRAMS_LIBS_DIR}/libavoid.a",
    f"{ADAPTAGRAMS_LIBS_DIR}/libcola.a",
    f"{ADAPTAGRAMS_LIBS_DIR}/libdialect.a",
    f"{ADAPTAGRAMS_LIBS_DIR}/libproject.a",
    f"{ADAPTAGRAMS_LIBS_DIR}/libtopology.a",
    f"{ADAPTAGRAMS_LIBS_DIR}/libvpsc.a",
]
INCLUDE_DIRS = [
    "src/pyhola",
    ADAPTAGRAMS_INCLUDE,
]
LIBRARY_DIRS = [
    ADAPTAGRAMS_LIBS_DIR,
]
LIBRARIES = []


def get_macos_deployment_target():
    """Get the macOS deployment target version.

    Uses MACOSX_DEPLOYMENT_TARGET env var if set, otherwise detects current OS version.
    Falls back to 10.14 (Mojave) as minimum for C++14 support.
    """
    # Check environment variable first
    env_target = os.environ.get("MACOSX_DEPLOYMENT_TARGET")
    if env_target:
        return env_target

    # Try to get current macOS version
    try:
        result = subprocess.run(
            ["sw_vers", "-productVersion"], capture_output=True, text=True, check=True
        )
        version = result.stdout.strip()
        # Use current version or 10.14 minimum (for C++14 support)
        major = int(version.split(".")[0])
        if major >= 11:
            return version.split(".")[0] + ".0"  # e.g., "14.0"
        return version
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
        return "10.14"  # Fallback to Mojave (minimum for C++14)


if PLATFORM == "Darwin":
    macos_target = get_macos_deployment_target()
    EXTRA_LINK_ARGS.append(f"-mmacosx-version-min={macos_target}")
    EXTRA_COMPILE_ARGS.append(f"-mmacosx-version-min={macos_target}")


ext_modules = [
    Pybind11Extension(
        name="pyhola",
        sources=["src/pyhola.cpp"],
        define_macros=[("VERSION_INFO", __version__)],
        include_dirs=INCLUDE_DIRS,
        libraries=LIBRARIES,
        library_dirs=LIBRARY_DIRS,
        extra_objects=EXTRA_OBJECTS,
        extra_compile_args=EXTRA_COMPILE_ARGS,
        extra_link_args=EXTRA_LINK_ARGS,
        cxx_std=14,
        language="c++",
    ),
]

setup(
    name="pyhola",
    version=__version__,
    author="Shakeeb Alireza",
    author_email="sa@example.org",
    url="https://github.com/shakfu/pyhola",
    description="A pybind11 wrapper to adaptagrams HOLA: Human-like Orthogonal Layout Algorithm.",
    long_description="",
    ext_modules=ext_modules,
    zip_safe=False,
    python_requires=">=3.7",
)
