"""
Tests for the selfhost plugin's mirroring and rewriting.
"""
from mkdocs_selfhost import mirror
from mkdocs_selfhost_check import finder

import unittest

FILES = {
    "https://fonts.example/css": (
        b"@font-face{src:url(https://static.example/a.woff2) format('woff2')}" +
        b"@font-face{src:url(/rel/b.woff2)}",
        "text/css",
    ),
    "https://static.example/a.woff2": (b"AAA", "font/woff2"),
    "https://fonts.example/rel/b.woff2": (b"BBB", "font/woff2"),
    "https://img.example/pic": (b"PNG", "image/png"),
}
"""
A fake internet: each address, with what it serves.
"""


def fake_fetch(url:str) -> tuple[bytes, str]:
    """
    Serve from `FILES`.

    Args:
        url: an address

    Returns:
        the bytes and content type

    Raises:
        OSError: for an address that is not in `FILES`
    """
    if (url not in FILES):
        raise OSError("not found")

    return FILES[url]


class TestMirror(unittest.TestCase):
    """
    Checks downloading, naming and rewriting.
    """

    def test_local_name(self) -> None:
        """
        A name keeps the file name, and takes its extension from the type.
        """
        name = mirror.local_name("https://img.example/pic", "image/png")

        self.assertTrue(name.endswith("-pic.png"))
        self.assertEqual(
            name,
            mirror.local_name("https://img.example/pic", "image/png"),
        )
        self.assertNotEqual(
            name,
            mirror.local_name("https://other.example/pic", "image/png"),
        )

    def test_stylesheet_brings_its_files(self) -> None:
        """
        A mirrored stylesheet has its font files mirrored and pointed at.
        """
        copies = mirror.Mirror(fake_fetch, set())
        name = copies.mirror("https://fonts.example/css")

        self.assertIsNotNone(name)
        self.assertEqual(len(copies.files), 3)

        css = copies.files[name].decode("utf-8")
        self.assertNotIn("https://", css)
        self.assertNotIn("/rel/b.woff2", css)

        for line_address in finder.find_in_css(css):
            self.assertIn(line_address, copies.files)

    def test_failed_download_is_reported_once(self) -> None:
        """
        A missing file is recorded as a failure, and not tried again.
        """
        copies = mirror.Mirror(fake_fetch, set())

        self.assertIsNone(copies.mirror("https://gone.example/x.js"))
        self.assertIsNone(copies.mirror("https://gone.example/x.js"))
        self.assertEqual(len(copies.failures), 1)

    def test_rewrite_page(self) -> None:
        """
        Only the tag that loads an address is changed, not a link to it.
        """
        html = (
            '<a href="https://img.example/pic">link</a>' +
            '<img src="https://img.example/pic">' +
            '<link rel="preconnect" href="https://fonts.example">'
        )
        tagged = finder.find_tagged_in_page(html)
        out = mirror.rewrite_page(
            html,
            tagged,
            {"https://img.example/pic": "assets/pic.png"},
            {"https://img.example/pic", "https://fonts.example"},
        )

        self.assertIn('<a href="https://img.example/pic">', out)
        self.assertIn('<img src="assets/pic.png">', out)
        self.assertNotIn("preconnect", out)

    def test_style_block(self) -> None:
        """
        An address inside a `<style>` element is found and rewritten.
        """
        html = "<style>a{background:url(https://img.example/pic)}</style>"
        tagged = finder.find_tagged_in_page(html)
        out = mirror.rewrite_page(
            html,
            tagged,
            {"https://img.example/pic": "p.png"},
            set(),
        )

        self.assertEqual(out, "<style>a{background:url(p.png)}</style>")

    def test_sniff_type(self) -> None:
        """
        A file the server does not describe is named from its first bytes.
        """
        self.assertEqual(mirror.sniff_type(b"wOF2rest"), "font/woff2")
        self.assertEqual(mirror.sniff_type(b"\x00\x01\x00\x00x"), "font/ttf")
        self.assertIsNone(mirror.sniff_type(b"nothing known"))

    def test_connect_only(self) -> None:
        """
        A preconnect link is recognized, and a stylesheet link is not.
        """
        self.assertTrue(mirror.is_connect_only('<link rel="preconnect" href="x">'))
        self.assertFalse(mirror.is_connect_only('<link rel="stylesheet" href="x">'))


if (__name__ == "__main__"):
    unittest.main()
