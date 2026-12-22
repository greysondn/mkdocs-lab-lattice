"""
Building the navigation tree for the API pages, from the modules' dotted
names. No MkDocs in here: it writes entries in the form of MkDocs' `nav`.
"""
from mkdocs_api import index


def children(names:list[str]) -> dict[str, list[str]]:
    """
    Find what each package holds.

    Every part of a dotted name before the last is a package, whether or not
    a module of that name was given.

    Args:
        names: the dotted names of the modules

    Returns:
        A dict from a package's dotted name to the dotted names of what is
        directly in it (modules and subpackages), in alphabetical order.
    """
    every = set(names)

    for name in names:
        parts = name.split(".")

        for count in range(1, len(parts)):
            every.add(".".join(parts[:count]))

    ret = {}

    for each in every:
        parent = each.rpartition(".")[0]

        if parent != "":
            ret.setdefault(parent, []).append(each)

    return {key: sorted(value, key=str.lower) for key, value in ret.items()}


def node_of(root:dict, parts:list[str]) -> dict:
    """
    Find, or make, the node for a dotted name in a tree.

    Args:
        root: the tree's top node
        parts: the parts of the name, such as `["pkg", "sub"]`

    Returns:
        The node, a dict with `children` (a dict of nodes by name) and
        `module` (None, or a tuple of the module's full name and its class
        names).
    """
    node = root

    for part in parts:
        made = node.get("name", "")
        full = part

        if made != "":
            full = made + "." + part

        node = node["children"].setdefault(part, {"children": {}, "module": None, "name": full})

    return node


def module_entries(name:str, classes:list[str], per:str, folder:str) -> list:
    """
    Write the entries a module contributes.

    Args:
        name: the module's full dotted name
        classes: the names of its top-level classes
        per: `class` or `module`
        folder: the folder the pages are in

    Returns:
        A module's overview page, followed by its classes when each class has
        a page of its own.
    """
    ret = [{"Overview": index.page(folder, name)}]

    if per == "class":
        for each in sorted(classes, key=str.lower):
            ret.append({each: index.page(folder, "{}.{}".format(name, each))})

    return ret


def entries_of(node:dict, per:str, folder:str) -> list:
    """
    Write the entries for everything under a node.

    Packages (and modules, when each class has a page) are sections; in
    module-per-page mode a module with nothing under it is a plain page.

    Args:
        node: a node from `node_of`
        per: `class` or `module`
        folder: the folder the pages are in

    Returns:
        A list in the form of MkDocs' `nav`, in alphabetical order.
    """
    ret = []

    for part in sorted(node["children"], key=str.lower):
        child = node["children"][part]
        inner = entries_of(child, per, folder)
        module = child["module"]

        if module is None:
            ret.append({part: [{"Overview": index.page(folder, child["name"])}] + inner})
        elif (per == "module") and (not inner):
            ret.append({part: index.page(folder, module[0])})
        else:
            ret.append({part: module_entries(module[0], module[1], per, folder) + inner})

    return ret


def build(modules:list[tuple[str, list[str]]], per:str, folder:str) -> list:
    """
    Build the tree of API pages.

    Args:
        modules: each module's full dotted name and the names of its classes
        per: `class` or `module`
        folder: the folder the pages are in

    Returns:
        A list in the form of MkDocs' `nav`.
    """
    root = {"children": {}, "module": None}

    for name, classes in modules:
        node_of(root, name.split("."))["module"] = (name, classes)

    return entries_of(root, per, folder)
