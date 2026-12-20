---
category: Why
tags:
    - why
description: Why every feature sits in its own folder and what that allows.
---

# Why the features are separate

Each feature of the theme lives in its own folder under `mkdocs_lab_lattice/features/<name>/`, with its own template partial, stylesheet and script. A feature depends on MkDocs variables and Lab Lattice tokens and on nothing else: not another feature, and not the theme's markup. Selectors are passed in through `data-` attributes.

The reason is that any of them can be moved into a plugin of its own later without taking the others with it. The owner's decision was that the theme and each plugin are separate packages in separate repositories, that the theme depends on the plugins, and that a growing number of repositories is acceptable. For now everything is in one repository and one package, so there is one install.

## What the features share

Instant navigation swaps the page body without a reload, so scripts re-initialize on a `lablattice:pagechange` event. A link with `data-no-instant` is skipped. Anything in the header that depends on the page marks itself `data-instant-swap`.

## The layout

The left navigation is sticky and its sections fold. Below 1180px the contents column is hidden, and below 760px the layout stacks and a Menu button folds the navigation. Those breakpoints were chosen by eye and are not a design.

## Where the theme stops

The theme does not write what a project says about itself. A slash page that is missing is a warning and not a placeholder. It does not decide who counts as a model, and it does not pick colors for a person that the project has not given it.
