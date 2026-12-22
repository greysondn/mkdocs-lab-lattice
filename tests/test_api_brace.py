"""
Tests for reading JavaScript, TypeScript and CSS into the API model.
"""
import unittest

from mkdocs_api import css
from mkdocs_api import ecmascript
from mkdocs_api import index
from mkdocs_api import render

TYPESCRIPT = b'''/**
 * A made up module.
 */
import { Thing } from "thing";

/**
 * How many.
 */
export const LIMIT: number = 3;

/**
 * Where a ferry is.
 */
export type Where = "here" | "gone";

export interface Ferry {
    /**
     * Its lamp.
     */
    lit: boolean;
}

export default class Harbor extends Thing {
    #tide = 0;

    constructor(private readonly name: string) { super(); }

    /**
     * Wait for a ferry.
     *
     * @param hours - how long, see {@link Where}
     *
     * @returns the ferry
     *
     * @throws {Error} when it is not coming
     */
    async wait(hours: number = 1, ...rest: string[]): Promise<Ferry> {}

    ring = (times?: number): void => {};
}

enum Bell { Low = "low", High = "high" }

function bare() {}
'''
"""
A module with one of each thing.
"""

JAVASCRIPT = b'''(function () {
    "use strict";

    const helper = require("helper");

    /**
     * Add.
     *
     * @param {number} a one
     * @param {number} [b=2] - another
     * @return {number} the sum
     */
    function add(a, b = 2) {
        return a + b;
    }
})();
'''
"""
A script wrapped in a function, typed by its doc comment.
"""

STYLES = b'''/** Colors and boxes. */

:root {
    /** The page. */
    --surface-0: lab(5 0 0);
}

/**
 * A box.
 */
.case:hover > .face {
    color: red;
}

@media (max-width: 760px) {
    .case { display: none; }
}

@keyframes spin { from { opacity: 0; } }
'''
"""
A stylesheet with one of each thing.
"""


def by_name(module) -> dict:
    """
    Index a symbol's members by name.
    """
    return {each.name: each for each in module.members}


class TestTypeScript(unittest.TestCase):
    """
    The reader, on TypeScript.
    """

    def setUp(self) -> None:
        """
        Read the sample, with Windows line endings.
        """
        self.module = ecmascript.read_module(
            TYPESCRIPT.replace(b"\n", b"\r\n"),
            "made.up",
            ".ts",
        )
        self.named = by_name(self.module)

    def test_module(self) -> None:
        """
        The first comment is the module's, and imports are left out.
        """
        self.assertEqual(self.module.doc.summary, "A made up module.")
        self.assertEqual(
            list(self.named),
            ["LIMIT", "Where", "Ferry", "Harbor", "Bell", "bare"],
        )
        self.assertIsNone(self.named["bare"].doc)

    def test_kinds(self) -> None:
        """
        Each declaration is its own kind, shown as written.
        """
        self.assertEqual(
            [each.kind for each in self.module.members],
            ["variable", "type", "interface", "class", "enum", "function"],
        )
        self.assertEqual(
            self.named["LIMIT"].code,
            "export const LIMIT: number = 3",
        )
        self.assertEqual(
            self.named["Harbor"].code,
            "export default class Harbor extends Thing",
        )
        self.assertEqual(
            [each.name for each in self.named["Bell"].members],
            ["Low", "High"],
        )

    def test_members(self) -> None:
        """
        Private names, constructor fields and arrow fields are all shown.
        """
        members = by_name(self.named["Harbor"])

        self.assertEqual(
            list(members),
            ["#tide", "constructor", "name", "wait", "ring"],
        )
        self.assertEqual(members["#tide"].path, "made.up.Harbor.tide")
        self.assertEqual(members["name"].annotation, "string")
        self.assertEqual(members["ring"].kind, "method")

    def test_method(self) -> None:
        """
        A method's parameters, return and doc tags are read.
        """
        wait = by_name(self.named["Harbor"])["wait"]
        sections = {each.name: each for each in wait.doc.sections}

        self.assertTrue(wait.is_async)
        self.assertEqual(wait.returns, "Promise<Ferry>")
        self.assertEqual(
            [(each.star, each.name, each.annotation) for each in wait.params],
            [("", "hours", "number"), ("...", "rest", "string[]")],
        )
        self.assertEqual(
            sections["Args"].entries,
            [("hours", "how long, see `Where`")],
        )
        self.assertEqual(sections["Returns"].text, "the ferry")
        self.assertEqual(
            sections["Raises"].entries,
            [("Error", "when it is not coming")],
        )

    def test_render(self) -> None:
        """
        With a page per class, everything that holds members has a page.
        """
        made = render.pages(self.module, "class", "api", "made/up.ts")

        self.assertEqual(
            sorted(made),
            [
                "api/made.up.Bell.md",
                "api/made.up.Ferry.md",
                "api/made.up.Harbor.md",
                "api/made.up.md",
            ],
        )
        self.assertIn("## Types", made["api/made.up.md"])
        self.assertEqual(
            index.locate(self.module, "class", "api")["made.up.Ferry.lit"],
            "api/made.up.Ferry.md",
        )


class TestJavaScript(unittest.TestCase):
    """
    The reader, on JavaScript.
    """

    def test_wrapped_script(self) -> None:
        """
        A wrapper function's insides are the file's, and types come from the
        doc comment. A `require` is an import.
        """
        module = ecmascript.read_module(JAVASCRIPT, "made", ".js")
        add = module.members[0]

        self.assertEqual([each.name for each in module.members], ["add"])
        self.assertEqual(
            [(each.name, each.annotation) for each in add.params],
            [("a", "number"), ("b", "number")],
        )
        self.assertEqual(add.returns, "number")


class TestCss(unittest.TestCase):
    """
    The CSS reader.
    """

    def setUp(self) -> None:
        """
        Read the sample.
        """
        self.module = css.read_module(STYLES, "made")
        self.named = by_name(self.module)

    def test_what_is_found(self) -> None:
        """
        Rules, custom properties and animations, inside blocks too.
        """
        self.assertEqual(self.module.doc.summary, "Colors and boxes.")
        self.assertEqual(
            [(each.kind, each.name) for each in self.module.members],
            [
                ("rule", ":root"),
                ("variable", "--surface-0"),
                ("rule", ".case:hover > .face"),
                ("rule", ".case"),
                ("keyframes", "spin"),
            ],
        )
        self.assertEqual(self.named["--surface-0"].doc.summary, "The page.")
        self.assertEqual(self.named[".case:hover > .face"].doc.summary, "A box.")

    def test_context(self) -> None:
        """
        A signature keeps what it was inside, and an anchor is safe.
        """
        self.assertEqual(
            self.named[".case"].code,
            "@media (max-width: 760px) {\n    .case { display: none; }\n}",
        )
        self.assertEqual(
            self.named[".case:hover > .face"].path,
            "made.case_hover_face",
        )


if __name__ == "__main__":
    unittest.main()
