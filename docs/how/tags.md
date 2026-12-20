---
category: How
tags:
    - tags
    - navigation
description: Tag pages, give each one a category, and get a listing page for each.
---

# Add tags and categories

Tags and categories go in a page's front matter.

```yaml
---
tags:
    - provenance
    - navigation
category: How
---
```

`tags` is a list. `category` is one name: a page has one category, not several.

Turn the plugin on:

```yaml
plugins:
    - tags
```

The plugin writes an index of all tags and a page for each one, and the same for categories. Each page ends with links to its own tags and its category. This site lists them under [Extras](../tags/index.md).

| Option | Default | Meaning |
| --- | --- | --- |
| `tags_dir` | `tags` | The folder of tag pages and the tag index. |
| `categories_dir` | `categories` | The folder of category pages and the category index. |

Tags that become the same slug are one tag, and the first spelling wins: `Examples` and `examples` are one. The other spelling is not told. The folder names and the one-category rule are first choices.

This site uses the category for the Diataxis kind of a page (Tutorial, How, Why) and tags for the feature the page is about.
