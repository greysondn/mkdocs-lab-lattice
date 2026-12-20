"""
The `coverage` MkDocs plugin.
"""
from mkdocs.config import base
from mkdocs.config import config_options
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.plugins import BasePlugin
from mkdocs.plugins import get_plugin_logger
from mkdocs.structure.files import File
from mkdocs.structure.files import Files
from pathlib import Path

from mkdocs_coverage import report

LOG = get_plugin_logger("coverage")
"""
Where messages go.
"""


class CoverageConfig(base.Config):
    """
    Options of the plugin.
    """

    file = config_options.Type(str, default="coverage.json")
    """
    coverage.py's JSON report (`coverage json`), relative to `mkdocs.yaml`.
    """

    page = config_options.Type(str, default="coverage.md")
    """
    Where the generated page goes under the docs folder.
    """

    title = config_options.Type(str, default="Coverage")
    """
    The page's heading.
    """

    strip = config_options.Type(str, default="")
    """
    A path to cut from the front of each file name in the table.
    """


class CoveragePlugin(BasePlugin[CoverageConfig]):
    """
    Writes a coverage page from coverage.py's JSON report. If the report does
    not exist, it warns and writes nothing, so a site can be built before the
    tests have been run.
    """

    def on_files(self, files:Files, config:MkDocsConfig) -> Files:
        """
        Add the coverage page.

        Args:
            files: the project's files
            config: the project's configuration

        Returns:
            The files.
        """
        path = Path(config.config_file_path).parent / self.config.file

        if not path.is_file():
            LOG.warning("No coverage report at %s. Run `coverage json` first.", path)
        else:
            text = report.page(path.read_text(encoding="utf-8"), self.config.title, self.config.strip)

            files.append(File.generated(config, self.config.page, content=text))

        return files
