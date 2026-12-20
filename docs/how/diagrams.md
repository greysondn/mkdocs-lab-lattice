---
category: How
tags:
    - mermaid
description: Draw diagrams, including railroad diagrams, with Mermaid, served from the site.
---

# Draw diagrams

Diagrams are Mermaid. The library is part of the theme and loads only on pages that have a diagram. Register a `mermaid` fence with `pymdownx.superfences`:

```yaml
markdown_extensions:
    - pymdownx.superfences:
        custom_fences:
            - name: mermaid
              class: mermaid
              format: !!python/name:pymdownx.superfences.fence_code_format
```

Then write the diagram in a fence.

````markdown
```mermaid
flowchart LR
    write[Write Markdown] --> build[mkdocs build]
    build --> site[Site]
```
````

```mermaid
flowchart LR
    write[Write Markdown] --> build[mkdocs build]
    build --> site[Site]
    build -.-> cards[Social cards]
```

Diagrams take the colors of the current palette, and redraw when it changes. Mermaid cannot read the color format the design system's colors are written in, so the theme draws each color onto a canvas and reads back what the canvas says it is.

## Railroad diagrams

A fence whose first line is `railroad-ebnf`, `railroad-abnf` or `railroad-peg` draws a syntax diagram.

```mermaid
railroad-ebnf
title "Arithmetic"

expression = term ( ( "+" | "-" ) term )* ;
term = factor ( ( "*" | "/" ) factor )* ;
factor = number | "(" expression ")" ;
number = digit+ ;
digit = "0" | "1" | "2" | "3" ;
```

Nothing extra is installed for these: they are part of Mermaid, from version 11.16. The theme vendors 13.0.0.
