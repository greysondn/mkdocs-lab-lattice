"""
Tests for reading Glorp into the API model. They are skipped where the Glorp
extra is not installed.
"""
import unittest

from mkdocs_api import glorp
from mkdocs_api import render

SOURCE = b'''"""
A made up module.
"""
from snes.entry import SnesEntry

@constant()
LIMIT = 3

score:UInt16

class Counter(SnesEntry):
    """
    Counts.
    """

    size:UInt8 = 3
    """
    How big.
    """

    @static
    def grow(by:UInt8, other) -> UInt8:
        """
        Grow it.

        Args:
            by: how much
        """
        return by

def bare():
    pass
'''
"""
A module with one of each thing.
"""


@unittest.skipUnless(glorp.available(), "the glorp extra is not installed")
class TestGlorp(unittest.TestCase):
    """
    The Glorp reader.
    """

    def setUp(self) -> None:
        """
        Read the sample, with Windows line endings.
        """
        self.module = glorp.read_module(
            SOURCE.replace(b"\n", b"\r\n"),
            "made.up",
        )
        self.named = {each.name: each for each in self.module.members}

    def test_module(self) -> None:
        """
        The module has its doc comment, and its imports are left out.
        """
        self.assertEqual(self.module.doc.summary, "A made up module.")
        self.assertEqual(
            list(self.named),
            ["LIMIT", "score", "Counter", "bare"],
        )

    def test_variables(self) -> None:
        """
        A constant keeps its decorator, and a variable its type.
        """
        self.assertEqual(self.named["LIMIT"].decorators, ["constant()"])
        self.assertEqual(self.named["LIMIT"].value, "3")
        self.assertEqual(self.named["score"].annotation, "UInt16")
        self.assertIsNone(self.named["score"].doc)

    def test_class(self) -> None:
        """
        A class has its bases, fields and methods, each with its doc comment.
        """
        counter = self.named["Counter"]
        size, grow = counter.members

        self.assertEqual(counter.bases, "SnesEntry")
        self.assertEqual(counter.doc.summary, "Counts.")
        self.assertEqual(size.doc.summary, "How big.")
        self.assertEqual(size.path, "made.up.Counter.size")
        self.assertEqual(grow.kind, "method")
        self.assertEqual(grow.decorators, ["static"])
        self.assertEqual(grow.returns, "UInt8")
        self.assertEqual(
            [(each.name, each.annotation) for each in grow.params],
            [("by", "UInt8"), ("other", None)],
        )

    def test_renders(self) -> None:
        """
        The pages are written from it as from Python.
        """
        made = render.pages(self.module, "class", "api", "made/up.glorp")

        self.assertIn("api/made.up.Counter.md", made)
        self.assertIn("how much", made["api/made.up.Counter.md"])

    def test_broken_file_warns(self) -> None:
        """
        What cannot be read is said, and fails a strict build.
        """
        with self.assertLogs("mkdocs.plugins.api", "WARNING"):
            glorp.read_module(b"def (:\n", "broken")


if (__name__ == "__main__"):
    unittest.main()
