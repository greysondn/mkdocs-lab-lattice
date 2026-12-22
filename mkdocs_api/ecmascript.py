"""
Reading JavaScript and TypeScript source into the model, with tree-sitter.

A signature is shown as it is written in the source. Types come from
TypeScript's annotations, and in JavaScript from the `{Type}` of a JSDoc tag.
"""
import tree_sitter_javascript
import tree_sitter_typescript
from mkdocs.plugins import get_plugin_logger
from tree_sitter import Language
from tree_sitter import Node
from tree_sitter import Parser

from mkdocs_api import jsdoc
from mkdocs_api import syntax
from mkdocs_api.model import Doc
from mkdocs_api.model import Param
from mkdocs_api.model import Symbol

LOG = get_plugin_logger("api")
"""
Where messages go.
"""

JAVASCRIPT = Language(tree_sitter_javascript.language())
"""
The JavaScript grammar, which reads JSX too.
"""

LANGUAGES = {
    ".js":  JAVASCRIPT,
    ".jsx": JAVASCRIPT,
    ".mjs": JAVASCRIPT,
    ".cjs": JAVASCRIPT,
    ".ts":  Language(tree_sitter_typescript.language_typescript()),
    ".mts": Language(tree_sitter_typescript.language_typescript()),
    ".cts": Language(tree_sitter_typescript.language_typescript()),
    ".tsx": Language(tree_sitter_typescript.language_tsx()),
}
"""
The grammar for each file suffix that is read here.
"""

FUNCTION_VALUES = (
    "arrow_function",
    "function_expression",
    "generator_function",
)
"""
Values that make a variable or a field a function.
"""

FUNCTIONS = (
    "function_declaration",
    "generator_function_declaration",
    "function_signature",
)
"""
Statements that declare a function.
"""

METHODS = (
    "method_definition",
    "method_signature",
    "abstract_method_signature",
)
"""
Members that are methods.
"""

FIELDS = (
    "public_field_definition",
    "field_definition",
    "property_signature",
)
"""
Members that are fields.
"""

CONTAINER_KINDS = {
    "class_declaration":          "class",
    "abstract_class_declaration": "class",
    "class":                      "class",
    "interface_declaration":      "interface",
    "enum_declaration":           "enum",
    "internal_module":            "namespace",
    "module":                     "namespace",
}
"""
The kind of symbol for each node that holds others.
"""


def wrapper_body(node:Node) -> Node|None:
    """
    Find the body of a function that is called where it is written, the
    `(function () { ... })();` that keeps a script's names to itself.

    Args:
        node: an expression

    Returns:
        The function's body, or None if the expression is something else.
    """
    ret:Node|None = None
    inner:Node = node
    was_called:bool = False

    # Peel off the parentheses, the call and a leading `!` or `void`.
    while (
        inner.type in (
            "call_expression",
            "parenthesized_expression",
            "unary_expression",
        )
    ):
        if (inner.type == "call_expression"):
            was_called = True
            inner = inner.child_by_field_name("function")
        elif (inner.type == "unary_expression"):
            inner = inner.child_by_field_name("argument")
        else:
            inner = inner.named_children[-1]

    if ((was_called) and (inner.type in FUNCTION_VALUES)):
        body:Node|None = inner.child_by_field_name("body")

        if ((body is not None) and (body.type == "statement_block")):
            ret = body

    return ret


