# mkdocs-lab-lattice

A MkDocs theme in the Lab Lattice design system. It replaces `mkdocs-material` in the owner's projects. The plan and the decisions are in the owner's standards repo, `documentation/CLAUDE.md`. Read it before changing anything. What the owner wants and has not built is the site's `/ideas` page (`docs/ideas.md`).

What the theme and its plugins do, how to use them and why they are built as they are is in the documentation site, which is the only place for it: <https://greysondn.github.io/mkdocs-lab-lattice/>. Its source is `docs/` and `mkdocs.yaml`. This file holds only the rules for working in the repo. Do not describe a feature here; describe it on its page.

@../claude_standards/coding-standards/CLAUDE.md
@../claude_standards/coding-standards/code-style.md
@../claude_standards/coding-standards/python.md
@../claude_standards/coding-standards/javascript.md
@../claude_standards/coding-standards/html.md
@../claude_standards/coding-standards/css.md
@../claude_standards/documentation/CLAUDE.md
@../claude_standards/documentation/tone.md

## Layout of the repo

- The theme is the package `mkdocs_lab_lattice/`. Templates, `theme.css` and the design system sit inside it, because MkDocs serves a theme's files from there.
- `lab-lattice/` at the repo root is the full copy of the design system from the standards repo. Do not edit it here; change it in the standards repo and copy it again. Follow its `CLAUDE.md` for the theme's look. Never add a color or a shadow.
- `mkdocs_lab_lattice/lab-lattice/` holds only the files the theme uses, because MkDocs publishes every file in the theme folder. It is generated: run `invoke sync` after changing the full copy or the file lists in `tasks.py`, and commit the result. Do not edit it by hand.
- A page kind is a template under `kinds/`, chosen by `template:` in a page's front matter. `main.html` is the default kind. Every kind extends `base.html`.
- Each feature lives in its own folder under `mkdocs_lab_lattice/features/<name>/`, with its own template partial, CSS and JavaScript. A feature depends only on MkDocs variables and Lab Lattice tokens, never on another feature or on the theme's own markup (pass selectors in through `data-` attributes), so it can be moved into a plugin of its own later.
- Each plugin is a package beside the theme (`mkdocs_api/`, `mkdocs_tags/` and so on) and is written to move into its own repo. New plugins are built here and extracted into their own packages when they are ready. `mkdocs_selfhost_check/` depends on nothing but MkDocs, and `mkdocs_selfhost/` uses its finder: keep the first free of anything from the theme.
- `example/` is a fixture for trying features, with its own small package to document (`example/sample/`). Try the theme with it: `mkdocs build --strict` from that folder. It does not document the theme's code, because a docstring's `See also` has to resolve in whichever site documents it.
- Plugin order in `plugins:` matters: `selfhost`, then `woff2`, then `selfhost-check`.

## Documentation

- The documentation site is the only documentation. The `README.md` is a few lines pointing at it. Do not add other docs files, and do not repeat a page's facts in a comment, the README or here.
- When you change a feature, change its page. Plugin options are described once, as the doc comments on each plugin's `Config` class, and the pages link to them.
- Build it with `mkdocs build --strict`, after `coverage run ...` and `coverage json` for the coverage page (see `invoke coverage`). The module list under the `api` plugin in `mkdocs.yaml` is written by hand: add a module there when you add one.
- It follows the owner's Diataxis arrangement and `documentation/tone.md`. Pages that state the owner's own position (use of models, contributing, privacy) are the owner's to write.
- `.github/workflows/docs.yaml` publishes it to `gh-pages` with mike.

## Rules for changes

- The theme does not write what a project says about itself, and does not choose a person's colors. The theme ships two people, `greysondn` and `claude`; a teammate's entry belongs in that teammate's project or a child theme.
- Do not edit `mkdocs-robust-chat` from here. The chat feature fills its `--rc-*` variables from tokens and re-runs `window.robustChat.enhance` after a swap.
- Tests: `python -m pytest tests`. Test classes use `unittest`.
- Windows line endings in source are normalised where it is read (a stray `\r` stopped `inspect.cleandoc` from dedenting); do the same in any new reader.

## Gotchas

- The search feature talks to the `search` plugin's worker through its `postMessage` protocol (`{init: true}`, `{query}`, then `config`, `allowSearch` and `results` messages). That is the plugin's internal interface and may change. The theme does not load the plugin's `main.js`.
- Mermaid is vendored unmodified in `features/mermaid/vendor/` (version and licenses in `vendor/README.txt`). To update it, `npm pack mermaid`, copy `dist/mermaid.min.js` and the licenses over, and say the version in `vendor/README.txt`.
- Instant navigation changes the page's address before the new page's scripts and styles are compared with the old, so never read a relative `src`, `href` or `data-` address back after the first move: `features/instant/` notes the page's assets once, before the first navigation, and `features/mermaid/` makes its library address absolute when its script starts.
- Mermaid 13 draws every `.mermaid` element by itself when it loads into a page that has finished loading (always true after a swap) and mistakes the `<code>` markup for the diagram, so the feature records each diagram's source and sets `data-processed` before the library loads.
- Links outside `.site-body` and the `data-instant-swap` parts (site name, footer) are not replaced, so their relative addresses belong to the first page loaded: `instant.js` resolves each link with `targetOf` against the page its markup was rendered for.
- A swap takes the `href` off every link it removes (`retire`), because a press that starts on a link can end as a click on it after it is detached, and the browser then follows its relative address from the new page.
- Test navigation by clicking from a page with no diagram to one with a diagram, not only by loading the page.
- A marker comment may not go before a page's title (`provenance` skips a leading `# ` heading when the page has no `title:`), because MkDocs finds the title only if the first element is the heading.
- MkDocs reads anchor ids from the tree before escapes are undone, so the `api` plugin escapes underscores in an id only when the path has a double underscore.
- On Windows, run `mike` from PowerShell with the venv's `Scripts` folder on the path.
