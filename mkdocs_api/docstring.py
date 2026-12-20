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


def entries(lines:list[str]) -> list[tuple[str, str]]:
    """
    Read the entries of a section such as `Args`.

    A line at the section's own indent that looks like `name: text` starts an
    entry. Any more indented line, or a line that does not look like an
    entry, continues the one before it (a hanging indent).

    Args:
        lines: the section's lines, dedented

    Returns:
        (name, description) pairs in order.
    """
    ret = []
    base = None

    for line in lines:
        if line.strip() == "":
            if ret and (not ret[-1][1].endswith("\n\n")):
                ret[-1] = (ret[-1][0], ret[-1][1] + "\n\n")
        else:
            if base is None:
                base = indent_of(line)

            match = ENTRY.match(line.strip())

            if (indent_of(line) <= base) and match:
                ret.append((match.group(1), match.group(2)))
            elif ret:
                name, text = ret[-1]
                joiner = ""

                if text and (not text.endswith("\n\n")):
                    joiner = " "

                ret[-1] = (name, text + joiner + line.strip())

    return [(name, text.strip()) for name, text in ret]


def parse(raw:str) -> Doc:
    """
    Read a doc comment.

    Args:
        raw: the text between the quotes, as written

    Returns:
        The doc: summary, body and sections.
    """
    text = inspect.cleandoc(raw)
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

        doc.sections.append(section)

    return doc
