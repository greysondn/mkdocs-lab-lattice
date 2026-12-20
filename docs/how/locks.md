---
category: How
tags:
    - provenance
description: Mark a passage that models must not change, and see who wrote what.
---

# Lock a passage

A lock marker tells a model editing the page to leave a passage alone. The marker is an HTML comment in the page's Markdown, on a line of its own, so it works wherever the Markdown does. An HTML comment is hidden from readers and shown to models, which is the audience this one is for.

```markdown
<!-- ai-lock: Wording agreed with the owner. -->
The passage.
<!-- /ai-lock -->
```

The text after the colon is the reason, and it is optional. Here is one in use:

<!-- ai-lock: This paragraph is the live example for the page. -->
This paragraph is between lock markers. Hover the icon in the margin beside it: the details say it is locked and give the reason.
<!-- /ai-lock -->

## What the plugin does

The `provenance` plugin reads the markers when the site is built. It does not stop an edit. It marks the locked blocks, shows a second mark under the person's icon, and warns in three cases:

- an opening marker with no closing marker,
- a closing marker with no opening one, and
- a model changing text inside a lock after the marker was written.

With `--strict` a warning fails the build.

## Who wrote what

The same plugin credits every block of every page from `git blame`. The icon in the left margin follows the pointer. Hover it for the contributors to the block and how many lines each wrote.

- A commit is credited to a model when a model is the author or a `Co-Authored-By` trailer names one. The model comes first, then the person who committed for it: `Model (via Human)`.
- A model is a name that matches the `model_pattern` option, a regular expression. The default recognises Claude, GPT and several others.
- The icon shows the person who wrote most of the block. The person comes from `extra.people`, matched on commit emails. See [Add people](people.md).
- The `icons` option sets the fallback characters for `human`, `model` and `locked`, for a person with no icon of their own.

Generated pages, and files git does not track, have no provenance. Hover is the only way in: there is no keyboard path, which was a decision. Below 760px wide the margin icon is hidden. The details open below the icon and can cover the text under them.

!!! warning "History"
    Blame needs the repository's full history. A shallow clone credits every line to one commit. In CI, check out with `fetch-depth: 0`.
