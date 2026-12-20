---
category: Why
tags:
    - why
    - navigation
description: Why the page has three columns, why search has its own page, and why the header menu is configurable.
---

# Why the pages are laid out this way

## Three columns

The main navigation is on the left, the page is in the middle and the page's own contents are on the right. The left navigation is sticky and its sections fold. Below 1180px the contents column is hidden, and below 760px the layout stacks and a Menu button folds the navigation. Those breakpoints were chosen by eye and are not a design.

Without JavaScript the navigation stays above the page.

## The contents column

The column outlines every heading section that is on screen, not only one. It draws a box around that run of entries, and scrolls to follow the reader. The idea was a teammate's, and the owner lost the version they were shown.

It is theme JavaScript and not a plugin, and its design is not settled.

## Search has its own page

Results go on a page of their own and not in a dropdown, because a dropdown overwhelms people. That was the owner's decision. The address of a search, `search.html?q=...`, can be shared, and arriving at a result highlights the matched terms on the page.

The engine is the one MkDocs' `search` plugin ships and maintains. The theme writes only the interface.

## The header menu is configurable

The owner wanted the header to be customizable so that it does not overload. The `header-menu` plugin takes a list written like MkDocs' `nav`, so a site chooses what goes in the header and what goes in a dropdown. [Why this site is arranged as it is](index.md#how-this-site-is-arranged) is one such choice.

## A person is one entry

One entry in `extra.people` colors a person's admonitions, chat bubbles and provenance icon. The owner's standard is that each person's color is isolated in one place, so it can be changed there or extracted into its own package later.
