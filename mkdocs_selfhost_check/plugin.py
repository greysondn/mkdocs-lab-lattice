"""
The `selfhost-check` MkDocs plugin.
"""
from mkdocs.config import base
from mkdocs.config import config_options
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.plugins import BasePlugin
from mkdocs.plugins import get_plugin_logger
from mkdocs.structure.pages import Page
from pathlib import Path
from urllib.parse import urlsplit

from mkdocs_selfhost_check import finder

LOG = get_plugin_logger("selfhost-check")
"""
Where warnings go. They fail the build when MkDocs runs with `--strict`.
"""


class SelfHostCheckConfig(base.Config):
    """
    Options of the plugin.
    """

    allow = config_options.Type(list, default=[])
    """
    Hosts that may be loaded from without a warning. The site's own host
    (from `site_url`) is always allowed.
    """


class SelfHostCheckPlugin(BasePlugin[SelfHostCheckConfig]):
    """
    Warns about every external resource in the built site.

    Pages are checked as they are built, and the built stylesheets once the
    build is done. JavaScript is not read: what a script loads while it runs
    cannot be told from its text.
    """

    def on_config(self, config:MkDocsConfig) -> MkDocsConfig:
        """
        Work out which hosts count as the site itself.

        Args:
            config: the project's configuration

        Returns:
            the configuration, unchanged
        """
        self._own_hosts:set[str] = set()

        for host in self.config.allow:
            self._own_hosts.add(str(host).lower())

        if (config.site_url):
            host = urlsplit(config.site_url).hostname

            if (host):
                self._own_hosts.add(host.lower())

        return config

    def on_post_page(
        self,
        output:str,
        page:Page,
        config:MkDocsConfig,
    ) -> str:
        """
        Check one built page.

        Args:
            output: the page's HTML
            page: the page
            config: the project's configuration

        Returns:
            the page's HTML, unchanged
        """
        external = finder.find_external(
            finder.find_in_page(output),
            self._own_hosts,
        )

        for address in external:
            LOG.warning(f"{page.file.src_uri}: loads {address}")

        return output

    def on_post_build(self, config:MkDocsConfig) -> None:
        """
        Check the built stylesheets.

        Args:
            config: the project's configuration
        """
        # A page's folder can be named so, such as `api/package.css/`.
        styles = Path(config.site_dir).rglob("*.css")

        for path in sorted(each for each in styles if each.is_file()):
            text = path.read_text(encoding="utf-8", errors="replace")
            external = finder.find_external(
                finder.find_in_css(text),
                self._own_hosts,
            )

            for address in external:
                name = path.relative_to(config.site_dir).as_posix()
                LOG.warning(f"{name}: loads {address}")
