"""
Who wrote each symbol, from blame on the source file. A symbol is credited
for every line it spans, so a long function shows all its contributors.
"""
import json
from pathlib import Path

from mkdocs_api.model import Symbol
from mkdocs_provenance import attribution
from mkdocs_provenance import blame


def walk(symbol:Symbol) -> list[Symbol]:
    """
    List a symbol and everything under it.

    Args:
        symbol: any symbol

    Returns:
        The symbol, then its members, depth first.
    """
    ret = [symbol]

    for member in symbol.members:
        ret += walk(member)

    return ret


def symbols_by(module:Symbol, path:Path, pattern:str, people:dict) -> dict[str, dict]|None:
    """
    Work out who wrote each symbol of a module.

    Args:
        module: the module symbol
        path: the source file
        pattern: a regular expression for the names that are models
        people: the project's people, from `attribution.people_of`

    Returns:
        A dict from dotted path to the result of `attribution.who_wrote`, or
        None if the file has no history (it is not tracked, or git is not
        there).
    """
    hashes = blame.blame_file(path)
    ret = None

    if hashes is not None:
        details = blame.commits(path.parent, sorted(set(hashes)))
        ret = {}

        for each in walk(module):
            run = hashes[each.line - 1:each.end_line]
            ret[each.path] = attribution.who_wrote(run, details, pattern, people)

    return ret


def trailer(entries:dict[str, dict], icons:dict) -> str:
    """
    Write the data a page's script reads to put provenance icons on headings.

    Args:
        entries: the result of `symbols_by`
        icons: the icon settings

    Returns:
        Markdown to put at the end of a page: a JSON script.
    """
    payload = json.dumps({"entries": entries, "icons": icons}).replace("<", "\\u003c")

    return '\n<script type="application/json" class="api-provenance">{}</script>\n'.format(payload)
