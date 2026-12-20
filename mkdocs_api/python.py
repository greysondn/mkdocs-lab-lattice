"""
Reading Python source into the model, with tree-sitter.

Tree-sitter gives the syntax tree and nothing more. Deciding that a string
is a docstring, that it belongs to the thing above it, and what a parameter's
hint is, is done here.
"""
import tree_sitter_python
from tree_sitter import Language
from tree_sitter import Node
from tree_sitter import Parser

from mkdocs_api import docstring
from mkdocs_api.model import Param
from mkdocs_api.model import Symbol

LANGUAGE = Language(tree_sitter_python.language())
"""
The Python grammar.
"""

SPLATS = ("list_splat_pattern", "dictionary_splat_pattern")
"""
Node types for `*args` and `**kwargs`.
"""


def text(node:Node, source:bytes) -> str:
    """
    Get the source text of a node.

    Args:
        node: the node
        source: the whole file

    Returns:
        The node's text.
    """
    return source[node.start_byte:node.end_byte].decode("utf-8")


def string_of(node:Node, source:bytes) -> str|None:
    """
    Get the text of a plain string node.

    Args:
        node: any node
        source: the whole file

    Returns:
        The text between the quotes, or None if the node is not a string.
    """
    ret = None

    if node.type == "string":
        ret = "".join(
            text(child, source)
            for child in node.children
            if child.type == "string_content"
        )

    return ret


def statement_string(node:Node, source:bytes) -> str|None:
    """
    Get the string a statement consists of, if it is one.

    Args:
        node: a statement
        source: the whole file

    Returns:
        The string's text, or None if the statement is anything else.
    """
    ret = None

    if (node.type == "expression_statement") and node.named_children:
        ret = string_of(node.named_children[0], source)

    return ret


def param_of(node:Node, source:bytes) -> Param|None:
    """
    Read one entry of a parameter list.

    Args:
        node: a child of a `parameters` node
        source: the whole file

    Returns:
        The parameter, or None for punctuation.
    """
    ret = None
    kind = node.type

    if kind == "identifier":
        ret = Param(name=text(node, source))
    elif kind in SPLATS:
        raw = text(node, source)
        ret = Param(name=raw.lstrip("*"), star=raw[:len(raw) - len(raw.lstrip("*"))])
    elif kind == "keyword_separator":
        ret = Param(name="", star="*")
    elif kind == "positional_separator":
        ret = Param(name="", star="/")
    elif kind in ("typed_parameter", "default_parameter", "typed_default_parameter"):
        first = node.children[0]
        raw = text(first, source)
        stars = raw[:len(raw) - len(raw.lstrip("*"))]
        annotation = node.child_by_field_name("type")
        value = node.child_by_field_name("value")
        ret = Param(
            name=raw.lstrip("*"),
            star=stars,
            annotation=annotation and text(annotation, source),
            default=value and text(value, source),
        )

    return ret


def first_line(value:str) -> str:
    """
    Cut a value down to its first line, marking that it was cut.

    Args:
        value: source text

    Returns:
        The text, or its first line followed by `...`.
    """
    ret = value
    lines = value.split("\n")

    if len(lines) > 1:
        ret = lines[0] + " ..."

    return ret


def read_block(parent:Node, source:bytes, path:str, in_class:bool) -> list[Symbol]:
    """
    Read the statements of a module or class body.

    Args:
        parent: a `module` or `block` node
        source: the whole file
        path: the dotted path of the thing that holds them
        in_class: whether this is a class body, so functions are methods

    Returns:
        The symbols, in source order.
    """
    ret = []
    children = parent.named_children
    used = set()

    for index, node in enumerate(children):
        if index in used:
            continue

        decorators = []

        if node.type == "decorated_definition":
            decorators = [
                text(child, source).lstrip("@").strip()
                for child in node.named_children
                if child.type == "decorator"
            ]
            node = node.child_by_field_name("definition")

        if node.type == "function_definition":
            ret.append(read_function(node, source, path, in_class, decorators))
        elif node.type == "class_definition":
            ret.append(read_class(node, source, path, decorators))
        elif (node.type == "expression_statement") and node.named_children:
            inner = node.named_children[0]

            if inner.type == "assignment":
                symbol = read_variable(inner, source, path)

                if symbol is not None:
                    following = None

                    if (index + 1) < len(children):
                        following = statement_string(children[index + 1], source)

                    if following is not None:
                        symbol.doc = docstring.parse(following)
                        used.add(index + 1)

                    ret.append(symbol)

    return ret


