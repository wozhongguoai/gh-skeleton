"""Planning, applying and checking the skeleton on disk.

Writes are conservative: existing files are never overwritten without
``--force``, and every decision is reported back to the caller.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from . import stacks, templates


@dataclass(frozen=True)
class Action:
    path: str
    content: str
    status: str  # "create" | "overwrite" | "skip"

    @property
    def written(self) -> bool:
        return self.status in ("create", "overwrite")


@dataclass(frozen=True)
class Context:
    project: str
    author: str
    year: str
    license: str = "mit"

    def as_dict(self) -> dict[str, str]:
        return {
            "project": self.project,
            "author": self.author,
            "year": self.year,
            "license": self.license,
        }


def default_author() -> str:
    """``git config user.name`` if available, else a placeholder."""
    import subprocess

    try:
        result = subprocess.run(
            ["git", "config", "user.name"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        name = result.stdout.strip()
        if name:
            return name
    except (OSError, subprocess.SubprocessError):
        pass
    return "your name"


def resolve_stack(root: Path, choice: str) -> str:
    if choice == "auto":
        return stacks.detect(root)
    if choice not in stacks.STACK_CHOICES:
        raise ValueError(f"unknown stack {choice!r}; choose from {', '.join(stacks.STACK_CHOICES)}")
    return choice


def plan(root: Path, context: Context, stack: str, *, force: bool = False) -> list[Action]:
    """Decide what would happen to every skeleton file, without touching disk."""
    files = templates.render(context.as_dict(), stack)
    actions: list[Action] = []
    for rel, content in sorted(files.items()):
        target = root / rel
        exists = target.exists()
        if exists and not force:
            status = "skip"
        elif exists:
            status = "overwrite"
        else:
            status = "create"
        actions.append(Action(path=rel, content=content, status=status))
    return actions


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # newline="\n" keeps Windows checkouts from flipping LF to CRLF, which
    # would make the very first commit noisy in CI diffs.
    path.write_text(content, encoding="utf-8", newline="\n")


def apply(actions: list[Action], root: Path) -> int:
    """Write everything that is not a skip. Returns how many files were written."""
    written = 0
    for action in actions:
        if not action.written:
            continue
        _write(root / action.path, action.content)
        written += 1
    return written


def check(root: Path, context: Context, stack: str) -> list[str]:
    """Paths from the skeleton that are missing from ``root``."""
    files = templates.render(context.as_dict(), stack)
    return sorted(rel for rel in files if not (root / rel).exists())
