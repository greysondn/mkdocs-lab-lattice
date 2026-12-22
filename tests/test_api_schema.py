"""
Tests for reading a JSON Schema and writing its pages.
"""
import json
import unittest

from mkdocs_api import index
from mkdocs_api import render
from mkdocs_api import schema

SOURCE = json.dumps(
    {
        "description": "A shed.\n\nIt leans.",
        "type": "object",
        "required": ["doors"],
        "properties": {
            "doors": {"type": "array", "items": {"$ref": "#/$defs/door"}},
            "roof": {
                "type": "object",
                "properties": {"holes": {"type": "integer", "maximum": 9}},
                "if": {"required": ["holes"]},
            },
            "door": {"type": "string", "enum": ["ajar"], "default": "ajar"},
        },
        "$defs": {"door": {"type": "object", "description": "A plank."}},
    },
    indent=4,
).encode("utf-8")


class TestRead(unittest.TestCase):
    """
    The model a schema becomes.
    """

    def setUp(self) -> None:
        """
        Read the sample.
        """
        self.module = schema.read_module(SOURCE, "shed")
        self.doors, self.roof, self.door, self.plank = self.module.members

    def test_the_file(self) -> None:
        """
        The description is split into a summary and a body.
        """
        self.assertEqual(self.module.kind, "schema")
        self.assertEqual(self.module.doc.summary, "A shed.")
        self.assertEqual(self.module.doc.body, "It leans.")

    def test_fields(self) -> None:
        """
        Fields carry their type, whether they are needed and their line.
        """
        self.assertEqual(self.doors.annotation, "list of door")
        self.assertTrue(self.doors.required)
        self.assertFalse(self.roof.required)
        self.assertEqual(self.roof.kind, "object")
        self.assertGreater(self.roof.line, self.doors.line)
        self.assertEqual(self.door.code, 'door: string = "ajar"')

    def test_a_definition_that_shares_a_name(self) -> None:
        """
        The field keeps the name, and references find the definition.
        """
        self.assertEqual(self.door.path, "shed.door")
        self.assertEqual(self.plank.path, "shed.door_2")
        self.assertTrue(self.plank.definition)
        self.assertIn("[`door`][shed.door_2]", self.doors.doc.sections[0].text)

    def test_rules(self) -> None:
        """
        Limits are written in words, and what has no words is shown as is.
        """
        holes = self.roof.members[0]
        names = [each.name for each in self.roof.doc.sections]

        self.assertIn("At most 9.", holes.doc.sections[0].text)
        self.assertIn("Other rules", names)

    def test_not_an_object(self) -> None:
        """
        A file that is not a schema is refused.
        """
        with self.assertRaises(ValueError):
            schema.read_module(b"[1]", "shed")


class TestPages(unittest.TestCase):
    """
    The pages a schema becomes.
    """

    def test_a_page_for_each_object(self) -> None:
        """
        Objects get pages and tables say what a file has to have.
        """
        module = schema.read_module(SOURCE, "shed")
        made = render.pages(module, "class", "api/schema", "shed.json")
        front = made["api/schema/shed.md"]

        self.assertIn("api/schema/shed/roof.md", made)
        self.assertNotIn("api/schema/shed/door_2.md", made)
        self.assertIn(
            "| [`doors`](#shed.doors) | `list of door` | yes |",
            front,
        )
        self.assertIn("**Definitions**", front)
        self.assertIn("{#shed.roof.holes}", made["api/schema/shed/roof.md"])

    def test_roles(self) -> None:
        """
        Every field is in the symbol list.
        """
        roles = dict(index.entries(schema.read_module(SOURCE, "shed")))

        self.assertEqual(roles["shed.roof.holes"], "attribute")


if __name__ == "__main__":
    unittest.main()
