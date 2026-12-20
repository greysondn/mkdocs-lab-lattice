"""
Building the navigation tree for the API pages, from the modules' dotted
names. No MkDocs in here: it writes entries in the form of MkDocs' `nav`.
"""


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
        node = node["children"].setdefault(part, {"children": {}, "module": None})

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
    ret = [{"Overview": "{}/{}.md".format(folder, name)}]

    if per == "class":
        for each in sorted(classes, key=str.lower):
            ret.append({each: "{}/{}.{}.md".format(folder, name, each)})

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
            ret.append({part: inner})
        elif (per == "module") and (not inner):
            ret.append({part: "{}/{}.md".format(folder, module[0])})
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
