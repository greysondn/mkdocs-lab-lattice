"""
Tests for the selfhost-check finder.
"""
from mkdocs_selfhost_check import finder

import unittest


class TestFinder(unittest.TestCase):
    """
    Checks what counts as an external resource.
    """

    def test_relative_and_own_host(self) -> None:
        """
        Relative paths and the site's own host are not external.
        """
        html = (
            '<link rel="stylesheet" href="theme.css">' +
            '<img src="https://me.example/a.png">' +
            '<script src="/x.js"></script>'
        )
        found = finder.find_external(
            finder.find_in_page(html),
            {"me.example"},
        )

        self.assertEqual(found, [])

    def test_tags_that_load(self) -> None:
        """
        Scripts, images, stylesheets and srcset entries are all found.
        """
        html = (
            '<script src="https://cdn.example/a.js"></script>' +
            '<img src="//img.example/a.png" srcset="https://s.example/b.png 2x, c.png 1x">' +
            '<link rel="stylesheet" href="https://fonts.example/css">' +
            '<link rel="preconnect" href="https://fonts.example">'
        )
        found = finder.find_external(finder.find_in_page(html), set())

        self.assertEqual(
            found,
            [
                "https://cdn.example/a.js",
                "//img.example/a.png",
                "https://s.example/b.png",
                "https://fonts.example/css",
                "https://fonts.example",
            ],
        )

    def test_links_and_meta_do_not_count(self) -> None:
        """
        Plain links, canonical links and meta tags load nothing.
        """
        html = (
            '<a href="https://other.example/">x</a>' +
            '<link rel="canonical" href="https://other.example/">' +
            '<meta property="og:image" content="https://other.example/a.png">'
        )
        found = finder.find_external(finder.find_in_page(html), set())

        self.assertEqual(found, [])

    def test_css(self) -> None:
        """
        url() and @import in CSS are found, local ones are not.
        """
        css = (
            '@import "https://fonts.example/css";' +
            "a{background:url(https://img.example/a.png)}" +
            'b{background:url("fonts/Hack.ttf")}'
        )
        found = finder.find_external(finder.find_in_css(css), set())

        self.assertEqual(
            found,
            ["https://img.example/a.png", "https://fonts.example/css"],
        )

    def test_inline_style(self) -> None:
        """
        An address in a style attribute is found.
        """
        html = '<div style="background:url(https://img.example/a.png)"></div>'
        found = finder.find_external(finder.find_in_page(html), set())

        self.assertEqual(found, ["https://img.example/a.png"])


if (__name__ == "__main__"):
    unittest.main()
