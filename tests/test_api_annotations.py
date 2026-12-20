"""
Tests for documenting a Glorp project's annotations. They are skipped where no
Glorp that reads them is installed.
"""
import pathlib
import tempfile
import unittest

from mkdocs_api import annotations
from mkdocs_api import render

NOTES:str = '''
meta:
    namespace: myGame
classes:
    -   name: Enemy
        doc: An enemy ingame.
        fields:
            -   {name: hp, type: UInt8, doc: current hit points}
        methods:
            -   name: take_damage
                address: 0x808400
                length: 0x20
                args:
                    -   {name: self, type: 'Pointer[Enemy]', in: x}
                    -   {name: amount, type: UInt8, in: a, doc: how much}
                doc: Lower hit points.
variables:
    -   {name: potato, address: 0x808400, type: UInt8, doc: how potato}
'''
"""
A made up file of annotations.
"""


@unittest.skipUnless(annotations.available(), "glorp is not installed")
class TestAnnotations(unittest.TestCase):
    """
    Check the model and pages made of annotations.
    """

    def test_a_namespace_is_a_module(self) -> None:
        """
        Check the classes, methods and variables, and their docs.
        """
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "notes.yaml"
            path.write_text(NOTES, encoding="utf-8")
            made = annotations.read_modules(path)

        module = made[0]
        self.assertEqual(module.path, "myGame")
        enemy, potato = module.members
        self.assertEqual(enemy.path, "myGame.Enemy")
        self.assertEqual(potato.annotation, "UInt8")
        method = enemy.members[1]
        self.assertEqual(method.kind, "method")
        self.assertIn("`self` in `x`", method.doc.body)
        self.assertEqual(method.doc.sections[0].entries, [("amount", "how much")])
        pages = render.pages(module, "module", "api", "notes.yaml")
        text = "".join(pages.values())
        self.assertIn("take_damage", text)
        self.assertNotIn("notes.yaml:0", text)


if __name__ == "__main__":
    unittest.main()
