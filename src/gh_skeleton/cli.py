"""Command line interface for gh-skeleton."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import __version__, templates
from .core import Action, Context, apply, check, default_author, plan, resolve_stack

SYMBOL = {"create": "create", "overwrite": "overwrite", "skip": "skip", "missing": "missing"}


def _utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except (AttributeError, ValueError):
            pass


def _context(args: argparse.Namespace, root: Path) -> Context:
    project = args.name or root.resolve().name or "project"
    author = args.author or default_author()
    year = args.year or str(datetime.now(timezone.utc).year)
    return Context(project=project, author=author, year=year, license=args.license)


def _describe(action: Action) -> str:
    if action.status == "skip":
        return f"[skip]      {action.path} (exists — use --force to overwrite)"
    return f"[{action.status:<9}] {action.path}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gh-skeleton",
        description="Give a folder a complete open-source project skeleton in one command.",
        epilog="Run 'gh-skeleton check' in CI to make sure the skeleton never regresses.",
    )
    parser.add_argument("--version", action="version", version=f"gh-skeleton {__version__}")

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("path", nargs="?", default=".", help="Project directory (default: .)")
    common.add_argument("--stack", default="auto", choices=("auto", "python", "node", "rust", "go", "cpp", "minimal"))
    common.add_argument("--name", help="Project name (default: directory name)")
    common.add_argument("--author", help="Copyright holder (default: git config user.name)")
    common.add_argument("--year", help="Copyright year (default: current year)")

    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", parents=[common], help="Write the skeleton into a project")
    init.add_argument("--license", default="mit", choices=templates.LICENSE_CHOICES)
    init.add_argument("--force", action="store_true", help="Overwrite files that already exist")
    init.add_argument("--dry-run", action="store_true", help="Show what would happen, write nothing")
    init.set_defaults(func=cmd_init)

    chk = sub.add_parser("check", parents=[common], help="Report skeleton files that are missing")
    chk.add_argument("--license", default="mit", choices=templates.LICENSE_CHOICES)
    chk.set_defaults(func=cmd_check)

    lst = sub.add_parser("list", parents=[common], help="List the files the skeleton contains")
    lst.add_argument("--license", default="mit", choices=templates.LICENSE_CHOICES)
    lst.set_defaults(func=cmd_list)
    return parser


def _prepare(args: argparse.Namespace):
    root = Path(args.path).expanduser()
    if not root.is_dir():
        print(f"error: not a directory: {root}", file=sys.stderr)
        return None
    stack = resolve_stack(root, args.stack)
    context = _context(args, root)
    return root, stack, context


def cmd_init(args: argparse.Namespace) -> int:
    prepared = _prepare(args)
    if prepared is None:
        return 2
    root, stack, context = prepared
    actions = plan(root, context, stack, force=args.force)

    print(f"project={context.project}  stack={stack}  license={context.license}")
    for action in actions:
        print(_describe(action))

    if args.dry_run:
        print("dry run: nothing was written")
        return 0

    written = apply(actions, root)
    skipped = len(actions) - written
    print(f"{written} file(s) written, {skipped} skipped")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    prepared = _prepare(args)
    if prepared is None:
        return 2
    root, stack, context = prepared
    missing = check(root, context, stack)
    if not missing:
        print(f"ok: skeleton complete for stack={stack}")
        return 0
    for rel in missing:
        print(f"[missing]   {rel}")
    print(f"{len(missing)} missing (stack={stack}). Run: gh-skeleton init {args.path} --stack {stack}")
    return 1


def cmd_list(args: argparse.Namespace) -> int:
    prepared = _prepare(args)
    if prepared is None:
        return 2
    root, stack, context = prepared
    for rel in sorted(templates.render(context.as_dict(), stack)):
        print(rel)
    return 0


def main(argv: list[str] | None = None) -> int:
    _utf8_stdio()
    parser = build_parser()
    args = parser.parse_args(argv if argv is not None else sys.argv[1:])
    try:
        return int(args.func(args))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("interrupted", file=sys.stderr)
        return 130


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
