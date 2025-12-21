ADAPTAGRAMS := thirdparty/adaptagrams/lib/libdialect.a

.PHONY: all build rebuild cmake test clean swig-python lint \
		format help typecheck check

all: build

help:
	@echo "pyhola build targets:"
	@echo "  build       Build via uv/setup.py (default)"
	@echo "  cmake       Build via CMake"
	@echo "  rebuild     Clean and rebuild"
	@echo "  test        Run pytest"
	@echo "  lint        Run ruff linter"
	@echo "  format      Format code with ruff"
	@echo "  check       run lint, typecheck, and test"
	@echo "  clean       Remove build artifacts"
	@echo "  swig-python Build SWIG wrapper (if available)"
	@echo "  typecheck   Run mypy type checks"

$(ADAPTAGRAMS):
	@bash scripts/setup.sh
	@mkdir -p build && cd build && cmake .. && cmake --build . --config Release

cmake:
	@mkdir -p build && cd build && cmake .. && cmake --build . --config Release

build: $(ADAPTAGRAMS)
	@uv sync --reinstall-package pyhola

rebuild: clean build

swig-python: $(ADAPTAGRAMS)
	@cd build/adaptagrams && make python

typecheck:
	@uv run mypy src/

test:
	@uv run pytest

lint:
	@uv run ruff check --fix .

format:
	@uv run ruff format .

check: lint format typecheck test

clean:
	@rm -rf .pytest_cache
	@rm -rf __pycache__ tests/__pycache__ src/__pycache__
	@rm -rf outputs build thirdparty .venv
	@rm -rf src/*.so src/*.egg-info
