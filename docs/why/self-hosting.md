---
category: Why
tags:
    - why
    - selfhost
    - privacy
description: Why fonts, scripts and images come from the site, and one licensing caveat about fonts.
---

# Why self-host

Anything a page loads from another host tells that host who visited. The page does not do the telling. The browser does, as designed. The theme and its plugins are written so that nothing is: all assets, fonts included, are served from the site. The theme publishes only the design-system files it uses.

For what a site's own authors add, `selfhost` downloads whatever a built site loads from another host and serves it from the site, as Material's `privacy` plugin did for any theme. `selfhost-check` warns about anything still loaded from elsewhere, and with `--strict` fails the build.

## Mermaid

Mermaid is vendored in the theme and is fetched by the browser only on a page that has a diagram. It is 2.6 MB, which is the cost of not using a CDN.

## Fonts and the license

Fonts are converted to WOFF2 when the site is built, and never in the source. The conversion only repackages the font.

One font needs a note. Chelsea Market's Reserved Font Name is its own name, and the Open Font License limits what a modified version may be called. The converted copy is published under the original name because the data is unchanged apart from compression, which is the condition the OFL's FAQ gives. That reading is from a 2010 copy of the FAQ. The current text has not been read.
