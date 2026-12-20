---
category: Why
tags:
    - why
    - provenance
description: Why authorship comes from git blame, why the model is named first, and why the lock is a comment.
---

# Why blame

A project that is written partly by models needs to say who wrote what, and a record that is kept by hand goes stale. `git blame` already holds it, per line, so the plugin reads that and keeps no record of its own.

These were the owner's answers when the design was proposed:

- Blame is sufficient.
- A commit with a model's name is credited to the model first, then the person who committed for it: `Model (via Human)`.
- Hover is enough. Keyboard use is not a goal.
- The icon is customizable in the site's settings, as admonition icons are.
- Do-not-change markers are sufficient as long as they work in Markdown.

## The icon shows a person

The icon is the person's, as an admonition's is: its color and icon come from `extra.people`. A lock is a separate fact from who wrote the text, so it is a second mark below the icon. Those two were one icon in the first version, which the owner corrected.

## The lock is a comment

`<!-- ai-lock -->` is an HTML comment in the page's Markdown, because the lock has to work in the source, where a model editing the page can see it, and not only in the built site.

## How a model is recognised

By a name pattern, a regular expression matched against the commit's author and its `Co-Authored-By` trailers. The default list of names is a first choice, not a decision, which is why `model_pattern` is an option.

## What blame cannot say

Blame says who last changed a line. It does not say who first wrote it, or that a human reviewed what a model wrote. A commit that only reindents a file becomes the author of every line it touched. A block is credited to whoever wrote most of its lines, and the details list everyone who wrote any of them, with counts.
