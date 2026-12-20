"""
Tests for the slash pages that are written from facts.
"""
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from mkdocs_slashpages import generate


class TestColophon(unittest.TestCase):
    """
    The colophon page.
    """

    def test_lists_facts_and_skips_empty_ones(self) -> None:
        """
        A fact with no value is left out.
        """
        text = generate.colophon("Site", {"MkDocs": "1.6", "Theme": ""}, date(2026, 12, 20))

        self.assertIn("- MkDocs: 1.6", text)
        self.assertNotIn("Theme", text)
        self.assertIn("2026-12-20", text)


class TestChangelog(unittest.TestCase):
    """
    The changelog page.
    """

    def test_gets_a_title(self) -> None:
        """
        A file of release headings is put under one page title.
        """
        text = generate.changelog("# v0.2.0\n\n* a thing\n\n# v0.1.0\n\n* first\n")

        self.assertTrue(text.startswith("# Changelog"))
        self.assertIn("## v0.2.0", text)
        self.assertIn("## v0.1.0", text)

    def test_keeps_an_existing_title(self) -> None:
        """
        A file that already says Changelog is left alone.
        """
        self.assertEqual(generate.changelog("# Changelog\n\nx\n"), "# Changelog\n\nx\n")


class TestFindChangelog(unittest.TestCase):
    """
    Looking for the file.
    """

    def test_finds_changes_md(self) -> None:
        """
        The usual names are tried.
        """
        with TemporaryDirectory() as folder:
            (Path(folder) / "changes.md").write_text("x", encoding="utf-8")

            self.assertEqual(generate.find_changelog(Path(folder), ""), Path(folder) / "changes.md")

    def test_none(self) -> None:
        """
        No file gives None.
        """
        with TemporaryDirectory() as folder:
            self.assertIsNone(generate.find_changelog(Path(folder), ""))


if __name__ == "__main__":
    unittest.main()
