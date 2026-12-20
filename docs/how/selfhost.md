---
category: How
tags:
    - selfhost
    - privacy
description: Serve every font, script and image from the site, and fail the build when something is not.
---

# Keep everything self-hosted

Three plugins keep a site from loading anything from another host. List them in this order:

```yaml
plugins:
    - selfhost
    - woff2
    - selfhost-check
```

The order matters. `selfhost` runs first so that the files it downloads can be converted by `woff2`, and `selfhost-check` runs last so it sees the rewritten pages.

## selfhost

Downloads what pages and stylesheets load from other hosts into `assets/external/` in the built site, rewrites the pages to match, and drops `preconnect` links, which ask the browser to contact a host before the page has said it needs anything from it. Downloads are kept in `.cache/selfhost/`, so a second build is quicker and works offline for what it has already fetched. Add the cache to `.gitignore`.

| Option | Default | Meaning |
| --- | --- | --- |
| `skip` | none | Hosts to leave alone, neither downloaded nor rewritten. |
| `directory` | `assets/external` | Where in the built site downloads are saved. |
| `cache_dir` | `.cache/selfhost` | Where downloads are kept between builds. An empty string turns the cache off. |
| `user_agent` | the plugin's own | What the downloader calls itself. |
| `timeout` | `30.0` | Seconds to wait on one download. |

The site's own host, taken from `site_url`, is always left alone.

## woff2

Converts every TTF and OTF in the built site to WOFF2, in place, and updates the stylesheets. It repackages the font and does not edit, rename or subset it. It has no options.

## selfhost-check

Warns about anything the built site still loads from another host. With `--strict` the warning fails the build.

| Option | Default | Meaning |
| --- | --- | --- |
| `allow` | none | Hosts that may be loaded from without a warning. |

The site's own host is always allowed. Links the reader follows, such as the one to this repository, are not loads, and are not reported.
