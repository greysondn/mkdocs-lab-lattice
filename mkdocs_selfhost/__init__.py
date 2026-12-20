"""
A MkDocs plugin that downloads what a site loads from other hosts, and
serves it from the site itself.

Registered as `selfhost`. It does what Material's `privacy` plugin did, and
works with any theme. It uses the finder from `mkdocs_selfhost_check` to see
what a page loads, so the two are installed together.
"""
