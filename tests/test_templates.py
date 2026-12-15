from __future__ import annotations

import unittest

from gh_skeleton import templates


class LicenseTests(unittest.TestCase):
    def test_mit_contains_author_and_year(self):
        text = templates.license_text("mit", "Ada Lovelace", "2026")
        self.assertIn("Copyright (c) 2026 Ada Lovelace", text)
        self.assertIn("MIT License", text)

    def test_bsd_contains_clauses(self):
        text = templates.license_text("bsd-3-clause", "Ada", "2026")
        self.assertIn("BSD 3-Clause License", text)
        self.assertIn("Neither the name of the copyright holder", text)

    def test_apache_is_the_real_thing(self):
        text = templates.license_text("apache-2.0", "Ada", "2026")
        self.assertIn("Apache License", text)
        self.assertIn("Version 2.0, January 2004", text)
        self.assertGreater(len(text), 10_000)

    def test_unknown_license_is_rejected(self):
        with self.assertRaises(ValueError):
            templates.license_text("wtfpl", "Ada", "2026")


class RenderTests(unittest.TestCase):
    def context(self, **overrides):
        base = {"project": "demo", "author": "Ada", "year": "2026", "license": "mit"}
        base.update(overrides)
        return base

    def test_python_skeleton_has_ci(self):
        files = templates.render(self.context(), "python")
        self.assertIn(".github/workflows/ci.yml", files)
        self.assertIn("LICENSE", files)
        self.assertIn(".github/ISSUE_TEMPLATE/bug_report.yml", files)
        self.assertIn("__pycache__", files[".gitignore"])

    def test_minimal_skeleton_has_no_ci(self):
        files = templates.render(self.context(), "minimal")
        self.assertNotIn(".github/workflows/ci.yml", files)
        self.assertIn(".github/dependabot.yml", files)

    def test_placeholders_are_replaced(self):
        files = templates.render(self.context(), "minimal")
        self.assertIn("# demo", files["README.md"])
        self.assertIn("2026 Ada", files["README.md"])
        for content in files.values():
            self.assertNotIn("{{project}}", content)
            self.assertNotIn("{{author}}", content)

    def test_unknown_placeholder_is_left_alone(self):
        self.assertEqual(templates.substitute("x {{mystery}} y", {"project": "d"}), "x {{mystery}} y")

    def test_dependabot_lists_ecosystems(self):
        files = templates.render(self.context(), "rust")
        self.assertIn("package-ecosystem: cargo", files[".github/dependabot.yml"])
        self.assertIn("package-ecosystem: github-actions", files[".github/dependabot.yml"])


if __name__ == "__main__":
    unittest.main()
