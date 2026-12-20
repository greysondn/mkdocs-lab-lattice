"""
The `api` MkDocs plugin.
"""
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


class ApiPlugin(BasePlugin[ApiConfig]):
    """
    Writes an API page for each configured Python module, read with
    tree-sitter. Everything in the file is shown, private names included; a
    symbol without a docstring shows its signature only.
    """

    def on_config(self, config:MkDocsConfig) -> MkDocsConfig:
        """
        Make sure the Markdown extension the pages need is on.

        The headings carry their dotted path as an id, written `{#id}`.

        Args:
            config: the project's configuration

        Returns:
            The configuration.
        """
        if "attr_list" not in config.markdown_extensions:
            config.markdown_extensions.append("attr_list")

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

        for entry in self.config.modules:
            path = base_folder / entry["file"]

            if not path.is_file():
                LOG.warning("No such file: %s", path)
            else:
                name = entry.get("name", path.stem)
                module = python.read_module(path.read_bytes(), name)
                made = render.pages(module, self.config.page_per, self.config.folder)

                for page, text in made.items():
                    files.append(File.generated(config, page, content=text))

        return files
