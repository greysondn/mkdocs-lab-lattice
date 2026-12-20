"""
Reading a Glorp project's annotations into the model: classes, variables and
functions that are described in a YAML file and have no source of their own.

Glorp reads the files (`glorp.documented`); this shapes what it says as the
pages of a Glorp module, one module for each namespace.
"""
import logging
from pathlib import Path

from mkdocs_api import docstring
from mkdocs_api.model import Doc
from mkdocs_api.model import Param
from mkdocs_api.model import Section
from mkdocs_api.model import Symbol

try:
    from glorp import documented
except ImportError:
    documented = None

LOG:logging.Logger = logging.getLogger("mkdocs.plugins.api")
"""
Where warnings go.
"""


def available() -> bool:
    """
    Say whether annotations can be read.

    Returns:
        True when a Glorp that reads them is installed.
    """
    return documented is not None


def read_modules(path:Path) -> list[Symbol]:
    """
    Read an annotation file, and what it includes.

    Args:
        path: the file

    Returns:
        A module symbol for each namespace. What has no namespace is under
        the file's name.
    """
    ret:list[Symbol] = []

    for namespace, held in documented.read(path).items():
        name:str = namespace or path.stem
        members:list[Symbol] = [
            read_class(each, name) for each in held["classes"]
        ]
        members += [read_value(each, name) for each in held["variables"]]
        members += [
            read_function(each, name, "function")
            for each in held["functions"]
        ]
        ret.append(Symbol(kind="module", name=name, path=name, members=members))

    return ret


def read_class(held:dict, under:str) -> Symbol:
    """
    Shape one class.

    Args:
        held: the class, as Glorp read it
        under: the dotted path of what holds it

    Returns:
        The class symbol, with its fields and then its methods.
    """
    path:str = "{}.{}".format(under, held["name"])
    members:list[Symbol] = [read_value(each, path) for each in held["fields"]]
    members += [
        read_function(each, path, "method") for each in held["methods"]
    ]
    ret:Symbol = Symbol(
        kind="class",
        name=held["name"],
        path=path,
        doc=doc_of(held["doc"], [], {}),
        bases=", ".join(held["extends"]) or None,
        members=members,
    )

    return ret


def read_value(held:dict, under:str) -> Symbol:
    """
    Shape a field or a variable.

    Args:
        held: it, as Glorp read it
        under: the dotted path of what holds it

    Returns:
        The variable symbol.
    """
    ret:Symbol = Symbol(
        kind="variable",
        name=held["name"],
        path="{}.{}".format(under, held["name"]),
        annotation=held["type"],
        doc=doc_of(held["doc"], placed(held["places"]), {}),
    )

    return ret


def read_function(held:dict, under:str, kind:str) -> Symbol:
    """
    Shape a function or a method.

    Args:
        held: it, as Glorp read it
        under: the dotted path of what holds it
        kind: `function` or `method`

    Returns:
        The symbol.
    """
    facts:list[str] = placed(held["places"])
    registers:list[str] = [
        "`{}` in `{}`".format(each["name"], each["register"])
        for each in held["args"]
        if each["register"]
    ]
    returns:dict|None = held["returns"]

    if returns and returns["register"]:
        registers.append("the result in `{}`".format(returns["register"]))

    if registers:
        facts.append("Registers: {}.".format(", ".join(registers)))

    if held["convention"]:
        facts.append("Convention: `{}`.".format(held["convention"]))

    said:dict[str, str] = {
        each["name"]: each["doc"] for each in held["args"] if each["doc"]
    }
    ret:Symbol = Symbol(
        kind=kind,
        name=held["name"],
        path="{}.{}".format(under, held["name"]),
        params=[
            Param(name=each["name"], annotation=each["type"])
            for each in held["args"]
        ],
        returns=returns["type"] if returns else None,
        doc=doc_of(held["doc"], facts, said),
    )

    return ret


def placed(places:list[dict]) -> list[str]:
    """
    Write where something is, a line for each release that says.

    Args:
        places: the places, as Glorp read them

    Returns:
        The lines.
    """
    ret:list[str] = []

    for place in places:
        line:str = "At `0x{:X}`".format(place["address"])

        if place["bank"]:
            line += " in `{}`".format(place["bank"])

        if place["length"]:
            line += ", {} {}".format(
                place["length"],
                "byte" if place["length"] == 1 else "bytes",
            )

        if place["release"]:
            line += " ({})".format(place["release"])

        ret.append(line + ".")

    return ret


def doc_of(text:str|None, facts:list[str], args:dict[str, str]) -> Doc|None:
    """
    Put what a person wrote together with what the entry itself says.

    Args:
        text: the doc as written, or None
        facts: lines about where it is and how it is called
        args: what is said of an argument in its own entry, by name

    Returns:
        The doc, or None when there is nothing to show.
    """
    ret:Doc|None = None

    if text or facts or args:
        ret = docstring.parse(text) if text else Doc(raw="")
        ret.body = "\n\n".join(part for part in [ret.body, *facts] if part)
        wanted:dict[str, str] = dict(args)

        for section in ret.sections:
            if section.name == "Args":
                for name, _ in section.entries:
                    wanted.pop(name, None)

        if wanted:
            found:list[Section] = [
                each for each in ret.sections if each.name == "Args"
            ]

            if not found:
                found = [Section(name="Args")]
                ret.sections.insert(0, found[0])

            found[0].entries += list(wanted.items())

    return ret
