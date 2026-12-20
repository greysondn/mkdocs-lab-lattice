---
category: How
tags:
    - slashpages
    - navigation
description: Add pages such as /about and /colophon, linked from the footer.
---

# Add slash pages

A slash page is a page that every site tends to have at a short address: `/about`, `/colophon` and so on. The `slashpages` plugin gives them their own page kind, which has no navigation, and links them from the footer.

```yaml
plugins:
    - slashpages:
        pages:
            - about
            - colophon
```

The names it knows are `about`, `ai`, `changelog`, `colophon`, `contact`, `faq`, `ideas`, `privacy` and `roadmap`. The owner chose them, after slashpages.net.

## Who writes them

You do. A page's content is the project's own statement about itself, and the plugin does not write one for it. A listed page with no `docs/<name>.md` is a warning, which `--strict` turns into a failure.

Two are the exception. If `docs/colophon.md` does not exist, the plugin generates it: the versions of MkDocs, the theme and the plugins, and the build date. If `docs/changelog.md` does not exist, it generates one from a `CHANGELOG.md`, `changelog.md`, `changes.md` or `CHANGES.md` beside `mkdocs.yaml`. This site's [colophon](../colophon.md) is generated. The plugin writes facts. The other seven are statements, and it has none to make.

| Option | Default | Meaning |
| --- | --- | --- |
| `pages` | none | The slash pages this site has. |
| `changelog_file` | search the names above | The changelog file, beside `mkdocs.yaml`. |
| `template` | `kinds/slash.html` | The template slash pages use. |

A page that is not a slash page can use the slash kind by naming the template in its front matter: `template: kinds/slash.html`.
