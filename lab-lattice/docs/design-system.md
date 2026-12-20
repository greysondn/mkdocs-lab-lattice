Every color in this system is a point on one CIELAB lattice, chosen for perceptual lightness. Treat the lattice as the whole palette: a color that is off it does not belong here.

## The lattice

A permissible color has Lab coordinates (L, a, b) where:

- L is a multiple of 5, from 0 to 100 (21 steps).
- a is a multiple of 12.8, from -128 to 128 (21 steps: 0, ±12.8, ±25.6, ±38.4, ±51.2, ±64, ±76.8, ±89.6, ±102.4, ±115.2, ±128).
- b follows the same rule as a.

That is 9,261 lattice points in all. L is perceptual lightness, so two tokens one L step apart are the closest pair of lightnesses this system allows; choose ground and text by the L gap between them.

## Writing a color token

- Write the value as `lab(L a b)` with exactly the lattice numbers, for example `lab(45 -25.6 38.4)`. Do not convert to hex or round the coordinates; tools that need sRGB convert at the edge.
- Name a neutral by its L: `neutral-45` is `lab(45 0 0)`. Name a hued color for its role or hue, never for its coordinates, and put the coordinates in the usage note.
- Give every token a usage note that names the token it is read against, and keep text at 4.5:1 (3:1 at 24px and up, and for borders, focus rings and icons) in every theme.
- Pick a lattice point rather than adjusting one. When a color you want falls between points, take the nearest lattice point and keep that lightness.

## Gamut

The lattice is larger than sRGB: only 1,036 of its 9,261 points fall inside it. Points outside clip on an sRGB display, which flattens their chroma and can shift their lightness. Use an out-of-gamut point only when that clipping is acceptable, and say so in its usage note. The counts per lightness step:

| L | points inside sRGB |
| --- | --- |
| 0 | 1 |
| 5 | 7 |
| 10 | 16 |
| 15 | 21 |
| 20 | 32 |
| 25 | 40 |
| 30 | 53 |
| 35 | 61 |
| 40 | 74 |
| 45 | 77 |
| 50 | 89 |
| 55 | 92 |
| 60 | 86 |
| 65 | 82 |
| 70 | 72 |
| 75 | 62 |
| 80 | 60 |
| 85 | 51 |
| 90 | 41 |
| 95 | 18 |
| 100 | 1 |

The extremes are narrow: L 0 and L 100 only have the neutral, and L 95 keeps just 18 points. Most usable chroma sits between L 40 and L 70.

## Surfaces

The page is dark and every surface is a neutral. Depth comes from stepping lightness by 10 (two lattice steps) per level:

- `surface-0` (`neutral-5`) is the page background.
- `surface-1` (`neutral-15`) is a content box on the page, `surface-2` (`neutral-25`) is a box inside that, and so on up to `surface-9` (`neutral-95`). Each stacked box is one level brighter.
- A box's outline is two steps brighter than its fill: `outline-n` is surface n plus 10 L, so a `neutral-15` box gets a `neutral-25` outline. `outline-9` clamps to `neutral-100` because the ramp ends. The page has no outline.
- Shadows generally do not exist: a box has none by default, and the page never has one. When a box does have a shadow, its color is three steps darker than its fill (`shadow-n` is surface n minus 15 L, so a `neutral-15` box gets a `neutral-0` shadow) and the shadow is small.
- Deeply nested boxes are discouraged but allowed. Prefer three levels or fewer.

Set body text in `ink` (`neutral-95`) on `surface-0` through `surface-4`; it reaches 4.7:1 on `surface-4` and fails 4.5:1 from `surface-5`. From `surface-5` upward set text in `ink-inverse` (`neutral-5`), which is 5.0:1 on `surface-5`. An outline is only 10 L from its fill, so it reads at 1.30:1 to 1.45:1 and `outline-9` at 1.13:1. Use outlines to separate boxes, and give controls and focus rings a border that reaches 3:1 from a hue ramp or a brighter neutral.

The grey ramp `neutral-0` to `neutral-100` is the complete set the surfaces draw from; it does not use the hue ramps' lightness set.

## Light variant

Set `data-theme="light"` on the root element (`<html>`) to switch to the light variant. Without it the page is dark. `tokens.css` carries both; a component needs nothing extra. In `tokens.json` each token that changes has a `light` value next to its `default` one.

The variant is the same colors with the lightness ramp inverted: a color at lightness L in the dark variant is at 100 minus L in the light one. The surfaces and the text follow from that, because the neutral ramp itself is inverted, so in the light variant `neutral-5` is L 95 and `neutral-95` is L 5. The names stay as they are, so `surface-0` is still `neutral-5` and is now the lightest grey. Every role (fill, outline, accent, hover and pressed), the link, focus and selected colors and the syntax colors are inverted the same way. A point exists on the lattice for each of them, because the ramps are symmetrical at the lightnesses used.

What does not change: the hue ramps themselves, the skin tones, spacing, corners and fonts.

What to know:

