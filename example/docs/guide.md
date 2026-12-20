---
tags:
    - guides
    - Examples
category: Documentation
description: A second ordinary page, so the navigation has something to show, and the card has a sentence to put under the title.
---

# First guide

A second ordinary page, so the navigation has something to show.

## A diagram

```mermaid
flowchart LR
    write[Write Markdown] --> build[mkdocs build]
    build --> site[Site]
    build -.-> cards[Social cards]
```

## Admonitions

!!! note
    A note, which uses the info role.

!!! tip "A tip"
    Uses the success role.

!!! warning
    Uses the warning role.

!!! danger
    Uses the danger role.

!!! example
    A plain box.

??? bug "A folded one"
    Opens when clicked.

!!! greysondn "greysondn - Setting in the middle of things"
    A person's box, in that person's color and, for this one, font.

!!! claude "Claude - A color with no icon"
    A person defined by a color alone.

!!! reviewer "reviewer - Added in the project"
    A person the project adds in `extra.people`.

??? reviewer "reviewer - Folded"
    A person's folded box.

## A railroad diagram

Mermaid draws these too. Write a `mermaid` fence that starts with `railroad-ebnf`.

```mermaid
railroad-ebnf
title "Arithmetic"

expression = term ( ( "+" | "-" ) term )* ;
term = factor ( ( "*" | "/" ) factor )* ;
factor = number | "(" expression ")" ;
number = digit+ ;
digit = "0" | "1" | "2" | "3" ;
```

## A locked passage

<!-- ai-lock: Wording agreed with the owner. -->
This paragraph is between lock markers. A model must report a problem here
instead of editing it, and the provenance icon says so.
<!-- /ai-lock -->

## The API pages

The header menu is resolved by [`resolve`][mkdocs_header_menu.resolve.resolve] and
configured through [`HeaderMenuPlugin`][mkdocs_header_menu.plugin.HeaderMenuPlugin].
Those links name a symbol, not a page, so they keep working if the API pages are
arranged differently.

