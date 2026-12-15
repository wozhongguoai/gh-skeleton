from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from gh_skeleton import stacks


class DetectTests(unittest.TestCase):
    def detect_with(self, *names: str) -> str:
        with tempfile.TemporaryDirectory() as tmp:
            for name in names:
                (Path(tmp) / name).write_text("", encoding="utf-8")
            return stacks.detect(Path(tmp))

    def test_python_markers(self):
        self.assertEqual(self.detect_with("pyproject.toml"), "python")
        self.assertEqual(self.detect_with("requirements.txt"), "python")

    def test_other_stacks(self):
        self.assertEqual(self.detect_with("package.json"), "node")
        self.assertEqual(self.detect_with("Cargo.toml"), "rust")
        self.assertEqual(self.detect_with("go.mod"), "go")
        self.assertEqual(self.detect_with("CMakeLists.txt"), "cpp")

    def test_empty_directory_is_minimal(self):
        self.assertEqual(self.detect_with(), "minimal")

    def test_missing_directory_is_minimal(self):
        self.assertEqual(stacks.detect(Path("/definitely/not/here")), "minimal")


class SnippetTests(unittest.TestCase):
    def test_gitignore_is_stack_specific(self):
        self.assertIn("__pycache__", stacks.gitignore("python"))
        self.assertIn("node_modules", stacks.gitignore("node"))
        generic = stacks.gitignore("minimal")
        self.assertIn(".idea/", generic)
        self.assertNotIn("__pycache__", generic)

    def test_ci_exists_for_known_stacks_only(self):
        for stack in ("python", "node", "rust", "go", "cpp"):
            workflow = stacks.ci_workflow(stack)
            self.assertIsNotNone(workflow, stack)
            self.assertIn("actions/checkout", workflow)
            self.assertIn("Adjust the commands", workflow)
        self.assertIsNone(stacks.ci_workflow("minimal"))

    def test_python_ci_runs_pytest(self):
        self.assertIn("pytest", stacks.ci_workflow("python") or "")

    def test_dependabot_ecosystems(self):
        self.assertEqual(stacks.dependabot_ecosystems("python"), ["pip", "github-actions"])
        self.assertEqual(stacks.dependabot_ecosystems("minimal"), ["github-actions"])


if __name__ == "__main__":
    unittest.main()
