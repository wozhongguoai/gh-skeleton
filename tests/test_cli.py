from __future__ import annotations

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from gh_skeleton.cli import main


class CliTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def run_cli(self, *argv: str):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def init_args(self, *extra: str) -> list[str]:
        return [
            "init",
            str(self.root),
            "--name",
            "demo",
            "--author",
            "Ada",
            "--year",
            "2026",
            "--stack",
            "python",
            *extra,
        ]


class InitTests(CliTestCase):
    def test_dry_run_writes_nothing(self):
        code, out, _ = self.run_cli(*self.init_args("--dry-run"))
        self.assertEqual(code, 0)
        self.assertIn("dry run", out)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_init_writes_skeleton(self):
        code, out, _ = self.run_cli(*self.init_args())
        self.assertEqual(code, 0)
        self.assertIn("written", out)
        self.assertTrue((self.root / "LICENSE").exists())
        self.assertTrue((self.root / ".github" / "workflows" / "ci.yml").exists())

    def test_second_init_skips_everything(self):
        self.run_cli(*self.init_args())
        code, out, _ = self.run_cli(*self.init_args())
        self.assertEqual(code, 0)
        self.assertIn("0 file(s) written", out)
        self.assertIn("[skip]", out)

    def test_force_overwrites(self):
        self.run_cli(*self.init_args())
        (self.root / "README.md").write_text("old\n", encoding="utf-8")
        code, out, _ = self.run_cli(*self.init_args("--force"))
        self.assertEqual(code, 0)
        self.assertIn("[overwrite]", out)
        self.assertIn("# demo", (self.root / "README.md").read_text(encoding="utf-8"))

    def test_missing_directory_exits_2(self):
        code, _, err = self.run_cli("init", str(self.root / "nope"))
        self.assertEqual(code, 2)
        self.assertIn("not a directory", err)


class CheckAndListTests(CliTestCase):
    def test_check_exits_1_until_complete(self):
        code, out, _ = self.run_cli("check", str(self.root), "--stack", "minimal")
        self.assertEqual(code, 1)
        self.assertIn("[missing]", out)

        self.run_cli(*self.init_args())
        code, out, _ = self.run_cli(
            "check", str(self.root), "--stack", "python", "--author", "Ada"
        )
        self.assertEqual(code, 0)
        self.assertIn("skeleton complete", out)

    def test_list_names_files(self):
        code, out, _ = self.run_cli("list", str(self.root), "--stack", "python")
        self.assertEqual(code, 0)
        self.assertIn("LICENSE", out)
        self.assertIn(".github/workflows/ci.yml", out)


if __name__ == "__main__":
    unittest.main()