- The variant is functional, not tuned. The system was never made for a light page, and some colors are loud on it (the cyan `greysondn` box especially).
- The contrast ratios quoted elsewhere in these docs were measured on the dark variant. They have not been measured on the light one, so do not claim them for it.
- Interaction states keep their meaning: hover moves toward the text color and pressed moves away from it. That makes hover one step darker and pressed one step lighter in the light variant.
- The shadow tokens follow the inverted neutrals, so they come out lighter than their fill. Shadows still do not exist by default.
- The rules in "Surfaces" are written for the dark variant: "brighter" there means "further from the page color" in the light one.

## Spacing rules

Spacing steps are `space-0.25` (4px), `space-0.5` (8px), `space-1` (16px), `space-2` (32px), `space-3` (48px) and `space-4` (64px). Three rules say which to use:

- A nested element sits at least `space-0.25` inside its parent, measured from the top of the parent to the top of the child (and likewise on the other sides).
- Adjacent elements, as in a grid or a stack, are `space-0.5` apart.
- A heading has `space-1` between it and the content above it.

Component padding is `space-1` and is above the nesting minimum.

## Admonitions and roles

Semantic color comes through admonition boxes, one per role: `success` is green, `warning` is orange, `danger` is red, `info` is blue and `greysondn` is cyan. Each role has three tokens: `<role>-fill`, `<role>-outline` and `<role>-accent`. The fill is the role's ramp at L 15, the same brightness as `surface-1`, and it stays at L 15 however deeply the box is nested. The outline follows the surface rule (fill plus 10 L, so ramp L 25). The accent colors the icon and title and is ramp L 65, which holds 5.6:1 to 5.7:1 on the fill. Body text in an admonition is `ink`, above 13:1 on every fill. The `greysondn` box is also set in the `greysondn` font.

Other roles: `ink-muted` (`neutral-65`) for secondary text, good on `surface-0` and `surface-1` only (7.05:1 and 5.65:1; 4.18:1 on `surface-2`). `link`, `focus` and `selected-*` are purples: `link` is `purple-75` (4.5:1 or better on `surface-0` to `surface-2`), `focus` is `purple-85` (3:1 or better on `surface-0` to `surface-4`), and a selected item is `selected-fill` (`purple-25`) with `selected-outline` (`purple-35`) and `ink` text. `disabled-ink` is `neutral-50` for inactive, greyed-out controls, kept off surfaces deeper than `surface-2`; "off" is not a color of its own.

Interaction states: hover is one lattice step brighter (5 L) and pressed is one step darker (5 L), for any interactive color. Where that point is not a ramp token it is a `lab()` token: `link-hover`, `link-pressed`, `selected-hover` and `selected-pressed`.

## Motion

None by default. Nothing animates unless a request asks for it.

## Admonition box

`components/Admonition` is the box those tokens color. It is a rounded rectangle (`radius-1`) with three parts: a title row, a rule in the outline color, and the body. The title is bold in the role's accent color and the body is `ink` at `body` size. There is a place for an icon to the left of the title (`.admonition-icon`, 20px) but no icons are chosen yet. Markup: `<div class="admonition admonition-warning" role="note"><div class="admonition-title">Warning</div><div class="admonition-body">...</div></div>`, with `success`, `warning`, `danger`, `info` or `greysondn` as the role.

## Controls and boxes

Buttons, inputs and plain boxes are all rectangles with `radius-1` corners, in colors comparable to the admonitions. A `button` has a role variant for each admonition role (`success`, `warning`, `danger`, `info`, `greysondn`) using that role's fill and outline, plus a neutral default; hover is one lattice step brighter and pressed one step darker, and a disabled button keeps its fill and takes `disabled-ink`. An `input` is a `neutral-5` field with a `neutral-45` border and the `focus` ring. A `content-box` is a plain box at one surface level, `content-box-1` to `content-box-9`, with that level's outline and no shadow. The components are `components/Button`, `components/Input` and `components/Box`.

## Voice

The general tone is plain and conversational, the way greysondn talks: warm, direct and a little wry, with no corporate language, and contractions are fine. Say what happened and what to do next, then stop. There is no content style guide beyond that. Each admonition has its own voice: `success` is brief and affirming; `warning` is careful and specific about what could go wrong; `danger` is blunt and states the consequence plainly, with no softening; `info` is neutral and explanatory; `greysondn` is first person, unfiltered, whatever is on greysondn's mind, and only greysondn writes in it.

## Hue ramps

Fourteen hue ramps plus `brown` share one set of ten lightness steps: L 5, 15, 25, 35, 45, 55, 65, 75, 85 and 95. A token is named `<ramp>-<L>`, so `blue-35` and `red-35` are the same perceptual brightness and a row across ramps is a lightness. The ramps are `red`, `red-orange`, `orange`, `orange-yellow`, `yellow`, `yellow-green`, `green`, `green-blue`, `blue`, `blue-purple`, `purple`, `purple-red`, `brown`, `cyan` and `magenta`.