def read_variable(node:Node, source:bytes, path:str) -> Symbol|None:
    """
    Read an assignment to a plain name.

    Args:
        node: an `assignment` node
        source: the whole file
        path: the dotted path of the thing that holds it

    Returns:
        The variable, or None if the left side is not a single name.
    """
    ret = None
    left = node.child_by_field_name("left")

    if (left is not None) and (left.type == "identifier"):
        name = text(left, source)
        annotation = node.child_by_field_name("type")
        value = node.child_by_field_name("right")
        ret = Symbol(
            kind="variable",
            name=name,
            path=path + "." + name,
            line=node.start_point[0] + 1,
            end_line=node.end_point[0] + 1,
            annotation=annotation and text(annotation, source),
            value=value and first_line(text(value, source)),
        )

    return ret


def body_doc(body:Node, source:bytes):
    """
    Read the docstring that is the first statement of a body.

    Args:
        body: a `block` or `module` node
        source: the whole file

    Returns:
        The doc, or None if the first statement is not a string.
    """
    ret = None

    if body.named_children:
        value = statement_string(body.named_children[0], source)

        if value is not None:
            ret = docstring.parse(value)

    return ret


def read_function(node:Node, source:bytes, path:str, in_class:bool, decorators:list[str]) -> Symbol:
    """
    Read a function or method.

    Args:
        node: a `function_definition` node
        source: the whole file
        path: the dotted path of the thing that holds it
        in_class: whether it is a method
        decorators: its decorators, without the `@`

    Returns:
        The symbol, with its parameters and return type.
    """
    name = text(node.child_by_field_name("name"), source)
    returns = node.child_by_field_name("return_type")
    body = node.child_by_field_name("body")
    parameters = node.child_by_field_name("parameters")
    params = []

    for child in parameters.named_children:
        param = param_of(child, source)

        if param is not None:
            params.append(param)

    kind = "function"

    if in_class:
        kind = "method"

    return Symbol(
        kind=kind,
        name=name,
        path=path + "." + name,
        line=node.start_point[0] + 1,
        end_line=node.end_point[0] + 1,
        doc=body_doc(body, source),
        params=params,
        returns=returns and text(returns, source),
        decorators=decorators,
        is_async=any(child.type == "async" for child in node.children),
    )


def read_class(node:Node, source:bytes, path:str, decorators:list[str]) -> Symbol:
    """
    Read a class and, inside it, everything it holds.

    Args:
        node: a `class_definition` node
        source: the whole file
        path: the dotted path of the thing that holds it
        decorators: its decorators, without the `@`

    Returns:
        The symbol, with its members.
    """
    name = text(node.child_by_field_name("name"), source)
    body = node.child_by_field_name("body")
    bases = node.child_by_field_name("superclasses")
    full = path + "." + name

    return Symbol(
        kind="class",
        name=name,
        path=full,
        line=node.start_point[0] + 1,
        end_line=node.end_point[0] + 1,
        doc=body_doc(body, source),
        bases=bases and text(bases, source).strip("()"),
        decorators=decorators,
        members=read_block(body, source, full, True),
    )


def read_module(source:bytes, name:str) -> Symbol:
    """
    Read a Python module.

    Args:
        source: the file's bytes
        name: the module's dotted name, such as `package.module`

    Returns:
        The module symbol, holding everything in the file.
    """
    # Windows line endings would leave a stray carriage return on every line.
    source = source.replace(b"\r\n", b"\n")
    tree = Parser(LANGUAGE).parse(source)
    root = tree.root_node
    members = read_block(root, source, name, False)

    # The first string of the file is the module's docstring, not a variable.
    doc = body_doc(root, source)

    return Symbol(
        kind="module",
        name=name,
        path=name,
        line=1,
        end_line=root.end_point[0] + 1,
        doc=doc,
        members=members,
    )
