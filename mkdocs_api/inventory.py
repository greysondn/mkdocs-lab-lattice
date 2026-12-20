"""
The symbol list: a Sphinx-format `objects.inv`, which other sites can read to
link into this one.
"""
import zlib

ROLES = {"module": "module", "class": "class", "function": "function", "method": "method", "attribute": "attribute", "data": "data"}
"""
The roles the list uses, from the python domain.
"""


def write(entries:list[tuple[str, str, str]], project:str, version:str) -> bytes:
    """
    Write an inventory.

    Args:
        entries: (name, role, address) for each symbol; the address is the
            page and anchor, and ends in `#$`, which stands for the name
        project: the project's name
        version: the project's version

    Returns:
        The file's bytes: four lines of text, then the entries compressed.
    """
    head = "# Sphinx inventory version 2\n# Project: {}\n# Version: {}\n# The remainder of this file is compressed using zlib.\n".format(project, version)
    body = "".join("{} py:{} 1 {} -\n".format(name, role, address) for name, role, address in entries)

    return head.encode("utf-8") + zlib.compress(body.encode("utf-8"))


def read(data:bytes) -> list[tuple[str, str, str]]:
    """
    Read an inventory, as far as this plugin writes them.

    Args:
        data: the file's bytes

    Returns:
        (name, role, address) for each entry, with `#$` expanded to the name.
    """
    lines = data.split(b"\n", 4)
    ret = []

    for line in zlib.decompress(lines[4]).decode("utf-8").splitlines():
        name, domain_role, _, address, _ = line.split(" ", 4)

        ret.append((name, domain_role.split(":", 1)[1], address.replace("$", name)))

    return ret
