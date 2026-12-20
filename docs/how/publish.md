---
category: How
tags:
    - publish
    - versions
description: Build with GitHub Actions and publish to the gh-pages branch with mike.
---

# Publish to GitHub Pages

This site is published by a workflow, `.github/workflows/docs.yaml`, that runs on every push to `main` and can be started by hand. It does the following.

1. Checks out the whole history. Provenance and API pages read `git blame`. The default checkout fetches one commit, and blame then reports that whoever made it wrote every line in the project, on the day of the build.
2. Installs Python, the theme and the packages the site needs.
3. Runs the tests under coverage, so that the coverage page has a report.
4. Builds the site with `mkdocs build --strict`. Any warning fails the job.
5. Publishes with `mike deploy`, which commits the site to the `gh-pages` branch as version `dev` with the alias `latest`, and sets `latest` as the default.

The names `dev` and `latest` are first choices. When you start tagging releases, deploy those under their own version numbers.

## Set up the repository

1. In the repository's Settings, under Actions, then General, set Workflow permissions to "Read and write permissions". The default lets a workflow whose job is to push a branch read it.
2. After the first run has created the `gh-pages` branch, go to Settings, then Pages, and set the source to "Deploy from a branch", branch `gh-pages`, folder `/ (root)`. The branch cannot be chosen until it exists, so the first run publishes a site that nothing is serving.
3. Set `site_url` in `mkdocs.yaml` to `https://<user>.github.io/<repository>/`.

Use the branch and not the artifact-based deployment: mike writes to the branch, and the two do not mix.

## Packages in CI

The workflow installs the theme with `pip install .`. This site also needs `mike`, `pymdown-extensions`, and `mkdocs-robust-chat` from its repository, which has to be public. The tests need `pytest` and `coverage`.
