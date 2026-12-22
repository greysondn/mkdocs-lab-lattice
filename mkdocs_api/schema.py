"""
Reading a JSON Schema into the shared model, so that the files it describes
are documented. The descriptions live in the schema; the files it checks are
not read.
"""
import json

import tree_sitter_json
from tree_sitter import Language
from tree_sitter import Node
from tree_sitter import Parser

from mkdocs_api import syntax
from mkdocs_api.model import Doc
from mkdocs_api.model import Section
from mkdocs_api.model import Symbol

SUFFIX = ".json"
"""
The suffix of the files read here.
"""

DEFINITIONS = ("$defs", "definitions")
"""
The keywords that hold named, shared parts of a schema.
"""

LIMITS = {
    "minimum":          "At least {}.",
    "exclusiveMinimum": "More than {}.",
    "maximum":          "At most {}.",
    "exclusiveMaximum": "Less than {}.",
    "multipleOf":       "A multiple of {}.",
    "minLength":        "At least {} characters.",
    "maxLength":        "At most {} characters.",
    "minItems":         "At least {} items.",
    "maxItems":         "At most {} items.",
    "minProperties":    "At least {} fields.",
    "maxProperties":    "At most {} fields.",
}
"""
How each limit reads.
"""

PLAIN = (
    "$schema", "$id", "$comment", "$anchor", "$ref", "title", "description",
    "markdownDescription", "type", "properties", "required", "items", "enum",
    "const", "default", "examples", "pattern", "format", "deprecated",
    "uniqueItems", "additionalProperties",
) + DEFINITIONS + tuple(LIMITS)
"""
The keywords that are written out in words. Any other is shown as JSON, so
that nothing a schema asks for is left off its page.
"""


def written(value) -> str:
    """
    Write a value as the JSON a person would type.

    Args:
        value: anything that JSON holds

    Returns:
        The value on one line.
    """
    return json.dumps(value, ensure_ascii=False)


def places(root:Node, source:bytes) -> dict[tuple, tuple[int, int]]:
    """
    Find the lines of every member of the file.

    Args:
        root: the file's top node
        source: the whole file

    Returns:
        A dict from the keys that lead to a member to its first and last
        line, counted from 1.
    """
    ret:dict[tuple, tuple[int, int]] = {}

    def visit(node:Node, keys:tuple) -> None:
        """
        Record the members of an object, and of what they hold.
        """
        if (node.type == "object"):
            for pair in node.named_children:
                if (pair.type == "pair"):
                    key:str = json.loads(
                        syntax.text(pair.child_by_field_name("key"), source),
                    )
                    held:tuple = keys + (key,)
                    ret[held] = (
                        pair.start_point[0] + 1,
                        pair.end_point[0] + 1,
                    )
                    visit(pair.child_by_field_name("value"), held)

    for child in root.named_children:
        visit(child, ())

    return ret