class Reader:
    """
    Reads one file. It holds what every step needs: the source and the
    anchors already given out.
    """

    def __init__(self, source:bytes) -> None:
        """
        Start on a file.

        Args:
            source: the file's bytes, with Unix line endings
        """
        self.source:bytes = source
        self.used:set[str] = set()

    def field(self, node:Node, name:str) -> str|None:
        """
        Get the source text of one of a node's fields.

        Args:
            node: the node
            name: the field's name in the grammar

        Returns:
            The text, or None if the node has no such field.
        """
        ret:str|None = None
        child:Node|None = node.child_by_field_name(name)

        if (child is not None):
            ret = syntax.text(child, self.source)

        return ret

    def type_of(self, node:Node, name:str) -> str|None:
        """
        Get a type annotation, without its colon.

        Args:
            node: the node that has it
            name: the field it is in

        Returns:
            The type, or None.
        """
        ret:str|None = self.field(node, name)

        if (ret is not None):
            ret = ret.lstrip(":").strip()

        return ret

    def doc_of(self, outer:Node) -> tuple[Doc|None, dict[str, str]]:
        """
        Read the doc comment before a statement or member.

        Args:
            outer: the whole statement, `export` and all

        Returns:
            The doc, or None, and the types its tags gave.
        """
        ret:tuple[Doc|None, dict[str, str]] = (None, {})
        comment:Node|None = syntax.comment_before(outer, self.source)

        if (comment is not None):
            # The file's own comment is not also the first thing's.
            top:Node|None = syntax.module_comment(
                outer.parent,
                self.source,
                ("import_statement",),
            )

            if ((outer.parent.type != "program") or (top != comment)):
                ret = jsdoc.parse(syntax.text(comment, self.source))

        return ret

    def head(self, outer:Node, end:Node|None) -> str:
        """
        Write a declaration as it is written, up to where its body starts.

        Args:
            outer: the whole statement
            end: the body, or None to take the whole statement

        Returns:
            The signature.
        """
        stop:int = outer.end_byte

        if (end is not None):
            stop = end.start_byte

        written:str = self.source[outer.start_byte:stop].decode("utf-8")
        written = written.rstrip().removesuffix("=>").rstrip().rstrip(";")

        return syntax.dedent(written, outer.start_point[1])

    def symbol(
        self,
        kind:str,
        name:str,
        path:str,
        node:Node,
        doc:Doc|None,
        code:str,
    ) -> Symbol:
        """
        Make a symbol.

        Args:
            kind: what it is
            name: its name as written
            path: the dotted path of what holds it
            node: the node that spans it
            doc: its doc comment, or None
            code: its signature

        Returns:
            The symbol.
        """
        return Symbol(
            kind=kind,
            name=name,
            path=syntax.unique(path, name, self.used),
            line=node.start_point[0] + 1,
            end_line=node.end_point[0] + 1,
            doc=doc,
            code=code,
        )

    def param_of(self, node:Node, types:dict[str, str]) -> Param:
        """
        Read one parameter.

        Args:
            node: a child of a parameter list
            types: the types the doc comment gave

        Returns:
            The parameter.
        """
        pattern:Node = node
        annotation:str|None = None
        default:str|None = None
        star:str = ""

        # TypeScript wraps a parameter; JavaScript does not.
        if (node.type in ("required_parameter", "optional_parameter")):
            pattern = node.child_by_field_name("pattern") or node
            annotation = self.type_of(node, "type")
            default = self.field(node, "value")
        elif (node.type == "assignment_pattern"):
            pattern = node.child_by_field_name("left")
            default = self.field(node, "right")
        else:
            pattern = node

        name:str = syntax.text(pattern, self.source)

        if (pattern.type == "rest_pattern"):
            star = "..."
            name = name.removeprefix("...")

        name = " ".join(name.split())

        return Param(
            name=name,
            annotation=annotation or types.get(name),
            default=default,
            star=star,
        )

    def function(
        self,
        kind:str,
        name:str,
        path:str,
        outer:Node,
        node:Node,
    ) -> Symbol:
        """
        Read a function or method.

        Args:
            kind: `function` or `method`
            name: its name
            path: the dotted path of what holds it
            outer: the whole statement or member
            node: the node that has the parameters

        Returns:
            The symbol.
        """
        doc, types = self.doc_of(outer)
        body:Node|None = node.child_by_field_name("body")
        ret:Symbol = self.symbol(
            kind,
            name,
            path,
            outer,
            doc,
            self.head(outer, body),
        )
        parameters:Node|None = node.child_by_field_name("parameters")

        # An arrow function of one name has no parentheses.
        if (parameters is not None):
            ret.params = [
                self.param_of(child, types)
                for child in parameters.named_children
                if (child.type not in ("comment", "decorator"))
            ]
        elif (node.child_by_field_name("parameter") is not None):
            ret.params = [
                self.param_of(node.child_by_field_name("parameter"), types)
            ]
        else:
            ret.params = []

        ret.returns = self.type_of(node, "return_type") or types.get("")
        ret.is_async = any(child.type == "async" for child in node.children)

        return ret

    def container(
        self,
        path:str,
        outer:Node,
        node:Node,
        name:str,
    ) -> Symbol:
        """
        Read a class, interface, enum or namespace and what it holds.

        Args:
            path: the dotted path of what holds it
            outer: the whole statement
            node: the declaration
            name: its name

        Returns:
            The symbol, with its members.
        """
        kind:str = CONTAINER_KINDS[node.type]
        body:Node|None = node.child_by_field_name("body")
        doc, _ = self.doc_of(outer)
        ret:Symbol = self.symbol(
            kind,
            name,
            path,
            outer,
            doc,
            self.head(outer, body),
        )

        if (body is None):
            ret.members = []
        elif (kind == "namespace"):
            ret.members = self.statements(body, ret.path)
        elif (kind == "enum"):
            ret.members = self.enum_members(body, ret.path)
        else:
            ret.members = self.members(body, ret.path)

        return ret

    def enum_members(self, body:Node, path:str) -> list[Symbol]:
        """
        Read the names of an enum.

        Args:
            body: the enum's body
            path: the enum's dotted path

        Returns:
            A variable for each name.
        """
        ret:list[Symbol] = []

        for node in body.named_children:
            if (node.type != "comment"):
                name:str = (
                    self.field(node, "name") or
                    syntax.text(node, self.source)
                )
                doc, _ = self.doc_of(node)
                ret.append(
                    self.symbol(
                        "variable",
                        name,
                        path,
                        node,
                        doc,
                        self.head(node, None),
                    )
                )

        return ret

    def members(self, body:Node, path:str) -> list[Symbol]:
        """
        Read the members of a class or interface.

        Args:
            body: its body
            path: its dotted path

        Returns:
            The symbols, in source order.
        """
        ret:list[Symbol] = []

        for node in body.named_children:
            if (node.type in METHODS):
                name:str = (
                    self.field(node, "name") or
                    syntax.text(node, self.source)
                )
                ret.append(self.function("method", name, path, node, node))

                if (name == "constructor"):
                    ret += self.promoted(node, path)
            elif (node.type in FIELDS):
                ret.append(self.class_field(node, path))
            else:
                # A comment, an index signature or a static block.
                pass

        return ret

    def promoted(self, constructor:Node, path:str) -> list[Symbol]:
        """
        Read the fields that a TypeScript constructor declares in its
        parameters, such as `private app: App`.

        Args:
            constructor: the constructor
            path: the class's dotted path

        Returns:
            A variable for each.
        """
        ret:list[Symbol] = []
        parameters:Node = constructor.child_by_field_name("parameters")

        for node in parameters.named_children:
            declares:bool = any(
                child.type in ("accessibility_modifier", "readonly")
                for child in node.children
            )

            if (declares):
                symbol:Symbol = self.symbol(
                    "variable",
                    self.field(node, "pattern"),
                    path,
                    node,
                    None,
                    self.head(node, None),
                )
                symbol.annotation = self.type_of(node, "type")
                ret.append(symbol)

        return ret

    def class_field(self, node:Node, path:str) -> Symbol:
        """
        Read a field. One whose value is a function is a method.

        Args:
            node: the member
            path: the dotted path of what holds it

        Returns:
            The symbol.
        """
        name:str = self.field(node, "name") or self.field(node, "property")
        value:Node|None = node.child_by_field_name("value")
        ret:Symbol|None = None

        if ((value is not None) and (value.type in FUNCTION_VALUES)):
            ret = self.function("method", name, path, node, value)
        else:
            doc, _ = self.doc_of(node)
            ret = self.symbol(
                "variable",
                name,
                path,
                node,
                doc,
                self.head(node, None),
            )
            ret.annotation = self.type_of(node, "type")

        return ret

    def variables(self, outer:Node, node:Node, path:str) -> list[Symbol]:
        """
        Read a `const`, `let` or `var`. Imports by `require` and names taken
        apart from another value are not shown.

        Args:
            outer: the whole statement
            node: the declaration
            path: the dotted path of what holds it

        Returns:
            A symbol for each name.
        """
        ret:list[Symbol] = []
        keyword:str = syntax.text(node.children[0], self.source)

        for each in node.named_children:
            if (each.type == "variable_declarator"):
                name:str = self.field(each, "name")
                value:Node|None = each.child_by_field_name("value")
                written:str = ""

                if (value is not None):
                    written = syntax.text(value, self.source)

                if (
                    (each.child_by_field_name("name").type != "identifier") or
                    (written.startswith("require("))
                ):
                    # Not something this file defines.
                    pass
                elif (
                    (value is not None) and
                    (value.type in FUNCTION_VALUES)
                ):
                    ret.append(
                        self.function("function", name, path, outer, value)
                    )
                elif ((value is not None) and (value.type == "class")):
                    ret.append(self.container(path, outer, value, name))
                else:
                    doc, _ = self.doc_of(outer)
                    code:str = "{} {}".format(
                        keyword,
                        syntax.dedent(
                            syntax.text(each, self.source),
                            outer.start_point[1],
                        ),
                    )

                    # Alone in its statement, it is shown with its `export`.
                    if (len(node.named_children) == 1):
                        code = self.head(outer, None)

                    # A long value is cut to its first line.
                    if ("\n" in code):
                        code = code.split("\n")[0] + " ..."

                    symbol:Symbol = self.symbol(
                        "variable", name, path, outer, doc, code,
                    )
                    symbol.annotation = self.type_of(each, "type")
                    ret.append(symbol)

        return ret

    def statements(self, parent:Node, path:str) -> list[Symbol]:
        """
        Read the declarations of a file or a namespace. Imports and code that
        only runs are not shown.

        Args:
            parent: a `program` or `statement_block` node
            path: the dotted path of what holds them

        Returns:
            The symbols, in source order.
        """
        ret:list[Symbol] = []

        for outer in parent.named_children:
            ret += self.statement(outer, outer, path)

        return ret

    def statement(self, outer:Node, node:Node, path:str) -> list[Symbol]:
        """
        Read one statement.

        Args:
            outer: the whole statement, which the doc comment is before
            node: the statement or what is wrapped in it
            path: the dotted path of what holds it

        Returns:
            What it declares, which may be nothing.
        """
        ret:list[Symbol] = []

        if (node.type == "export_statement"):
            inner:Node|None = node.child_by_field_name("declaration")

            if (inner is not None):
                ret = self.statement(outer, inner, path)
        elif (node.type in ("ambient_declaration", "expression_statement")):
            for inner in node.named_children:
                body:Node|None = wrapper_body(inner)

                # What a wrapper holds is what the file holds.
                if (body is not None):
                    ret += self.statements(body, path)
                elif (inner.type != "assignment_expression"):
                    ret += self.statement(outer, inner, path)
        elif (node.type in FUNCTIONS):
            name:str = self.field(node, "name")
            ret = [self.function("function", name, path, outer, node)]
        elif (
            (node.type in CONTAINER_KINDS) and
            (node.child_by_field_name("name") is not None)
        ):
            name = self.field(node, "name").strip("\"'")
            ret = [self.container(path, outer, node, name)]
        elif (node.type == "type_alias_declaration"):
            doc, _ = self.doc_of(outer)
            ret = [
                self.symbol(
                    "type",
                    self.field(node, "name"),
                    path,
                    outer,
                    doc,
                    self.head(outer, None),
                )
            ]
        elif (node.type in ("lexical_declaration", "variable_declaration")):
            ret = self.variables(outer, node, path)
        else:
            # An import, a comment or code that runs.
            pass

        return ret


def read_module(source:bytes, name:str, suffix:str) -> Symbol:
    """
    Read a JavaScript or TypeScript module.

    A file the grammar cannot read all of is warned about, and what could be
    read is returned.

    Args:
        source: the file's bytes
        name: the module's dotted name, such as `package.module`
        suffix: the file's suffix, which says which grammar reads it

    Returns:
        The module symbol, holding everything in the file.
    """
    # Windows line endings would leave a stray carriage return on every line.
    source = source.replace(b"\r\n", b"\n")
    root:Node = Parser(LANGUAGES[suffix]).parse(source).root_node
    reader:Reader = Reader(source)
    comment:Node|None = syntax.module_comment(
        root,
        source,
        ("import_statement",),
    )
    doc:Doc|None = None

    if (root.has_error):
        LOG.warning("%s: not all of it could be read", name)

    if (comment is not None):
        doc, _ = jsdoc.parse(syntax.text(comment, source))

    ret:Symbol = Symbol(
        kind="module",
        name=name,
        path=name,
        line=1,
        end_line=root.end_point[0] + 1,
        doc=doc,
        members=reader.statements(root, name),
    )

    return ret
