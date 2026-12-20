"""
The `social-cards` MkDocs plugin.
"""
from html import escape
from mkdocs.config import base
from mkdocs.config import config_options
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.plugins import BasePlugin
from mkdocs.plugins import get_plugin_logger
from mkdocs.structure.pages import Page
from pathlib import Path

from mkdocs_social_cards import cards

LOG = get_plugin_logger("social-cards")
"""
Where messages go.
"""

BACKGROUND = cards.lab_to_hex(5, 0, 0)
FOREGROUND = cards.lab_to_hex(95, 0, 0)
MUTED = cards.lab_to_hex(65, 0, 0)
ACCENT = cards.lab_to_hex(75, 25.6, -25.6)
"""
Defaults: Lab Lattice's dark surface-0, ink, ink-muted and purple-75.
"""


def bundled_font(name:str) -> Path:
    """
    Find a font that ships with the Lab Lattice theme.

    Args:
        name: the font's file name

    Returns:
        Its path, which may not exist if the theme is not installed.
    """
    ret = Path(name)

    try:
        import mkdocs_lab_lattice
        ret = Path(mkdocs_lab_lattice.__file__).parent / "lab-lattice" / "fonts" / name
    except ImportError:
        pass

    return ret


class SocialCardsConfig(base.Config):
    """
    Options of the plugin.
    """

    enabled = config_options.Type(bool, default=True)
    """
    Set to false to skip drawing cards, for fast local builds.
    """

    directory = config_options.Type(str, default="assets/social")
    """
    Where, inside the built site, the cards go.
    """

    display_font = config_options.Optional(config_options.Type(str))
    """
    Font file for titles. Defaults to the theme's Chelsea Market.
    """

    body_font = config_options.Optional(config_options.Type(str))
    """
    Font file for descriptions. Defaults to the theme's Bitter.
    """

    background = config_options.Type(str, default=BACKGROUND)
    foreground = config_options.Type(str, default=FOREGROUND)
    muted = config_options.Type(str, default=MUTED)
    accent = config_options.Type(str, default=ACCENT)
    """
    Colors, as hex strings.
    """


class SocialCardsPlugin(BasePlugin[SocialCardsConfig]):
    """
    Draws a preview image for every page, and adds the tags that make link
    previews use it.

    The tags need an absolute address, so without `site_url` the cards are
    drawn but not linked, and the plugin says so. A page can opt out with
    `social: false` in its front matter, and set the card's text with
    `title:` and `description:`.
    """

    def on_config(self, config:MkDocsConfig) -> MkDocsConfig:
        """
        Reset the list of cards to draw, and warn about a missing site_url.

        Args:
            config: the project's configuration

        Returns:
            The configuration.
        """
        self.pending = {}

        if self.config.enabled and (not config.site_url):
            LOG.warning("`site_url` is not set, so cards are drawn but not linked from the pages.")

        return config

    def card_name(self, page:Page) -> str:
        """
        Work out where a page's card goes, relative to the site root.

        Args:
            page: the page

        Returns:
            For example `assets/social/guide/index.png`.
        """
        stem = page.file.src_uri.rsplit(".", 1)[0]

        return "{}/{}.png".format(self.config.directory.strip("/"), stem)

    def on_post_page(self, output:str, page:Page, config:MkDocsConfig) -> str:
        """
        Remember the page for drawing, and add the preview tags.

        Args:
            output: the page's HTML
            page: the page
            config: the project's configuration

        Returns:
            The HTML, with tags added when `site_url` is set.
        """
        ret = output

        if self.config.enabled and (page.meta.get("social") is not False):
            name = self.card_name(page)
            description = str(page.meta.get("description", ""))

            self.pending[name] = (page.title, description)

            if config.site_url and ("</head>" in output):
                url = config.site_url.rstrip("/") + "/" + name
                tags = (
                    '<meta property="og:image" content="{0}">\n'
                    '<meta property="og:image:width" content="{1}">\n'
                    '<meta property="og:image:height" content="{2}">\n'
                    '<meta name="twitter:card" content="summary_large_image">\n'
                    '<meta name="twitter:image" content="{0}">\n'
                ).format(escape(url, quote=True), cards.WIDTH, cards.HEIGHT)

                ret = output.replace("</head>", tags + "</head>", 1)

        return ret

    def on_post_build(self, config:MkDocsConfig) -> None:
        """
        Draw the cards once the site is built.

        Args:
            config: the project's configuration
        """
        display = Path(self.config.display_font or bundled_font("ChelseaMarket-Regular.ttf"))
        body = Path(self.config.body_font or bundled_font("Bitter-VariableFont_wght.ttf"))
        colors = {
            "background": self.config.background,
            "foreground": self.config.foreground,
            "muted": self.config.muted,
            "accent": self.config.accent,
        }

        if self.config.enabled and self.pending:
            if display.is_file() and body.is_file():
                for name, text in self.pending.items():
                    cards.draw_card(
                        Path(config.site_dir) / name,
                        text[0],
                        text[1],
                        config.site_name,
                        display,
                        body,
                        colors,
                    )

                LOG.info("Drew %d social card(s).", len(self.pending))
            else:
                LOG.warning("Card fonts not found (%s, %s), so no cards were drawn.", display, body)
