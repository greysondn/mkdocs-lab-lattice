# mkdocs-lab-lattice

A MkDocs theme in the Lab Lattice design system. It replaces `mkdocs-material` in the owner's projects. The plan, the decisions and the wish list are in the owner's standards repo, `documentation/` (`CLAUDE.md` and `wanted.md` there). Read them before changing anything.

@../claude_standards/coding-standards/CLAUDE.md
@../claude_standards/coding-standards/code-style.md
@../claude_standards/coding-standards/python.md
@../claude_standards/coding-standards/javascript.md
@../claude_standards/coding-standards/html.md
@../claude_standards/coding-standards/css.md
@../claude_standards/documentation/CLAUDE.md

## Rules for this repo

- The theme is the package `mkdocs_lab_lattice/`. Templates, `theme.css` and the design system sit inside it, because MkDocs serves a theme's files from there.
- `mkdocs_lab_lattice/lab-lattice/` is a copy of the design system from the standards repo. Do not edit it here; change it in the standards repo and copy it again. Follow its `CLAUDE.md` for the theme's look. Never add a color or a shadow.
- A page kind is a template under `kinds/`, chosen by `template:` in a page's front matter. `main.html` is the default kind. Every kind extends `base.html`.
- Each feature (the table of contents, and later code copy, search and the rest) lives in its own folder under `mkdocs_lab_lattice/features/<name>/`, with its own template partial, CSS and JavaScript. A feature depends only on MkDocs variables and Lab Lattice tokens, never on another feature or on the theme's own markup (pass selectors in through `data-` attributes), so it can be moved into a plugin of its own later. For now they all live here.
- Plugins are separate packages in their own repos that this theme depends on. Do not put a plugin in here.
- Try the theme with `example/`: `mkdocs build` from that folder.
