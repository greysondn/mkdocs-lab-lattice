"""
Tests for the API documentation: the doc comment reader, the Python
extractor and the page renderer.
"""
import unittest

from mkdocs_api import docstring
from mkdocs_api import python
from mkdocs_api import index
from mkdocs_api import inventory
from mkdocs_api import links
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
        self.assertIn('<p class="api-kind">method &middot; <span class="api-source">pkg/sample.py:25</span></p>', self.class_page)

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
                {"Overview": "api/pkg.md"},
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
        self.assertEqual(got[1], {"pkg": [{"Overview": "api/pkg.md"}, {"a": "api/pkg.a.md"}, {"b": "api/pkg.b.md"}]})

    def test_package_that_is_also_a_module(self) -> None:
        """
        A module with modules under it keeps its own overview first.
        """
        got = tree.build([("pkg", []), ("pkg.sub", [])], "module", "api")

        self.assertEqual(got, [{"pkg": [{"Overview": "api/pkg.md"}, {"sub": "api/pkg.sub.md"}]}])


class TestChildren(unittest.TestCase):
    """
    Finding what packages hold.
    """

    def test_children(self) -> None:
        """
        Every part of a dotted name before the last is a package.
        """
        got = tree.children(["a.b.c", "a.d", "e"])

        self.assertEqual(got, {"a": ["a.b", "a.d"], "a.b": ["a.b.c"]})


class TestPackagePage(unittest.TestCase):
    """
    The page for a package, and a module that is one too.
    """

    ROWS = [
        {"name": "pkg.sub", "kind": "package", "summary": ""},
        {"name": "pkg.zed", "kind": "module", "summary": "Does zed."},
    ]

    def test_package_page(self) -> None:
        """
        A package page lists its packages and modules with links.
        """
        text = render.package_page("pkg", self.ROWS)

        self.assertIn('<p class="api-kind">package</p>', text)
        self.assertIn("**Packages**", text)
        self.assertIn("| [`sub`](pkg.sub.md) |  |", text)
        self.assertIn("| [`zed`](pkg.zed.md) | Does zed. |", text)

    def test_module_that_is_a_package(self) -> None:
        """
        A module page can carry the same listing.
        """
        module = python.read_module(SOURCE, "pkg")
        text = render.module_page(module, "class", "pkg.py", self.ROWS)

        self.assertIn("| [`zed`](pkg.zed.md) | Does zed. |", text)


class TestLinks(unittest.TestCase):
    """
    Finding and rewriting links in Markdown.
    """

    def test_xrefs_skip_code(self) -> None:
        """
        Links by dotted name are found, but not inside a fence.
        """
        text = "See [x][pkg.a] and [y][pkg.b].\n```\n[z][pkg.c]\n```\n"

        self.assertEqual(links.xrefs_in(text), ["pkg.a", "pkg.b"])

    def test_rewrite_file_links(self) -> None:
        """
        Addresses of Markdown links are rewritten, and others are left.
        """
        text = "[a](docs/a.md#x) [b](https://example.invalid/) [c](docs/c.md)"
        out = links.rewrite_file_links(text, lambda address, anchor: "../" + address[5:] + anchor if address != "docs/c.md" else None)

        self.assertEqual(out, "[a](../a.md#x) [b](https://example.invalid/) [c](docs/c.md)")

    def test_title(self) -> None:
        """
        A page's title is the front matter's, else its first heading.
        """
        self.assertEqual(links.title_of("---\ntitle: Named\n---\n# Heading\n", "f"), "Named")
        self.assertEqual(links.title_of("text\n# Heading {#id}\n", "f"), "Heading")
        self.assertEqual(links.title_of("none", "f"), "f")


class TestXref(unittest.TestCase):
    """
    The Markdown extension for links by dotted name.
    """

    def test_placeholder(self) -> None:
        """
        A link by dotted name becomes a placeholder for the build to fill.
        """
        import markdown

        out = markdown.markdown("See [`make`][pkg.core.make].", extensions=["mkdocs_api.xref"])

        self.assertIn('data-xref="pkg.core.make"', out)
        self.assertIn("<code>make</code>", out)

    def test_defined_reference_is_left_alone(self) -> None:
        """
        A reference defined in the page is an ordinary link.
        """
        import markdown

        out = markdown.markdown("See [x][pkg.a].\n\n[pkg.a]: https://example.invalid/", extensions=["mkdocs_api.xref"])

        self.assertIn('href="https://example.invalid/"', out)
        self.assertNotIn("data-xref", out)


