---
category: Tutorial
tags:
    - tutorial
description: Install the theme, build a first site, and turn on a few features.
---

# Your first site

This tutorial builds a small site with the theme, one step at a time. It takes a few minutes and ends with a site you can serve and build. Nothing is skipped, so follow the steps in order.

You need Python 3.10 or newer and a shell.

## 1. Install

Make a folder for the project and a virtual environment inside it.

```powershell
mkdir my-docs
cd my-docs
python -m venv .venv
.venv\Scripts\Activate.ps1
```

On Linux and macOS the last line is `source .venv/bin/activate`.

If PowerShell refuses to run `Activate.ps1`, it is citing its execution policy. Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` and repeat the last line. The policy decides whether the person who typed a script's name may run it, and the answer is sometimes no.

Install the theme. MkDocs comes with it.

```powershell
pip install git+https://github.com/greysondn/mkdocs-lab-lattice.git
```

## 2. Write the configuration

Create `mkdocs.yaml` in the project folder:

```yaml
site_name: My docs

theme:
    name: lab-lattice
```

## 3. Write a page

Create the folder `docs` and, in it, `index.md`:

```markdown
# My docs

The first page.
```

## 4. Serve it

```powershell
mkdocs serve
```

Open `http://127.0.0.1:8000/`. The page is there, in the dark palette, with a header, a left navigation and a footer. Leave the server running: it rebuilds when a file changes.

## 5. Add a second palette

Change the theme section of `mkdocs.yaml`:

```yaml
theme:
    name: lab-lattice
    palette:
        - dark
        - light
```

Save. The header gains a lights switch. Until it is used, the page follows the visitor's system setting; after that it remembers their choice.

## 6. Add a second page and a header menu

Create `docs/second.md`:

```markdown
# Second page

More text.
```

Add the page to the navigation and add a header menu, in `mkdocs.yaml`:

```yaml
plugins:
    - search
    - header-menu:
        items:
            - Home: index.md
            - Second: second.md

nav:
    - Home: index.md
    - Second: second.md
```

The header now holds two entries, and the one for the current page is lit. Listing `search` keeps the search box, because naming any plugin replaces MkDocs' default list, which is `search`. Adding a plugin removes one.

## 7. Build it

Stop the server with Ctrl+C and build:

```powershell
mkdocs build --strict
```

`--strict` turns warnings into failures. Without it the build prints the same warnings and exits successfully, which it counts as success. The theme's plugins warn about a menu entry whose page does not exist, a missing slash page, and anything the built site loads from another host, so a strict build is the cheap way to find them. The site is in the `site` folder.

## Next

- [Document a Python module](api.md) adds generated API pages to this site.
- [How](../how/index.md) has a page for each feature.
