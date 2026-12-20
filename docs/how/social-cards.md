---
category: How
tags:
    - social-cards
description: Draw a preview image for each page, for link previews.
---

# Make social cards

The `social-cards` plugin draws a 1200 by 630 PNG for each page and adds the `og:image` and Twitter tags that link previews read.

```yaml
site_url: https://greysondn.github.io/mkdocs-lab-lattice/

plugins:
    - social-cards
```

`site_url` is required, because the tags need an absolute address. Without it no tags are written.

A card has the page's title and, under it, the page's `description` from front matter. The plugin uses Pillow only, so there is no native library to install. The colors are Lab Lattice's dark palette and the fonts are the theme's.

```yaml
---
description: The sentence under the title.
social: false
---
```

`social: false` skips a page.

| Option | Default | Meaning |
| --- | --- | --- |
| `enabled` | `true` | Set to `false` to skip drawing, for fast local builds. |
| `directory` | `assets/social` | Where in the built site the cards go. |
| `display_font` | the theme's Chelsea Market | A font file for titles. |
| `body_font` | the theme's Bitter | A font file for descriptions. |
| `background`, `foreground`, `muted`, `accent` | the theme's | Colors, as hex strings. |

There is no cache yet, so every build redraws every card, including the ones that did not change. The card layout is a first version and has not been reviewed.
