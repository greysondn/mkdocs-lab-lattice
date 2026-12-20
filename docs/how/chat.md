---
category: How
tags:
    - chat
description: Draw conversations with mkdocs-robust-chat, in the theme's colors.
---

# Write chat threads

The theme draws `mkdocs-robust-chat` threads in its own colors. The plugin is a separate package:

```powershell
pip install git+https://github.com/greysondn/mkdocs-robust-chat.git
```

Register it as the plugin's own README says: the plugin, a `chat` fence, and its stylesheet and script. The plugin is registered in four places so that it can be used in one.

```yaml
plugins:
    - robust-chat

extra_css:
    - assets/robust-chat/chat.css
extra_javascript:
    - assets/robust-chat/chat.js

markdown_extensions:
    - pymdownx.superfences:
        custom_fences:
            - name: chat
              class: chat
              format: !!python/name:robust_chat.superfence.format_chat
              validator: !!python/name:robust_chat.superfence.validator
```

A thread:

````markdown
```chat
displays:
  greysondn:
    type: human
  claude:
    type: model

user: greysondn
message:
> Does the theme color these?

user: claude
message:
> Yes, from the person's entry in `extra.people`.
```
````

```chat
displays:
  greysondn:
    type: human
  claude:
    type: model

user: greysondn
message:
> Does the theme color these?

user: claude
message:
> Yes, from the person's entry in `extra.people`.
```

The theme fills the plugin's `--rc-*` variables from its own tokens, so a bubble takes the color of the person whose id matches its `user` (ignoring case). See [Add people](people.md). The theme re-runs the plugin after an instant-navigation swap, which versions of the plugin before 0.2.0 do not do on their own. Those versions waited for Material to announce that the page had changed. Material is the theme this one replaces.
