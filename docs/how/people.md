---
category: How
tags:
    - people
description: Give each author a color, an icon, a font and a name that the theme uses everywhere that author appears.
---

# Add people

A person is an entry in `extra.people`. One entry colors that person's admonitions, their chat bubbles and their provenance icon, so each person's look is kept in one place.

```yaml
extra:
    people:
        reviewer:
            color: "#8bc34a"
            icon: "M12 2 1 21h22zm0 4 7.5 13h-15z"
            emails:
                - reviewer@example.invalid
            name: The Reviewer
```

| Field | Meaning |
| --- | --- |
| `color` | A hex color for the person. |
| `role` | A Lab Lattice role instead of a color: `success`, `warning`, `danger`, `info` or `greysondn`. |
| `icon` | An SVG path, the `d` of a `<path>` in a 24 by 24 box. |
| `font` | A font for the person's admonitions. |
| `emails` | The commit emails that are this person, read from the git log. They are used for matching and are never shown. |
| `name` | How the person is shown in provenance, for commits made with one of their emails. Without it the commit's own name is shown. |

A person's color is mixed against the surface and ink tokens, so it follows the palette.

## Use it

In a page, the person's id is an admonition type:

```markdown
!!! reviewer "A note"
    Written in the reviewer's color.
```

!!! claude "A note from a built-in person"
    This box is the `claude` admonition, one of the two people the theme defines.

Chat threads match a person on the `user` of each message, ignoring case. See [Write chat threads](chat.md).

## The built-in people

The theme defines `greysondn` (the design system's own role) and `claude` (`#d97757`). Between them they account for the commit history. Entries in `extra.people` are merged into them field by field, so adding `emails` to `claude` keeps its color and icon. A new id adds a person. A teammate's entry belongs in that teammate's project or in a child theme, not in this theme.
