"""All file templates in one place.

Placeholders use ``{{name}}`` and are substituted with plain ``str.replace`` —
no formatting engine, so YAML braces and shell snippets need no escaping.
Unknown placeholders are left alone on purpose: a typo shows up in the output
instead of raising.
"""

from __future__ import annotations

from . import stacks
from ._apache_license import APACHE_2_0

PLACEHOLDER_KEYS = ("project", "author", "year", "license")


def substitute(text: str, context: dict[str, str]) -> str:
    for key in PLACEHOLDER_KEYS:
        text = text.replace("{{" + key + "}}", str(context.get(key, "")))
    return text


MIT = """MIT License

Copyright (c) {{year}} {{author}}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

BSD_3 = """BSD 3-Clause License

Copyright (c) {{year}}, {{author}}
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this
   list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice,
   this list of conditions and the following disclaimer in the documentation
   and/or other materials provided with the distribution.

3. Neither the name of the copyright holder nor the names of its
   contributors may be used to endorse or promote products derived from
   this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
"""

LICENSES = {
    "mit": MIT,
    "bsd-3-clause": BSD_3,
    "apache-2.0": APACHE_2_0,
}
LICENSE_CHOICES = ("mit", "apache-2.0", "bsd-3-clause")


def license_text(spdx: str, author: str, year: str) -> str:
    template = LICENSES.get(spdx.lower())
    if template is None:
        raise ValueError(
            f"unknown license {spdx!r}; choose one of {', '.join(LICENSE_CHOICES)}"
        )
    text = substitute(template, {"author": author, "year": year})
    if not text.endswith("\n"):
        text += "\n"
    return text


EDITORCONFIG = """root = true

[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
trim_trailing_whitespace = true
indent_style = space
indent_size = 4

[*.{yml,yaml,json,md,toml}]
indent_size = 2

[*.md]
trim_trailing_whitespace = false
"""

README = """# {{project}}

> One sentence about what this is and who it is for.

## Install

```bash
# fill in
```

## Usage

```bash
# fill in
```

## Development

```bash
# fill in the exact commands you actually ran
```

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull
request, and check the issue templates for bug reports.

## License

[{{license}}](LICENSE) © {{year}} {{author}}
"""

CONTRIBUTING = """# Contributing to {{project}}

## Setup

```bash
# clone, install, and run the test suite here
```

## Making a change

1. Open an issue first for anything larger than a typo, so we can agree on the approach.
2. One logical change per pull request. Keep unrelated formatting out.
3. Add a test for bug fixes and new behaviour.
4. Run the tests and paste the command in the PR description.

## Pull requests

- Link the issue with `Fixes #123`.
- Open a draft PR early if you want feedback.
- Reviews may ask for design changes; follow-up commits are preferred over force-pushes while
  the conversation is open.

## Code of Conduct

By participating you agree to [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
"""

SECURITY = """# Security Policy

## Reporting a vulnerability

Please **do not** open a public issue for a security problem. Use GitHub's private vulnerability
reporting on this repository (Security → Report a vulnerability), or contact the maintainers
directly.

Include:

- what the problem is and who is affected,
- the smallest reproduction you can manage,
- the version or commit where you saw it.

This is a volunteer project; expect an acknowledgement within a few days.

## Supported versions

The latest released version receives security fixes.
"""

CODE_OF_CONDUCT = """# Code of Conduct

This project adopts the
[Contributor Covenant, version 2.1](https://www.contributor-covenant.org/version/2/1/code_of_conduct/).

The short version: assume good faith, critique the work and not the person, keep reviews
specific, and do not harass anyone. Reports can be sent privately to the maintainers through
GitHub or by direct message on GitHub. Maintainers may remove comments or block accounts that
violate this code.
"""

PR_TEMPLATE = """## What changed

<!-- One or two sentences on the outcome, not a file list. -->

Fixes #

## How I verified it

- [ ] The project's test command passes
- [ ] New behaviour has a test (or: N/A because ...)

## Scope check

- [ ] No unrelated reformatting, dependency bumps, or drive-by fixes
"""

BUG_FORM = """name: Bug report
description: Something behaves differently from what the docs say
labels: ["bug"]
body:
  - type: textarea
    id: what
    attributes:
      label: What happened
      description: Include the command or steps that trigger it.
    validations:
      required: true
  - type: textarea
    id: expected
    attributes:
      label: What you expected
    validations:
      required: true
  - type: input
    id: env
    attributes:
      label: Version, OS and runtime
      placeholder: v0.1.0 / Windows 11 / Python 3.12
    validations:
      required: true
  - type: textarea
    id: extra
    attributes:
      label: Anything else
"""

FEATURE_FORM = """name: Feature request
description: A new capability or behaviour
labels: ["enhancement"]
body:
  - type: textarea
    id: problem
    attributes:
      label: The problem you hit
      description: Describe the situation, not only the solution you imagined.
    validations:
      required: true
  - type: textarea
    id: proposal
    attributes:
      label: What you would like
"""

ISSUE_CONFIG = """blank_issues_enabled: true
"""


def dependabot(stack: str, context: dict[str, str] | None = None) -> str:
    lines = ["version: 2", "updates:"]
    for ecosystem in stacks.dependabot_ecosystems(stack):
        lines += [
            f"  - package-ecosystem: {ecosystem}",
            '    directory: "/"',
            "    schedule:",
            "      interval: monthly",
            "    commit-message:",
            '      prefix: "chore(deps)"',
            "    groups:",
            "      all:",
            '        patterns: ["*"]',
        ]
    return "\n".join(lines) + "\n"


def render(context: dict[str, str], stack: str) -> dict[str, str]:
    """Everything the skeleton consists of, keyed by repository-relative path."""
    files: dict[str, str] = {
        "LICENSE": license_text(context.get("license", "mit"), context.get("author", ""), context.get("year", "")),
        ".gitignore": stacks.gitignore(stack),
        ".editorconfig": EDITORCONFIG,
        "README.md": substitute(README, context),
        "CONTRIBUTING.md": substitute(CONTRIBUTING, context),
        "SECURITY.md": substitute(SECURITY, context),
        "CODE_OF_CONDUCT.md": substitute(CODE_OF_CONDUCT, context),
        ".github/PULL_REQUEST_TEMPLATE.md": PR_TEMPLATE,
        ".github/ISSUE_TEMPLATE/bug_report.yml": BUG_FORM,
        ".github/ISSUE_TEMPLATE/feature_request.yml": FEATURE_FORM,
        ".github/ISSUE_TEMPLATE/config.yml": ISSUE_CONFIG,
        ".github/dependabot.yml": dependabot(stack, context),
    }
    ci = stacks.ci_workflow(stack)
    if ci:
        files[".github/workflows/ci.yml"] = ci
    return files
