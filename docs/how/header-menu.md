---
category: How
tags:
    - navigation
description: Build the menu in the header, with dropdowns, and link back to a parent site.
---

# Build the header menu

The `header-menu` plugin draws a menu in the header. It is written like MkDocs' `nav`.

```yaml
plugins:
    - header-menu:
        items:
            - Overview: index.md
            - Tutorial: tutorial/index.md
            - Extras:
                - Tags: tags/index.md
                - Source: https://github.com/greysondn/mkdocs-lab-lattice
```

An entry is one of:

| Written as | Meaning |
| --- | --- |
| `Title: page.md` | A page of the site. |
| `Title: https://address` | A link to another site. |
| `Title: [entries]` | A dropdown holding more entries. |

The entry for a page is lit when the page is current. An `index.md` below the docs root stays lit for every page in its folder, so `Tutorial: tutorial/index.md` is lit throughout the tutorial. A dropdown is lit when one of its entries is. Dropdowns open on hover, on focus and on click.

A listed page that does not exist is a warning, which `--strict` turns into a failure. It is the same page either way.

## With the left navigation

With a menu configured, the theme does not draw its automatic tabs. The theme option `tabs: true` still has an effect, though not on tabs: the left navigation shows only the open top-level section, which keeps a large site's navigation short.

## A link back to a parent site

A project published as a subsite can link back to the site that holds it:

```yaml
extra:
    parent_site:
        title: All projects
        url: https://example.invalid/
```

The link appears at the left of the header.

## Without the plugin

The theme option `tabs: true` alone draws one tab per top-level `nav` entry. A section's tab goes to its first page.
