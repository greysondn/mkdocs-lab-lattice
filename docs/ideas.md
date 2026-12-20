---
description: What the owner wants from the theme and the documentation system and has not built yet.
---

# Ideas

Things the owner has said they want that do not exist yet. Nothing here is decided or promised, and some of it may not belong in MkDocs. The owner would like to do all of it through MkDocs if that is practical, and the rest would go in a personal site on a static site generator such as Jekyll, or whatever replaces it. When an idea is built it leaves this page.

## More kinds of page

Diataxis covers four kinds of page. These are others.

- **A blog**, in a format better than the current one. What is disliked about the current format is not written down yet.
- **Microblogging**, integrated with the blog.
- **RSS feeds.**
- **Interactive tools**, and a standard for how they are presented to the reader, such as tools put in front of them. Diataxis does not cover this.
- **A glossary**, of the owner's own terms and of terms foreign to readers.
- **Bibliography and references.** BibTeX is disliked. A MediaWiki-like reference system is the model.
- **Awesome lists**, with custom tooling.
- **A tiny random quote**, as a snippet.

## Writing

- **Math** in Markdown.
- **Image captions**, perhaps with sidecar files. The owner has a sidecar system built for Obsidian that may fit.
- **PICO-8 embeds.**
- **Inline code runners**, mainly for JavaScript and for Python (Brython or something like it), where they are relevant.

## From code and data

- **Docstring support for Glorp**, largely provided by the Glorp project. It needs a tree-sitter grammar, which the owner will write. The generator is likely a plugin called `mkdocs-glorp`.
- **More rich data from git** than blame.
- **Docs for offline readers**: docsets for Zeal, and something like aardict, which is not yet pinned down.
- **Good Obsidian integration**, possibly as separate tooling.

## Standards

- **A standard for contributions.** The contributor guide is not written.
- **Per-project overrides of model output** in general. Tone has one already.
- **Splitting plugins into separate packages**, robustly. This is more a project cookie cutter than something specific to MkDocs.

## Separate projects

- **A code autograder** for the owner's students and other projects, with some lines fixed and some left for the learner to fill in.
