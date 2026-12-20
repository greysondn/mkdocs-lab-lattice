# Lab Lattice (design system)

Use this system for any UI, page, doc or graphic in this project, unless told otherwise. Dark by default; there is also a light variant (see "Light variant" in `lab-lattice/docs/design-system.md`), switched on with `data-theme="light"` on the root element.

## Load it
- Link `lab-lattice/tokens.css` first, then `lab-lattice/components/bundle.css`, then (if you need JS) `lab-lattice/components/bundle.js`.
- Colors, spacing, radius and fonts are CSS custom properties (`var(--surface-1)`, `var(--space-0\.5)`; escape the dot in CSS selectors and `var()`).
- Full rules: `lab-lattice/docs/design-system.md`. Token list with usage notes: `lab-lattice/tokens.json`. Per-component notes: `lab-lattice/docs/*.md`.
- Never invent a color. Every color is a CIELAB lattice point (L multiple of 5, a and b multiples of 12.8, D50, CSS `lab()`). Pick an existing token. To snap a new color, use the picker: `LabLattice.ColorPicker.mount(el)`.

## Rules to follow
- Page background `surface-0`. Boxes step up one surface level per nesting level, with that level's `outline-N`. Text is `ink` (use `ink-inverse` from level 5 up).
- Shadows generally do not exist. Never add one by default and never put one on the page.
- Fonts: `--font-body` (Bitter) for text, `--font-display` (Chelsea Market, regular weight only) for h1 to h6, `--font-mono` (Hack) for code, `--font-greysondn` (Fuzzy Bubbles) only for the greysondn admonition. Kenney fonts have no role.
- Sizes: h1 36px scaling to body 15/22 at h6; small and caption 10px; code 14/22.
- Spacing: at least `space-0.25` between a child and its parent; `space-0.5` between adjacent elements; `space-1` between a heading and the content above it.
- Corners: `radius-1` on everything.
- Roles: success=green, warning=orange, danger=red, info=blue, greysondn=cyan (greysondn is the author's own thoughts; other roles are plain and direct). Use the `*-fill`, `*-outline`, `*-accent` tokens.
- States: hover one lattice step brighter, pressed one step darker, focus ring `focus`, selected `selected-*`, disabled `disabled-ink`. No motion by default.
- Tone of copy: warm, direct, a little wry, plain. No marketing voice. This is for interface text, code and doc comments. Prose documentation, such as a documentation site, has its own tone standard, which wins there.
- Placeholder assets: Kenney, in `lab-lattice/assets/` (read `assets/kenney-svg/README.md` and `assets/casino-audio/README.md`; `assets/kenney-svg/index.json` lists every icon). Input prompts for the matching device sheet; board game packs for board games.
- Accessibility rules are not defined yet; do not claim any.
- Games: the system may be broken if, and only if, the break is a better match for the standard design of the game in question (the game's own board, cards, tokens, money and the like). Everything around the game (lobby, panels, tool bars, dialogs, admonitions) stays on the system. Deviate narrowly, say so in a comment or the commit message, and name what part of the game's own design it follows.

## Open items
See `lab-lattice/TODO.md`. There is no progress bar component yet; it has a proposal there, which is not a rule.

## Components (classes in bundle.css)
`admonition admonition-{success,warning,danger,info,greysondn}` with `.admonition-title` and `.admonition-body`; `button button-{role}`; `input`, `field`, `field-label`, `field-help`; `content-box`, `content-box-2` to `-9`; `code-block` via `LabLattice.CodeBlock.mount(el, code, {lang:"python", lineNumbers:true})`. See `demo.html`.
