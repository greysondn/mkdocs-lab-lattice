---
category: Reference
tags:
    - reference
description: Settings, markers and the generated API of the theme and its plugins.
---

# API

Reference for the theme and its plugins. Three pages are written by hand and the rest of this section is generated from the source.

| Page | Holds |
| --- | --- |
| [Theme settings](theme.md) | The `theme` options, the `extra` settings, page kinds and the design system. |
| [Plugins](plugins.md) | Each plugin, its job, and where its options are listed. |
| [Front matter and markers](markers.md) | What a page may say about itself, and the comments the plugins read. |

The generated pages are in the left navigation under this heading, by package, then module, then class. Every module of the theme and its plugins is there, private names included. A plugin's options are the attributes of its `Config` class, and each has a description.

The hand-written pages and the generated ones link to each other. A symbol's page ends with a list of the pages that link to it.

The symbol list for other sites to link into this one is `objects.inv`, at the root of the site.
