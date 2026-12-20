"""
The `woff2` MkDocs plugin.
"""
from mkdocs.config import base
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.plugins import BasePlugin
from mkdocs.plugins import get_plugin_logger
from pathlib import Path

from mkdocs_woff2 import convert

LOG = get_plugin_logger("woff2")
"""
Where messages go.
"""


class Woff2Config(base.Config):
    """
    Options of the plugin. It has none.
    """


class Woff2Plugin(BasePlugin[Woff2Config]):
    """
    Converts every TTF and OTF font in the built site to WOFF2, in place, and
    updates the stylesheets to match.

    Put it after `selfhost` in `plugins:`, so fonts that plugin downloads are
    converted too.
    """

    def on_post_build(self, config:MkDocsConfig) -> None:
        """
        Convert the fonts once the site is built.

        Args:
            config: the project's configuration
        """
        converted = convert.convert_site(Path(config.site_dir))
        before = sum(item[1] for item in converted)
        after = sum(item[2] for item in converted)

        LOG.info(
            f"converted {len(converted)} font(s) to WOFF2: " +
            f"{before} bytes down to {after}"
        )