The basis is `#4240bf`. In CIELAB it is L 34.1, a 32.4, b -67.8: chroma 75.2 at a hue angle of 295.6°, and 72% of the most chroma sRGB can hold at that lightness and hue. Every ramp keeps those three properties:

- Brightness: each step sits at its fixed L, so lightness is the same in every ramp.
- Saturation: the target chroma at each step is 72% of the in-gamut maximum for that ramp's hue at that L. Saturation is relative to the gamut edge, as HSV saturation is, so light and dark steps get less chroma because the gamut gives them less.
- Hue: each ramp's hue is its HSV angle, taken at the basis's saturation and value (S 66.5%, V 74.9%) and converted to a Lab hue angle, then held fixed down the ramp.

The target is then rounded to a lattice point: the nearest in-gamut point that is not neutral and lies within 30° of the ramp's hue. When no such point exists the step is missing and has no token; nothing is substituted. 16 of the 150 ramp steps are missing, all at L 5 and L 95 and at the dark end of the warm ramps, where sRGB holds no chromatic color of that hue. Cells are `a, b`.

| Ramp | HSV hue | Lab hue | L 5 | L 15 | L 25 | L 35 | L 45 | L 55 | L 65 | L 75 | L 85 | L 95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `red` | 0° | 30° | 12.8, 0 | 25.6, 12.8 | 38.4, 25.6 | 38.4, 25.6 | 51.2, 25.6 | 51.2, 38.4 | 38.4, 25.6 | 25.6, 12.8 | 12.8, 12.8 | missing |
| `red-orange` | 18° | 48° | missing | 12.8, 12.8 | 25.6, 25.6 | 25.6, 38.4 | 38.4, 38.4 | 38.4, 51.2 | 38.4, 38.4 | 25.6, 25.6 | 12.8, 12.8 | missing |
| `orange` | 33° | 69° | missing | 0, 12.8 | 12.8, 25.6 | 12.8, 25.6 | 12.8, 38.4 | 12.8, 38.4 | 25.6, 51.2 | 25.6, 51.2 | 12.8, 25.6 | 0, 12.8 |
| `orange-yellow` | 47° | 88° | missing | 0, 12.8 | 0, 25.6 | 0, 25.6 | 0, 38.4 | 0, 38.4 | 0, 51.2 | 0, 51.2 | 0, 64 | 0, 12.8 |
| `yellow` | 60° | 101° | missing | 0, 12.8 | 0, 25.6 | 0, 25.6 | -12.8, 38.4 | -12.8, 38.4 | -12.8, 51.2 | -12.8, 51.2 | -12.8, 64 | -12.8, 64 |
| `yellow-green` | 88° | 122° | missing | -12.8, 12.8 | -12.8, 25.6 | -12.8, 25.6 | -25.6, 38.4 | -25.6, 38.4 | -25.6, 51.2 | -38.4, 51.2 | -38.4, 51.2 | -25.6, 25.6 |
| `green` | 125° | 139° | missing | -12.8, 12.8 | -25.6, 12.8 | -25.6, 25.6 | -38.4, 25.6 | -38.4, 38.4 | -38.4, 38.4 | -51.2, 38.4 | -51.2, 51.2 | -25.6, 12.8 |
| `green-blue` | 155° | 161° | missing | -12.8, 0 | -12.8, 12.8 | -25.6, 12.8 | -25.6, 12.8 | -25.6, 12.8 | -38.4, 12.8 | -38.4, 12.8 | -51.2, 12.8 | -12.8, 12.8 |
| `blue` | 241° | 296° | 12.8, -25.6 | 25.6, -38.4 | 25.6, -51.2 | 38.4, -64 | 25.6, -64 | 25.6, -51.2 | 12.8, -38.4 | 12.8, -25.6 | 12.8, -12.8 | missing |
| `blue-purple` | 262° | 305° | 12.8, -25.6 | 25.6, -51.2 | 38.4, -64 | 51.2, -76.8 | 38.4, -64 | 38.4, -51.2 | 25.6, -38.4 | 12.8, -25.6 | 12.8, -12.8 | missing |
| `purple` | 283° | 316° | 12.8, -12.8 | 25.6, -25.6 | 38.4, -38.4 | 51.2, -38.4 | 51.2, -51.2 | 51.2, -51.2 | 38.4, -38.4 | 25.6, -25.6 | 12.8, -12.8 | missing |
| `purple-red` | 338° | 3° | 12.8, 0 | 25.6, 0 | 38.4, 0 | 38.4, 0 | 51.2, 0 | 64, 0 | 38.4, 0 | 25.6, 0 | 12.8, 0 | missing |
| `brown` | 30° | 65° | missing | 0, 12.8 | 12.8, 12.8 | 12.8, 25.6 | 12.8, 25.6 | 12.8, 25.6 | 12.8, 25.6 | 12.8, 25.6 | 12.8, 12.8 | 0, 12.8 |
| `cyan` | 182° | 201° | missing | -12.8, 0 | -12.8, 0 | -12.8, 0 | -25.6, -12.8 | -25.6, -12.8 | -25.6, -12.8 | -25.6, -12.8 | -38.4, -12.8 | -12.8, 0 |
| `magenta` | 308° | 332° | 12.8, -12.8 | 25.6, -12.8 | 38.4, -25.6 | 38.4, -25.6 | 51.2, -25.6 | 64, -38.4 | 51.2, -25.6 | 38.4, -25.6 | 25.6, -12.8 | missing |

