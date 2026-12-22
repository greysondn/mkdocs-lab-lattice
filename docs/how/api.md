---
category: How
tags:
    - api
description: Generate API pages from Python, Glorp, JavaScript, TypeScript and CSS source and from JSON Schema, link to them, and link out of them.
---

# Document code

The `api` plugin reads Python, Glorp, JavaScript, TypeScript and CSS files with tree-sitter and writes a page for each module, class and package. [Documenting a Python module](../tutorial/api.md) is the walk-through. This page is the rest of it.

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

## Glorp

Glorp needs the `glorp` extra, which also colors `glorp` code fences.

```powershell
pip install "mkdocs-lab-lattice[glorp] @ git+https://github.com/greysondn/mkdocs-lab-lattice.git"
```

The extra compiles the Glorp grammar as it installs, so it needs a C compiler, such as Microsoft's C++ Build Tools on Windows. Without the extra, the rest of the theme works as before, and a `.glorp` module is a warning.

A `.glorp` file is listed under `modules` as a Python file is, and its pages read the same way. Doc comments are read where Glorp allows them: on a module, a class, a function or method, and a field. A module's variables and constants have none, so they show their signature only. Imports are not shown.

## JavaScript and TypeScript

List the file under `modules`. The suffix picks the grammar: `.js`, `.jsx`, `.mjs` and `.cjs` for JavaScript, `.ts`, `.mts`, `.cts` and `.tsx` for TypeScript. Nothing extra is installed.

Classes, interfaces, enums, namespaces, functions, type aliases and variables are shown, exported or not, each as its declaration is written. A `const` holding a function is a function. A script wrapped in `(function () { ... })();` is read from the inside. Imports, `require` among them, code that only runs and names taken apart from another value (`const { a } = b`) are not shown.

A doc comment is a `/** */` comment before the declaration, in the form TSDoc and JSDoc share:

```typescript
/**
 * Turn a target into an address.
 *
 * @param target - a page, or a dotted name
 *
 * @returns the address
 *
 * See the note on links.
 *
 * @see docs/how/api.md The page that describes this
 */
function resolve(target: string): string {
```

The first paragraph is the summary. `@param`, `@returns`, `@throws`, `@example` and `@see` become the same parts a Python page has, any other tag is a part under its own name, and `{@link name}` is shown as code, or as a link if it is a web address. In JavaScript the types come from `{Type}` in the tags.

The first comment in a file is the module's when a blank line or an import follows it, or when it carries `@module`, `@file` or `@packageDocumentation`.

## CSS

A `.css` file's page lists its rules, custom properties and `@keyframes`. A rule inside `@media` or `@supports` is shown inside it, so the signature says when it applies. Doc comments are `/** */` comments before a rule, a property or an animation. A plain `/* */` comment is left alone.

The CSS grammar does not read an escaped dot in a selector, as in `.p-\.25`. The build warns, which fails a strict build.

## Glorp annotations

A Glorp project can describe a game's classes, variables and functions in YAML, with no source for them. List the file in place of a module:

```yaml
plugins:
    - api:
        modules:
            - annotations: notes.yaml
```

Each namespace in it is a module page: its classes with their fields and methods, its variables and its functions, with the address of each. This needs [glorp](https://github.com/greysondn/glorp) installed beside the theme.

## File schemas

A `.json` file in `modules` is read as a [JSON Schema](https://json-schema.org/), and documents the files it describes, JSON or YAML. Those files are not read, so their fields are described in the schema.

```yaml
modules:
    - file: harbour.schema.json
      name: harbour
```

The name defaults to the file's name without `.json` or `.schema.json`.

The pages are under File Schemas. A field with fields of its own, or a list or map of them, is documented like a class. A definition from `$defs` or `definitions` is listed apart, and a field that uses one links to it. `description` is Markdown, and may hold `[text][name]` links; `markdownDescription` is used in its place where there is one, and `title` where there is neither.

Types, required fields, allowed values, defaults, limits, `pattern`, `format` and `examples` are written out. Any other keyword, such as `if` or `oneOf`, is shown as JSON under "Other rules". A `$ref` to another file is named, not followed.

## What a page shows

Everything: private names, and symbols with no doc comment, which show their signature only. A page opens with the description and tables of what it holds, in alphabetical order, then each item in full in source order. Under each heading is its kind and its file and line. Each parameter, return value and exception is a block: `name:Type` on its own line, then its description, however long.

Types come from the hints and are `Unknown` where there is none, which is accurate, except for `self` and `cls`.

## One class per page, or one module

With `page_per: class` each top-level class has its own page, and the module's page lists the classes and holds the functions and variables. With `page_per: module` a module is one page. Python's own documentation uses the second. The navigation goes language, package, module and, in class mode, class. A package that is not itself a configured module gets a page listing what it holds.

## Where the pages go

Each language has its own folder of pages and its own section of the navigation: Python, Glorp, JavaScript, TypeScript, CSS and File Schemas, whose folder is `schema`. A folder follows for each part of the dotted name.

| Symbol | Page |
| --- | --- |
| the Python module `pkg.mod` | `api/python/pkg/mod.md` |
| its class `Thing` | `api/python/pkg/mod/Thing.md` |
| the TypeScript module `pkg.mod` | `api/typescript/pkg/mod.md` |

So two languages can use one name. A part of a name that is `index` or `README` gets an underscore, as `index_`, because MkDocs gives those file names to the folder's own page. Anchors are the dotted name, without the language.

## Writing doc comments

In Python and Glorp the style is Google's: a summary, extended text, then sections.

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
| a page | a symbol | `[text][pkg.mod.Name]`, or `[text][python/pkg.mod.Name]` to say which language. It leads to the right page and heading in either `page_per` mode. |
| a doc comment | a page | A link to the page's source file, relative to `source_root`: `[the guide](docs/how/api.md)`. The build rewrites it. A missing page is a warning. |
| a doc comment | a page or symbol | An entry in a `See also` section: `target: description`, where the target is a `.md` path or a dotted name, with or without a language. |

A name with no language means the language it is written in: a doc comment's own, or an API page's. If that language does not have it, or the page is one of yours, it means whichever language does. A name that more than one language has is then ambiguous, and one that none has is missing. Both are warnings.

Each symbol ends with a list called "pages that link here", built from the site's pages and from other symbols' doc comments. The link text is the page's `title` or its first heading.

## The symbol list

At the end of a build the plugin writes `objects.inv` at the site's root, in the format Sphinx reads, so that other sites can link into this one. Every name is listed in the Python domain, Glorp names included, as Sphinx has no Glorp one. A name two languages share is listed once for each, as `python/pkg.mod` and `typescript/pkg.mod`.

## Not built

Only the languages above are read. A file in any other language is not documented incorrectly: give it to the plugin and it is read as Python, so do not. Types inside signatures are not links.
