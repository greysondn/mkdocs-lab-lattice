---
category: Reference
tags:
    - reference
    - plugins
description: Each plugin in the package, what it does, and where its options are described.
---

# Plugins

All of these are in the one package, and installing the theme installs them. Their options are the attributes of the `Config` class named in the table, which have descriptions, and the how-to pages give examples.

| Plugin | Does | Options | How |
| --- | --- | --- | --- |
| `api` | API pages from Python, Glorp, JavaScript, TypeScript and CSS source, and from JSON Schema. | [`ApiConfig`][mkdocs_api.plugin.ApiConfig] | [Document code](../how/api.md) |
| `coverage` | A page from coverage.py's report. | [`CoverageConfig`][mkdocs_coverage.plugin.CoverageConfig] | [Show test coverage](../how/coverage.md) |
| `header-menu` | The menu in the header. | [`HeaderMenuConfig`][mkdocs_header_menu.plugin.HeaderMenuConfig] | [Build the header menu](../how/header-menu.md) |
| `provenance` | Who wrote each block, and lock markers. | [`ProvenanceConfig`][mkdocs_provenance.plugin.ProvenanceConfig] | [Lock a passage](../how/locks.md) |
| `selfhost` | Downloads what a site loads from other hosts. | [`SelfHostConfig`][mkdocs_selfhost.plugin.SelfHostConfig] | [Keep everything self-hosted](../how/selfhost.md) |
| `selfhost-check` | Warns about what is still loaded from other hosts. | [`SelfHostCheckConfig`][mkdocs_selfhost_check.plugin.SelfHostCheckConfig] | [Keep everything self-hosted](../how/selfhost.md) |
| `slashpages` | `/about`, `/colophon` and the others. | [`SlashPagesConfig`][mkdocs_slashpages.plugin.SlashPagesConfig] | [Add slash pages](../how/slash-pages.md) |
| `social-cards` | A preview image for each page. | [`SocialCardsConfig`][mkdocs_social_cards.plugin.SocialCardsConfig] | [Make social cards](../how/social-cards.md) |
| `tags` | Tags and categories. | [`TagsConfig`][mkdocs_tags.plugin.TagsConfig] | [Add tags and categories](../how/tags.md) |
| `woff2` | Converts fonts to WOFF2. | [`Woff2Config`][mkdocs_woff2.plugin.Woff2Config] | [Keep everything self-hosted](../how/selfhost.md) |

## Order

The order in `plugins:` matters in one place: `selfhost`, then `woff2`, then `selfhost-check`. `selfhost` runs first so that what it downloads is converted by `woff2`, and `selfhost-check` runs last so that it sees the rewritten pages.

Plugins that are on while `search` is not listed lose the search box: naming any plugin replaces MkDocs' default list, which is `search` alone.

## Not plugins

The theme's features, such as the contents column, the palette switch and the chat colors, are in the theme and need no plugin. [Why the features are separate](../why/features.md) says how they are kept apart. `robust-chat` and `mike` are separate packages that the theme knows how to draw.