`blue-35` is the lattice point nearest the basis (a 38.4, b -64), so it reads a little more violet than `#4240bf`. Use `blue-35` where the basis is meant.

`brown` uses the same lightness steps and an orange hue (HSV 30°) at 45% of the in-gamut maximum chroma, so it is orange held back to a dull, earthy saturation. Use `brown` for wood, leather and soil, and `orange` for signal color.

Rounding to a 12.8 grid means neighboring ramps share some colors (`blue-75` and `blue-purple-75`, for example). That is expected: reuse the token in either ramp.

## Skin tones

`skin-1` to `skin-10` follow the Monk Skin Tone scale. Each tone is snapped to the nearest in-gamut lattice point that is not neutral, within ΔE 10 and 25° of the tone's hue, with every tone a distinct point and lightness never rising from tone to tone. Where no point qualifies the tone is missing. The lattice is too coarse for the pale and the deepest tones, where tones 1, 2, 9 and 10 have chroma under one lattice step:

| Monk tone | Source | Lattice point |
| --- | --- | --- |
| 1 | #f6ede4 | L 95, a 0, b 12.8 (`skin-1`) |
| 2 | #f3e7db | L 90, a 0, b 12.8 (`skin-2`) |
| 3 | #f7ead0 | L 85, a 0, b 12.8 (`skin-3`) |
| 4 | #eadaba | L 85, a 0, b 25.6 (`skin-4`) |
| 5 | #d7bd96 | L 80, a 0, b 25.6 (`skin-5`) |
| 6 | #a07e56 | L 55, a 12.8, b 25.6 (`skin-6`) |
| 7 | #825c43 | L 45, a 12.8, b 25.6 (`skin-7`) |
| 8 | #604134 | L 30, a 12.8, b 12.8 (`skin-8`) |
| 9 | #3a312a | missing |
| 10 | #292420 | missing |

Tones 1 to 5 land on yellow-leaning lattice points (a 0) and read as warm beige, not as the original skin. Use a skin token only as a representative swatch; check it against the real tone before using it for imagery or product claims about skin color.

## Code font

Set code samples and other literal text (commands, file names, tokens, inline code) in `mono`, which is Hack, version 3.003, in four files: Regular, Bold, Italic and Bold Italic. Use `code` (Hack Regular) or `code-bold` (Hack Bold), whichever reads better for the sample; both are `ink` on `surface-0` to `surface-4`. Italic and Bold Italic are in the family when a sample needs them. The 14px size and 22px line height in those two styles are placeholders.

Hack is monospace with a wide Latin set, and every character is 0.602em wide, so a line of n characters needs n × 0.602em. `mono` falls back to `ui-monospace`, `SFMono-Regular`, `Menlo`, `Consolas` and `monospace`, which are close in width but not identical; check wrapping in tight layouts.

License: Hack is MIT licensed, copyright 2018 Source Foundry Authors. It is built on DejaVu, which was released to the public domain, and on Bitstream Vera Sans Mono, copyright 2003 Bitstream, Inc. under the Bitstream Vera License. `fonts/hack-license.md` is the license file from the Hack repository, and its text matches what is embedded in the font files. Keep it beside the fonts, because the MIT and Vera licenses both require the notices to stay with copies. The font files are exactly as supplied. If anyone edits them, the Vera License says the edited fonts must not be named with "Bitstream" or "Vera", and that no Vera typeface may be sold by itself.

## Code and syntax colors

Code is set in Hack inside a `code-block` on `surface-1`, with colors from the `syntax-*` tokens: `syntax-keyword` for `def` and `class`, `syntax-control` for `for`, `in` and `if`, `syntax-type` for class and type names, `syntax-function` for defined and builtin functions, `syntax-magic` for dunder methods, `syntax-string`, `syntax-constant` for numbers, constants and f-string braces, `syntax-comment`, and `syntax-text` for everything else. Brackets cycle through `syntax-bracket-1` to `-3` by depth. The colors are the nearest lattice points to the author's editor theme, and every one has at least 5.5:1 contrast on `surface-1`. The component is `components/CodeBlock`.

## Body font

Set running text in `body`, which is Bitter, version 3.021, using the `body` style. Bitter ships here as two variable files, upright and italic, that each cover every weight from 100 to 900, so any weight can be set, upright or italic; the `body` style uses 400. The 15px size and 22px line height in `body` are placeholders.

`body` falls back to `Georgia`, `Times New Roman` and `serif`, which are narrower than Bitter, so check wrapping in tight layouts. Like the other faces it takes `ink` on `surface-0` to `surface-4`.

