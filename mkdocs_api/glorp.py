"""
Reading Glorp source into the model, with tree-sitter.

Glorp is shaped much as Python is, with its doc comments in the same places
and the same style, so what comes out reads as a Python module's does. The
grammar is an extra of this package, and may not be installed.
"""
from mkdocs.plugins import get_plugin_logger
from tree_sitter import Language
from tree_sitter import Node
from tree_sitter import Parser

from mkdocs_api import docstring
from mkdocs_api import python
from mkdocs_api.model import Doc
from mkdocs_api.model import Param
from mkdocs_api.model import Symbol

try:
    import tree_sitter_glorp
except ImportError:
    tree_sitter_glorp = None

LOG = get_plugin_logger("api")
"""
Where messages go.
"""

SUFFIX:str = ".glorp"
"""
What a Glorp file's name ends with.
"""


def available() -> bool:
    """
    Say whether Glorp can be read.

    Returns:
        Whether the grammar is installed.
    """
    return tree_sitter_glorp is not None


def doc_of(node:Node, source:bytes) -> Doc|None:
    """
    Read the doc comment that is directly inside a node.

    A module, a class's body, a function's body and a field each hold their
    own.

    Args:
        node: the node
        source: the whole file

    Returns:
        The doc, or None if it has none.
    """
    ret:Doc|None = None

    for child in node.named_children:
        if ((ret is None) and (child.type == "doc_comment")):
            # The three quotes at each end are not part of what is said.
            ret = docstring.parse(python.text(child, source)[3:-3])

    return ret


def field_text(node:Node, name:str, source:bytes) -> str|None:
    """
    Get the source text of one of a node's fields.

    Args:
        node: the node
        name: the field's name in the grammar
        source: the whole file

    Returns:
        The text, or None if the node has no such field.
    """
    ret:str|None = None
    child:Node|None = node.child_by_field_name(name)

    if (child is not None):
        ret = python.text(child, source)

    return ret


def read_variable(
    node:Node,
    source:bytes,
    path:str,
    decorators:list[str],
) -> Symbol:
    """
    Read a variable, a constant or a class's field.

    Args:
        node: a declaration or definition node with a name
        source: the whole file
        path: the dotted path of the thing that holds it
        decorators: its decorators, without the `@`

    Returns:
        The symbol.
    """
    name:str = field_text(node, "name", source)
    value:str|None = field_text(node, "value", source)

    if (value is not None):
        value = python.first_line(value)

    ret:Symbol = Symbol(
        kind="variable",
        name=name,
        path=path + "." + name,
        line=node.start_point[0] + 1,
        end_line=node.end_point[0] + 1,
        doc=doc_of(node, source),
        annotation=field_text(node, "type", source),
        value=value,
        decorators=decorators,
    )

    return ret


def read_function(
    node:Node,
    source:bytes,
    path:str,
    in_class:bool,
    decorators:list[str],
) -> Symbol:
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
    name:str = field_text(node, "name", source)
    params:list[Param] = []
    kind:str = "function"

    for child in node.child_by_field_name("parameters").named_children:
        if (child.type == "parameter"):
            params.append(
                Param(
                    name=field_text(child, "name", source),
                    annotation=field_text(child, "type", source),
                )
            )

    if (in_class):
        kind = "method"

    ret:Symbol = Symbol(
        kind=kind,
        name=name,
        path=path + "." + name,
        line=node.start_point[0] + 1,
        end_line=node.end_point[0] + 1,
        doc=doc_of(node.child_by_field_name("body"), source),
        params=params,
        returns=field_text(node, "return_type", source),
        decorators=decorators,
    )

    return ret


def read_class(
    node:Node,
    source:bytes,
    path:str,
    decorators:list[str],
) -> Symbol:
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
    name:str = field_text(node, "name", source)
    body:Node = node.child_by_field_name("body")
    bases:str|None = field_text(node, "bases", source)
    full:str = path + "." + name

    if (bases is not None):
        bases = bases.strip("()")

    ret:Symbol = Symbol(
        kind="class",
        name=name,
        path=full,
        line=node.start_point[0] + 1,
        end_line=node.end_point[0] + 1,
        doc=doc_of(body, source),
        bases=bases,
        decorators=decorators,
        members=read_block(body, source, full, True),
    )

    return ret


def read_block(
    parent:Node,
    source:bytes,
    path:str,
    in_class:bool,
) -> list[Symbol]:
    """
    Read the definitions of a module or class body. Imports are not shown.

    Args:
        parent: a `source_file` or `class_body` node
        source: the whole file
        path: the dotted path of the thing that holds them
        in_class: whether this is a class body, so functions are methods

    Returns:
        The symbols, in source order.
    """
    ret:list[Symbol] = []
    variables:tuple[str, ...] = (
        "variable_declaration",
        "constant_declaration",
        "field_definition",
    )

    for node in parent.named_children:
        decorators:list[str] = []

        # Decorators sit around the definition they are of.
        if (node.type in ("decorated_definition", "decorated_member")):
            decorators = [
                python.text(child, source).lstrip("@").strip()
                for child in node.named_children
                if (child.type == "decorator")
            ]
            node = node.child_by_field_name("definition")

        if (node.type == "function_definition"):
            ret.append(
                read_function(node, source, path, in_class, decorators)
            )
        elif (node.type == "class_definition"):
            ret.append(read_class(node, source, path, decorators))
        elif (node.type in variables):
            ret.append(read_variable(node, source, path, decorators))
        else:
            # An import, a comment or the doc comment of what holds these.
            pass

    return ret


def read_module(source:bytes, name:str) -> Symbol:
    """
    Read a Glorp module.

    A file the grammar cannot read all of is warned about, and what could be
    read is returned.

    Args:
        source: the file's bytes
        name: the module's dotted name, such as `package.module`

    Returns:
        The module symbol, holding everything in the file.
    """
    # Windows line endings would leave a stray carriage return on every line.
    source = source.replace(b"\r\n", b"\n")
    parser:Parser = Parser(Language(tree_sitter_glorp.language()))
    root:Node = parser.parse(source).root_node

    if (root.has_error):
        LOG.warning("%s: not all of it could be read as Glorp", name)

    ret:Symbol = Symbol(
        kind="module",
        name=name,
        path=name,
        line=1,
        end_line=root.end_point[0] + 1,
        doc=doc_of(root, source),
        members=read_block(root, source, name, False),
    )

    return ret
