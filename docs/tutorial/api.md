---
category: Tutorial
tags:
    - tutorial
    - api
description: Add generated API pages for a Python module to a site.
---

# Documenting a Python module

This continues [Your first site](index.md). It adds API pages, generated from a Python file's doc comments, to that site.

## 1. Write a module

Create `greeter.py` beside `mkdocs.yaml`:

```python
"""
Greetings.
"""


def greet(name:str, excited:bool = False) -> str:
    """
    Make a greeting.

    Args:
        name: who is being greeted
        excited: whether to end with an exclamation mark

    Returns:
        The greeting.
    """
    ret = "Hello, " + name

    if excited:
        ret = ret + "!"

    return ret
```

The doc comment is in the Google style: a summary line, then sections such as `Args` and `Returns`. Types come from the hints.

## 2. Turn on the plugin

Add `api` to the plugins and give it the module, in `mkdocs.yaml`:

```yaml
plugins:
    - search
    - header-menu:
        items:
            - Home: index.md
            - Second: second.md
    - api:
        modules:
            - file: greeter.py
              name: greeter
```

`file` is relative to `mkdocs.yaml`. `name` is the module's dotted name, which becomes the page's title and the start of every anchor.

## 3. Add the section to the navigation

The plugin adds its pages to the navigation under a section called `API`. Add an empty one to `nav` so it lands where you want it:

```yaml
nav:
    - Home: index.md
    - Second: second.md
    - API: []
```

## 4. Build and read it

```powershell
mkdocs serve
```

There is a new section, API, in the left navigation. Under it is Python, then `greeter`, and under that an Overview page. The page opens with the module's description and a table of what it holds, then shows `greet` in full: its signature, the parameters as `name:Type` with their descriptions, and what it returns. Under the heading is the kind and the file and line the function is on.

## 5. Link to it

In `docs/second.md`, link to the function by its dotted name:

```markdown
Greetings come from [`greet`][greeter.greet].
```

The link goes to the right page and heading. If the name is wrong the build warns, which `--strict` turns into a failure.

## Next

[Document code](../how/api.md) covers the rest of the plugin: one page per module, `See also` sections, links to other pages and the symbol list.
