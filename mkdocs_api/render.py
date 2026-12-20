"""
Turning the model into a page of Markdown. The renderer knows nothing about
the language the symbols came from.
"""
from mkdocs_api.model import Doc
from mkdocs_api.model import Param
from mkdocs_api.model import Symbol

UNKNOWN = "Unknown"
"""
The type shown when there is no type hint, as pyright calls it.
"""

LITERAL_SECTIONS = ("Example", "Examples")
"""
Sections whose text is shown as it is, in a preformatted block.
"""

WIDTH = 72
"""
Past this many characters a signature is wrapped, one parameter per line.
"""

IMPLICIT = ("self", "cls")
"""
First parameters of a method that are not given a type.
"""


def cell(value:str) -> str:
    """
    Make text safe for a table cell.

    Args:
        value: any text

    Returns:
        The text on one line, with pipes escaped.
    """
    return " ".join(value.split()).replace("|", "\\|")


def param_text(param:Param) -> str:
    """
    Write one parameter as it appears in a signature.

    Args:
        param: the parameter

    Returns:
        For example `*args`, `by: int` or `size: int = 3`.
    """
    ret = param.star + param.name

    if param.annotation is not None:
        ret = ret + ": " + param.annotation

    if param.default is not None:
        joiner = "="

        if param.annotation is not None:
            joiner = " = "

        ret = ret + joiner + param.default

    return ret


def signature(symbol:Symbol) -> str:
    """
    Write a symbol's signature as source code.

    Args:
        symbol: a class, function, method or variable

    Returns:
        The line or lines of code.
    """
    ret = symbol.name
    prefix = "".join("@" + each + "\n" for each in symbol.decorators)

    if symbol.kind == "class":
        ret = "class " + symbol.name

        if symbol.bases:
            ret = ret + "(" + symbol.bases + ")"
    elif symbol.kind in ("function", "method"):
        keyword = "def "

        if symbol.is_async:
            keyword = "async def "

        parts = [param_text(each) for each in symbol.params]
        tail = ""

        if symbol.returns is not None:
            tail = " -> " + symbol.returns

        ret = keyword + symbol.name + "(" + ", ".join(parts) + ")" + tail

        if len(ret) > WIDTH:
            inner = ",\n".join("    " + each for each in parts)
            ret = keyword + symbol.name + "(\n" + inner + "\n)" + tail
    else:
        if symbol.annotation is not None:
            ret = ret + ": " + symbol.annotation

        if symbol.value is not None:
            ret = ret + " = " + symbol.value

    return prefix + ret


def params_table(symbol:Symbol, doc:Doc|None) -> list[str]:
    """
    Write the table of a function's parameters.

    The names and types come from the signature. The descriptions come from
    the `Args` section. A name in `Args` that is not in the signature is
    still listed.

    Args:
        symbol: a function or method
        doc: its doc comment, or None

    Returns:
        Lines of Markdown, or an empty list if there is nothing to show.
    """
    described = {}

    if doc is not None:
        for section in doc.sections:
            if section.name in ("Args", "Arguments", "Parameters"):
                described.update({name.lstrip("*"): text for name, text in section.entries})

    rows = []
    seen = set()

    for index, param in enumerate(symbol.params):
        if param.name == "":
            continue

        seen.add(param.name)

        if (index == 0) and (symbol.kind == "method") and (param.name in IMPLICIT):
            continue

        hint = param.annotation or UNKNOWN
        rows.append((param.star + param.name, hint, described.get(param.name, "")))

    for name, text in described.items():
        if name not in seen:
            rows.append((name, UNKNOWN, text))

    ret = []

    if rows:
        ret = ["| Name | Type | Description |", "| --- | --- | --- |"]
        ret += ["| `{}` | `{}` | {} |".format(name, hint, cell(text)) for name, hint, text in rows]

    return ret


def doc_lines(symbol:Symbol) -> list[str]:
    """
    Write a symbol's documentation.

    Args:
        symbol: any symbol

    Returns:
        Lines of Markdown: the summary, the body, then the sections.
    """
    doc = symbol.doc
    ret = []

    if doc is not None:
        if doc.summary:
            ret += [doc.summary, ""]

        if doc.body:
            ret += [doc.body, ""]

    if symbol.kind in ("function", "method"):
        table = params_table(symbol, doc)

        if table:
            ret += table + [""]

    if doc is not None:
        for section in doc.sections:
            ret += section_lines(symbol, section)

    return ret


def section_lines(symbol:Symbol, section) -> list[str]:
    """
    Write one section of a doc comment, other than the parameters.

    Args:
        symbol: the symbol it belongs to
        section: the section

    Returns:
        Lines of Markdown.
    """
    ret = []
    name = section.name

    if name in ("Args", "Arguments", "Parameters"):
        pass
    elif name in ("Returns", "Return", "Yields"):
        hint = symbol.returns or UNKNOWN
        ret = ["**{}** `{}`".format(name, hint), "", section.text, ""]
    elif name == "Raises":
        ret = ["**Raises**", ""]
        ret += ["- `{}`: {}".format(each, cell(text)) for each, text in section.entries]
        ret += [""]
    elif name in LITERAL_SECTIONS:
        ret = ["**{}**".format(name), "", "```", section.text, "```", ""]
    elif section.entries:
        ret = ["**{}**".format(name), ""]
        ret += ["- `{}`: {}".format(each, cell(text)) for each, text in section.entries]
        ret += [""]
    else:
        ret = ["**{}**".format(name), "", section.text, ""]

    return ret


def symbol_lines(symbol:Symbol, level:int) -> list[str]:
    """
    Write a symbol and everything it holds.

    Args:
        symbol: any symbol
        level: the heading level for it

    Returns:
        Lines of Markdown.
    """
    hashes = "#" * min(level, 6)
    ret = ["{} {} {{#{}}}".format(hashes, symbol.name, symbol.path), ""]
    ret += ["```python", signature(symbol), "```", ""]
    ret += doc_lines(symbol)

    for member in symbol.members:
        ret += symbol_lines(member, level + 1)

    return ret


def page(module:Symbol, title:str|None = None) -> str:
    """
    Write the page for a module.

    Args:
        module: the module symbol
        title: the page's heading, or None to use the module's name

    Returns:
        The page, as Markdown. Each symbol's heading carries its dotted path
        as its anchor, for attr_list.
    """
    heading = title or module.name
    ret = ["# {} {{#{}}}".format(heading, module.path), ""]
    ret += doc_lines(module)

    for member in module.members:
        ret += symbol_lines(member, 2)

    return "\n".join(ret).rstrip("\n") + "\n"
