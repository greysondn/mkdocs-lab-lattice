"""
Converts font files to WOFF2 and points stylesheets at the result.

The conversion only repackages the font: the tables are kept as they are and
compressed, nothing is edited, renamed or subset. That is a format change
without a change to the font itself.
"""
from fontTools.ttLib import TTFont
from pathlib import Path

import re

FONT_SUFFIXES = {".otf", ".ttf"}
"""
The font formats that are converted.
"""

FONT_URL = re.compile(
    r"""url\(\s*(['"]?)([^'")]+)\.(?:ttf|otf)\1\s*\)"""
    r"""(\s*format\(\s*['"](?:truetype|opentype)['"]\s*\))?""",
    re.IGNORECASE,
)
"""
Matches a `url(...)` that names a TTF or OTF file, with the `format(...)`
hint after it when there is one.
"""


def to_woff2(source:Path, target:Path) -> None:
    """
    Convert one font file to WOFF2.

    Args:
        source: a TTF or OTF file
        target: where to write the WOFF2 file
    """
    font = TTFont(source)

    font.flavor = "woff2"
    font.save(target)
    font.close()


def rewrite_css(css:str) -> str:
    """
    Point the font addresses in a stylesheet at WOFF2 files.

    Args:
        css: stylesheet text

    Returns:
        the stylesheet, with every `.ttf` or `.otf` address now ending in
        `.woff2` and its format hint changed to match
    """
    def swap(match:re.Match) -> str:
        """
        Rewrite one `url(...)`, and the format hint after it.
        """
        quote:str = match.group(1)

        return f'url({quote}{match.group(2)}.woff2{quote}) format("woff2")'

    return FONT_URL.sub(swap, css)


def convert_site(site_dir:Path) -> list[tuple[Path, int, int]]:
    """
    Convert every font in a built site, and fix the stylesheets.

    The original files are removed, so the site holds only the WOFF2 files.

    Args:
        site_dir: the built site

    Returns:
        for each font converted, its original path and its size before and
        after, in bytes
    """
    ret:list[tuple[Path, int, int]] = []

    for path in sorted(site_dir.rglob("*")):
        if ((path.is_file()) and (path.suffix.lower() in FONT_SUFFIXES)):
            target = path.with_suffix(".woff2")
            before = path.stat().st_size

            to_woff2(path, target)
            ret.append((path, before, target.stat().st_size))
            path.unlink()

    # A page's folder can be named so, such as `api/package.css/`.
    for path in [each for each in site_dir.rglob("*.css") if each.is_file()]:
        css = path.read_text(encoding="utf-8")
        fixed = rewrite_css(css)

        if (fixed != css):
            path.write_text(fixed, encoding="utf-8")

    return ret
