---
category: Reference
tags:
    - reference
    - theme
description: Every setting the theme reads, and the page kinds it provides.
---

# Theme settings

## `theme`

```yaml
theme:
    name: lab-lattice
    palette: [dark]
    tabs: false
```

| Option | Default | Values |
| --- | --- | --- |
| `name` | none | `lab-lattice`. |
| `palette` | `[dark]` | A list of `dark` and `light`. With both there is a lights switch. See [Choose the palettes](../how/palettes.md). |
| `tabs` | `false` | `true` limits the left navigation to the open top-level section, and, with no `header-menu` plugin, draws one tab per top-level `nav` entry in the header. |
| `include_search_page` | `true` | Makes the `search` plugin build `search.html` from the theme's template. |

The theme sets `include_search_page` and leaves the search plugin's `search_index_only` off. Local search uses the `search` plugin's own engine: list `search` in `plugins`. Results go on a page of their own, at an address that can be shared, and arriving at a result highlights the matched terms.

## `extra`

```yaml
extra:
    version:
        provider: mike
    parent_site:
        title: All projects
        url: https://example.invalid/
    people:
        reviewer:
            color: "#8bc34a"
```

| Setting | Meaning |
| --- | --- |
| `version.provider` | `mike` turns on the [version selector](../how/versions.md). |
| `parent_site.title`, `parent_site.url` | A link in the header back to the site that holds this one. |
| `people` | The people of the project. See [Add people](../how/people.md). |

## Other MkDocs settings

- `site_url` is needed by the `social-cards` plugin, by the `selfhost` plugins to know the site's own host, and by `mike`.
- `copyright` is shown in the footer, beside the links to the slash pages.
- `extra_css` and `extra_javascript` are rendered by the theme.

## Page kinds

A page chooses its kind with `template:` in its front matter.

| Kind | Template | Layout |
| --- | --- | --- |
| Main | `main.html` | The default: navigation on the left, the page, contents on the right. |
| Slash | `kinds/slash.html` | The page alone, centered, with no navigation. |

Every kind extends `base.html`. The `slashpages` plugin applies the slash kind to its pages.

## Features of the page

These need no setting.

- **Breadcrumbs** above the page.
- **Instant navigation.** Links inside the site swap the page body without a reload and prefetch on hover. A link with `data-no-instant` loads normally, and so do links to other sites, other versions and the parent site.
- **Code copy** on code blocks.
- **Anchors.** A link beside every heading from `h2` to `h4` that has an id, shown on hover, which copies the heading's address.
- **A contents column** on the right, outlining every heading section that is on screen. It is hidden below 1180px.
- **A Menu button** below 760px, which folds the navigation.

## Design system

The look is [Lab Lattice](https://github.com/greysondn/claude_standards), the owner's design system, whose files the theme carries a copy of. Colors, spacing and fonts are tokens. The theme adds no color of its own, which is why a person's color is mixed from the surface and ink tokens.

Fonts are Bitter for text, Chelsea Market for headings and Hack for code.
