"""
The `api` MkDocs plugin.
"""
import os
from pathlib import Path

from mkdocs.config import base
from mkdocs.config import config_options
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.plugins import BasePlugin
from mkdocs.plugins import get_plugin_logger
from mkdocs.structure.files import File
from mkdocs.structure.files import Files

from mkdocs_api import python
from mkdocs_api import render
from mkdocs_api import tree

LOG = get_plugin_logger("api")
"""
Where messages go.
"""


class ApiConfig(base.Config):
    """
    Options of the plugin.
    """

    modules = config_options.Type(list, default=[])
    """
    The modules to document. Each is a dict with `file` (a Python file,
    relative to `mkdocs.yaml`) and, optionally, `name` (the dotted module
    name, which is the page's title and the start of every anchor; it
    defaults to the file's name).
    """

    folder = config_options.Type(str, default="api")
    """
    The folder under the docs folder that the generated pages go in.
    """

    page_per = config_options.Choice(("class", "module"), default="class")
    """
    How much goes on a page. `class`: each class has its own page and the
    module's page lists what it owns. `module`: a module is one page.
    """

    source_root = config_options.Type(str, default="")
    """
    The folder that source paths are shown relative to, relative to
    `mkdocs.yaml`. Empty means the folder `mkdocs.yaml` is in.
    """

    nav_title = config_options.Type(str, default="API")
    """
    The title of the navigation section the API pages are added to. If the
    project's `nav` already has a list under this title, the pages are added
    to it; otherwise a section is added at the end.
    """


class ApiPlugin(BasePlugin[ApiConfig]):
    """
    Writes an API page for each configured Python module, read with
    tree-sitter. Everything in the file is shown, private names included; a
    symbol without a docstring shows its signature only.
    """

    def on_config(self, config:MkDocsConfig) -> MkDocsConfig:
        """
        Make sure the Markdown extensions the pages need are on.

        The headings carry their dotted path as an id, written `{#id}`, and
        each parameter is a block with Markdown inside it.

        Args:
            config: the project's configuration

        Returns:
            The configuration.
        """
        for name in ("attr_list", "md_in_html"):
            if name not in config.markdown_extensions:
                config.markdown_extensions.append(name)

        return config

    def on_files(self, files:Files, config:MkDocsConfig) -> Files:
        """
        Add a generated page for each module.

        Args:
            files: the project's files
            config: the project's configuration

        Returns:
            The files.
        """
        base_folder = Path(config.config_file_path).parent
        root = (base_folder / self.config.source_root).resolve()
        found = []

        for entry in self.config.modules:
            path = base_folder / entry["file"]

            if not path.is_file():
                LOG.warning("No such file: %s", path)
            else:
                name = entry.get("name", path.stem)
                module = python.read_module(path.read_bytes(), name)
                shown = Path(os.path.relpath(path.resolve(), root)).as_posix()
                made = render.pages(module, self.config.page_per, self.config.folder, shown)

                for page, text in made.items():
                    files.append(File.generated(config, page, content=text))

                found.append((name, [each.name for each in module.members if each.kind == "class"]))

        self.add_to_nav(config, found)

        return files

    def add_to_nav(self, config:MkDocsConfig, found:list[tuple[str, list[str]]]) -> None:
        """
        Add the API pages to the navigation as a tree of packages, modules
        and classes.

        Args:
            config: the project's configuration
            found: each module's dotted name and the names of its classes
        """
        entries = tree.build(found, self.config.page_per, self.config.folder)

        if (config.nav is None) or (not entries):
            return

        for item in config.nav:
            if isinstance(item, dict) and isinstance(item.get(self.config.nav_title), list):
                item[self.config.nav_title].extend(entries)

                return

        config.nav.append({self.config.nav_title: entries})
