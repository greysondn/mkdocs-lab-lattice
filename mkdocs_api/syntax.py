"""
What the readers of the brace languages share: getting source text out of a
tree, doc comments that sit before what they describe, and unique anchors.
"""
import re

from tree_sitter import Node

from mkdocs_api import jsdoc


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


def dedent(written:str, column:int) -> str:
    """
    Move source that started partway along a line back to the left edge.

    Args:
        written: the text of a node
        column: how far along its first line it started

    Returns:
        The text with that much indentation taken off its later lines.
    """
    lines:list[str] = written.split("\n")
    ret:list[str] = [lines[0]]

    for line in lines[1:]:
        spaces:int = len(line) - len(line.lstrip(" "))
        ret.append(line[min(spaces, column):])

    return "\n".join(ret)


def comment_before(node:Node, source:bytes) -> Node|None:
    """
    Find the doc comment that describes a node.

    Args:
        node: the node
        source: the whole file

    Returns:
        The comment just before it, or None if that is not a doc comment.
    """
    ret:Node|None = None
    before:Node|None = node.prev_named_sibling

    # A comment after code on the same line is about that line.
    if ((before is not None) and (before.type == "comment")):
        earlier:Node|None = before.prev_named_sibling
        trails:bool = (
            (earlier is not None) and
            (earlier.end_point[0] == before.start_point[0])
        )

        if ((jsdoc.is_doc(text(before, source))) and (not trails)):
            ret = before

    return ret


def module_comment(
    root:Node,
    source:bytes,
    preambles:tuple[str, ...],
) -> Node|None:
    """
    Find the doc comment that is about the whole file: the first thing in it,
    if it is tagged so, or is set apart from what follows, or is followed by
    something that takes no doc comment.

    Args:
        root: the file's top node
        source: the whole file
        preambles: the node types that take no doc comment

    Returns:
        The comment, or None.
    """
    ret:Node|None = None

    if (root.named_children):
        first:Node = root.named_children[0]

        if (
            (first.type == "comment") and
            (jsdoc.is_doc(text(first, source)))
        ):
            after:Node|None = first.next_named_sibling

            if (
                (after is None) or
                (jsdoc.is_about_module(text(first, source))) or
                (after.type in preambles) or
                (after.start_point[0] > (first.end_point[0] + 1))
            ):
                ret = first

    return ret


def unique(path:str, name:str, used:set[str]) -> str:
    """
    Make an anchor for a name. An anchor holds only letters, digits,
    underscores and dots, and no two are alike.

    Args:
        path: the dotted path of what holds it
        name: the name, or a selector
        used: the anchors already taken; the new one is added

    Returns:
        The dotted path.
    """
    part:str = name

    if (re.fullmatch(r"\w+", name) is None):
        part = re.sub(r"\W+", "_", name).strip("_") or "item"

    ret:str = path + "." + part
    count:int = 1

    while (ret in used):
        count += 1
        ret = "{}.{}_{}".format(path, part, count)

    used.add(ret)

    return ret
