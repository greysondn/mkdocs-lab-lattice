"""
Tests for the API documentation: the doc comment reader, the Python
extractor and the page renderer.
"""
import unittest

from mkdocs_api import docstring
from mkdocs_api import python
from mkdocs_api import render
from mkdocs_api import tree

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

        self.assertEqual(doc.sections[0].entries, [("a", "one\ntwo"), ("b", "three")])

    def test_long_description_keeps_its_structure(self) -> None:
        """
        Paragraphs and extra indentation in a description survive.
        """
        doc = docstring.parse("S.\n\nArgs:\n    a: first line\n       second\n\n       - item\n    b: next\n")

        self.assertEqual(doc.sections[0].entries[0], ("a", "first line\nsecond\n\n- item"))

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
    Writing the pages.
    """

    def setUp(self) -> None:
        """
        Render the sample both ways.
        """
        module = python.read_module(SOURCE, "pkg.sample")
        self.by_class = render.pages(module, "class", "api", "pkg/sample.py")
        self.by_module = render.pages(module, "module", "api", "pkg/sample.py")
        self.module_page = self.by_class["api/pkg.sample.md"]
        self.class_page = self.by_class["api/pkg.sample.Thing.md"]
        self.whole = self.by_module["api/pkg.sample.md"]

    def test_page_sets(self) -> None:
        """
        A page per class adds class pages; per module is one page.
        """
        self.assertEqual(sorted(self.by_class), ["api/pkg.sample.Thing.md", "api/pkg.sample.md"])
        self.assertEqual(sorted(self.by_module), ["api/pkg.sample.md"])

    def test_module_page_lists_classes_but_does_not_hold_them(self) -> None:
        """
        In class mode the module page links to the class page and has no
        heading for it.
        """
        self.assertIn("| [`Thing`](pkg.sample.Thing.md) | A thing. |", self.module_page)
        self.assertNotIn("{#pkg.sample.Thing}", self.module_page)
        self.assertIn("{#pkg.sample.helper}", self.module_page)

    def test_module_mode_holds_everything(self) -> None:
        """
        In module mode the class is on the page, with a link in the summary
        to the place on it.
        """
        self.assertIn("| [`Thing`](#pkg.sample.Thing) |", self.whole)
        self.assertIn("{#pkg.sample.Thing.grow}", self.whole)

    def test_class_page(self) -> None:
        """
        A class page links back and has summaries before detail.
        """
        self.assertIn("Module: [pkg.sample](pkg.sample.md)", self.class_page)
        self.assertLess(self.class_page.index("**Methods**"), self.class_page.index("## Methods"))
        self.assertIn("| [`grow(by, *rest, mode, **extra)`](#pkg.sample.Thing.grow) | Grow it. |", self.class_page)

    def test_unknown_type_and_self(self) -> None:
        """
        A missing hint reads Unknown, except for self.
        """
        self.assertIn("`*rest:Unknown`", self.class_page)
        self.assertNotIn("`self", self.class_page)

    def test_params_are_labelled_blocks(self) -> None:
        """
        Parameters sit under an args label, each as name:Type with its
        description under it.
        """
        self.assertIn('<p class="api-label">args</p>', self.class_page)
        self.assertIn('<div class="api-arg" markdown="1">\n\n`by:int`\n\nhow much, and this\nwraps with a hanging indent\n\n</div>', self.class_page)

    def test_returns_and_raises_have_labels(self) -> None:
        """
        Returns and Raises are labelled parts of the entry.
        """
        self.assertIn('<p class="api-label">returns</p>', self.class_page)
        self.assertIn('<p class="api-label">Raises</p>', self.class_page)
        self.assertIn("`ValueError`", self.class_page)

    def test_summary_rows_are_alphabetical(self) -> None:
        """
        Summary tables are sorted, though the detail is in source order.
        """
        self.assertLess(self.class_page.index("[`bare("), self.class_page.index("[`grow("))
        self.assertLess(self.class_page.index("{#pkg.sample.Thing.grow}"), self.class_page.index("{#pkg.sample.Thing.bare}"))

    def test_source_reference(self) -> None:
        """
        A heading is followed by its kind and its file and line.
        """
        self.assertIn('<p class="api-kind">method <span class="api-source">pkg/sample.py:25</span></p>', self.class_page)

    def test_undocumented_is_signature_only(self) -> None:
        """
        A symbol without a docstring still gets a heading and signature.
        """
        self.assertIn("async def bare(self)", self.class_page)

    def test_signature_is_escaped_html(self) -> None:
        """
        Signatures are plain preformatted blocks, with markup escaped.
        """
        self.assertIn('<pre class="api-sig"><code>def helper(a, b: str = "x") -&gt; None</code></pre>', self.module_page)

    def test_example_is_literal(self) -> None:
        """
        An Example section is shown in a block, as written.
        """
        self.assertIn('<p class="api-label">Example</p>\n\n```\nhelper(1)\n```', self.module_page)


class TestTree(unittest.TestCase):
    """
    Building the navigation tree.
    """

    MODULES = [("pkg.b", ["Zed", "alpha"]), ("pkg.a", []), ("other", ["One"])]

    def test_class_mode(self) -> None:
        """
        Packages and modules are sections; a module holds its overview and
        its classes.
        """
        got = tree.build(self.MODULES, "class", "api")

        self.assertEqual(got[0], {"other": [{"Overview": "api/other.md"}, {"One": "api/other.One.md"}]})
        self.assertEqual(
            got[1],
            {"pkg": [
                {"a": [{"Overview": "api/pkg.a.md"}]},
                {"b": [{"Overview": "api/pkg.b.md"}, {"alpha": "api/pkg.b.alpha.md"}, {"Zed": "api/pkg.b.Zed.md"}]},
            ]},
        )

    def test_module_mode(self) -> None:
        """
        A module is a plain page.
        """
        got = tree.build(self.MODULES, "module", "api")

        self.assertEqual(got[0], {"other": "api/other.md"})
        self.assertEqual(got[1], {"pkg": [{"a": "api/pkg.a.md"}, {"b": "api/pkg.b.md"}]})

    def test_package_that_is_also_a_module(self) -> None:
        """
        A module with modules under it keeps its own overview first.
        """
        got = tree.build([("pkg", []), ("pkg.sub", [])], "module", "api")

        self.assertEqual(got, [{"pkg": [{"Overview": "api/pkg.md"}, {"sub": "api/pkg.sub.md"}]}])


class TestSentence(unittest.TestCase):
    """
    Cutting a summary to a sentence.
    """

    def test_first_sentence(self) -> None:
        """
        Only the first sentence is kept.
        """
        self.assertEqual(render.first_sentence("One. Two."), "One.")
        self.assertEqual(render.first_sentence("No stop"), "No stop")


if __name__ == "__main__":
    unittest.main()
