"""
Tests for pages kept apart by language: their addresses, and what a name
means from each place.
"""
import pathlib
import subprocess
import sys
import tempfile
import unittest

from mkdocs_api import index
from mkdocs_api import render
from mkdocs_api.plugin import language_of

PYTHON = '''"""
Speaking.
"""


def greet() -> None:
    """
    Say hello. See [`greet`][tool.greet].
    """


def alone() -> None:
    """
    Only Python has this.
    """
'''

TYPESCRIPT = """/**
 * Speaking, again.
 *
 * @module
 */

/**
 * Say hello. See [`greet`][tool.greet] and [the other][python/tool.greet].
 *
 * Also [`alone`][tool.alone].
 */
export function greet(): void {}
"""

CONFIG = """site_name: Two languages
plugins:
    - api:
        source_root: .
        provenance: false
        modules:
            - file: tool.py
            - file: tool.ts
"""


class TestAddresses(unittest.TestCase):
    """
    Naming pages.
    """

    def test_a_folder_for_each_part(self) -> None:
        """
        The dotted path becomes folders under the language's own.
        """
        self.assertEqual(
            index.page("api/python", "pkg.mod.Thing"),
            "api/python/pkg/mod/Thing.md",
        )

    def test_names_mkdocs_reserves(self) -> None:
        """
        A module called `index` does not take its folder's page.
        """
        self.assertEqual(
            index.page("api/python", "pkg.index"),
            "api/python/pkg/index_.md",
        )

    def test_link_between_pages(self) -> None:
        """
        Links are relative to the folder the page they are on is in.
        """
        self.assertEqual(
            render.link_between("pkg.mod", "pkg.mod.Thing"),
            "mod/Thing.md",
        )
        self.assertEqual(
            render.link_between("pkg.mod.Thing", "pkg.mod"),
            "../mod.md",
        )

    def test_languages_by_suffix(self) -> None:
        """
        Every suffix that is read has a language.
        """
        self.assertEqual(language_of(".py"), "python")
        self.assertEqual(language_of(".tsx"), "typescript")
        self.assertEqual(language_of(".mjs"), "javascript")


class TestBuild(unittest.TestCase):
    """
    A site with the same names in two languages.
    """

    def build(self, index_page:str) -> tuple[int, str, pathlib.Path]:
        """
        Build the site strictly with a given front page.
        """
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = pathlib.Path(folder.name)
        (root / "docs").mkdir()
        (root / "docs" / "index.md").write_text(index_page, encoding="utf-8")
        (root / "tool.py").write_text(PYTHON, encoding="utf-8")
        (root / "tool.ts").write_text(TYPESCRIPT, encoding="utf-8")
        (root / "mkdocs.yaml").write_text(CONFIG, encoding="utf-8")
        ran = subprocess.run(
            [sys.executable, "-m", "mkdocs", "build", "--strict", "-f", "mkdocs.yaml"],
            cwd=root,
            capture_output=True,
            text=True,
        )

        return ran.returncode, ran.stderr, root / "site"

    def test_names_mean_the_language_they_are_written_in(self) -> None:
        """
        Each language links to itself, a prefix crosses over, and a name only
        one language has is found from anywhere.
        """
        code, output, site = self.build(
            "# Home\n\n[x][typescript/tool.greet] [y][tool.alone]\n",
        )
        self.assertEqual(code, 0, output)
        python_page = (site / "api/python/tool/index.html").read_text("utf-8")
        script_page = (site / "api/typescript/tool/index.html").read_text("utf-8")
        front = (site / "index.html").read_text("utf-8")

        self.assertIn('class="xref" href="./#tool.greet"', python_page)
        self.assertIn('class="xref" href="./#tool.greet"', script_page)
        self.assertIn('href="../../python/tool/#tool.greet"', script_page)
        self.assertIn('href="../../python/tool/#tool.alone"', script_page)
        self.assertIn('href="api/typescript/tool/#tool.greet"', front)

    def test_an_ambiguous_name_fails_a_strict_build(self) -> None:
        """
        From a page with no language, a shared name has to say which.
        """
        code, output, _ = self.build("# Home\n\n[x][tool.greet]\n")

        self.assertNotEqual(code, 0)
        self.assertIn("python/tool.greet or typescript/tool.greet", output)


if __name__ == "__main__":
    unittest.main()
