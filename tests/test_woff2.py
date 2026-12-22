"""
Tests for the woff2 plugin's conversion.
"""
from fontTools.ttLib import TTFont
from pathlib import Path

from mkdocs_woff2 import convert

import shutil
import tempfile
import unittest

FONT = (
    Path(__file__).parent.parent / "mkdocs_lab_lattice" / "lab-lattice" /
    "fonts" / "Hack-Regular.ttf"
)
"""
A real font to convert.
"""


class TestWoff2(unittest.TestCase):
    """
    Checks that fonts are converted without change, and stylesheets follow.
    """

    def test_rewrite_css(self) -> None:
        """
        A font address and its format hint are both updated.
        """
        css = (
            '@font-face{src:url("fonts/Hack.ttf") format("truetype")}' +
            "@font-face{src:url(x/y.otf)}" +
            "a{background:url(pic.png)}"
        )
        out = convert.rewrite_css(css)

        self.assertIn('url("fonts/Hack.woff2") format("woff2")', out)
        self.assertIn('url(x/y.woff2) format("woff2")', out)
        self.assertIn("url(pic.png)", out)

    def test_folder_named_like_a_stylesheet(self) -> None:
        """
        A page's folder ending in `.css` is not read as a stylesheet.
        """
        site = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, site)
        (site / "api" / "package.css").mkdir(parents=True)

        self.assertEqual(convert.convert_site(site), [])

    def test_convert_site(self) -> None:
        """
        A converted font is smaller, keeps its glyphs and names, replaces
        the original, and the stylesheet points at it.
        """
        with tempfile.TemporaryDirectory() as folder:
            site = Path(folder)
            (site / "fonts").mkdir()
            shutil.copyfile(FONT, site / "fonts" / "Hack-Regular.ttf")
            (site / "a.css").write_text(
                '@font-face{src:url("fonts/Hack-Regular.ttf") format("truetype")}',
                encoding="utf-8",
            )

            done = convert.convert_site(site)
            target = site / "fonts" / "Hack-Regular.woff2"

            self.assertEqual(len(done), 1)
            self.assertFalse((site / "fonts" / "Hack-Regular.ttf").exists())
            self.assertTrue(target.is_file())
            self.assertLess(done[0][2], done[0][1])
            self.assertIn(
                "Hack-Regular.woff2",
                (site / "a.css").read_text(encoding="utf-8"),
            )

            before = TTFont(FONT)
            after = TTFont(target)

            self.assertEqual(before.getGlyphOrder(), after.getGlyphOrder())
            self.assertEqual(before.getBestCmap(), after.getBestCmap())
            self.assertEqual(
                before["name"].getDebugName(1),
                after["name"].getDebugName(1),
            )


if (__name__ == "__main__"):
    unittest.main()
