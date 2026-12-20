"""
The `tags` MkDocs plugin.
"""
from mkdocs.config import base
from mkdocs.config import config_options
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.plugins import BasePlugin
from mkdocs.plugins import get_plugin_logger
from mkdocs.structure.files import File
from mkdocs.structure.files import Files
from mkdocs.structure.pages import Page
from mkdocs.utils import get_relative_url

from mkdocs_tags import collect

LOG = get_plugin_logger("tags")
"""
Where messages go.
"""


class TagsConfig(base.Config):
    """
    Options of the plugin.
    """

    tags_dir = config_options.Type(str, default="tags")
    """
    The folder of tag pages, and of the tag index.
    """

    categories_dir = config_options.Type(str, default="categories")
    """
    The folder of category pages, and of the category index.
    """


class TagsPlugin(BasePlugin[TagsConfig]):
    """
    Reads `tags:` (a list) and `category:` (one name) from each page's front
    matter, and writes a page for every tag and every category, plus an index
    of each. Give a page `tags: []` or leave them out to have none.

    Pages get `tag_links` and `category_link` in their template context, so a
    theme can show them.
    """

    def on_files(self, files:Files, config:MkDocsConfig) -> Files:
        """
        Read every page's tags and add the listing pages.

        Args:
            files: the project's files
            config: the project's configuration

        Returns:
            The files, with the generated pages added.
        """
        pages = []

        for file in files.documentation_pages():
            if not file.generated_by:
                text = file.content_string
                pages.append(collect.read_page(file.src_uri, text))

        self.tags = collect.group(pages, "tags")
        self.categories = collect.group(pages, "category")

        for kind, directory, groups in self.kinds():
            if groups:
                self.add(files, config, "{}/index.md".format(directory), collect.index(kind[1], groups, directory, "{}/index.md".format(directory)))

                for name, members in groups.items():
                    src_uri = "{}/{}.md".format(directory, collect.slugify(name))

                    self.add(files, config, src_uri, collect.listing(kind[0], name, members, src_uri))

        return files

    def kinds(self) -> list:
        """
        The two kinds of listing, as (singular, plural), folder and groups.

        Returns:
            A list of three-item tuples.
        """
        return [
            (("Tag", "Tags"), self.config.tags_dir, self.tags),
            (("Category", "Categories"), self.config.categories_dir, self.categories),
        ]

    def add(self, files:Files, config:MkDocsConfig, src_uri:str, content:str) -> None:
        """
        Add one generated page.

        Args:
            files: the project's files
            config: the project's configuration
            src_uri: the page's path under the docs folder
            content: its Markdown
        """
        files.append(File.generated(config, src_uri, content=content))

    def on_page_context(self, context:dict, page:Page, config:MkDocsConfig, nav) -> dict:
        """
        Give a page the links to its tags and category.

        Args:
            context: the template variables
            page: the page
            config: the project's configuration
            nav: the navigation

        Returns:
            The context, with `tag_links` and `category_link`.
        """
        meta = collect.read_page(page.file.src_uri, "---\n" + _dump(page.meta) + "---\n")
        links = []
        category = None

        for name in meta["tags"]:
            target = "{}/{}/".format(self.config.tags_dir, collect.slugify(name))

            links.append({"name": name, "url": get_relative_url(target, page.url)})

        if meta["category"] != "":
            target = "{}/{}/".format(self.config.categories_dir, collect.slugify(meta["category"]))
            category = {"name": meta["category"], "url": get_relative_url(target, page.url)}

        context["tag_links"] = links
        context["category_link"] = category

        return context


def _dump(meta:dict) -> str:
    """
    Turn a page's parsed front matter back into YAML.

    Args:
        meta: `page.meta`

    Returns:
        YAML text.
    """
    import yaml

    return yaml.safe_dump(dict(meta), allow_unicode=True)
