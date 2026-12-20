---
category: Why
tags:
    - why
description: Why the theme exists and what it replaces.
---

# Why not Material

The owner's usual theme, `mkdocs-material`, is being retired and will not be replaced by Zensical. The owner judges Zensical immature and expects the community to split over it. So new work does not assume `mkdocs-material`, and this theme is written from scratch on plain MkDocs, taking its look from the Lab Lattice design system and not from Material's.

## What it had to replace

These are the Material features the owner's sites depend on. Each is built here.

- Code copy.
- Instant navigation, minus the progress bar, which was dropped.
- Breadcrumbs.
- Navigation sections.
- Social cards.
- A version selector for `mike`.
- Admonitions, including one box type per person.
- Mermaid, with the library served from the site and not from a CDN.
- The `privacy` plugin's job, which is done by the [self-hosting plugins](self-hosting.md).

Code annotations, Material's numbered popups in code blocks, are dropped. The owner would not use them.

## Themable

The theme has to be themable, because the owner's two-person team uses different colors and fonts than the owner does. Their look is meant to live in its own repository, as a child theme that overrides what it needs. How that plugs in is not designed yet.

## A setting kept

`extra.version.provider: mike` is Material's own setting for the version selector, kept as it was.
