---
category: How
tags:
    - palette
description: Offer the dark palette, the light palette, or both with a lights switch.
---

# Choose the palettes

The theme option `palette` lists the palettes the site offers.

```yaml
theme:
    name: lab-lattice
    palette:
        - dark
        - light
```

| Value | Result |
| --- | --- |
| `[dark]` | Dark only, no switch. This is the default. |
| `[light]` | Light only, no switch. |
| `[dark, light]` | Both, with a lights switch in the header. |

With both, the page follows the visitor's system setting until they use the switch. After that it uses their choice, which is kept in the browser's `localStorage`. Without JavaScript the page stays dark. The switch is JavaScript.

The light palette is the dark one with the lightness ramp inverted. It is functional and not tuned. Its contrast has not been measured, so whether the text can be read is for now a matter of opinion.