License: Bitter is licensed under the SIL Open Font License 1.1. The copyright line is "Copyright 2011 The Bitter Project Authors (https://github.com/solmatas/BitterPro)", and the designer in the font metadata is Sol Matas. `fonts/bitter-OFL.txt` is the license file from the Google Fonts download, and it names "Bitter Pro" as the Reserved Font Name, not "Bitter". The OFL lets the fonts be used, embedded and redistributed, but not sold by themselves, and it requires the copyright and license to stay with copies; keep that file beside the fonts. Because "Bitter Pro" is reserved, an edited copy must not use that name. The two files are exactly as supplied. The Google Fonts download also holds 18 static files, one per weight and style; they are not included, because the variable files cover them.

## Display font

Set display text (large titles and the system name) in `display`, which is Chelsea Market, version 1.001, using the `display` style. It has one weight, Regular, and no italic, so never set it bold or italic: browsers would fake them. Use it at large sizes (the 36px in `display` is a placeholder) and keep running text in `body`. Like the other faces it takes `ink` on `surface-0` to `surface-4`.

`display` falls back to `system-ui` and `sans-serif`, which are much narrower than Chelsea Market, so check any display line that must fit a fixed width. On the Cover, "Lattice" at 96px measures about 326px.

License: Chelsea Market is licensed under the SIL Open Font License 1.1. The copyright line is "Copyright (c) 2011 by Font Diner, Inc DBA Tart Workshop", the designer in the font metadata is Crystal Kluge, and the name "Chelsea Market" is a Reserved Font Name. `fonts/chelseamarket-OFL.txt` is the license file from the Google Fonts download; keep it beside the font. The OFL lets the font be used, embedded and redistributed, but not sold by itself. Because the name is reserved, an edited copy of these files must be renamed and must not be called "Chelsea Market". The file is exactly as supplied.

## Headings

`display` is h1. Headings `h1` to `h6` are all set in Chelsea Market, Regular weight, and step down linearly in size from `display` (36px) to `body` (15px): 36, 32, 28, 23, 19 and 15px, with line height stepping from 0.95 to 1.47 (22px at 15px). `h6` matches `body` in size but keeps the display font. `display` and `h1` are the same size; if one changes, change the other. `small` and `caption` are set in the body font (Bitter) at 10px, both the same, with the same 1.47 line height as the headings' last step. The Kenney fonts have no roles.

## The `greysondn` box

A `greysondn` box is an admonition box in greysondn's own voice, for brain droppings: rambling, or something on her mind that does not fit a normal admonition. In code it is named `greysondn`. Its text is set in `greysondn`, which is Fuzzy Bubbles, using the `greysondn` style (Regular). Fuzzy Bubbles Bold is in the family if a phrase needs stress.

- Put only greysondn's own thoughts in a `greysondn` box, so a reader can tell at a glance that it is her rambling. Do not use it for anyone else's remarks, and do not use it as a stand-in for a normal admonition.
- This system fixes the box's font and meaning, not its look. Build the box like any other content box: a surface, its outline, `radius-1`, and `ink` text on `surface-0` to `surface-4`. Normal admonitions are not defined yet.
- Fuzzy Bubbles is a hand-drawn face, so keep `greysondn` text at or above the size of `body`. The 15px size and 22px line height in `greysondn` are placeholders.
- `greysondn` falls back to `cursive`, `system-ui` and `sans-serif`, which differ a lot from Fuzzy Bubbles in width. Check wrapping in tight layouts.

License: Fuzzy Bubbles, version 1.010, is licensed under the SIL Open Font License 1.1. The copyright line in the files is "Copyright 2005 The Fuzzy Bubbles Project Authors (https://github.com/googlefonts/fuzzy-bubbles)", and the designer in the font metadata is Robert E. Leuschke. `fonts/fuzzybubbles-OFL.txt` is the license file from the Google Fonts download, and it declares no Reserved Font Name. The OFL lets the fonts be used, embedded and redistributed, but not sold by themselves, and it requires the copyright and license to stay with copies; keep that file beside the fonts. The files are exactly as supplied.

## Kenney pack (unassigned)

The Kenney pack, by Kenney Vleugels, is in `fonts/` and declared in `tokens.json`, so each family below can be named in CSS. It has no role in this system yet: use it only when a request asks for one of these faces or for a pixel or retro-futuristic look, and set everything else in `body`. Its families are not in `type.families` on purpose, so that list stays free for role fonts.

| Family | What it is |
| --- | --- |
| `KenPixel` | The standard pixel face, on an 8-pixel grid. The baseline of the pack. |
| `KenPixel Square` | KenPixel with the corner pixels filled in, so rounds read as squares. |
| `KenPixel Blocks` | A heavy, blocky cut of the same grid. |
| `KenPixel Future` | A wide, extended pixel face on an 8-pixel grid. |
| `KenPixel Future Square` | Future with squared corners. |
| `KenPixel High` | A narrow, tall pixel face on a 16-pixel grid. |
| `KenPixel High Square` | High with squared corners. |
| `KenPixel Mini` | A compact pixel face on an 8-pixel grid. |
| `KenPixel Mini Square` | Mini with squared corners. |
| `KenVector Future` | A wide, geometric vector face, not pixel art. |
| `KenVector Future Thin` | The same face in a lighter, narrower cut. |

