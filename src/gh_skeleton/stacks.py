"""Stack detection plus the stack-specific pieces of the skeleton.

Detection is intentionally dumb: a few marker files, first match wins. A
scaffolding tool that guesses wrong is worse than one the user can override
with ``--stack``.
"""

from __future__ import annotations

from pathlib import Path

STACK_CHOICES = ("auto", "python", "node", "rust", "go", "cpp", "minimal")

PYTHON_MARKERS = ("pyproject.toml", "setup.py", "setup.cfg", "requirements.txt", "tox.ini")
NODE_MARKERS = ("package.json",)
RUST_MARKERS = ("Cargo.toml",)
GO_MARKERS = ("go.mod",)
CPP_MARKERS = ("CMakeLists.txt", "meson.build")

PYTHON_GITIGNORE = """
# Python
__pycache__/
*.py[cod]
*.egg-info/
.eggs/
build/
dist/
.pytest_cache/
.mypy_cache/
.ruff_cache/
.tox/
.nox/
.venv/
venv/
""".lstrip()

NODE_GITIGNORE = """
# Node
node_modules/
npm-debug.log*
yarn-error.log*
.pnpm-store/
coverage/
dist/
.next/
""".lstrip()

RUST_GITIGNORE = """
# Rust
/target/
**/*.rs.bk
Cargo.lock  # remove this line for binaries (keep it for libraries is also fine)
""".lstrip()

GO_GITIGNORE = """
# Go
/bin/
*.test
*.out
coverage.txt
""".lstrip()

CPP_GITIGNORE = """
# C / C++
build/
cmake-build-*/
*.o
*.obj
*.so
*.dylib
*.dll
*.exe
compile_commands.json
""".lstrip()

GENERIC_GITIGNORE = """
# Editors and OS noise
.idea/
.vscode/
*.swp
.DS_Store
Thumbs.db
""".lstrip()


def detect(root: Path) -> str:
    """Return the stack name for a directory, or ``"minimal"``."""
    names = {entry.name for entry in root.iterdir()} if root.is_dir() else set()
    if names & set(PYTHON_MARKERS):
        return "python"
    if names & set(NODE_MARKERS):
        return "node"
    if names & set(RUST_MARKERS):
        return "rust"
    if names & set(GO_MARKERS):
        return "go"
    if names & set(CPP_MARKERS):
        return "cpp"
    return "minimal"


def gitignore(stack: str) -> str:
    extra = {
        "python": PYTHON_GITIGNORE,
        "node": NODE_GITIGNORE,
        "rust": RUST_GITIGNORE,
        "go": GO_GITIGNORE,
        "cpp": CPP_GITIGNORE,
    }.get(stack, "")
    body = (extra + "\n" + GENERIC_GITIGNORE) if extra else GENERIC_GITIGNORE
    return body.strip() + "\n"


def dependabot_ecosystems(stack: str) -> list[str]:
    return {
        "python": ["pip", "github-actions"],
        "node": ["npm", "github-actions"],
        "rust": ["cargo", "github-actions"],
        "go": ["gomod", "github-actions"],
        "cpp": ["github-actions"],
        "minimal": ["github-actions"],
    }.get(stack, ["github-actions"])


_CI_PREFIX = """name: CI

on:
  push:
    branches: [main]
  pull_request:
  workflow_dispatch:

permissions:
  contents: read

jobs:
  check:
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, windows-latest]
    steps:
      - uses: actions/checkout@v4
"""

_CI_BODIES = {
    "python": """
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Install
        run: python -m pip install -e ".[dev]" || python -m pip install -e .
      - name: Test
        run: python -m pytest -q
""",
    "node": """
      - uses: actions/setup-node@v4
        with:
          node-version: 22
          cache: npm
      - run: npm ci
      - run: npm test
""",
    "rust": """
      - uses: dtolnay/rust-toolchain@stable
        with:
          components: rustfmt, clippy
      - run: cargo fmt --all -- --check
      - run: cargo clippy --all-targets -- -D warnings
      - run: cargo test --all-features
""",
    "go": """
      - uses: actions/setup-go@v5
        with:
          go-version: stable
      - run: go build ./...
      - run: go test ./...
""",
    "cpp": """
      - name: Configure
        run: cmake -B build -DCMAKE_BUILD_TYPE=Debug
      - name: Build
        run: cmake --build build --config Debug
      - name: Test
        run: ctest --test-dir build --output-on-failure
""",
}


def ci_workflow(stack: str) -> str | None:
    """A CI workflow for the stack, or ``None`` when we would only guess.

    Every body has a trailing comment reminding the reader to adjust commands;
    a scaffold that silently pretends to know how to test your project is a
    scaffold that turns CI red on the first run.
    """
    body = _CI_BODIES.get(stack)
    if body is None:
        return None
    return (
        _CI_PREFIX
        + body
        + "\n# Adjust the commands above to match your project before committing.\n"
    )