class Reader:
    """
    Reads one schema file.
    """

    def __init__(self, data:dict, lines:dict, name:str) -> None:
        """
        Args:
            data: the schema
            lines: where each member is, as from `places`
            name: the dotted name it is documented under
        """
        self.data:dict = data
        self.lines:dict = lines
        self.name:str = name
        self.used:set[str] = set()
        self.definitions:dict[str, str] = {}
        """
        The dotted path of each definition, by the reference that names it.
        """

    def shape(self, node:dict, keys:tuple) -> tuple[dict, tuple]:
        """
        Find the part of a schema that lists fields: itself, or what each
        item of a list or each value of a map is.

        Args:
            node: a schema
            keys: the keys that lead to it

        Returns:
            (The part with `properties`, its keys), or an empty dict.
        """
        ret:tuple[dict, tuple] = ({}, keys)

        if (isinstance(node.get("properties"), dict)):
            ret = (node, keys)
        else:
            for keyword in ("items", "additionalProperties"):
                inner = node.get(keyword)

                if ((not ret[0]) and (isinstance(inner, dict))):
                    ret = self.shape(inner, keys + (keyword,))

        return ret

    def type_of(self, node) -> str:
        """
        Name the type a schema asks for.

        Args:
            node: a schema, which may be `true` or `false`

        Returns:
            For example `string`, `list of place` or `string | null`.
        """
        ret:str = "any"

        if (node is False):
            ret = "nothing"
        elif (isinstance(node, dict)):
            kinds = node.get("type")
            choices = node.get("anyOf", node.get("oneOf"))

            if ("$ref" in node):
                ret = node["$ref"].rstrip("/").rpartition("/")[2]
            elif (isinstance(kinds, list)):
                ret = " | ".join(kinds)
            elif ((kinds == "array") and ("items" in node)):
                ret = "list of " + self.type_of(node["items"])
            elif (
                (kinds == "object") and
                (isinstance(node.get("additionalProperties"), dict))
            ):
                ret = "map of " + self.type_of(node["additionalProperties"])
            elif (kinds is not None):
                ret = kinds
            elif ("const" in node):
                ret = written(node["const"])
            elif ("enum" in node):
                ret = "enum"
            elif (choices):
                ret = " | ".join(
                    dict.fromkeys(self.type_of(each) for each in choices),
                )
            elif ("properties" in node):
                ret = "object"
            else:
                ret = "any"

        return ret

    def references(self, node) -> list[str]:
        """
        Find the definitions a field's type names, not looking into fields
        of its own.

        Args:
            node: a schema

        Returns:
            The references, each once.
        """
        ret:list[str] = []

        if (isinstance(node, dict)):
            if ("$ref" in node):
                ret.append(node["$ref"])

            for keyword in ("items", "additionalProperties"):
                ret += self.references(node.get(keyword))

            for keyword in ("anyOf", "oneOf", "allOf"):
                for each in node.get(keyword, []):
                    ret += self.references(each)

        return list(dict.fromkeys(ret))

    def doc(self, node:dict) -> Doc:
        """
        Write a schema's description and rules as a doc comment.

        Args:
            node: a schema

        Returns:
            The doc.
        """
        text:str = node.get("markdownDescription") or node.get(
            "description", node.get("title", ""),
        )
        summary, _, body = text.strip().partition("\n\n")
        ret:Doc = Doc(raw=text, summary=summary, body=body.strip())
        links:list[str] = []

        for reference in self.references(node):
            if (reference in self.definitions):
                path:str = self.definitions[reference]
                links.append("[`{}`][{}]".format(
                    reference.rpartition("/")[2], path,
                ))
            elif (reference.startswith(("http://", "https://"))):
                links.append("<{}>".format(reference))
            else:
                links.append("`{}`".format(reference))

        if (links):
            ret.sections.append(Section("Refers to", ", ".join(links)))

        allowed:list = node.get("enum", [])

        if (allowed):
            ret.sections.append(Section(
                "Allowed values",
                "\n".join("- `{}`".format(written(each)) for each in allowed),
            ))

        rules:list[str] = [
            words.format(node[keyword])
            for keyword, words in LIMITS.items()
            if (keyword in node)
        ]

        if ("pattern" in node):
            rules.append("Matches the pattern `{}`.".format(node["pattern"]))

        if ("format" in node):
            rules.append("Has the format `{}`.".format(node["format"]))

        if (node.get("uniqueItems")):
            rules.append("No item is repeated.")

        if (node.get("additionalProperties") is False):
            rules.append("No other fields are allowed.")

        if (node.get("deprecated")):
            rules.append("Deprecated.")

        if (rules):
            ret.sections.append(Section(
                "Rules", "\n".join("- " + each for each in rules),
            ))

        other:dict = {
            key: value for key, value in node.items() if (key not in PLAIN)
        }

        if (other):
            ret.sections.append(Section(
                "Other rules", json.dumps(other, indent=4, ensure_ascii=False),
            ))

        if (node.get("examples")):
            ret.sections.append(Section(
                "Examples",
                "\n".join(written(each) for each in node["examples"]),
            ))

        return ret

    def symbol(
        self,
        key:str,
        node,
        keys:tuple,
        holder:str,
        required:bool,
    ) -> Symbol:
        """
        Read one field or definition, and the fields under it.

        Args:
            key: its name
            node: its schema
            keys: the keys that lead to it
            holder: the dotted path of what holds it
            required: whether a file has to have it

        Returns:
            The symbol: an `object` if it has fields, otherwise a `field`.
        """
        path:str = syntax.unique(holder, key, self.used)

        # A definition's path is settled before anything refers to it.
        if ((len(keys) == 2) and (keys[0] in DEFINITIONS)):
            path = self.definitions["#/{}/{}".format(*keys)]

        inner:dict = node
        held:tuple = keys

        if (not isinstance(node, dict)):
            inner = {}

        shape, held = self.shape(inner, keys)
        line, end_line = self.lines.get(keys, (0, 0))
        kind:str = "field"
        code:str = "{}: {}".format(key, self.type_of(node))

        if ("default" in inner):
            code += " = " + written(inner["default"])

        if (shape):
            kind = "object"

        ret:Symbol = Symbol(
            kind=kind,
            name=key,
            path=path,
            line=line,
            end_line=end_line,
            doc=self.doc(inner),
            annotation=self.type_of(node),
            code=code,
            required=required,
        )

        # What a list's items say about themselves belongs on this page too.
        if (shape and (shape is not inner)):
            own:Doc = self.doc(shape)

            if ((not ret.doc.summary) and own.summary):
                ret.doc.summary, ret.doc.body = own.summary, own.body

        ret.members = self.fields(shape, held, path)

        return ret

    def fields(self, node:dict, keys:tuple, holder:str) -> list[Symbol]:
        """
        Read the fields a schema lists.

        Args:
            node: a schema, or an empty dict
            keys: the keys that lead to it
            holder: the dotted path of what holds them

        Returns:
            The fields, in the order written.
        """
        needed:list = node.get("required", [])

        return [
            self.symbol(
                key,
                value,
                keys + ("properties", key),
                holder,
                key in needed,
            )
            for key, value in node.get("properties", {}).items()
        ]

    def module(self) -> Symbol:
        """
        Read the whole file.

        Returns:
            The schema, with its fields and then its definitions.
        """
        held:list[tuple[str, str]] = [
            (keyword, key)
            for keyword in DEFINITIONS
            for key in self.data.get(keyword, {})
        ]
        shape, keys = self.shape(self.data, ())
        taken:set[str] = set()

        # Fields keep their own names; a definition that shares one is
        # numbered.
        for key in shape.get("properties", {}):
            syntax.unique(self.name, key, taken)

        for keyword, key in held:
            self.definitions["#/{}/{}".format(keyword, key)] = syntax.unique(
                self.name, key, taken,
            )

        members:list[Symbol] = self.fields(shape, keys, self.name)

        for keyword, key in held:
            each:Symbol = self.symbol(
                key,
                self.data[keyword][key],
                (keyword, key),
                self.name,
                False,
            )
            each.definition = True
            members.append(each)

        doc:Doc = self.doc(self.data)

        if (self.type_of(self.data) not in ("object", "any")):
            doc.sections.insert(0, Section(
                "The file holds", "`{}`".format(self.type_of(self.data)),
            ))

        lines:int = max((end for _, end in self.lines.values()), default=0)

        return Symbol(
            kind="schema",
            name=self.name,
            path=self.name,
            line=1,
            end_line=lines + 1,
            doc=doc,
            members=members,
        )


def read_module(source:bytes, name:str) -> Symbol:
    """
    Read a JSON Schema.

    Args:
        source: the file
        name: the dotted name it is documented under

    Returns:
        The schema.

    Raises:
        ValueError: the file is not a JSON object
    """
    data = json.loads(source.decode("utf-8"))

    if (not isinstance(data, dict)):
        raise ValueError("a schema has to be a JSON object")

    root:Node = Parser(Language(tree_sitter_json.language())).parse(
        source,
    ).root_node

    return Reader(data, places(root, source), name).module()
