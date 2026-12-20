"""
Tests for the API documentation: the doc comment reader, the Python
extractor and the page renderer.
"""
import unittest

from mkdocs_api import docstring
from mkdocs_api import python
from mkdocs_api import render

SOURCE = b'''"""
A sample module.
"""
import os

LIMIT = 3
"""
The limit.
"""

NOTE:str = "x"


@decorate
class Thing(Base):
    """
    A thing.
    """

    size:int = 3
    """
    How big.
    """

    def grow(self, by:int, *rest, mode="a", **extra) -> int:
        """
        Grow it.

        Args:
            by: how much, and this
                wraps with a hanging indent
            mode: how

        Returns:
            The new size.

        Raises:
            ValueError: when by is negative
        """
        return by

    async def bare(self):
        pass


def helper(a, b:str = "x") -> None:
    """
    Help.

    Example:
        helper(1)
    """
'''


class TestDocstring(unittest.TestCase):
    """
    Reading Google style doc comments.
    """

    def test_parts(self) -> None:
        """
        Summary, body and sections are told apart.
        """
        doc = docstring.parse("\n    Sum.\n\n    Body here.\n\n    Args:\n        a: first\n    ")

        self.assertEqual(doc.summary, "Sum.")
        self.assertEqual(doc.body, "Body here.")
        self.assertEqual(doc.sections[0].name, "Args")
        self.assertEqual(doc.sections[0].entries, [("a", "first")])

    def test_hanging_indent(self) -> None:
        """
        A more indented line continues the entry before it.
        """
        doc = docstring.parse("S.\n\nArgs:\n    a: one\n       two\n    b: three\n")

        self.assertEqual(doc.sections[0].entries, [("a", "one two"), ("b", "three")])

    def test_no_sections(self) -> None:
        """
        A doc with only a summary has no body or sections.
        """
        doc = docstring.parse("\nJust this.\n")

        self.assertEqual((doc.summary, doc.body, doc.sections), ("Just this.", "", []))


class TestPython(unittest.TestCase):
    """
    Reading Python into the model.
    """

    def setUp(self) -> None:
        """
        Read the sample.
        """
        self.module = python.read_module(SOURCE, "pkg.sample")
        self.by_name = {each.name: each for each in self.module.members}

    def test_module_doc_and_members(self) -> None:
        """
        The module's docstring is the doc, not a variable.
        """
        self.assertEqual(self.module.doc.summary, "A sample module.")
        self.assertEqual(list(self.by_name), ["LIMIT", "NOTE", "Thing", "helper"])

    def test_variable_docstring(self) -> None:
        """
        A string straight after an assignment documents it.
        """
        self.assertEqual(self.by_name["LIMIT"].doc.summary, "The limit.")
        self.assertIsNone(self.by_name["NOTE"].doc)
        self.assertEqual(self.by_name["NOTE"].annotation, "str")

    def test_class(self) -> None:
        """
        A class has its bases, decorators and members, with paths.
        """
        thing = self.by_name["Thing"]

        self.assertEqual(thing.bases, "Base")
        self.assertEqual(thing.decorators, ["decorate"])
        self.assertEqual([each.path for each in thing.members], ["pkg.sample.Thing.size", "pkg.sample.Thing.grow", "pkg.sample.Thing.bare"])
        self.assertEqual(thing.members[1].kind, "method")

    def test_parameters(self) -> None:
        """
        Hints, defaults and stars are read.
        """
        grow = self.by_name["Thing"].members[1]
        got = [(each.star + each.name, each.annotation, each.default) for each in grow.params]

        self.assertEqual(got, [("self", None, None), ("by", "int", None), ("*rest", None, None), ("mode", None, '"a"'), ("**extra", None, None)])
        self.assertEqual(grow.returns, "int")

    def test_async_and_undocumented(self) -> None:
        """
        Async is noticed, and no docstring means no doc.
        """
        bare = self.by_name["Thing"].members[2]

        self.assertTrue(bare.is_async)
        self.assertIsNone(bare.doc)


class TestRender(unittest.TestCase):
    """
    Writing the page.
    """

    def setUp(self) -> None:
        """
        Render the sample.
        """
        self.page = render.page(python.read_module(SOURCE, "pkg.sample"))

    def test_anchors_are_dotted_paths(self) -> None:
        """
        Every heading carries its dotted path as an id.
        """
        for path in ("pkg.sample", "pkg.sample.Thing", "pkg.sample.Thing.grow", "pkg.sample.helper"):
            self.assertIn("{#" + path + "}", self.page)

    def test_unknown_type_and_self(self) -> None:
        """
        A missing hint reads Unknown, except for self.
        """
        self.assertIn("| `*rest` | `Unknown` |", self.page)
        self.assertNotIn("| `self` |", self.page)

    def test_description_from_args(self) -> None:
        """
        A parameter gets its description from the Args section.
        """
        self.assertIn("| `by` | `int` | how much, and this wraps with a hanging indent |", self.page)

    def test_undocumented_is_signature_only(self) -> None:
        """
        A symbol without a docstring still gets a heading and signature.
        """
        self.assertIn("async def bare(self)", self.page)

    def test_example_is_literal(self) -> None:
        """
        An Example section is shown in a block, as written.
        """
        self.assertIn("**Example**\n\n```\nhelper(1)\n```", self.page)


if __name__ == "__main__":
    unittest.main()
