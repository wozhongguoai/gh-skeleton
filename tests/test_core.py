from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from gh_skeleton.core import Context, apply, check, default_author, plan, resolve_stack

CTX = Context(project="demo", author="Ada", year="2026", license="mit")


class ResolveStackTests(unittest.TestCase):
    def test_explicit_choice_wins(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(resolve_stack(Path(tmp), "rust"), "rust")

    def test_auto_uses_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "go.mod").write_text("module x\n", encoding="utf-8")
            self.assertEqual(resolve_stack(Path(tmp), "auto"), "go")

    def test_unknown_choice_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                resolve_stack(Path(tmp), "cobol")


class PlanApplyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_fresh_directory_is_all_creates(self):
        actions = plan(self.root, CTX, "python")
        self.assertTrue(actions)
        self.assertTrue(all(a.status == "create" for a in actions))

    def test_existing_file_is_skipped(self):
        (self.root / "README.md").write_text("mine\n", encoding="utf-8")
        actions = plan(self.root, CTX, "python")
        readme = next(a for a in actions if a.path == "README.md")
        self.assertEqual(readme.status, "skip")

    def test_force_turns_skip_into_overwrite(self):
        (self.root / "README.md").write_text("mine\n", encoding="utf-8")
        actions = plan(self.root, CTX, "python", force=True)
        readme = next(a for a in actions if a.path == "README.md")
        self.assertEqual(readme.status, "overwrite")

    def test_apply_writes_and_does_not_clobber_without_force(self):
        (self.root / "README.md").write_text("mine\n", encoding="utf-8")
        actions = plan(self.root, CTX, "python")
        written = apply(actions, self.root)
        self.assertEqual(written, len(actions) - 1)
        self.assertEqual((self.root / "README.md").read_text(encoding="utf-8"), "mine\n")
        self.assertTrue((self.root / ".github" / "workflows" / "ci.yml").exists())

    def test_written_files_use_lf_only(self):
        apply(plan(self.root, CTX, "python"), self.root)
        raw = (self.root / "LICENSE").read_bytes()
        self.assertNotIn(b"\r\n", raw)

    def test_check_reports_missing_then_clean(self):
        missing = check(self.root, CTX, "python")
        self.assertIn("LICENSE", missing)
        apply(plan(self.root, CTX, "python"), self.root)
        self.assertEqual(check(self.root, CTX, "python"), [])

    def test_default_author_is_never_empty(self):
        self.assertTrue(default_author().strip())


if __name__ == "__main__":
    unittest.main()
