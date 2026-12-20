"""
Turning the configured menu into entries a template can draw. No MkDocs in
here: the page lookup is passed in, so it can be tested on its own.
"""
from collections.abc import Callable
from pathlib import PurePosixPath

EXTERNAL = ("http://", "https://", "mailto:", "/")
"""
What an address starts with when it is not a page of this site.
"""


def is_external(target:str) -> bool:
    """
    Tell whether a menu target is an address rather than a page path.

    Args:
        target: the value in the menu

    Returns:
        True for anything that starts with a scheme or a slash.
    """
    return target.startswith(EXTERNAL)


def covers(item_uri:str, current_uri:str) -> bool:
    """
    Tell whether a page item stands for the current page.

    A page stands for itself. An `index.md` that is not at the top of the
    docs also stands for every page in its folder, so a section's tab stays
    lit anywhere inside the section.

    Args:
        item_uri: the item's page, as a path under the docs folder
        current_uri: the page being built, in the same form

    Returns:
        True if the item should show as open.
    """
    ret = item_uri == current_uri
    path = PurePosixPath(item_uri)

    if (not ret) and (path.name == "index.md") and (path.parent != PurePosixPath(".")):
        ret = current_uri.startswith(path.parent.as_posix() + "/")

    return ret


def resolve(
    items:list,
    current_uri:str,
    find:Callable[[str], str|None],
    problems:list[str],
) -> list[dict]:
    """
    Resolve a configured menu for one page.

    The menu is written like MkDocs' own `nav`: a list whose entries are
    `Title: path.md`, `Title: https://address`, or `Title: [entries]` for a
    dropdown.

    Args:
        items: the configured list
        current_uri: the page being built, as a path under the docs folder
        find: given a page path, returns the address to link to from the page
            being built, or None if there is no such page
        problems: a list that gets a message for each entry that could not be
            resolved; those entries are left out

    Returns:
        Entries with `title`, `url`, `active`, `external` and `children`. A
        dropdown has `url` of None and is active if a child is.
    """
    ret = []

    for item in items:
        if isinstance(item, str):
            item = {item: item}

        for title, value in item.items():
            entry = {"title": title, "url": None, "active": False, "external": False, "children": []}

            if isinstance(value, list):
                entry["children"] = resolve(value, current_uri, find, problems)
                entry["active"] = any(child["active"] for child in entry["children"])
                ret.append(entry)
            elif is_external(str(value)):
                entry["url"] = str(value)
                entry["external"] = True
                ret.append(entry)
            else:
                url = find(str(value))

                if url is None:
                    problems.append("'{}': no page '{}'".format(title, value))
                else:
                    entry["url"] = url
                    entry["active"] = covers(str(value), current_uri)
                    ret.append(entry)

    return ret
