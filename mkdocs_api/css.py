"""
Reading CSS into the model, with tree-sitter.

What a stylesheet defines is its rules, its custom properties and its
animations. A doc comment is a `/** */` comment before one of them.
"""
import tree_sitter_css
from mkdocs.plugins import get_plugin_logger
from tree_sitter import Language
from tree_sitter import Node
from tree_sitter import Parser

from mkdocs_api import jsdoc
from mkdocs_api import syntax
from mkdocs_api.model import Doc
from mkdocs_api.model import Symbol

LOG = get_plugin_logger("api")
"""
Where messages go.
"""

LANGUAGE = Language(tree_sitter_css.language())
"""
The CSS grammar.
"""

SUFFIX:str = ".css"
"""
What a stylesheet's name ends with.
"""

PREAMBLES = ("import_statement", "charset_statement", "namespace_statement")
"""
Statements that take no doc comment.
"""


def one_line(written:str) -> str:
    """
    Put a selector or a prelude on one line.

    Args:
        written: the source text

    Returns:
        The text with each run of space made one space.
    """
    return " ".join(written.split())


class Reader:
    """
    Reads one stylesheet.
    """

    def __init__(self, source:bytes, name:str) -> None:
        """
        Start on a file.

        Args:
            source: the file's bytes, with Unix line endings
            name: the module's dotted name
        """
        self.source:bytes = source
        self.name:str = name
        self.used:set[str] = set()
        self.found:list[Symbol] = []
        self.top:Node|None = None

    def doc_of(self, node:Node) -> Doc|None:
        """
        Read the doc comment before a node.

        Args:
            node: a rule, a declaration or an at-rule

        Returns:
            The doc, or None.
        """
        ret:Doc|None = None
        comment:Node|None = syntax.comment_before(node, self.source)

        if ((comment is not None) and (comment != self.top)):
            ret, _ = jsdoc.parse(syntax.text(comment, self.source))

        return ret

    def add(
        self,
        kind:str,
        name:str,
        node:Node,
        code:str,
        around:list[str],
    ) -> None:
        """
        Record one thing the stylesheet defines.

        Args:
            kind: `rule`, `variable` or `keyframes`
            name: the selector, property or animation name
            node: the node that spans it
            code: its source, without what surrounds it
            around: the preludes of the blocks it is inside, outermost first
        """
        # Put it back inside what it was written in, so it reads rightly.
        for prelude in reversed(around):
            inner:str = "\n".join("    " + line for line in code.split("\n"))
            code = prelude + " {\n" + inner + "\n}"

        self.found.append(
            Symbol(
                kind=kind,
                name=name,
                path=syntax.unique(self.name, name, self.used),
                line=node.start_point[0] + 1,
                end_line=node.end_point[0] + 1,
                doc=self.doc_of(node),
                code=code,
            )
        )

    def source_of(self, node:Node) -> str:
        """
        Get a node's source, moved to the left edge.

        Args:
            node: the node

        Returns:
            The text.
        """
        return syntax.dedent(
            syntax.text(node, self.source),
            node.start_point[1],
        )

    def rule(self, node:Node, around:list[str]) -> None:
        """
        Read a rule, and the custom properties it sets.

        Args:
            node: a `rule_set`
            around: the preludes of the blocks it is inside
        """
        selector:str = ""
        block:Node|None = None

        for child in node.named_children:
            if (child.type == "selectors"):
                selector = one_line(syntax.text(child, self.source))
            elif (child.type == "block"):
                block = child
            else:
                # A comment between the two.
                pass

        self.add("rule", selector, node, self.source_of(node), around)

        if (block is not None):
            for child in block.named_children:
                if (child.type == "declaration"):
                    name:str = syntax.text(
                        child.named_children[0],
                        self.source,
                    )

                    if (name.startswith("--")):
                        self.add(
                            "variable",
                            name,
                            child,
                            self.source_of(child),
                            around + [selector],
                        )
                elif (child.type == "rule_set"):
                    self.rule(child, around + [selector])
                else:
                    # A comment, or an at-rule inside a rule.
                    pass

    def walk(self, parent:Node, around:list[str]) -> None:
        """
        Read the statements of a stylesheet or of an at-rule's block.

        Args:
            parent: the `stylesheet` or a `block`
            around: the preludes of the blocks they are inside
        """
        for node in parent.named_children:
            if (node.type == "rule_set"):
                self.rule(node, around)
            elif (node.type == "keyframes_statement"):
                title:str = ""

                for child in node.named_children:
                    if (child.type == "keyframes_name"):
                        title = syntax.text(child, self.source)

                self.add(
                    "keyframes",
                    title,
                    node,
                    self.source_of(node),
                    around,
                )
            elif (node.type not in PREAMBLES):
                # `@media`, `@supports` and the like hold rules of their own.
                for child in node.named_children:
                    if (child.type == "block"):
                        head:str = self.source[
                            node.start_byte:child.start_byte
                        ].decode("utf-8")
                        self.walk(child, around + [one_line(head)])
            else:
                # An import or the like.
                pass


def read_module(source:bytes, name:str) -> Symbol:
    """
    Read a stylesheet.

    A file the grammar cannot read all of is warned about, and what could be
    read is returned.

    Args:
        source: the file's bytes
        name: the module's dotted name

    Returns:
        The module symbol, holding everything in the file.
    """
    # Windows line endings would leave a stray carriage return on every line.
    source = source.replace(b"\r\n", b"\n")
    root:Node = Parser(LANGUAGE).parse(source).root_node
    reader:Reader = Reader(source, name)
    doc:Doc|None = None

    if (root.has_error):
        LOG.warning("%s: not all of it could be read as CSS", name)

    reader.top = syntax.module_comment(root, source, PREAMBLES)

    if (reader.top is not None):
        doc, _ = jsdoc.parse(syntax.text(reader.top, source))

    reader.walk(root, [])

    ret:Symbol = Symbol(
        kind="module",
        name=name,
        path=name,
        line=1,
        end_line=root.end_point[0] + 1,
        doc=doc,
        members=reader.found,
    )

    return ret
