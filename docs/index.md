---
category: Overview
tags:
    - overview
description: A MkDocs theme in the Lab Lattice design system, and the plugins that come with it.
---

# Lab Lattice for MkDocs

A MkDocs theme in the [Lab Lattice](reference/theme.md#design-system) design system. It replaces `mkdocs-material` and ships with the plugins its features need, so installing the theme installs everything.

This site is built with the theme and its plugins. When a page here says a feature exists, the page you are reading uses it, so a broken feature is found on the page that describes it.

## What it does

- **Layout:** a sticky left navigation with foldable sections, the page, and a contents column on the right that outlines every heading section on screen.
- **Navigation:** breadcrumbs, instant page swaps, a header menu with dropdowns, and a local search page.
- **Palettes:** dark, light, or both with a lights switch.
- **Writing:** admonitions, code copy, Mermaid diagrams (railroad diagrams included), tags and categories, slash pages such as `/about` and `/colophon`, and chat threads.
- **Code:** API pages read from Python source with tree-sitter, with cross references, backlinks and a symbol list for other sites to link into (`objects.inv`).
- **Provenance:** an icon beside each block, and beside each API heading, saying who wrote it, from `git blame`. Passages can be locked against model edits.
- **Privacy:** everything a page loads is served from the site itself.
- **Reports:** a coverage page from coverage.py's JSON report, and social cards for link previews.

## Status

Early. The theme works and builds this site. Items the owner has not decided yet are not documented, and some of what is documented is a first choice, which the page says where it matters. The [Why](why/index.md) section records which is which.

## Where to go

| If you want to... | Go to |
| --- | --- |
| Make a first site | [Your first site](tutorial/index.md) |
| Do one particular thing | [How](how/index.md) |
| Know why something is the way it is | [Why](why/index.md) |
| Look up a setting or a marker | [Theme settings](reference/theme.md) |
| Look up a function or class | The API tree on the left, under [API](reference/index.md) |

## Install

The theme is not on PyPI. Install it from its repository:

```powershell
pip install git+https://github.com/greysondn/mkdocs-lab-lattice.git
```

It needs Python 3.10 or newer. The plugins are in the same package, so there is nothing else to install for the theme itself. Some features need more packages; the page for each feature says which.
