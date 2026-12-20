"""
Tests for reading tags and writing listing pages.
"""
import unittest

from mkdocs_tags import collect


class TestSlugify(unittest.TestCase):
    """
    Turning names into address parts.
    """

    def test_plain(self) -> None:
        """
        Spaces and case are flattened.
        """
        self.assertEqual(collect.slugify("Rom Hacking"), "rom-hacking")

    def test_punctuation(self) -> None:
        """
        Punctuation collapses to one hyphen, and the ends are trimmed.
        """
        self.assertEqual(collect.slugify("  C++ / tools! "), "c-tools")

    def test_nothing_usable(self) -> None:
        """
        A name with no letters still gets an address.
        """
        self.assertEqual(collect.slugify("!!!"), "untitled")


class TestReadPage(unittest.TestCase):
    """
    Reading front matter and titles.
    """

    def test_front_matter(self) -> None:
        """
        Tags, a category and a description come from the front matter.
        """
        page = collect.read_page("a/b.md", "---\ntags: [x, y]\ncategory: Guides\ndescription: Hi\n---\n# Heading\n")

        self.assertEqual(page["tags"], ["x", "y"])
        self.assertEqual(page["category"], "Guides")
        self.assertEqual(page["title"], "Heading")

    def test_single_tag_string(self) -> None:
        """
        A lone string is one tag, not a list of letters.
        """
        self.assertEqual(collect.read_page("a.md", "---\ntags: solo\n---\n")["tags"], ["solo"])

    def test_no_front_matter(self) -> None:
        """
        A page with none has no tags, and takes its title from its file name.
        """
        page = collect.read_page("notes/plain.md", "just text\n")

        self.assertEqual(page["tags"], [])
        self.assertEqual(page["title"], "plain")


class TestGroup(unittest.TestCase):
    """
    Grouping pages.
    """

    def test_spelling_joins(self) -> None:
        """
        Two spellings that slugify alike are one tag, named by the first.
        """
        pages = [
            {"tags": ["ROM Hacking"], "category": "", "title": "a", "src_uri": "a.md", "description": ""},
            {"tags": ["rom hacking"], "category": "", "title": "b", "src_uri": "b.md", "description": ""},
        ]
        grouped = collect.group(pages, "tags")

        self.assertEqual(list(grouped), ["ROM Hacking"])
        self.assertEqual(len(grouped["ROM Hacking"]), 2)


class TestLink(unittest.TestCase):
    """
    Relative links between source files.
    """

    def test_from_a_folder_to_the_root(self) -> None:
        """
        A page in a folder reaches the root by going up.
        """
        self.assertEqual(collect.link("tags/x.md", "guide.md"), "../guide.md")

    def test_shared_folder(self) -> None:
        """
        A shared folder is not climbed out of and back into.
        """
        self.assertEqual(collect.link("a/x.md", "a/b/y.md"), "b/y.md")


if __name__ == "__main__":
    unittest.main()
