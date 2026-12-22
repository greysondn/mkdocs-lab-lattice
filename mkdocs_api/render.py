"""
Turning the model into a page of Markdown. The renderer knows nothing about
the language the symbols came from.
"""
import html
import posixpath
import re

from mkdocs_api import index
from mkdocs_api.docstring import SEE_ALSO
from mkdocs_api.model import CONTAINERS
from mkdocs_api.model import Doc
from mkdocs_api.model import Param
from mkdocs_api.model import Symbol

UNKNOWN = "Unknown"
"""
The type shown when there is no type hint, as pyright calls it.
"""

LITERAL_SECTIONS = ("Example", "Examples", "Other rules")
"""
Sections whose text is shown as it is, in a preformatted block.
"""

WIDTH = 72
"""
Past this many characters a signature is wrapped, one parameter per line.
"""

NOTHING = (None, "None", "void", "Promise<void>")
"""
Return types that are not worth a part of their own.
"""

GROUPS = (
    ("Classes", ("class",)),
    ("Interfaces", ("interface",)),
    ("Enums", ("enum",)),
    ("Namespaces", ("namespace",)),
    ("Functions", ("function",)),
    ("Types", ("type",)),
    ("Variables", ("variable",)),
    ("Rules", ("rule",)),
    ("Animations", ("keyframes",)),
)
"""
The parts of a module's page, in order, and the kinds in each.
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
    if symbol.code is not None:
        return symbol.code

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


ARGS_NAMES = ("Args", "Arguments", "Parameters")
"""
Names of the section that describes parameters.
"""

RETURN_NAMES = ("Returns", "Return", "Yields")
"""
Names of the section that describes what comes back.
"""


def label(text:str) -> list[str]:
    """
    Write the small label that opens a part of an entry, like `args`.

    Args:
        text: the label

    Returns:
        Lines of Markdown.
    """
    return ['<p class="api-label">' + html.escape(text, quote=False) + "</p>", ""]


def block(head:str, text:str) -> list[str]:
    """
    Write one entry of an `args`, `returns` or `raises` part: a line naming
    it, and under it a description of any length.

    Args:
        head: the line that names it, such as `by:int`
        text: the description, as Markdown, or an empty string

    Returns:
        Lines of Markdown.
    """
    ret = ['<div class="api-arg" markdown="1">', "", "`" + head + "`", ""]

    if text != "":
        ret += [text, ""]

    ret += ["</div>", ""]

    return ret


def params_lines(symbol:Symbol, doc:Doc|None) -> list[str]:
    """
    Write the parameters of a function: each one as `name:Type`, with its
    description under it.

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
            if section.name in ARGS_NAMES:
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
        rows.append((param.star + param.name + ":" + hint, described.get(param.name, "")))

    for name, text in described.items():
        if name not in seen:
            rows.append((name + ":" + UNKNOWN, text))

    ret = []

    if rows:
        ret = label("args")

        for head, text in rows:
            ret += block(head, text)

    return ret


def returns_lines(symbol:Symbol, text:str) -> list[str]:
    """
    Write what a function gives back.

    Args:
        symbol: a function or method
        text: the description from the `Returns` section, or an empty string

    Returns:
        Lines of Markdown.
    """
    return label("returns") + block(symbol.returns or UNKNOWN, text)


def doc_lines(symbol:Symbol) -> list[str]:
    """
    Write a symbol's documentation.

    Args:
        symbol: any symbol

    Returns:
        Lines of Markdown: the summary, the body, the parameters, then the
        other sections in the order they were written.
    """
    doc = symbol.doc
    ret = []

    if doc is not None:
        if doc.summary:
            ret += [doc.summary, ""]

        if doc.body:
            ret += [doc.body, ""]

    function = symbol.kind in ("function", "method")

    if function:
        ret += params_lines(symbol, doc)

    named = doc is not None and any(each.name in RETURN_NAMES for each in doc.sections)

    if function and (not named) and (symbol.returns not in NOTHING):
        ret += returns_lines(symbol, "")

    if doc is not None:
        for section in doc.sections:
            ret += section_lines(symbol, section)

    if symbol.linked_from:
        ret += label("pages that link here")
        ret += ["- [{}]({})".format(each["title"], each["href"]) for each in symbol.linked_from]
        ret.append("")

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

    if name in ARGS_NAMES:
        pass
    elif name in RETURN_NAMES:
        ret = returns_lines(symbol, section.text)
    elif name in SEE_ALSO:
        ret = label("see also")

        for link, text in section.entries:
            line = "- " + link

            if text != "":
                line = line + " \u2014 " + cell(text)

            ret.append(line)

        ret.append("")
    elif name in LITERAL_SECTIONS:
        ret = label(name) + ["```", section.text, "```", ""]
    elif section.entries:
        ret = label(name)

        for each, text in section.entries:
            ret += block(each, text)
    else:
        ret = label(name) + [section.text, ""]

    return ret


