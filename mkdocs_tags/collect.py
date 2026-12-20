"""
Reading tags and categories out of pages, and writing the listing pages. No
MkDocs in here, so it can be tested on its own.
"""
from pathlib import PurePosixPath
import re

import yaml

FRONT = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
"""
A page's front matter block.
"""

HEADING = re.compile(r"^#\s+(.+?)\s*#*\s*$", re.MULTILINE)
"""
A page's first level one heading.
"""


def slugify(name:str) -> str:
    """
    Make a name safe to use in an address.

    Args:
        name: a tag or category name

    Returns:
        Lower case, with runs of anything but letters and digits made into
        one hyphen. A name with no letters or digits gives `untitled`.
    """
    slug = re.sub(r"[^\w]+", "-", name.strip().lower()).strip("-")

    if slug == "":
        slug = "untitled"

    return slug


def read_page(src_uri:str, text:str) -> dict:
    """
    Read what the listings need from one page's source.

    Args:
        src_uri: the page's path under the docs folder, with forward slashes
        text: the page's Markdown, with its front matter

    Returns:
        A dict with `src_uri`, `title`, `description`, `tags` (a list of
        names) and `category` (a name or an empty string).
    """
    meta = {}
    body = text
    match = FRONT.match(text)

    if match:
        loaded = yaml.safe_load(match.group(1))
        body = text[match.end():]

        if isinstance(loaded, dict):
            meta = loaded

    tags = meta.get("tags", [])

    if isinstance(tags, str):
        tags = [tags]

    title = str(meta.get("title", ""))
    found = HEADING.search(body)

    if (title == "") and found:
        title = found.group(1)

    if title == "":
        title = PurePosixPath(src_uri).stem

    return {
        "src_uri": src_uri,
        "title": title,
        "description": str(meta.get("description", "")),
        "tags": [str(tag) for tag in tags],
        "category": str(meta.get("category", "")),
    }


def group(pages:list[dict], key:str) -> dict[str, list[dict]]:
    """
    Group pages by tag or by category.

    Args:
        pages: results of `read_page`
        key: `tags` or `category`

    Returns:
        A dict from each name to its pages, in the order the names first
        appear. A tag's spelling is taken from its first use; later uses that
        slugify the same join it.
    """
    ret = {}
    spelled = {}

    for page in pages:
        names = page[key]

        if isinstance(names, str):
            names = [names]

        for name in names:
            if name != "":
                slug = slugify(name)
                spelled.setdefault(slug, name)
                ret.setdefault(spelled[slug], []).append(page)

    return ret


def link(from_uri:str, to_uri:str) -> str:
    """
    Work out a Markdown link target from one source file to another.

    Args:
        from_uri: the file the link is written in
        to_uri: the file it points to

    Returns:
        A path relative to the first file's folder.
    """
    start = PurePosixPath(from_uri).parent
    target = PurePosixPath(to_uri)
    shared = 0

    # Walk down shared folders so the link stays short.
    for left, right in zip(start.parts, target.parts):
        if left != right:
            break

        shared = shared + 1

    ret = PurePosixPath(*([".."] * (len(start.parts) - shared)), *target.parts[shared:])

    return ret.as_posix()


def listing(kind:str, name:str, pages:list[dict], src_uri:str) -> str:
    """
    Write the Markdown of one tag or category page.

    Args:
        kind: the word for the heading, such as `Tag` or `Category`
        name: the tag's or category's name
        pages: the pages that have it
        src_uri: where this listing page will live

    Returns:
        The Markdown.
    """
    lines = ["# {}: {}".format(kind, name), ""]

    for page in sorted(pages, key=lambda each: each["title"].lower()):
        entry = "- [{}]({})".format(page["title"], link(src_uri, page["src_uri"]))

        if page["description"] != "":
            entry = entry + " &mdash; " + page["description"]

        lines.append(entry)

    return "\n".join(lines) + "\n"


def index(kind:str, groups:dict[str, list[dict]], directory:str, src_uri:str) -> str:
    """
    Write the Markdown of the page that lists every tag or category.

    Args:
        kind: the plural heading, such as `Tags` or `Categories`
        groups: the result of `group`
        directory: the folder the individual pages live in
        src_uri: where this index page will live

    Returns:
        The Markdown.
    """
    lines = ["# {}".format(kind), ""]

    for name in sorted(groups, key=str.lower):
        target = link(src_uri, "{}/{}.md".format(directory, slugify(name)))

        lines.append("- [{}]({}) ({})".format(name, target, len(groups[name])))

    return "\n".join(lines) + "\n"
