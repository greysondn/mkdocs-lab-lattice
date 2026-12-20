"""
Tests for resolving the header menu.
"""
import unittest

from mkdocs_header_menu import resolve


def find(path:str) -> str|None:
    """
    A page lookup for the tests: every path under `known` exists.

    Args:
        path: a page path

    Returns:
        An address, or None.
    """
    known = ["index.md", "tutorial/index.md", "tutorial/one.md", "about.md"]
    ret = None

    if path in known:
        ret = "/" + path

    return ret


class TestResolve(unittest.TestCase):
    """
    Resolving a menu.
    """

    def test_dropdown_is_active_with_its_child(self) -> None:
        """
        A dropdown shows as open when a page inside it is.
        """
        items = [{"Extras": [{"About": "about.md"}]}]
        menu = resolve.resolve(items, "about.md", find, [])

        self.assertTrue(menu[0]["active"])
        self.assertIsNone(menu[0]["url"])
        self.assertTrue(menu[0]["children"][0]["active"])

    def test_section_index_covers_its_folder(self) -> None:
        """
        A section's index stays lit on the pages inside the section.
        """
        menu = resolve.resolve([{"Tutorial": "tutorial/index.md"}], "tutorial/one.md", find, [])

        self.assertTrue(menu[0]["active"])

    def test_home_does_not_cover_everything(self) -> None:
        """
        The top index lights only for itself.
        """
        menu = resolve.resolve([{"Overview": "index.md"}], "about.md", find, [])

        self.assertFalse(menu[0]["active"])

    def test_external_link(self) -> None:
        """
        An address is used as it is and marked external.
        """
        menu = resolve.resolve([{"Source": "https://example.invalid/"}], "index.md", find, [])

        self.assertEqual(menu[0]["url"], "https://example.invalid/")
        self.assertTrue(menu[0]["external"])

    def test_missing_page_is_reported_and_left_out(self) -> None:
        """
        A page that is not there is a problem, not an entry.
        """
        problems = []
        menu = resolve.resolve([{"Nope": "nope.md"}], "index.md", find, problems)

        self.assertEqual(menu, [])
        self.assertEqual(len(problems), 1)


if __name__ == "__main__":
    unittest.main()