def first_sentence(text:str) -> str:
    """
    Cut a summary down to its first sentence, for a summary table.

    Args:
        text: a doc comment's summary

    Returns:
        The text up to and including the first full stop, question mark or
        exclamation mark that is followed by a space.
    """
    return re.split(r"(?<=[.!?])\s", text, maxsplit=1)[0]


def call_text(symbol:Symbol) -> str:
    """
    Write a symbol's name as it reads in a summary table: a function with
    the names of its parameters.

    Args:
        symbol: any symbol

    Returns:
        For example `grow(by)` or `Thing`.
    """
    ret = symbol.name

    if symbol.kind in ("function", "method"):
        names = []

        for index, param in enumerate(symbol.params):
            hidden = (index == 0) and (symbol.kind == "method") and (param.name in IMPLICIT)

            if (param.name != "") and (not hidden):
                names.append(param.star + param.name)

        ret = symbol.name + "(" + ", ".join(names) + ")"

    return ret


def summary_table(title:str, symbols:list[Symbol], href) -> list[str]:
    """
    Write a table of symbols with a line about each, to scan a page by.

    Args:
        title: the label above the table
        symbols: the symbols to list; they are shown in alphabetical order
        href: a function that gives the link target for a symbol

    Returns:
        Lines of Markdown, or an empty list if there are no symbols.
    """
    ret = []

    if symbols:
        ret = ["**{}**".format(title), "", "| Name | Description |", "| --- | --- |"]

        for symbol in sorted(symbols, key=lambda each: each.name.lower()):
            line = ""

            if symbol.doc is not None:
                line = cell(first_sentence(symbol.doc.summary))

            ret.append("| [`{}`]({}) | {} |".format(call_text(symbol), href(symbol), line))

        ret.append("")

    return ret


def fields_table(title:str, symbols:list[Symbol], href) -> list[str]:
    """
    Write a table of a schema's fields or definitions. Unlike other tables it
    keeps the order of the file.

    Args:
        title: the label above the table
        symbols: the fields or definitions
        href: a function that gives the link target for a symbol

    Returns:
        Lines of Markdown, or an empty list if there are no symbols.
    """
    ret:list[str] = []

    if (symbols):
        needed:bool = not symbols[0].definition
        head:str = "| Name | Type | Description |"
        rule:str = "| --- | --- | --- |"

        if (needed):
            head = "| Name | Type | Required | Description |"
            rule = "| --- | --- | --- | --- |"

        ret = ["**{}**".format(title), "", head, rule]

        for symbol in symbols:
            line:str = ""

            if (symbol.doc is not None):
                line = cell(first_sentence(symbol.doc.summary))

            row:list[str] = [
                "[`{}`]({})".format(cell(symbol.name), href(symbol)),
                "`{}`".format(cell(symbol.annotation or "any")),
            ]

            if (needed):
                row.append("yes" if symbol.required else "")

            row.append(line)
            ret.append("| " + " | ".join(row) + " |")

        ret.append("")

    return ret


def heading_text(name:str) -> str:
    """
    Escape a name so it reads as it is written in a heading or in its id.
    Without it `__init__` would be bold, and the id would be broken.

    Args:
        name: a symbol's name

    Returns:
        The name, with its underscores and asterisks escaped.
    """
    return name.replace("\\", "\\\\").replace("_", "\\_").replace("*", "\\*")


def id_text(path:str) -> str:
    """
    Write a dotted path as the id of a heading. Underscores are escaped only
    where they would turn into emphasis, which is where two run together,
    as in `__init__`. An escaped id is correct in the page but MkDocs reads
    it before the escapes are undone, so it reports links to it as broken
    (at the INFO level); an id with no escapes has no such problem.

    Args:
        path: a symbol's dotted path

    Returns:
        The path as it goes inside `{#...}`.
    """
    ret = path

    if "__" in path:
        ret = heading_text(path)

    return ret


