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

The names it knows are `about`, `ai`, `changelog`, `colophon`, `contact`, `faq`, `ideas`, `privacy`, `roadmap`, `sitemap`, `slashes` and `tags`. The owner chose them, after slashpages.net.

## Who writes them

You do. A page's content is the project's own statement about itself, and the plugin does not write one for it. A listed page with no `docs/<name>.md` is a warning, which `--strict` turns into a failure.

Two are the exception. If `docs/colophon.md` does not exist, the plugin generates it: the versions of MkDocs, the theme and the plugins, and the build date. If `docs/changelog.md` does not exist, it generates one from a `CHANGELOG.md`, `changelog.md`, `changes.md` or `CHANGES.md` beside `mkdocs.yaml`. This site's [colophon](../colophon.md) is generated. The plugin writes the pages that are facts. That is four of the twelve.

- `/sitemap` lists every page you wrote, and the slash pages the plugin generated, nested by folder. A folder with no `index.md` is named without a link. Pages other plugins generate, such as one for each tag, are left out. Titles are read the way MkDocs reads them: the `title:` in the front matter, then the first heading, then the file's name.
- `/slashes` lists the slash pages this site has, with what each is for.
- `/tags` is not written here. It is the tag index that the [`tags` plugin](tags.md) writes, so the footer link goes there, and a build warns if the index is missing. If you have moved that plugin's folder with `tags_dir`, say where the index is with `tags_page`.

Write `docs/sitemap.md` or `docs/slashes.md` yourself and the plugin uses yours.

| Option | Default | Meaning |
| --- | --- | --- |
| `pages` | none | The slash pages this site has. |
| `changelog_file` | search the names above | The changelog file, beside `mkdocs.yaml`. |
| `template` | `kinds/slash.html` | The template slash pages use. |
| `tags_page` | `tags/index.md` | The tag index that `/tags` links to. |

A page that is not a slash page can use the slash kind by naming the template in its front matter: `template: kinds/slash.html`.
