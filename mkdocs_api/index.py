"""
Where each symbol is: which page holds it, and what kind of thing it is for
the symbol list. No MkDocs in here.
"""
from mkdocs_api.model import CONTAINERS
from mkdocs_api.model import Symbol

LANGUAGES = {
    "python":     "Python",
    "glorp":      "Glorp",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "css":        "CSS",
    "schema":     "File Schemas",
}
"""
Each section's folder name and title, in the order the navigation lists
them: the programming languages, and the schemas of files.
"""

RESERVED = ("index", "README")
"""
File names MkDocs treats as the page of the folder they are in.
"""


def page(folder:str, path:str) -> str:
    """
    Name the page for a module, package or class.

    Args:
        folder: the folder of the language's pages
        path: the dotted path

    Returns:
        A folder for each part of the path but the last, which names the file.
        A part that MkDocs would take for a folder's own page gets an
        underscore.
    """
    parts:list[str] = []

    for part in path.split("."):
        if (part in RESERVED):
            part = part + "_"

        parts.append(part)

    return "{}/{}.md".format(folder, "/".join(parts))


def locate(module:Symbol, per:str, folder:str) -> dict[str, str]:
    """
    Find the page each symbol of a module is on.

    Args:
        module: the module symbol
        per: `class` or `module`
        folder: the folder the pages are in

    Returns:
        A dict from dotted path to the page's path under the docs folder. With
        a page per class, a class and everything in it is on the class's page.
    """
    own = page(folder, module.path)
    ret = {module.path: own}

    def add(symbol:Symbol, found:str) -> None:
        """
        Record a symbol and what it holds.
        """
        ret[symbol.path] = found

        for member in symbol.members:
            add(member, found)

    for member in module.members:
        held = own

        if (member.kind in CONTAINERS) and (per == "class"):
            held = page(folder, member.path)

        add(member, held)

    return ret


def role_of(symbol:Symbol, parent:Symbol|None) -> str:
    """
    Name a symbol's role in the symbol list.

    Args:
        symbol: any symbol
        parent: the symbol that holds it, or None for a module

    Returns:
        One of the roles in `inventory.ROLES`.
    """
    ret = "module"
    in_class = (parent is not None) and (parent.kind in CONTAINERS)

    if symbol.kind in ("class", "function", "method"):
        ret = symbol.kind
    elif symbol.kind in CONTAINERS:
        ret = "class"
    elif symbol.kind != "module":
        ret = "data"

        if in_class:
            ret = "attribute"

    return ret


def entries(module:Symbol) -> list[tuple[str, str]]:
    """
    List every symbol of a module with its role.

    Args:
        module: the module symbol

    Returns:
        (dotted path, role) pairs, the module first.
    """
    ret = [(module.path, "module")]

    def add(symbol:Symbol, parent:Symbol) -> None:
        """
        Record a symbol and what it holds.
        """
        ret.append((symbol.path, role_of(symbol, parent)))

        for member in symbol.members:
            add(member, symbol)

    for member in module.members:
        add(member, module)

    return ret
