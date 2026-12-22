"""
Finding and rewriting links in Markdown text. No MkDocs in here.
"""
import re

XREF = re.compile(r"\[[^\[\]]+\]\[((?:[a-z]+/)?[A-Za-z_][\w.]*)\]")
"""
A link to a symbol by dotted name.
"""

MD_LINK = re.compile(r"\]\(([^)\s#]+\.md)(#[^)\s]*)?\)")
"""
The address part of a Markdown link to a Markdown file, with an optional
anchor.
"""

FENCE = re.compile(r"^\s*(```|~~~)")
"""
The start or end of a fenced code block.
"""


def outside_code(text:str) -> list[str]:
    """
    Pick out the lines of Markdown that are not in a fenced code block.

    Args:
        text: Markdown

    Returns:
        The lines outside fences.
    """
    ret = []
    inside = False

    for line in text.split("\n"):
        if FENCE.match(line):
            inside = not inside
        elif not inside:
            ret.append(line)

    return ret


def xrefs_in(text:str) -> list[str]:
    """
    Find the symbols a text links to by dotted name.

    Args:
        text: Markdown

    Returns:
        The names, in order, with repeats.
    """
    return XREF.findall("\n".join(outside_code(text)))


def file_links_in(text:str) -> list[tuple[str, str]]:
    """
    Find the Markdown files a text links to.

    Args:
        text: Markdown

    Returns:
        (address, anchor) pairs, where the anchor includes its `#` or is an
        empty string.
    """
    found = MD_LINK.findall("\n".join(outside_code(text)))

    return [(address, anchor) for address, anchor in found]


def rewrite_file_links(text:str, resolve) -> str:
    """
    Rewrite the addresses of links to Markdown files, outside code.

    Args:
        text: Markdown
        resolve: a function from (address, anchor) to a new address with its
            anchor, or None to leave the link as it is

    Returns:
        The text with the links rewritten.
    """
    def one(match) -> str:
        """
        Rewrite one link.
        """
        new = resolve(match.group(1), match.group(2) or "")
        ret = match.group(0)

        if new is not None:
            ret = "](" + new + ")"

        return ret

    out = []
    inside = False

    for line in text.split("\n"):
        if FENCE.match(line):
            inside = not inside
            out.append(line)
        elif inside:
            out.append(line)
        else:
            out.append(MD_LINK.sub(one, line))

    return "\n".join(out)


def title_of(text:str, fallback:str) -> str:
    """
    Find a page's title in its Markdown: the front matter's `title`, else the
    first heading.

    Args:
        text: the page's Markdown source
        fallback: what to use if there is neither

    Returns:
        The title.
    """
    ret = fallback
    front = re.match(r"\A---\r?\n(.*?)\r?\n---", text, re.DOTALL)
    title = None

    if front:
        title = re.search(r"(?m)^title:\s*(.+?)\s*$", front.group(1))

    if title:
        ret = title.group(1).strip("\"'")
    else:
        heading = re.search(r"(?m)^#\s+(.+?)\s*(?:\{.*\})?\s*$", text)

        if heading:
            ret = heading.group(1)

    return ret
