---
category: How
tags:
    - api
description: Generate API pages from Python source, link to them, and link out of them.
---

# Document code

The `api` plugin reads Python files with tree-sitter and writes a page for each module, class and package. [Documenting a Python module](../tutorial/api.md) is the walk-through. This page is the rest of it.

```yaml
plugins:
    - api:
        source_root: .
        page_per: class
        modules:
            - file: mkdocs_api/plugin.py
              name: mkdocs_api.plugin
```

| Option | Default | Meaning |
| --- | --- | --- |
| `modules` | none | The modules to document. Each has a `file` (relative to `mkdocs.yaml`) and optionally a `name`, the dotted module name. The name defaults to the file's name. |
| `folder` | `api` | The folder under the docs folder the pages go in. |
| `page_per` | `class` | `class` or `module`. See below. |
| `source_root` | the folder of `mkdocs.yaml` | The folder source paths are shown relative to. |
| `provenance` | `true` | Whether to show who wrote each symbol. |
| `nav_title` | `API` | The title of the navigation section the pages are added to. |

If `nav` already holds a list under the `nav_title`, the pages are added to the end of it. Otherwise a new section is added. That is how this site has hand-written reference pages and the generated tree under one `API` heading.

## What a page shows

Everything: private names, and symbols with no doc comment, which show their signature only. A page opens with the description and tables of what it holds, in alphabetical order, then each item in full in source order. Under each heading is its kind and its file and line. Each parameter, return value and exception is a block: `name:Type` on its own line, then its description, however long.

Types come from the hints and are `Unknown` where there is none, which is accurate, except for `self` and `cls`.

## One class per page, or one module

With `page_per: class` each top-level class has its own page, and the module's page lists the classes and holds the functions and variables. With `page_per: module` a module is one page. Python's own documentation uses the second. The navigation goes package, module and, in class mode, class. A package that is not itself a configured module gets a page listing what it holds.

## Writing doc comments

The style is Google's: a summary, extended text, then sections.

```python
def resolve(target:str) -> str:
    """
    Turn a target into an address.

    Args:
        target: a page, or a dotted name

    Returns:
        The address.

    See also:
        docs/how/api.md: The page that describes this
        mkdocs_api.xref.XrefProcessor: How names become links
    """
```

Doc text is Markdown and keeps its line breaks, so a list in a description needs a blank line before it. Without it the list is not a list. It is a paragraph that contains asterisks. A section named `Example` or `Examples` is shown literally, in a fence.

## Links

| From | To | Write |
| --- | --- | --- |
| a page | a symbol | `[text][pkg.mod.Name]`. It leads to the right page and heading in either `page_per` mode. A name that is not a symbol is a warning. |
| a doc comment | a page | A link to the page's source file, relative to `source_root`: `[the guide](docs/how/api.md)`. The build rewrites it. A missing page is a warning. |
| a doc comment | a page or symbol | An entry in a `See also` section: `target: description`, where the target is a `.md` path or a dotted name. |

Each symbol ends with a list called "pages that link here", built from the site's pages and from other symbols' doc comments. The link text is the page's `title` or its first heading.

## The symbol list

At the end of a build the plugin writes `objects.inv` at the site's root, in the format Sphinx reads, so that other sites can link into this one. It lists Python names only.

## Not built

Only Python is read. A file in any other language is not documented incorrectly. It is not documented. Types inside signatures are not links.
