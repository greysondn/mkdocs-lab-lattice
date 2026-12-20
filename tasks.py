"""
Tasks for working on the theme. Run with `invoke <task>`.

The full copy of the Lab Lattice design system sits at the repo root, as it
came from the standards repo. MkDocs publishes every file in the theme
folder, so the theme folder holds only the files the theme uses, copied out
of the full copy by the `sync` task. The result is committed, so installing
the theme from git needs no extra step.
"""
from invoke.context import Context
from invoke.tasks import task
from pathlib import Path

import shutil

SOURCE = Path("lab-lattice")
"""
The full design system copy.
"""

TARGET = Path("mkdocs_lab_lattice") / "lab-lattice"
"""
Where the files in use are copied to, inside the theme folder.
"""

FILES = [
    "tokens.css",
    "components/bundle.css",
    "fonts/Bitter-Italic-VariableFont_wght.ttf",
    "fonts/Bitter-VariableFont_wght.ttf",
    "fonts/ChelseaMarket-Regular.ttf",
    "fonts/FuzzyBubbles-Bold.ttf",
    "fonts/FuzzyBubbles-Regular.ttf",
    "fonts/Hack-Bold.ttf",
    "fonts/Hack-BoldItalic.ttf",
    "fonts/Hack-Italic.ttf",
    "fonts/Hack-Regular.ttf",
    "fonts/bitter-OFL.txt",
    "fonts/chelseamarket-OFL.txt",
    "fonts/fuzzybubbles-OFL.txt",
]
"""
Files copied as they are, relative to the design system folder. These are
the stylesheets, and the fonts the tokens name for body, display, code and
the greysondn role, with the licenses that must stay beside them.
"""

RENAMED = {
    "fonts/hack-license.md": "fonts/hack-license.txt",
}
"""
Files copied under another name. MkDocs never publishes `.md` files from a
theme, so Hack's license, which must stay beside its fonts, is published as
`.txt`. Its text is unchanged.
"""


@task
def sync(ctx:Context) -> None:
    """
    Rebuild the theme's copy of Lab Lattice from the full copy.

    Args:
        ctx: invoke's context, unused
    """
    # Start from nothing, so a file dropped from the lists disappears.
    if TARGET.exists():
        shutil.rmtree(TARGET)

    # Copy the files that are used.
    for name in FILES:
        destination = TARGET / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SOURCE / name, destination)

    # Copy the files that change name on the way.
    for name, new_name in RENAMED.items():
        destination = TARGET / new_name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SOURCE / name, destination)


@task
def coverage(ctx:Context) -> None:
    """
    Run the tests under coverage and write `coverage.json`, which the
    `coverage` plugin turns into a page. To try it, add `coverage` to a
    site's `plugins:` and point `file:` at the report.
    """
    ctx.run("coverage run --source=mkdocs_api,mkdocs_coverage,mkdocs_header_menu,mkdocs_provenance,mkdocs_slashpages,mkdocs_social_cards,mkdocs_tags,mkdocs_selfhost,mkdocs_selfhost_check,mkdocs_woff2 -m pytest -q tests")
    ctx.run("coverage json -o coverage.json")

