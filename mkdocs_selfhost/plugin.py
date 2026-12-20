"""
The `selfhost` MkDocs plugin.
"""
from mkdocs.config import base
from mkdocs.config import config_options
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.plugins import BasePlugin
from mkdocs.plugins import get_plugin_logger
from mkdocs.structure.pages import Page
from pathlib import Path
from urllib.parse import urlsplit

from mkdocs_selfhost import fetch
from mkdocs_selfhost import mirror
from mkdocs_selfhost_check import finder

LOG = get_plugin_logger("selfhost")
"""
Where messages go. Warnings fail the build when MkDocs runs with `--strict`.
"""


class SelfHostConfig(base.Config):
    """
    Options of the plugin.
    """

    skip = config_options.Type(list, default=[])
    """
    Hosts that are left alone: not downloaded, and not rewritten. The site's
    own host (from `site_url`) is always left alone.
    """

    directory = config_options.Type(str, default="assets/external")
    """
    Where, inside the built site, downloaded files are saved.
    """

    cache_dir = config_options.Type(str, default=".cache/selfhost")
    """
    Where downloads are kept between builds. An empty string turns the cache
    off.
    """

    user_agent = config_options.Type(str, default=fetch.DEFAULT_USER_AGENT)
    """
    What the downloader calls itself.
    """

    timeout = config_options.Type(float, default=30.0)
    """
    Seconds to wait on one download.
    """


class SelfHostPlugin(BasePlugin[SelfHostConfig]):
    """
    Downloads everything the built pages load from other hosts and serves it
    from the site.

    Put it before `selfhost-check` and `woff2` in `plugins:`, so the check
    sees the rewritten pages and the converter sees the downloaded fonts.
    JavaScript is not read: what a script loads while it runs is not found.
    """

    def on_config(self, config:MkDocsConfig) -> MkDocsConfig:
        """
        Set up the downloader.

        Args:
            config: the project's configuration

        Returns:
            the configuration, unchanged
        """
        leave_alone:set[str] = set()
        cache_dir:Path|None = None

        for host in self.config.skip:
            leave_alone.add(str(host).lower())

        if (config.site_url):
            host = urlsplit(config.site_url).hostname

            if (host):
                leave_alone.add(host.lower())

        if (self.config.cache_dir != ""):
            cache_dir = Path(config.config_file_path).parent / self.config.cache_dir

        fetcher = fetch.Fetcher(
            cache_dir,
            self.config.user_agent,
            self.config.timeout,
        )
        self._leave_alone:set[str] = leave_alone
        self._mirror = mirror.Mirror(fetcher.fetch, leave_alone)

        return config

    def on_post_page(
        self,
        output:str,
        page:Page,
        config:MkDocsConfig,
    ) -> str:
        """
        Mirror what one page loads, and point the page at the copies.

        Args:
            output: the page's HTML
            page: the page
            config: the project's configuration

        Returns:
            the page's HTML, rewritten
        """
        tagged = finder.find_tagged_in_page(output)
        depth:int = page.file.dest_uri.count("/")
        prefix:str = ("../" * depth) + self.config.directory + "/"
        local:dict[str, str] = {}
        dropped:set[str] = set()

        for source, address in tagged:
            if (finder.is_external(address, self._leave_alone)):
                if (mirror.is_connect_only(source)):
                    # Only names a host: there is nothing to download.
                    dropped.add(address)
                else:
                    name = self._mirror.mirror(address)

                    if (name is not None):
                        local[address] = prefix + name

        return mirror.rewrite_page(output, tagged, local, dropped)

    def on_post_build(self, config:MkDocsConfig) -> None:
        """
        Write the downloaded files into the site, and report failures.

        Args:
            config: the project's configuration
        """
        target = Path(config.site_dir) / self.config.directory

        if (len(self._mirror.files) > 0):
            target.mkdir(parents=True, exist_ok=True)

        for name, data in self._mirror.files.items():
            (target / name).write_bytes(data)

        for failure in self._mirror.failures:
            LOG.warning(f"could not download {failure}")

        LOG.info(f"mirrored {len(self._mirror.files)} external file(s)")
