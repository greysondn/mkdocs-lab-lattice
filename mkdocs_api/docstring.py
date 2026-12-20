"""
Reading a doc comment written in Google style.
"""
import inspect
import re
import textwrap

from mkdocs_api.model import Doc
from mkdocs_api.model import Section

SECTION = re.compile(r"^([A-Z][A-Za-z ]*):\s*$")
"""
A line that starts a section: a capitalised heading and a colon, at the left
edge.
"""

ENTRY = re.compile(r"^(\*{0,2}[\w.]+)\s*(?:\([^)]*\))?\s*:\s*(.*)$")
"""
An entry in a section like `Args`: `name: description`. A type in brackets
after the name is allowed and ignored, because types come from type hints.
"""

SEE_ENTRY = re.compile(r"^(\S+?)(?::\s+(.*))?$")
"""
An entry of a `See also` section: a target, then optionally a colon and a
description. The target has no spaces, so it can be the path to a page or a
dotted name.
"""

SEE_ALSO = ("See also", "See Also")
"""
Names of the section that points at other documentation.
"""

ENTRY_SECTIONS = ("Args", "Arguments", "Parameters", "Raises", "Attributes")
"""
Sections made of `name: description` entries.
"""


def indent_of(line:str) -> int:
    """
    Count the spaces a line starts with.

    Args:
        line: the line

    Returns:
        The number of leading spaces.
    """
    return len(line) - len(line.lstrip(" "))


def entries(lines:list[str], pattern=ENTRY) -> list[tuple[str, str]]:
    """
    Read the entries of a section such as `Args`.

    A line at the section's own indent that looks like `name: text` starts an
    entry. Any more indented line, or a line that does not look like an
    entry, continues the one before it (a hanging indent). The continuation
    keeps its lines, and any indentation beyond the hanging indent, so a long
    description with paragraphs or a list is not squashed into one line.

    Args:
        lines: the section's lines, dedented
        pattern: what an entry looks like

    Returns:
        (name, description) pairs in order.
    """
    found = []
    base = None

    for line in lines:
        if line.strip() == "":
            if found:
                found[-1][2].append("")
        else:
            if base is None:
                base = indent_of(line)

            match = pattern.match(line.strip())

            if (indent_of(line) <= base) and match:
                found.append([match.group(1), match.group(2) or "", []])
            elif found:
                found[-1][2].append(line)

    ret = []

    for name, first, rest in found:
        more = textwrap.dedent("\n".join(rest)).strip("\n")
        ret.append((name, "\n".join(each for each in (first, more) if each != "")))

    return ret


def parse(raw:str) -> Doc:
    """
    Read a doc comment.

    Args:
        raw: the text between the quotes, as written

    Returns:
        The doc: summary, body and sections.
    """
    text = inspect.cleandoc(raw.replace("\r\n", "\n"))
    head = []
    sections = []
    current = None

    for number, line in enumerate(text.split("\n")):
        match = SECTION.match(line)

        if (number > 0) and match:
            current = (match.group(1), [])
            sections.append(current)
        elif current is None:
            head.append(line)
        else:
            current[1].append(line)

    paragraphs = "\n".join(head).strip().split("\n\n", 1)
    doc = Doc(raw=text)
    doc.summary = " ".join(paragraphs[0].split())

    if len(paragraphs) > 1:
        doc.body = paragraphs[1].strip()

    for name, lines in sections:
        section = Section(name=name)
        section.text = textwrap.dedent("\n".join(lines)).strip()

        if name in ENTRY_SECTIONS:
            section.entries = entries(textwrap.dedent("\n".join(lines)).split("\n"))
        elif name in SEE_ALSO:
            section.entries = entries(textwrap.dedent("\n".join(lines)).split("\n"), SEE_ENTRY)

        doc.sections.append(section)

    return doc
