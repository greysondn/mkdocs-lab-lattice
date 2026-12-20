"""
The `header-menu` MkDocs plugin.
"""
from mkdocs.config import base
from mkdocs.config import config_options
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.plugins import BasePlugin
from mkdocs.plugins import get_plugin_logger
from mkdocs.structure.files import Files
from mkdocs.structure.pages import Page
from mkdocs.utils import get_relative_url

from mkdocs_header_menu import resolve

LOG = get_plugin_logger("header-menu")
"""
Where messages go.
"""


class HeaderMenuConfig(base.Config):
    """
    Options of the plugin.
    """

    items = config_options.Type(list, default=[])
    """
    The menu, written like MkDocs' `nav`.
    """


class HeaderMenuPlugin(BasePlugin[HeaderMenuConfig]):
    """
    Gives every page `header_menu`, the configured menu resolved for that
    page, for a theme to draw in its header. An entry whose page does not
    exist is a warning, which fails a strict build, and is left out.

    Example:

        plugins:
          - header-menu:
              items:
                - Overview: index.md
                - Tutorial: tutorial/index.md
                - Extras:
                    - About: about.md
                    - Colophon: colophon.md
                    - Source: https://example.invalid/repo

    See also:
        example/docs/guide.md: The example guide, which uses the menu
        mkdocs_header_menu.resolve.resolve: How the entries are resolved
    """

    def on_files(self, files:Files, config:MkDocsConfig) -> Files:
        """
        Keep the files, to look pages up in later.

        Args:
            files: the project's files
            config: the project's configuration

        Returns:
            The files.
        """
        self.files = files
        self.reported = set()

        return files

    def on_page_context(self, context:dict, page:Page, config:MkDocsConfig, nav) -> dict:
        """
        Give the page its menu.

        Args:
            context: the template variables
            page: the page
            config: the project's configuration
            nav: the navigation

        Returns:
            The context, with `header_menu`.
        """
        def find(path:str) -> str|None:
            """
            Find the address of a page, as seen from this page.
            """
            ret = None
            file = self.files.get_file_from_path(path)

            if file is not None:
                ret = get_relative_url(file.url, page.url)

            return ret

        problems = []
        context["header_menu"] = resolve.resolve(self.config.items, page.file.src_uri, find, problems)

        for problem in problems:
            if problem not in self.reported:
                self.reported.add(problem)
                LOG.warning(problem)

        return context