def link_between(start:str, end:str) -> str:
    """
    Link from one generated page to another.

    Args:
        start: the dotted path of the page the link is on
        end: the dotted path of the page it leads to

    Returns:
        The relative address of the second page's source.
    """
    return posixpath.relpath(
        index.page("api", end),
        posixpath.dirname(index.page("api", start)),
    )


def rows_table(title:str, rows:list[dict]) -> list[str]:
    """
    Write a table of the modules and packages inside a package.

    Args:
        title: the label above the table
        rows: dicts with `name` (the dotted name), `summary` (a line about it,
            possibly empty)

    Returns:
        Lines of Markdown, or an empty list if there are no rows.
    """
    ret = []

    if rows:
        ret = ["**{}**".format(title), "", "| Name | Description |", "| --- | --- |"]

        for row in rows:
            holder, _, short = row["name"].rpartition(".")
            ret.append("| [`{}`]({}) | {} |".format(short, link_between(holder, row["name"]), cell(row["summary"])))

        ret.append("")

    return ret


def listing_lines(rows:list[dict]) -> list[str]:
    """
    Write the packages and modules a package holds.

    Args:
        rows: dicts with `name`, `kind` (`package` or `module`) and `summary`

    Returns:
        Lines of Markdown.
    """
    ret = rows_table("Packages", [each for each in rows if each["kind"] == "package"])
    ret += rows_table("Modules", [each for each in rows if each["kind"] == "module"])

    return ret


def package_page(name:str, rows:list[dict]) -> str:
    """
    Write the page for a package that has no module of its own.

    Args:
        name: the package's dotted name
        rows: what it holds, as for `listing_lines`

    Returns:
        The page, as Markdown.
    """
    ret = ["# {} {{#{}}}".format(heading_text(name), id_text(name)), "", '<p class="api-kind">package</p>', ""]
    ret += listing_lines(rows)

    return "\n".join(ret).rstrip("\n") + "\n"


def signature_block(symbol:Symbol) -> list[str]:
    """
    Write a symbol's signature as a plain code block.

    This is raw HTML, so the theme's code blocks (title bar, copy button,
    line numbers) do not decorate every signature.

    Args:
        symbol: any symbol

    Returns:
        Lines of Markdown.
    """
    code = html.escape(signature(symbol), quote=False)

    return ['<pre class="api-sig"><code>' + code + "</code></pre>", ""]


def kind_line(symbol:Symbol, source:str) -> list[str]:
    """
    Write the small line under a heading: what kind of thing it is, and where
    in the source it is.

    Args:
        symbol: any symbol
        source: the source file's path as it should be shown

    Returns:
        Lines of Markdown.
    """
    # Line 0 is for what was read from no line of a file.
    place:str = "{}:{}".format(source, symbol.line) if symbol.line else source
    where:str = html.escape(place, quote=False)
    ret:list[str] = [
        '<p class="api-kind">{} &middot; <span class="api-source">{}</span></p>'
        .format(symbol.kind, where),
        "",
    ]

    return ret


def entry_lines(symbol:Symbol, level:int, nested:bool, source:str) -> list[str]:
    """
    Write one symbol in full: heading, kind, signature, docs.

    Args:
        symbol: any symbol
        level: the heading level for it
        nested: whether to write what it holds, as entries one level down
        source: the source file's path as it should be shown

    Returns:
        Lines of Markdown.
    """
    hashes = "#" * min(level, 6)
    ret = ["{} {} {{#{}}}".format(hashes, heading_text(symbol.name), id_text(symbol.path)), ""]
    ret += kind_line(symbol, source)
    ret += signature_block(symbol)
    ret += doc_lines(symbol)

    if nested:
        for member in symbol.members:
            ret += entry_lines(member, level + 1, True, source)

    return ret


def of_kind(symbols:list[Symbol], *kinds:str) -> list[Symbol]:
    """
    Pick the symbols of some kinds.

    Args:
        symbols: any symbols
        kinds: the kinds to keep

    Returns:
        The symbols, in their order.
    """
    return [each for each in symbols if each.kind in kinds]


