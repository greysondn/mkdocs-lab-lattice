"""
Writing the slash pages that can be written from facts. No MkDocs in here,
so it can be tested on its own.
"""
from datetime import date
from pathlib import Path
import re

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
}
"""
The slash pages this plugin knows, with what each is for (after
slashpages.net). Used in messages and in the footer.
"""

GENERATED = ("colophon", "changelog")
"""
The ones the plugin can write from facts; the rest are written by hand.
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
