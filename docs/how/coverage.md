---
category: How
tags:
    - coverage
description: Turn coverage.py's report into a page, worst file first.
---

# Show test coverage

The `coverage` plugin writes a page from coverage.py's JSON report: a table with the worst file first and the lines that are missing from each.

Make the report, then build:

```powershell
coverage run -m pytest
coverage json -o coverage.json
mkdocs build
```

```yaml
plugins:
    - coverage
```

| Option | Default | Meaning |
| --- | --- | --- |
| `file` | `coverage.json` | The report, relative to `mkdocs.yaml`. |
| `page` | `coverage.md` | Where the generated page goes under the docs folder. |
| `title` | `Coverage` | The page's heading. |
| `strip` | empty | A path to cut from the front of each file name in the table. |

If the report is missing, the plugin warns and writes no page, so a build before the tests have run still works. With `--strict` the warning fails it. This site's [coverage page](../coverage.md) is made this way, by the workflow that publishes it.
