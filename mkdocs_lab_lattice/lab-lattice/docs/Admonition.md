A rounded box with a title row, a rule, and a body, colored by role: success, warning, danger, info or greysondn.

Use `<div class="admonition admonition-warning" role="note">` with a `.admonition-title` and an `.admonition-body` inside. The role class picks `<role>-fill`, `<role>-outline` and `<role>-accent`; the default is info. The fill is always `surface-1` brightness, at any nesting depth, and the outline is the fill plus 10 L. The title is bold in the accent color and the body is `ink` at `body` size. The `greysondn` role is also set in the `greysondn` font.

The corners use `radius-1` and there is no shadow. The title row has room for an icon (`.admonition-icon`, 20px); none is chosen yet. Needs `tokens.css` and `components/bundle.css`.
