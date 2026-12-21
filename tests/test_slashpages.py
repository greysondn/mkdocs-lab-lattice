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


class TestAddress(unittest.TestCase):
    """
    Where a page is served.
    """

    def test_page_and_index(self) -> None:
        """
        A page is served at its name, and an index at its folder.
        """
        self.assertEqual(generate.address("about.md"), "about/")
        self.assertEqual(generate.address("tags/index.md"), "tags/")
        self.assertEqual(generate.address("index.md"), "")


class TestTitleOf(unittest.TestCase):
    """
    Finding a page's title.
    """

    def test_front_matter_wins(self) -> None:
        """
        A title in the front matter beats the heading.
        """
        self.assertEqual(generate.title_of("a.md", "---\ntitle: One\n---\n\n# Two\n"), "One")

    def test_heading_with_windows_line_endings(self) -> None:
        """
        The first heading is the title, and a carriage return is not part of it.
        """
        self.assertEqual(generate.title_of("a.md", "---\r\ntags: [x]\r\n---\r\n\r\n# Two\r\n"), "Two")

    def test_file_name(self) -> None:
        """
        A page with neither is called by its file's name.
        """
        self.assertEqual(generate.title_of("how/the-thing.md", "words\n"), "the-thing")


class TestSlashes(unittest.TestCase):
    """
    The page that lists the slash pages.
    """

    def test_lists_each_with_what_it_is_for(self) -> None:
        """
        Each entry links its target and says what the page is for.
        """
        text = generate.slashes([("about", "about.md"), ("tags", "tags/index.md")])

        self.assertIn("- [/about](about.md): {}".format(generate.KNOWN["about"]), text)
        self.assertIn("- [/tags](tags/index.md): {}".format(generate.KNOWN["tags"]), text)


class TestSitemap(unittest.TestCase):
    """
    The page that lists every page.
    """

    def test_nests_by_folder_with_index_first(self) -> None:
        """
        A folder's index heads its pages, which sit one level in.
        """
        text = generate.sitemap([("how/b.md", "B"), ("about.md", "About"), ("how/index.md", "How"), ("index.md", "Home")])

        self.assertEqual(text.splitlines()[4:], [
            "- [Home](index.md)",
            "- [About](about.md)",
            "- [How](how/index.md)",
            "    - [B](how/b.md)",
        ])

    def test_names_a_folder_with_no_index(self) -> None:
        """
        A folder that has no index of its own is named without a link.
        """
        text = generate.sitemap([("tutorial/api.md", "Api")])

        self.assertEqual(text.splitlines()[4:], ["- tutorial", "    - [Api](tutorial/api.md)"])

    def test_quotes_spaces_in_links(self) -> None:
        """
        A path with a space is still a link.
        """
        self.assertIn("(a%20b.md)", generate.sitemap([("a b.md", "A B")]))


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