Rules for using them:

- All eleven are uppercase only: lowercase letters draw as capitals, so write copy in capitals and do not rely on case to tell words apart.
- Each pixel face has a grid, and edges stay crisp only when one font pixel lands on whole screen pixels. Set the 8-pixel-grid faces at multiples of 8px (16, 24, 32px) and `KenPixel High` and `High Square` at multiples of 16px. The `KenVector` faces have no such rule.
- These faces are for display and labels. Check any pairing against its ground the way colors are checked: `ink` on `surface-0` to `surface-4`.
- Each plain face and its `Square` sibling are close at text sizes. Compare them at a large size before choosing one.

License: both Kenney's own pages, [OpenGameArt](https://opengameart.org/content/kenney-fonts) and [kenney.nl](https://kenney.nl/assets/kenney-fonts), list the pack as CC0, and `fonts/kenney-license.txt` (the file that shipped with it) says CC0 too, with credit welcome but not required. The fonts as supplied disagreed: their embedded license fields carried FontStruct's boilerplate for CC BY-SA 3.0. We treated that as a mislabel, not a different grant, since the author's own listings and license file all say CC0.

Modifications to the font files, all outside the glyph shapes:

- In all eleven files the embedded license description and license URL now read CC0 1.0 Universal and `http://creativecommons.org/publicdomain/zero/1.0/`, and the description says it was relabeled from the original CC BY-SA text. Nothing else in the name table was changed, and the copyright line still credits Kenney.
- The nine `KenPixel` files were also re-saved with a repaired character map, because browsers refused the originals (their cmap pointed one glyph past the end).

The relabel rests on our reading of those sources, not on a statement from Kenney about the metadata. If the license matters for what you ship, confirm with Kenney.

## Casino audio (Kenney)

Kenney's Casino Audio pack, version 1.1, by Kenney Vleugels (kenney.nl), CC0: free for personal and commercial use, credit welcome but not required. It lives in `assets/casino-audio/` as 55 Ogg Vorbis files (about 1.1 MB) with the pack's license text beside them as `license.txt`. The pack's `Preview.ogg` and its two web shortcuts were left out. Files are unmodified.

The file names say what each sound is for. Numbered files are variations of one sound; pick one at random so repeats do not sound mechanical. There is no further grouping.

- `card-place-1` to `4`, `card-slide-1` to `8`, `card-shove-1` to `4`, `card-fan-1` to `2`, `card-shuffle`: single cards.
- `cards-pack-open-1` to `2`, `cards-pack-take-out-1` to `2`: opening a pack and drawing from it.
- `chip-lay-1` to `3`, `chips-handle-1` to `6`, `chips-stack-1` to `6`, `chips-collide-1` to `4`: chips.
- `dice-grab-1` to `2`, `dice-shake-1` to `3`, `dice-throw-1` to `3`, `die-throw-1` to `4`: dice. The pack spells it both `dice-` and `die-`; the names are kept as shipped.

Placeholder assets default to Kenney unless a request names something else or a custom asset exists.

## Kenney SVG icons

