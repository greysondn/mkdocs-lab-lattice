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
- `lab-lattice/` at the repo root is the full copy of the design system from the standards repo. Do not edit it here; change it in the standards repo and copy it again. Follow its `CLAUDE.md` for the theme's look. Never add a color or a shadow.
- `mkdocs_lab_lattice/lab-lattice/` holds only the files the theme uses, because MkDocs publishes every file in the theme folder. It is generated: run `invoke sync` after changing the full copy or the file lists in `tasks.py`, and commit the result. Do not edit it by hand.
- A page kind is a template under `kinds/`, chosen by `template:` in a page's front matter. `main.html` is the default kind. Every kind extends `base.html`.
- Each feature (the table of contents, and later code copy, search and the rest) lives in its own folder under `mkdocs_lab_lattice/features/<name>/`, with its own template partial, CSS and JavaScript. A feature depends only on MkDocs variables and Lab Lattice tokens, never on another feature or on the theme's own markup (pass selectors in through `data-` attributes), so it can be moved into a plugin of its own later. For now they all live here.
- `mkdocs_selfhost_check/` is a plugin (`selfhost-check`) that warns about anything a built site loads from another host. It depends on nothing but MkDocs. It lives here for now and is written to move into its own repo; keep it free of anything from the theme. Run `mkdocs build --strict` to make its warnings fail the build.
- The palette feature (`features/palette/`) offers the dark and light variants of Lab Lattice. A project sets `theme: palette:` to `[dark]` (the default, no switch), `[light]`, or `[dark, light]` (a lights switch; the page follows the visitor's system setting until they use it, then their choice is remembered in `localStorage`). Without JavaScript the page stays dark.
- The search feature (`features/search/`) is the theme's part of search; the engine is the `search` plugin's own `lunr.js` and `worker.js`, which MkDocs copies into the site. The theme sets `include_search_page` (so `search.html` is built from the theme's template) and leaves `search_index_only` off. It does not load the plugin's `main.js`. It talks to the worker through its `postMessage` protocol (`{init: true}`, `{query}`, then `config`, `allowSearch` and `results` messages), which is the plugin's internal interface and may change.
- The version selector (`features/versions/`) is on when `extra.version.provider: mike` is set (Material's setting). It reads `../versions.json` (relative to the version's root, found from `data-base` on `.site-body`) and stays hidden if that fails. On a Windows machine run `mike` from a shell that has the venv's `Scripts` folder on its path, or it cannot find `mkdocs` (it failed from Git Bash here, worked from PowerShell).
- The Mermaid feature (`features/mermaid/`) draws `pre.mermaid` blocks. The library is vendored unmodified in `features/mermaid/vendor/` (mermaid 13.0.0, MIT, from the npm package; licenses beside it, 2.6 MB, fetched by the browser only on pages that have a diagram). It reads the palette's tokens through a canvas (Mermaid cannot read `lab()`), and redraws on palette change and page swap. A project turns it on with a `pymdownx.superfences` custom fence named `mermaid` (see the example's `mkdocs.yaml`). To update Mermaid, `npm pack mermaid` and copy `dist/mermaid.min.js` and the licenses over, and say the version in `vendor/README.txt`.
- The chat feature (`features/chat/`) makes `mkdocs-robust-chat` threads use this theme. It does not edit that plugin: it fills the plugin's `--rc-*` variables from Lab Lattice tokens (the `:root` in the selector beats the plugin's own Obsidian/Material bridge), and re-runs the plugin's `window.robustChat.enhance` after an instant-navigation swap, since the plugin only listens for Material's `document$`. The project still registers the fence and `extra_css`/`extra_javascript` as the plugin's README says. The theme renders `extra_javascript` (it did not before) and skips the `search` plugin's own `search/main.js`.
- `mkdocs_social_cards/` draws one 1200x630 PNG per page with Pillow only (no Cairo, so no native library) in Lab Lattice's dark colors and the theme's fonts, and adds the `og:image` and Twitter tags when `site_url` is set (the tags need an absolute address). Front matter: `social: false` skips a page; `description:` is the sentence under the title. It has no cache yet, so every build redraws all cards; `enabled: false` skips them for local builds.
- `mkdocs_selfhost/` is a plugin (`selfhost`) that downloads what pages and stylesheets load from other hosts into `assets/external/` in the built site, rewrites the pages to match, drops `preconnect` links, and caches downloads in `.cache/selfhost/`. It uses the finder from `mkdocs_selfhost_check`, so when they are split into repos the first depends on the second.
- `mkdocs_woff2/` is a plugin (`woff2`) that converts every TTF and OTF in the built site to WOFF2, in place, and updates the stylesheets. It only repackages the font; it never edits, renames or subsets it. It depends on nothing but MkDocs, fontTools and Brotli.
- Plugin order in `plugins:` matters: `selfhost`, then `woff2` (so downloaded fonts are converted), then `selfhost-check` (so it sees the rewritten pages). See `example/mkdocs.yaml`.
- Tests: `python -m pytest tests`. Test classes use `unittest`.
- Plugins are separate packages in their own repos that this theme depends on. Do not put a plugin in here.
- Try the theme with `example/`: `mkdocs build --strict` from that folder.
