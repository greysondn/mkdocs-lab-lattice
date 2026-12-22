---
category: Reference
tags:
    - reference
description: The front matter keys and the comment markers the theme and plugins read.
---

# Front matter and markers

## Front matter

Keys at the top of a page, between two lines of `---`.

| Key | Read by | Meaning |
| --- | --- | --- |
| `template` | MkDocs | The page kind. `kinds/slash.html` is the slash kind. |
| `tags` | `tags` | A list of tags. |
| `category` | `tags` | One category. |
| `description` | `social-cards` | The sentence under the title on the card. |
| `social` | `social-cards` | `false` skips the page's card. |
| `title` | MkDocs, `api` | The page's title. It is also the link text in a symbol's "pages that link here" list, where the first heading is used if there is none. |

## Comment markers

Markers are HTML comments on a line of their own.

| Marker | Read by | Meaning |
| --- | --- | --- |
| `<!-- ai-lock: reason -->` | `provenance` | Starts a locked region. The reason is optional. |
| `<!-- /ai-lock -->` | `provenance` | Ends it. |
| `<!--prov:N-->` | `provenance`, the theme | Written by the plugin before each block, and read by the theme. Never write one. |

Markers inside a fenced block are text, not markers. See [Lock a passage](../how/locks.md).

## Links

| Written | Where | Result |
| --- | --- | --- |
| `[text][pkg.mod.Name]` | a page or a doc comment | A link to the API page and heading of that symbol. Write `language/pkg.mod.Name` where two languages share the name. |
| `[text](path/to/page.md)` | a doc comment | A link to a page, relative to the API plugin's `source_root`. |
| `target: description` | a `See also` section | A link to a page or symbol with a description. |

## Doc comment sections

Google style. These are read: `Args`, `Arguments`, `Parameters`, `Raises` and `Attributes` (each entry is `name: description`, with a type taken from the hint), `Returns`, `Example` and `Examples` (shown literally), and `See also`. Any other section name is kept and shown under its own label.
