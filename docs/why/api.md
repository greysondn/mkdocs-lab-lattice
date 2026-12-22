---
category: Why
tags:
    - why
    - api
description: Why API pages are read with tree-sitter and not with griffe or mkdocstrings, and why they are laid out like Javadoc.
---

# Why read code with tree-sitter

The goal is a documentation generator that works for every language in the owner's coding standards, and more, and that documents itself. Python came first.

## What was dropped

`mkdocstrings`, `griffe` and `mkdocs-autorefs` are not used. `griffe` reads Python only. A generator built on it would document Python and nothing else. The cross-reference behavior of `autorefs` is reimplemented in the `api` plugin, down to the Sphinx-format `objects.inv`.

## What is used

tree-sitter has a grammar for most languages, and a grammar gives a syntax tree. That is all it gives: pairing a comment with its code, reading the sections of a doc comment and resolving names are written here, per language. Syntax highlighting stays with Pygments, which handles that well.

Parsers are installed as per-language wheels, such as `tree-sitter-python`, with the parser inside. `tree-sitter-language-pack` downloads parsers when it first needs one, which does not fit a build that must work offline and serve only what it ships. A dynamic download may be a fallback later. A language without a grammar has no fallback: it is not documented.

Glorp, the owner's own language, has [a grammar of its own](https://greysondn.github.io/tree-sitter-glorp/), installed by the `glorp` extra. It is an extra because it compiles as it installs.

## Layout

Pages are modeled on Javadoc and Python's own documentation: a page opens with its description and tables of what it holds, then each item in full. The owner found API documentation badly arranged in general. The aims were a navigation that goes from packages down to single modules, the page's own contents on the right, and links from API pages to tutorials and back.

`page_per` is a switch because the owner expects to prefer one class per page, and the owner's team to prefer a module per page.

## Show everything

Private names and undocumented symbols are shown, the second as a signature only. This was the owner's decision.

## Doc comments

Python and Glorp doc comments follow the owner's code style, which is Google's. JavaScript, TypeScript and CSS use `/** */` comments with TSDoc's and JSDoc's tags, which is what people who write those languages already write. The owner had no preference, so that is Claude's first choice. Rich text is Markdown.
