"""
Reading a `/** */` doc comment, as JSDoc and TSDoc write them, into the model.
The same form is read in CSS.
"""
import re

from mkdocs_api.docstring import SEE_ALSO
from mkdocs_api.model import Doc
from mkdocs_api.model import Section

TAG = re.compile(r"^@(\w+)\s*(.*)$")
"""
A line that starts a tag.
"""

LINK = re.compile(r"\{@link(?:code|plain)?\s+([^}|\s]+)\s*\|?\s*([^}]*)\}")
"""
An inline `{@link target|text}`.
"""

MODULE_TAGS = ("module", "file", "fileoverview", "packageDocumentation")
"""
Tags that say a comment is about the whole file.
"""


def is_doc(comment:str) -> bool:
    """
    Say whether a comment is a doc comment.

    Args:
        comment: the comment as written

    Returns:
        Whether it opens with exactly two stars.
    """
    return (comment.startswith("/**")) and (not comment.startswith("/***"))


def is_about_module(comment:str) -> bool:
    """
    Say whether a comment is tagged as being about its whole file.

    Args:
        comment: the comment as written

    Returns:
        Whether it has one of the file tags.
    """
    return any("@" + tag in comment for tag in MODULE_TAGS)


def clean(comment:str) -> list[str]:
    """
    Strip a comment of its marks.

    Args:
        comment: the comment as written, `/**` to `*/`

    Returns:
        Its lines, without the margin of stars.
    """
    inner:str = comment[3:-2]
    ret:list[str] = [
        re.sub(r"^\s*\*(?!\*) ?", "", line).rstrip()
        for line in inner.split("\n")
    ]

    # The first line sits after the opening mark, not behind a star.
    ret[0] = ret[0].strip()

    return ret


def link_text(match:re.Match) -> str:
    """
    Write an inline link as Markdown.

    A web address is linked. A name is shown as code, since it may not be a
    symbol these pages have.

    Args:
        match: a match of `LINK`

    Returns:
        The Markdown.
    """
    target:str = match.group(1)
    text:str = match.group(2).strip()
    ret:str = "`" + (text or target) + "`"

    if ("://" in target):
        ret = "[{}]({})".format(text or target, target)

    return ret


def take_type(text:str) -> tuple[str|None, str]:
    """
    Split a leading `{Type}` off a tag's text. Braces may be nested.

    Args:
        text: what follows the tag

    Returns:
        The type, or None if there is none, and the rest.
    """
    found:str|None = None
    rest:str = text
    depth:int = 0

    if (text.startswith("{") and (not text.startswith("{@"))):
        for i, mark in enumerate(text):
            if (mark == "{"):
                depth += 1
            elif (mark == "}"):
                depth -= 1
            else:
                # Anything else is part of the type.
                pass

            if ((depth == 0) and (found is None)):
                found = text[1:i]
                rest = text[i + 1:].lstrip()

    return (found, rest)


def undash(text:str) -> str:
    """
    Drop the hyphen that separates a name from its description.

    Args:
        text: the description

    Returns:
        The description alone.
    """
    return re.sub(r"^-\s+", "", text.strip())


def split_tags(lines:list[str]) -> tuple[list[str], list[tuple[str, str]]]:
    """
    Separate a comment's description from its tags.

    Args:
        lines: the comment's lines, cleaned

    Returns:
        The description's lines, and (tag, text) for each tag. A tag's text
        keeps its lines.
    """
    head:list[str] = []
    tags:list[list] = []

    for line in lines:
        match = TAG.match(line.strip())

        if (match is not None):
            tags.append([match.group(1), [match.group(2)]])
        elif (tags):
            tags[-1][1].append(line)
        else:
            head.append(line)

    ret = (head, [(name, "\n".join(body).strip()) for name, body in tags])

    return ret


def add_to(doc:Doc, name:str) -> Section:
    """
    Find a doc's section of some name, making it if it is not there.

    Args:
        doc: the doc
        name: the section's heading

    Returns:
        The section.
    """
    ret:Section|None = None

    for section in doc.sections:
        if (section.name == name):
            ret = section

    if (ret is None):
        ret = Section(name=name)
        doc.sections.append(ret)

    return ret


def read_tag(doc:Doc, tag:str, text:str, types:dict[str, str]) -> None:
    """
    Record one tag on a doc.

    Args:
        doc: the doc so far
        tag: the tag's name, without the `@`
        text: what follows it
        types: where to note the `{Type}` of a parameter or of the return
               value (under an empty name)
    """
    kind, rest = take_type(text)

    if (tag in ("param", "arg", "argument", "typeParam", "template")):
        name, _, described = rest.replace("\n", " \n", 1).partition(" ")

        # `[name=default]` marks a parameter that may be left out.
        name = name.strip("[]").split("=")[0]
        title:str = "Args"

        if (tag in ("typeParam", "template")):
            title = "Type parameters"

        add_to(doc, title).entries.append((name, undash(described)))

        if (kind is not None):
            types[name] = kind
    elif (tag in ("returns", "return")):
        add_to(doc, "Returns").text = undash(rest)

        if (kind is not None):
            types[""] = kind
    elif (tag in ("throws", "exception")):
        name = kind
        described = rest

        if (name is None):
            name, _, described = rest.partition(" ")

        add_to(doc, "Raises").entries.append(
            (name or "Error", undash(described))
        )
    elif (tag == "see"):
        target, _, described = rest.partition(" ")

        # Only a page or a dotted name can be linked by the build.
        if (("://" not in target) and ("." in target) and ("{" not in target)):
            add_to(doc, SEE_ALSO[0]).entries.append(
                (target.rstrip(":"), undash(described))
            )
        else:
            section = add_to(doc, "See")
            section.text = (section.text + "\n\n" + rest).strip()
    elif (tag == "example"):
        lines:list[str] = [
            line for line in rest.split("\n")
            if (not line.strip().startswith("```"))
        ]
        section = add_to(doc, "Example")
        section.text = (section.text + "\n" + "\n".join(lines)).strip("\n")
    elif ((tag == "remarks") or (tag in MODULE_TAGS)):
        doc.body = (doc.body + "\n\n" + rest).strip()
    else:
        section = add_to(doc, tag.capitalize())
        section.text = (section.text + "\n\n" + rest).strip()


def parse(comment:str) -> tuple[Doc, dict[str, str]]:
    """
    Read a doc comment.

    Args:
        comment: the comment as written, `/**` to `*/`

    Returns:
        The doc, and the types its tags gave: by parameter name, with the
        return type under an empty name.
    """
    lines:list[str] = clean(comment)
    text:str = LINK.sub(link_text, "\n".join(lines).strip())
    head, tags = split_tags(text.split("\n"))
    paragraphs:list[str] = "\n".join(head).strip().split("\n\n", 1)
    doc:Doc = Doc(raw=text)
    types:dict[str, str] = {}

    doc.summary = " ".join(paragraphs[0].split())

    if (len(paragraphs) > 1):
        doc.body = paragraphs[1].strip()

    for tag, body in tags:
        read_tag(doc, tag, body, types)

    # A comment that is only a file tag has its text there instead.
    if ((doc.summary == "") and (doc.body != "")):
        doc.summary, _, doc.body = doc.body.partition("\n\n")

    return (doc, types)
