"""
Writing the slash pages that can be written from facts. No MkDocs in here,
so it can be tested on its own.
"""
from datetime import date
from pathlib import Path
from pathlib import PurePosixPath
from urllib.parse import quote
import re

import yaml

KNOWN = {
    "about": "What this project is and who makes it.",
    "ai": "How AI is, and is not, used in making this project.",
    "changelog": "What changed, release by release.",
    "colophon": "How this site is made.",
    "contact": "How to reach the people behind it.",
    "faq": "Questions that come up often.",
    "ideas": "What is wanted and not built yet.",
    "privacy": "What this site collects, if anything.",
    "roadmap": "What is planned.",
    "sitemap": "Every page on this site.",
    "slashes": "The slash pages this site has.",
    "tags": "Every page, by tag.",
}
"""
The slash pages this plugin knows, with what each is for (after
slashpages.net). Used in messages and in the footer.
"""

GENERATED = ("colophon", "changelog", "sitemap", "slashes")
"""
The ones the plugin can write from facts; the rest are written by hand, except
`tags`, which the `tags` plugin writes.
"""

FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
"""
A page's front matter block.
"""

HEADING = re.compile(r"^#\s+(.+?)\s*#*\s*$", re.MULTILINE)
"""
A page's first level one heading.
"""


def colophon(site_name:str, facts:dict[str, str], today:date) -> str:
    """
    Write the colophon page.

    Args:
        site_name: the site's name
        facts: label to value, such as `MkDocs` to its version; empty values
            are left out
        today: the build date

    Returns:
        The Markdown.
    """
    lines = [
        "# Colophon",
        "",
        "{} is built with the following, on {}.".format(site_name, today.isoformat()),
        "",
    ]

    for label, value in facts.items():
        if value != "":
            lines.append("- {}: {}".format(label, value))

    return "\n".join(lines) + "\n"


def changelog(source:str) -> str:
    """
    Wrap a changelog file as a page.

    Args:
        source: the text of the changelog file

    Returns:
        The Markdown. A file that does not begin with a level one heading
        gets one, so the page has a title.
    """
    ret = source.strip() + "\n"

    if not ret.startswith("# Changelog"):
        # Release headings go one level down, under the page's own title.
        demoted = re.sub(r"^# ", "## ", ret, flags=re.MULTILINE)
        ret = "# Changelog\n\n" + demoted

    return ret


def address(src_uri:str) -> str:
    """
    Work out a page's address, with directory URLs.

    Args:
        src_uri: the page's path under the docs folder, with forward slashes

    Returns:
        `about.md` gives `about/`, and `tags/index.md` gives `tags/`.
    """
    path = PurePosixPath(src_uri)

    if path.name == "index.md":
        ret = "{}/".format(path.parent) if path.parent.parts else ""
    else:
        ret = "{}/".format(path.with_suffix(""))

    return ret


def title_of(src_uri:str, text:str) -> str:
    """
    Find a page's title the way MkDocs does: the front matter, then the first
    level one heading, then the file's name.

    Args:
        src_uri: the page's path under the docs folder, with forward slashes
        text: the page's Markdown, with its front matter

    Returns:
        The title.
    """
    text = text.replace("\r\n", "\n")
    body = text
    title = ""
    match = FRONT.match(text)

    if match:
        body = text[match.end():]

        try:
            loaded = yaml.safe_load(match.group(1))
        except yaml.YAMLError:
            loaded = None

        if isinstance(loaded, dict):
            title = str(loaded.get("title", ""))

    found = HEADING.search(body)

    if (title == "") and found:
        title = found.group(1)

    if title == "":
        title = PurePosixPath(src_uri).stem

    return title


def slashes(entries:list[tuple[str, str]]) -> str:
    """
    Write the page that lists the site's slash pages.

    Args:
        entries: the name and the link target of each slash page the site
            has, in the order to show them

    Returns:
        The Markdown. The description of each is the one in `KNOWN`.
    """
    lines = [
        "# Slashes",
        "",
        "The slash pages of this site, which are the pages a site tends to have at a short address.",
        "",
    ]

    for name, target in entries:
        lines.append("- [/{}]({}): {}".format(name, target, KNOWN[name]))

    return "\n".join(lines) + "\n"


def sitemap(pages:list[tuple[str, str]]) -> str:
    """
    Write the page that lists every page.

    Args:
        pages: the path under the docs folder and the title of each page

    Returns:
        The Markdown, a list that goes one level deeper for each folder. A
        folder with no `index.md` is named in the list without a link. Pages
        are ordered by folder, then name, `index.md` first.
    """
    lines = ["# Sitemap", "", "Every page on this site.", ""]
    folders = {PurePosixPath(src_uri).parent.parts for src_uri, title in pages if PurePosixPath(src_uri).name == "index.md"}
    seen = set()

    def order(page:tuple[str, str]) -> tuple:
        path = PurePosixPath(page[0])

        return (path.parent.parts, path.name != "index.md", path.name)

    for src_uri, title in sorted(pages, key=order):
        parts = PurePosixPath(src_uri).parent.parts

        for depth in range(1, len(parts) + 1):
            folder = parts[:depth]

            if (folder not in seen) and (folder not in folders):
                lines.append("{}- {}".format("    " * (depth - 1), folder[-1]))

            seen.add(folder)

        level = len(parts)

        if PurePosixPath(src_uri).name == "index.md":
            level = max(level - 1, 0)

        lines.append("{}- [{}]({})".format("    " * level, title, quote(src_uri)))

    return "\n".join(lines) + "\n"


def find_changelog(root:Path, name:str) -> Path|None:
    """
    Find the changelog file.

    Args:
        root: the folder that holds `mkdocs.yaml`
        name: a file name to use, or an empty string to look for the usual ones

    Returns:
        The path, or None if there is none.
    """
    ret = None
    candidates = [name]

    if name == "":
        candidates = ["CHANGELOG.md", "changelog.md", "changes.md", "CHANGES.md"]

    for candidate in candidates:
        if (ret is None) and (candidate != "") and (root / candidate).is_file():
            ret = root / candidate

    return ret