def module_page(module:Symbol, per:str, source:str, rows:list[dict]|None = None) -> str:
    """
    Write the page for a module.

    With `per` set to `class`, the module page holds its functions and
    variables in full and only lists its classes, each of which has a page of
    its own. With `module`, everything is on this page.

    Args:
        module: the module symbol
        per: `class` or `module`
        source: the source file's path as it should be shown
        rows: if this module is also a package, what it holds, as for
            `listing_lines`

    Returns:
        The page, as Markdown.
    """
    groups = [(title, of_kind(module.members, *kinds)) for title, kinds in GROUPS]

    def href(symbol:Symbol) -> str:
        """
        Link to a class's own page, or to a place on this page.
        """
        ret = "#" + symbol.path

        if (symbol.kind in CONTAINERS) and (per == "class"):
            ret = link_between(module.path, symbol.path)

        return ret

    ret = ["# {} {{#{}}}".format(heading_text(module.name), id_text(module.path)), ""]
    ret += kind_line(module, source)
    ret += doc_lines(module)
    ret += listing_lines(rows or [])

    if (module.kind == "schema"):
        groups = [
            ("Fields", [each for each in module.members if not each.definition]),
            ("Definitions", [each for each in module.members if each.definition]),
        ]

        for title, group in groups:
            ret += fields_table(title, group, href)

        for title, group in groups:
            # With a page per class, objects are written on their own.
            shown = [
                each for each in group
                if ((per == "module") or (each.kind not in CONTAINERS))
            ]

            if (shown):
                ret += ["## " + title, ""]

                for each in shown:
                    ret += entry_lines(each, 3, True, source)

        groups = []

    for title, group in groups:
        ret += summary_table(title, group, href)

    for title, group in groups:
        # With a page per class, what holds others is written there.
        holds = bool(group) and (group[0].kind in CONTAINERS)

        if group and ((not holds) or (per == "module")):
            ret += ["## " + title, ""]

            for each in group:
                ret += entry_lines(each, 3, holds, source)

    return "\n".join(ret).rstrip("\n") + "\n"


def class_page(cls:Symbol, module:Symbol, source:str) -> str:
    """
    Write the page for a class.

    Args:
        cls: the class symbol
        module: the module that holds it
        source: the source file's path as it should be shown

    Returns:
        The page, as Markdown: a link back, the signature and docs, tables of
        what it holds, then each member in full.
    """
    nested = of_kind(cls.members, *CONTAINERS)
    attributes = of_kind(cls.members, "variable", "type")
    methods = of_kind(cls.members, "function", "method")

    def href(symbol:Symbol) -> str:
        """
        Link to a place on this page.
        """
        return "#" + symbol.path

    ret = ["# {} {{#{}}}".format(heading_text(cls.name), id_text(cls.path)), ""]
    ret += kind_line(cls, source)
    ret += ["Module: [{}]({})".format(module.name, link_between(cls.path, module.path)), ""]
    ret += signature_block(cls)
    ret += doc_lines(cls)

    if (cls.kind == "object"):
        ret += fields_table("Fields", cls.members, href)
        nested, attributes, methods = [], [], []

        if (cls.members):
            ret += ["## Fields", ""]

            for each in cls.members:
                ret += entry_lines(each, 3, True, source)

    ret += summary_table("Classes", nested, href)
    ret += summary_table("Attributes", attributes, href)
    ret += summary_table("Methods", methods, href)

    for title, group in (("Classes", nested), ("Attributes", attributes), ("Methods", methods)):
        if group:
            ret += ["## " + title, ""]

            for each in group:
                ret += entry_lines(each, 3, True, source)

    return "\n".join(ret).rstrip("\n") + "\n"


def pages(module:Symbol, per:str, folder:str, source:str, extra:str = "", rows:list[dict]|None = None) -> dict[str, str]:
    """
    Write every page for a module.

    Args:
        module: the module symbol
        per: `class` for a page per class plus the module's own, or `module`
            for one page holding everything
        folder: the folder the pages go in, under the docs folder
        source: the source file's path as it should be shown
        extra: text to put at the end of every page
        rows: if the module is also a package, what it holds

    Returns:
        A dict from page path to Markdown.
    """
    ret = {index.page(folder, module.path): module_page(module, per, source, rows)}

    if per == "class":
        for each in of_kind(module.members, *CONTAINERS):
            ret[index.page(folder, each.path)] = class_page(each, module, source)

    return {page: text + extra for page, text in ret.items()}
