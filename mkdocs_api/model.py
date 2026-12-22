"""
The shared model: what every language's extractor fills in, and what the
renderer reads. Plain data, so it could be cached or written out.
"""
from dataclasses import dataclass
from dataclasses import field

CONTAINERS = ("class", "interface", "enum", "namespace", "object")
"""
The kinds that hold members, and can have a page of their own.
"""


@dataclass
class Param:
    """
    One parameter of a function.
    """

    name:str
    """
    The name, without any stars. Empty for a bare `*` or `/`.
    """

    annotation:str|None = None
    """
    The type hint as written, or None if there is none.
    """

    default:str|None = None
    """
    The default value as written, or None if there is none.
    """

    star:str = ""
    """
    `*` or `**` for a variadic parameter, `/` for the positional-only marker,
    otherwise an empty string.
    """


@dataclass
class Section:
    """
    One section of a doc comment, such as `Args` or `Returns`.
    """

    name:str
    """
    The heading as written, without the colon.
    """

    text:str = ""
    """
    The section's text, dedented.
    """

    entries:list[tuple[str, str]] = field(default_factory=list)
    """
    For sections of `name: description` entries, such as `Args` and `Raises`,
    the entries in order. Empty for the others.
    """


@dataclass
class Doc:
    """
    A doc comment, read.
    """

    raw:str
    """
    The text as written, cleaned of indentation. Kept so a renderer that can
    not do better can show it as it is.
    """

    summary:str = ""
    """
    The first paragraph.
    """

    body:str = ""
    """
    Everything between the summary and the first section, as Markdown.
    """

    sections:list[Section] = field(default_factory=list)
    """
    The sections, in order.
    """


@dataclass
class Symbol:
    """
    Something that has a name: a module, class, function, method or variable.
    """

    kind:str
    """
    `module`, `function`, `method`, `variable`, one of `CONTAINERS`, or
    `type`, `rule`, `keyframes`, `schema` or `field`.
    """

    name:str
    """
    The name as written, or the dotted name for a module.
    """

    path:str
    """
    The dotted path that identifies it: the anchor, the cross reference key
    and the entry in the symbol list.
    """

    line:int = 0
    """
    The first line, counted from 1.
    """

    end_line:int = 0
    """
    The last line.
    """

    doc:Doc|None = None
    """
    The doc comment, or None if there is none (so only a signature is shown).
    """

    params:list[Param] = field(default_factory=list)
    """
    A function's parameters.
    """

    returns:str|None = None
    """
    A function's return type hint, or None.
    """

    annotation:str|None = None
    """
    A variable's type hint, or None.
    """

    value:str|None = None
    """
    A variable's value as written, or None.
    """

    bases:str|None = None
    """
    A class's base list as written, or None.
    """

    code:str|None = None
    """
    The signature as the source writes it. None means the renderer writes one
    from the other fields, in Python's form.
    """

    decorators:list[str] = field(default_factory=list)
    """
    Decorators, as written, without the `@`.
    """

    is_async:bool = False
    """
    Whether a function is declared `async`.
    """

    required:bool = False
    """
    Whether a file has to have a schema's field.
    """

    definition:bool = False
    """
    Whether this is a schema's shared definition and not a field of the file.
    """

    members:list["Symbol"] = field(default_factory=list)
    """
    What it holds, in source order.
    """

    linked_from:list[dict] = field(default_factory=list)
    """
    The pages that link to it, as dicts with `title` and `href`. Filled in by
    the build after the model is read, not by an extractor.
    """