class TestHeadingText(unittest.TestCase):
    """
    Names in headings must not turn into emphasis.
    """

    def test_dunder_is_escaped(self) -> None:
        """
        `__init__` is written with its underscores escaped.
        """
        self.assertEqual(render.heading_text("__init__"), "\\_\\_init\\_\\_")

    def test_id_escaped_only_when_needed(self) -> None:
        """
        An ordinary id is left alone, so MkDocs finds it.
        """
        self.assertEqual(render.id_text("mkdocs_api.index.locate"), "mkdocs_api.index.locate")
        self.assertEqual(render.id_text("pkg.C.__init__"), "pkg.C.\\_\\_init\\_\\_")

    def test_renders_as_text_with_an_id(self) -> None:
        """
        The heading keeps its text and its anchor.
        """
        import markdown

        out = markdown.markdown("### " + render.heading_text("__init__") + " {#" + render.id_text("pkg.C.__init__") + "}", extensions=["attr_list"])

        self.assertEqual(out, '<h3 id="pkg.C.__init__">__init__</h3>')


class TestWindowsLineEndings(unittest.TestCase):
    """
    Files saved with Windows line endings read the same.
    """

    def test_sections_found(self) -> None:
        """
        A stray carriage return on blank lines must not stop the dedent.
        """
        source = b'def f():\r\n    """\r\n    S.\r\n\r\n    Args:\r\n        x: the x\r\n    """\r\n'
        module = python.read_module(source, "m")
        section = module.members[0].doc.sections[0]

        self.assertEqual((section.name, section.entries), ("Args", [("x", "the x")]))


class TestSeeAlso(unittest.TestCase):
    """
    The See also section.
    """

    def test_entries(self) -> None:
        """
        Entries are a target and an optional description.
        """
        doc = docstring.parse("S.\n\nSee also:\n    docs/a-b.md: The guide\n    pkg.core.make\n")

        self.assertEqual(doc.sections[0].entries, [("docs/a-b.md", "The guide"), ("pkg.core.make", "")])

    def test_rendered_as_a_list(self) -> None:
        """
        The renderer writes each entry as a bullet.
        """
        module = python.read_module(b'def f():\n    """\n    S.\n\n    See also:\n        x\n    """\n', "m")
        module.members[0].doc.sections[0].entries = [("[A](a.md)", "about a")]
        text = render.module_page(module, "class", "m.py")

        self.assertIn('<p class="api-label">see also</p>\n\n- [A](a.md) \u2014 about a', text)


class TestBacklinks(unittest.TestCase):
    """
    The list of pages that link to a symbol.
    """

    def test_rendered(self) -> None:
        """
        A symbol with links in shows a labelled list.
        """
        module = python.read_module(SOURCE, "pkg.sample")
        module.members[3].linked_from = [{"title": "The guide", "href": "../guide.md"}]
        text = render.module_page(module, "class", "pkg/sample.py")

        self.assertIn('<p class="api-label">pages that link here</p>\n\n- [The guide](../guide.md)', text)


class TestIndex(unittest.TestCase):
    """
    Where symbols are, and the symbol list.
    """

    def setUp(self) -> None:
        """
        Read the sample.
        """
        self.module = python.read_module(SOURCE, "pkg.sample")

    def test_locate_by_class(self) -> None:
        """
        With a page per class, a method is on its class's page.
        """
        where = index.locate(self.module, "class", "api")

        self.assertEqual(where["pkg.sample.Thing.grow"], "api/pkg.sample.Thing.md")
        self.assertEqual(where["pkg.sample.helper"], "api/pkg.sample.md")

    def test_locate_by_module(self) -> None:
        """
        With a page per module, everything is on the module's page.
        """
        where = index.locate(self.module, "module", "api")

        self.assertEqual(set(where.values()), {"api/pkg.sample.md"})

    def test_roles(self) -> None:
        """
        Roles follow the python domain's names.
        """
        roles = dict(index.entries(self.module))

        self.assertEqual(roles["pkg.sample"], "module")
        self.assertEqual(roles["pkg.sample.Thing"], "class")
        self.assertEqual(roles["pkg.sample.Thing.grow"], "method")
        self.assertEqual(roles["pkg.sample.Thing.size"], "attribute")
        self.assertEqual(roles["pkg.sample.LIMIT"], "data")
        self.assertEqual(roles["pkg.sample.helper"], "function")

    def test_inventory_round_trip(self) -> None:
        """
        What is written can be read back, with the shorthand expanded.
        """
        data = inventory.write([("pkg.sample.helper", "function", "api/pkg.sample/#$")], "T", "1")

        self.assertTrue(data.startswith(b"# Sphinx inventory version 2\n# Project: T\n"))
        self.assertEqual(inventory.read(data), [("pkg.sample.helper", "function", "api/pkg.sample/#pkg.sample.helper")])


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