Seven Kenney vector packs, 2,657 icons, all CC0 (each pack's license is `license.txt` in its folder). The design system holds at most 1,008 files, so the icons are not stored one per file. Each folder of the original packs became one sprite sheet, an SVG of `<symbol>` elements whose `id` is the original file name without `.svg`. `assets/kenney-svg/index.json` lists every id by pack and sheet.

Use an icon with `<svg width="32" height="32"><use href="assets/kenney-svg/cursor-pack/outline.svg#arrow_sw"/></svg>`. Paths are relative to `project/`, and the `use` reference needs the sheet served from the same origin as the page.

Changes from the originals, none to the artwork: each file is wrapped as a `<symbol>`; its `viewBox` is `0 0 width height` where the original gave a size, otherwise the measured bounding box (the originals have no size and are centered on the origin); gradient ids are prefixed with the icon id so they stay unique inside one sheet. `boardgame-pack` and `emotes` are large pictures of many pieces rather than separate icons: `boardgame-pack` is 12 such pictures (one per piece color and kind) and `emotes` is one.

Sheets, with icon counts:

- `board-game-icons/`: `board-game-icons.svg` (255).
- `boardgame-pack/`: `boardgame-pack.svg` (12).
- `board-game-info/`: `default.svg` (96), `fantasy.svg` (96), `space.svg` (96).
- `cursor-pack/`: `basic.svg` (182), `outline.svg` (182).
- `emotes/`: `emotes.svg` (1).
- `input-prompts/`: `generic.svg` (36), `keyboard-mouse.svg` (257), `meta-quest.svg` (50), `nintendo-gamecube.svg` (73), `nintendo-switch-2.svg` (122), `nintendo-switch.svg` (112), `nintendo-wii.svg` (84), `nintendo-wiiu.svg` (68), `playdate.svg` (28), `steam-controller.svg` (100), `steam-deck.svg` (116), `steam-frame.svg` (65), `touch.svg` (28), `valve-index.svg` (37), `xbox-series.svg` (99).
- `mobile-controls/`: `highlights-a.svg` (26), `highlights-b.svg` (26), `icons.svg` (42), `style-a.svg` (46), `style-b.svg` (46), `style-c.svg` (46), `style-d.svg` (46), `style-e.svg` (46), `style-f.svg` (46), `style-g.svg` (46), `style-h.svg` (46).

## Color picker

`components/ColorPicker` takes a color in HSV (hue ring plus a saturation and value square, and sliders), RGB (sliders, numeric inputs, an HTML hex field) or CIELAB (D50 sliders, as in CSS `lab()`), and snaps it to the lattice. Every slider bar shows the color you would get by jumping to the pointer, and the numeric field beside it takes a typed value.

Snapping uses all 1,036 of the 9,261 lattice points (L every 5, a and b every 12.8) that fit in sRGB, not just the points the named ramps use. The input goes to the nearest one in Lab. Under the result is a lightness scale at L 0 to 100: this color’s Lab hue and its saturation relative to the gamut edge are held at each L, and each step is the nearest lattice point there. Click a step to read its coordinates, or tick the box to limit the scale to the ramp steps (L 5, 15 … 95). The result shows HEX, RGB, HSV and `lab()` for both the input and the snapped color. Run on `#4240bf`, the ramp-step scale reproduces the `blue` ramp token for token. The picker is a bundle component: `LabLattice.ColorPicker.mount(element)` builds it into any element, and `LabLattice.color` exposes the same color math (`rgb2lab`, `lab2rgb`, `hsv2rgb`, `rgb2hsv`, `inGamut`, `gamutMaxChroma`, `lattice`, `latticePoints`). Styles are in `components/bundle.css`, all scoped under `.llp`.

## Icons and assets

Icons are the Kenney SVG sprite sheets in `assets/kenney-svg/`. Which sheet to use depends on the subject: when describing inputs on an interface, use that interface's sheet in `input-prompts` (`keyboard-mouse`, `generic` when no device is named, `meta-quest`, `nintendo-gamecube`, `nintendo-switch`, `nintendo-switch-2`, `nintendo-wii`, `nintendo-wiiu`, `playdate`, `steam-controller`, `steam-deck`, `steam-frame`, `touch`, `valve-index` and `xbox-series`); for board games use `board-game-icons` (actions and symbols), `board-game-info` (info tiles in `default`, `fantasy` and `space` themes) and `boardgame-pack` (pieces, dice, chips and playing cards). `cursor-pack` is for pointers, `mobile-controls` for on-screen touch controls and `emotes` for emotes; no use was stated for those three, so those are the obvious defaults. The icons keep their own colors. Casino sounds are in `assets/casino-audio/` for dice, cards and chips. Admonitions have a slot for an icon but none is chosen. Each asset group has its own README.

## Games

A project that is a game may break this system, if and only if the break is a better match for the standard design of the game in question: the game's own board, cards, tokens, money and the like (a Monopoly board and a Phase 10 card are the clear cases). Everything around the game (a lobby, panels, tool bars, dialogs, admonitions) stays on the system.

When you deviate, do it narrowly, say so in a comment or the commit message, and name what part of the game's own design it follows.

## Not yet defined

The system is dark by default. A functional light variant exists (see "Light variant"); it has not been tuned for looks. The components so far are the cover, palette, surfaces, color picker, admonition, button, input, content box and code block. Accessibility requirements are not defined yet, beyond the contrast figures noted with the colors. Add what is missing on the lattice from the ramps above, naming the ramp token each one points to. Hue ramps read at their best on `surface-0` and `surface-1`; check a ramp step against the surface it sits on before using it for text. Spacing runs `space-0.25` to `space-4` at 4, 8, 16, 32, 48 and 64px, and `radius-1` (8px) is the standard corner radius for everything. Four type roles are assigned: body text in `body` (Bitter), display in `display` (Chelsea Market), code in `mono` (Hack) and the `greysondn` box in `greysondn` (Fuzzy Bubbles).

---

## Consuming this system (generated — do not edit)

Every path named below is under `project/` in this design system: read `project/api/tokens.md`, not `api/tokens.md`.

2 components are documented without a runnable `components/bundle.js`: read each component’s card and build to it. Tokens: the values are on `api/tokens.md`; a Slides deck or Design canvas also takes `tokens.json` by file path. On a Design canvas, also copy `tokens.css` to `project/ds/<folder>/tokens.css` in the call that installs this system, and link it in each artboard that uses this system, right after the `support.js` line and before the system’s other stylesheets: `<link rel="stylesheet" href="ds/<folder>/tokens.css">` (with one `../` in front for each folder the artboard is in).

Fonts: `tokens.css` loads each font from its file, by path.

- **Design canvas:** copy `fonts/kenpixel.ttf`, `fonts/kenpixel_blocks.ttf`, `fonts/kenpixel_future.ttf`, `fonts/kenpixel_future_square.ttf`, `fonts/kenpixel_high.ttf`, `fonts/kenpixel_high_square.ttf`, `fonts/kenpixel_mini.ttf`, `fonts/kenpixel_mini_square.ttf`, `fonts/kenpixel_square.ttf`, `fonts/kenvector_future.ttf`, `fonts/kenvector_future_thin.ttf`, `fonts/Hack-Regular.ttf`, `fonts/Hack-Bold.ttf`, `fonts/Hack-Italic.ttf`, `fonts/Hack-BoldItalic.ttf`, `fonts/FuzzyBubbles-Regular.ttf`, `fonts/FuzzyBubbles-Bold.ttf` and `fonts/ChelseaMarket-Regular.ttf` to the same paths under the canvas’s `project/ds/<folder>/` (`<folder>` is the folder you install this system under; `fonts/kenpixel.ttf` lands on `project/ds/<folder>/fonts/kenpixel.ttf`), in the same call that installs this system; the copy of `tokens.css` that each artboard links loads them from there. If the install’s reply leaves a font out, bring that font in as for any other page.
- **Slides deck:** for each family you use in the deck (`faces` holds at most the number of typefaces Slides’ `deck-files.md` gives), install its file with the system and name the path it lands on as that family’s `src` in `project/deck.json` `faces`, under the key in the Slides column. A deck takes a font as a file only under the rule in Slides’ `fonts.md` (no space or leading underscore in its path, for two): any other font, or one kept by id, is uploaded as `fonts.md` says.
- **Any other page:** one file per family is enough (below: the upright face nearest regular weight; bold and italic synthesize). Fetch it as the fetch column says (Artifact tool `read`, that id or path as `path`), upload it as an asset (`publish`, `file_path`, `asset:true`) and declare it with an `@font-face { font-family: "<family>"; src: url(<uploaded>) }` rule.

| family | file | fetch | CSS | Slides `faces` key |
| --- | --- | --- | --- | --- |
| KenPixel | `fonts/kenpixel.ttf` (weight 400) | `read` the file with `project/` in front |  | `kenpixel` |
| KenPixel Blocks | `fonts/kenpixel_blocks.ttf` (weight 400) | `read` the file with `project/` in front |  | `kenpixel-blocks` |
| KenPixel Future | `fonts/kenpixel_future.ttf` (weight 400) | `read` the file with `project/` in front |  | `kenpixel-future` |
| KenPixel Future Square | `fonts/kenpixel_future_square.ttf` (weight 400) | `read` the file with `project/` in front |  | `kenpixel-future-square` |
| KenPixel High | `fonts/kenpixel_high.ttf` (weight 400) | `read` the file with `project/` in front |  | `kenpixel-high` |
| KenPixel High Square | `fonts/kenpixel_high_square.ttf` (weight 400) | `read` the file with `project/` in front |  | `kenpixel-high-square` |
| KenPixel Mini | `fonts/kenpixel_mini.ttf` (weight 400) | `read` the file with `project/` in front |  | `kenpixel-mini` |
| KenPixel Mini Square | `fonts/kenpixel_mini_square.ttf` (weight 400) | `read` the file with `project/` in front |  | `kenpixel-mini-square` |
| KenPixel Square | `fonts/kenpixel_square.ttf` (weight 400) | `read` the file with `project/` in front |  | `kenpixel-square` |
| KenVector Future | `fonts/kenvector_future.ttf` (weight 400) | `read` the file with `project/` in front |  | `kenvector-future` |
| KenVector Future Thin | `fonts/kenvector_future_thin.ttf` (weight 400) | `read` the file with `project/` in front |  | `kenvector-future-thin` |
| Hack | `fonts/Hack-Regular.ttf` (weight 400) | `read` the file with `project/` in front | `var(--font-mono)` | `hack` |
| Fuzzy Bubbles | `fonts/FuzzyBubbles-Regular.ttf` (weight 400) | `read` the file with `project/` in front | `var(--font-greysondn)` | `fuzzy-bubbles` |
| Chelsea Market | `fonts/ChelseaMarket-Regular.ttf` (weight 400) | `read` the file with `project/` in front | `var(--font-display)` | `chelsea-market` |

**Read, per thing:** a component’s props, parts and examples: `api/components/<Comp>.md`; token values: `api/tokens.md`. After this README, fetch the cards and fonts you need in ONE message as parallel calls — none depends on another.

**Two rules.** Before you use a thing — a component, a token group, an icon, an asset — read its card from the index below; a value you did not read from a card is a guess. `tokens.json`, `manifest.json` and `design-system.json` are sources for tools: hand them over. `SKILL.md` and `artifact-type/` beside them are authoring guidance, not needed to consume the system.

## Index (generated — do not edit)

**Tokens**

- `api/tokens.md` — Every token: surface, text, border, palette, type, spacing, radius. (23.9k)

**Components** (`api/components/<Comp>.md`, 2)

- **Color**: `Palette` — Palette · `Surfaces` — Surfaces
