"""
The `slashpages` MkDocs plugin.
"""
from datetime import date
from importlib import metadata
from mkdocs.config import base
from mkdocs.config import config_options
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.plugins import BasePlugin
from mkdocs.plugins import event_priority
from mkdocs.plugins import get_plugin_logger
from mkdocs.structure.files import File
from mkdocs.structure.files import Files
from mkdocs.structure.pages import Page
from mkdocs.utils import get_relative_url
from pathlib import Path

from mkdocs_slashpages import generate

LOG = get_plugin_logger("slashpages")
"""
Where messages go.
"""


def version_of(package:str) -> str:
    """
    Look up an installed package's version.

    Args:
        package: the distribution name

    Returns:
        The version, or an empty string if it is not installed.
    """
    ret = ""

    try:
        ret = metadata.version(package)
    except metadata.PackageNotFoundError:
        pass

    return ret


class SlashPagesConfig(base.Config):
    """
    Options of the plugin.
    """

    pages = config_options.Type(list, default=[])
    """
    The slash pages this site has, by name: `about`, `ai`, `changelog`,
    `colophon`, `contact`, `faq`, `ideas`, `privacy`, `roadmap`, `sitemap`,
    `slashes`, `tags`.
    """

    changelog_file = config_options.Type(str, default="")
    """
    The changelog file, beside `mkdocs.yaml`. Empty looks for `CHANGELOG.md`,
    `changelog.md`, `changes.md` and `CHANGES.md`.
    """

    template = config_options.Type(str, default="kinds/slash.html")
    """
    The template slash pages use.
    """

    tags_page = config_options.Type(str, default="tags/index.md")
    """
    The tag index, under the docs folder, which `/tags` links to. The `tags`
    plugin writes it; this plugin only warns when it is not there.
    """


class SlashPagesPlugin(BasePlugin[SlashPagesConfig]):
    """
    Makes the named slash pages exist and look like slash pages.

    A page written by hand as `docs/<name>.md` is used as it is. `colophon`,
    `changelog`, `sitemap` and `slashes` are generated when there is no such
    file. `tags` is the tag index, which the `tags` plugin writes. Any other
    that is named and missing is a warning, which fails a strict build: those
    say what the project itself says, and this plugin will not write that.
    """

    def src_uri_of(self, name:str) -> str:
        """
        Say where a slash page's source is.

        Args:
            name: a slash page's name

        Returns:
            Its path under the docs folder.
        """
        ret = "{}.md".format(name)

        if name == "tags":
            ret = self.config.tags_page

        return ret

    @event_priority(-50)
    def on_files(self, files:Files, config:MkDocsConfig) -> Files:
        """
        Add the generated slash pages and report missing ones. It runs after
        the other plugins, so that it sees the tag index and every page.

        Args:
            files: the project's files
            config: the project's configuration

        Returns:
            The files.
        """
        root = Path(config.config_file_path).parent

        for name in self.config.pages:
            src_uri = self.src_uri_of(name)

            if name in ("sitemap", "slashes"):
                continue
            elif name not in generate.KNOWN:
                LOG.warning("Unknown slash page '%s'. Known: %s.", name, ", ".join(sorted(generate.KNOWN)))
            elif files.get_file_from_path(src_uri) is not None:
                continue
            elif name == "colophon":
                facts = {
                    "MkDocs": version_of("mkdocs"),
                    "Theme": "{} {}".format(config.theme.name, version_of("mkdocs-lab-lattice")).strip(),
                    "Plugins": ", ".join(sorted(config.plugins.keys())),
                }

                files.append(File.generated(config, src_uri, content=generate.colophon(config.site_name, facts, date.today())))
            elif name == "changelog":
                found = generate.find_changelog(root, self.config.changelog_file)

                if found is None:
                    LOG.warning("No changelog file found for /changelog; add one, or write docs/changelog.md.")
                else:
                    text = found.read_text(encoding="utf-8")

                    files.append(File.generated(config, src_uri, content=generate.changelog(text)))
            else:
                LOG.warning("/%s is listed but docs/%s is missing. It says %s", name, src_uri, generate.KNOWN[name].lower())

        # These two read the others, so they go last.
        if ("sitemap" in self.config.pages) and (files.get_file_from_path("sitemap.md") is None):
            files.append(File.generated(config, "sitemap.md", content=generate.sitemap(self.listed(files))))

        if ("slashes" in self.config.pages) and (files.get_file_from_path("slashes.md") is None):
            entries = []

            for name in self.config.pages:
                if name in generate.KNOWN:
                    entries.append((name, self.src_uri_of(name)))

            files.append(File.generated(config, "slashes.md", content=generate.slashes(entries)))

        return files

    def listed(self, files:Files) -> list[tuple[str, str]]:
        """
        List the pages the sitemap shows: the ones written by hand, and the
        slash pages this plugin generated. Pages other plugins generate, such
        as one for each tag, are left out.

        Args:
            files: the project's files

        Returns:
            The path and title of each.
        """
        ret = []
        slash = [self.src_uri_of(name) for name in self.config.pages]

        for file in files.documentation_pages():
            if (file.src_uri != "sitemap.md") and ((not file.generated_by) or (file.src_uri in slash)):
                ret.append((file.src_uri, generate.title_of(file.src_uri, file.content_string)))

        return ret

    def on_page_markdown(self, markdown:str, page:Page, config:MkDocsConfig, files:Files) -> str:
        """
        Give slash pages the slash template, unless the page names its own.

        Args:
            markdown: the page's Markdown
            page: the page
            config: the project's configuration
            files: the project's files

        Returns:
            The Markdown, unchanged.
        """
        names = ["{}.md".format(name) for name in self.config.pages if name != "tags"]

        if page.file.src_uri in names:
            page.meta.setdefault("template", self.config.template)

        return markdown

    def on_page_context(self, context:dict, page:Page, config:MkDocsConfig, nav) -> dict:
        """
        Give every page the links to the slash pages, for a footer.

        Args:
            context: the template variables
            page: the page
            config: the project's configuration
            nav: the navigation

        Returns:
            The context, with `slash_links`.
        """
        links = []

        for name in self.config.pages:
            if name in generate.KNOWN:
                links.append({
                    "name": "/" + name,
                    "title": generate.KNOWN[name],
                    "url": get_relative_url(generate.address(self.src_uri_of(name)), page.url),
                })

        context["slash_links"] = links

        return context
