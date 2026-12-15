# Contributing to gh-skeleton

## Setup

```bash
git clone https://github.com/wozhongguoai/gh-skeleton.git
cd gh-skeleton
python -m pip install -e ".[dev]"
python -m unittest discover -s tests -t .    # 34 tests, no network
```

On Windows, use `py` if plain `python` is an isolated/bundled interpreter.

## The one thing to get right: templates are copy-paste-able

Everything under `src/gh_skeleton/templates.py` and `stacks.py` ends up in somebody else's
repository. Before opening a PR that changes a template, **generate a real skeleton from it and
read the output**:

```bash
py -m gh_skeleton init /tmp/demo --stack python --dry-run
py -m gh_skeleton init /tmp/demo --stack python
```

Rules for template changes:

- **No half-baked content.** A license file must be the full license text; never a placeholder.
- **CI commands must be editable and honest.** Keep the trailing "adjust the commands" comment.
- **Never add a placeholder that is not in `PLACEHOLDER_KEYS`.** Unknown `{{...}}` stays in the
  output on purpose so typos are visible; that means a typo you ship lands in user repos.
- **Keep LF endings.** Files are written with `newline="\n"`; do not introduce `\r\n`.

## Adding a stack

1. Add markers + gitignore + CI body in `stacks.py`.
2. Add the stack name to `STACK_CHOICES` and the `--stack` choices in `cli.py`
   (the CLI list is currently duplicated on purpose so `--help` is readable).
3. Add tests in `tests/test_stacks.py` (`detect`, `gitignore`, `ci_workflow`).
4. Update the table in `README.md`.

## Style

- Standard library only. No runtime dependencies.
- `from __future__ import annotations` and type hints on public functions.
- Comments explain why, not what.
- One logical change per PR; no drive-by reformatting.

## Pull requests

- Link the issue with `Fixes #123`.
- Paste the command you ran to verify (`python -m unittest discover -s tests -t .`).
- Draft PRs early are welcome.

## Code of Conduct

By participating you agree to [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
