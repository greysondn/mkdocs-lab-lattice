---
category: How
tags:
    - versions
    - navigation
description: Publish several versions of a site with mike and let readers switch between them.
---

# Add a version selector

Versions are published with [mike](https://github.com/jimporter/mike), which keeps each version in its own folder on the `gh-pages` branch. The theme draws the selector. Turn it on:

```yaml
extra:
    version:
        provider: mike
```

Publish a version:

```powershell
mike deploy --push --update-aliases 1.0 latest
mike set-default --push latest
```

The first command publishes version `1.0` and points the alias `latest` at it. `latest` is a name for `1.0`, which is a name for a folder. The second makes the site's root open on `latest`.

## How the selector works

The selector reads `versions.json`, which mike writes at the root of the published site, from one folder above the current version. If it cannot read it, for instance on a site that is served without mike, the selector stays hidden. Switching version keeps the same page when the other version has it, and goes to that version's home page when it does not. The reader finds out which by arriving.

## On Windows

Run `mike` from a shell that has the virtual environment's `Scripts` folder on its path, or it cannot find `mkdocs`. It failed from Git Bash and worked from PowerShell. The cause was not investigated, because PowerShell worked.
