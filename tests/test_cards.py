"""
Tests for drawing social cards.
"""
from pathlib import Path
from PIL import Image
from tempfile import TemporaryDirectory
import unittest

from mkdocs_social_cards import cards
from mkdocs_social_cards import plugin


class TestLabToHex(unittest.TestCase):
    """
    Lab to hex conversion.
    """

    def test_black_and_white(self) -> None:
        """
        The ends of the lightness ramp are black and white.
        """
        self.assertEqual(cards.lab_to_hex(0, 0, 0), "#000000")
        self.assertEqual(cards.lab_to_hex(100, 0, 0), "#ffffff")

    def test_neutral_is_gray(self) -> None:
        """
        A neutral color has equal channels.
        """
        value = cards.lab_to_hex(50, 0, 0)

        self.assertEqual(value[1:3], value[3:5])
        self.assertEqual(value[3:5], value[5:7])


class TestDrawCard(unittest.TestCase):
    """
    Drawing a card.
    """

    def test_card_has_the_expected_size(self) -> None:
        """
        A card is 1200 by 630, however long its text.
        """
        display = plugin.bundled_font("ChelseaMarket-Regular.ttf")
        body = plugin.bundled_font("Bitter-VariableFont_wght.ttf")
        colors = {
            "background": plugin.BACKGROUND,
            "foreground": plugin.FOREGROUND,
            "muted": plugin.MUTED,
            "accent": plugin.ACCENT,
        }

        with TemporaryDirectory() as folder:
            path = Path(folder) / "a" / "card.png"

            cards.draw_card(path, "word " * 60, "long " * 200, "Site", display, body, colors)

            with Image.open(path) as image:
                self.assertEqual(image.size, (1200, 630))


if __name__ == "__main__":
    unittest.main()
