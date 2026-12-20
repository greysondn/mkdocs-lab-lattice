# Chat threads

A conversation, drawn by `mkdocs-robust-chat` in this theme's colors.

```chat
displays:
  system:
    type: system
  greysondn:
    type: human
  claude:
    type: model

user: system
message:
> Session started.

user: greysondn
date: 2026-12-20T09:30:00Z
message:
> Can you move the chat styling onto the theme's tokens?
commentary:
> reviewer:
> > A note about the whole message.

user: claude
date: 2026-12-20T09:31:00Z
thoughts:
> The plugin draws from `--rc-*` variables, so the theme can fill those.
message:
> Yes. The theme now fills the plugin's variables from Lab Lattice tokens.
>
> tool_called:
> > ran the build
> > `exit 0`
>
> ```python
> def ready() -> bool:
>     return True
> ```
```
