"""
The `api` MkDocs plugin.
"""
import os
import posixpath
import re
from functools import partial
from pathlib import Path

from mkdocs.config import base
from mkdocs.config import config_options
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.plugins import BasePlugin
from mkdocs.plugins import get_plugin_logger
from mkdocs.structure.files import File
from mkdocs.structure.files import Files
from mkdocs.structure.pages import Page
from mkdocs.utils import get_relative_url

from mkdocs_api import annotations
from mkdocs_api import css
from mkdocs_api import ecmascript
from mkdocs_api import glorp
from mkdocs_api import index
from mkdocs_api import inventory
from mkdocs_api import links
from mkdocs_api import provenance
from mkdocs_api import python
from mkdocs_api import schema
from mkdocs_api import render
from mkdocs_api import tree
from mkdocs_api.docstring import SEE_ALSO
from mkdocs_api.model import CONTAINERS
from mkdocs_api.model import Symbol
from mkdocs_provenance import attribution
from mkdocs_provenance import blame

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
    The modules to document. Each is a dict with `file` (a Python, Glorp,
    JavaScript, TypeScript or CSS file, relative to `mkdocs.yaml`; the suffix
    says which) and, optionally, `name` (the dotted module
    name, which is the page's title and the start of every anchor; it
    defaults to the file's name). Or a dict with `annotations` instead: a
    Glorp project file whose classes, variables and functions are documented,
    a module for each namespace.
    """

    folder = config_options.Type(str, default="api")
    """
    The folder under the docs folder that the generated pages go in. Each
    language has a folder of its own inside it.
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

    provenance = config_options.Type(bool, default=True)
    """
    Whether to show who wrote each symbol, from `git blame`, as an icon after
    its heading. The `provenance` plugin's settings for models and icons are
    used if it is on; otherwise the defaults. Files git does not track get
    no icons.
    """

    nav_title = config_options.Type(str, default="API")
    """
    The title of the navigation section the API pages are added to. If the
    project's `nav` already has a list under this title, the pages are added
    to it; otherwise a section is added at the end.
    """


XREF_HTML = re.compile(r'<span\s+[^>]*?data-xref="([^"]+)"[^>]*>(.*?)</span>', re.DOTALL)
"""
The placeholder the Markdown extension writes for a link to a symbol.
"""


def language_of(suffix:str) -> str:
    """
    Name the language of a source file.

    Args:
        suffix: the file's suffix, with its dot

    Returns:
        A key of `index.LANGUAGES`.
    """
    ret:str = "python"

    if (suffix == glorp.SUFFIX):
        ret = "glorp"
    elif (suffix == css.SUFFIX):
        ret = "css"
    elif (suffix == schema.SUFFIX):
        ret = "schema"
    elif (suffix in (".ts", ".mts", ".cts", ".tsx")):
        ret = "typescript"
    elif (suffix in ecmascript.LANGUAGES):
        ret = "javascript"
    else:
        ret = "python"

    return ret


class ApiPlugin(BasePlugin[ApiConfig]):
    """
    Writes API pages for the configured modules, read with
    tree-sitter: a page per module (and per class, if asked), a page per
    package, the navigation tree, links between them and the rest of the
    site, and a symbol list (`objects.inv`). Everything in a file is shown,
    private names included; a symbol without a docstring shows its signature
    only.
    """

    def on_config(self, config:MkDocsConfig) -> MkDocsConfig:
        """
        Make sure the Markdown extensions the pages need are on.

        Headings carry their dotted path as an id, written `{#id}`; each
        parameter is a block with Markdown inside it; and `[text][pkg.name]`
        links to a symbol by name.

        Args:
            config: the project's configuration

        Returns:
            The configuration.
        """
        for name in ("attr_list", "md_in_html", "mkdocs_api.xref"):
            if name not in config.markdown_extensions:
                config.markdown_extensions.append(name)

        self.where = {}
        self.roles = []
        self.files = None

        return config

    def load(self, base_folder:Path, root:Path) -> list[dict]:
        """
        Read the configured modules.

        Args:
            base_folder: the folder `mkdocs.yaml` is in
            root: the folder source paths are shown relative to

        Returns:
            A dict for each module that could be read, with `name`, `language`
            (a key of `index.LANGUAGES`), `module` (the symbol), `path` (the
            file) and `shown` (its path as shown).
        """
        ret:list[dict] = []

        for entry in self.config.modules:
            if "annotations" in entry:
                ret += self.load_annotations(
                    base_folder / entry["annotations"], root,
                )
                continue

            path:Path = base_folder / entry["file"]

            reader = python

            # The file's suffix says what language it is in.
            if (path.suffix == glorp.SUFFIX):
                reader = glorp
            elif (path.suffix == css.SUFFIX):
                reader = css
            elif (path.suffix in ecmascript.LANGUAGES):
                reader = ecmascript
            elif (path.suffix == schema.SUFFIX):
                reader = schema

            if (not path.is_file()):
                LOG.warning("No such file: %s", path)
            elif ((reader is glorp) and (not glorp.available())):
                LOG.warning(
                    "Cannot read %s: install mkdocs-lab-lattice[glorp]",
                    path,
                )
            else:
                # `harbour.schema.json` is the schema of `harbour`.
                name:str = entry.get("name", path.stem.removesuffix(".schema"))
                if (reader is ecmascript):
                    module = reader.read_module(
                        path.read_bytes(), name, path.suffix,
                    )
                elif (reader is schema):
                    try:
                        module = reader.read_module(path.read_bytes(), name)
                    except ValueError as error:
                        LOG.warning("Cannot read %s: %s", path, error)
                        continue
                else:
                    module = reader.read_module(path.read_bytes(), name)

                shown = Path(os.path.relpath(path.resolve(), root)).as_posix()

                ret.append({
                    "name":     name,
                    "language": language_of(path.suffix),
                    "module":   module,
                    "path":     path,
                    "shown":    shown,
                })

        return ret

    def load_annotations(self, path:Path, root:Path) -> list[dict]:
        """
        Read an annotation file, as `load` reads a module.

        Args:
            path: the file
            root: the folder source paths are shown relative to

        Returns:
            A dict for each namespace's module.
        """
        ret:list[dict] = []

        if not path.is_file():
            LOG.warning("No such file: %s", path)
        elif not annotations.available():
            LOG.warning("Cannot read %s: install glorp", path)
        else:
            shown:str = Path(os.path.relpath(path.resolve(), root)).as_posix()
            ret = [
                {
                    "name": module.path,
                    "language": "glorp",
                    "module": module,
                    "path": path,
                    "shown": shown,
                }
                for module in annotations.read_modules(path)
            ]

        return ret

    def on_files(self, files:Files, config:MkDocsConfig) -> Files:
        """
        Add the generated pages.

        Args:
            files: the project's files
            config: the project's configuration

        Returns:
            The files.
        """
        base_folder = Path(config.config_file_path).parent
        root = (base_folder / self.config.source_root).resolve()
        loaded = self.load(base_folder, root)
        docs = Path(config.docs_dir).resolve()
        per = self.config.page_per
        groups = {
            language: [each for each in loaded if each["language"] == language]
            for language in index.LANGUAGES
        }
        groups = {language: group for language, group in groups.items() if group}

        self.files = files
        self.where = {}
        self.roles = []

        # Every address has to be known before any link is resolved.
        holds = {}

        for language, group in groups.items():
            folder = self.folder_of(language)
            by_name = {}

            for each in group:
                if each["name"] in by_name:
                    LOG.warning(
                        "Two %s modules are named '%s'; give one a `name`",
                        language, each["name"],
                    )

                by_name[each["name"]] = each

            kids = tree.children(list(by_name))
            packages = [name for name in kids if name not in by_name]
            holds[language] = (by_name, kids, packages)

            for each in group:
                for name, found in index.locate(each["module"], per, folder).items():
                    self.where[(language, name)] = found

                for name, role in index.entries(each["module"]):
                    self.roles.append((language, name, role))

            for name in packages:
                self.where[(language, name)] = index.page(folder, name)
                self.roles.append((language, name, "module"))

        for each in loaded:
            self.fix_docs(each["module"], each["language"], root, docs)

        self.find_backlinks(loaded, files)
        sections = []

        for language, group in groups.items():
            folder = self.folder_of(language)
            by_name, kids, packages = holds[language]

            for each in group:
                module = each["module"]
                extra = ""

                if self.config.provenance:
                    extra = self.provenance_for(module, each["path"], config)

                made = render.pages(module, per, folder, each["shown"], extra, self.rows_for(module.path, kids, by_name))

                for page, text in made.items():
                    files.append(File.generated(config, page, content=text))

            for name in packages:
                text = render.package_page(name, self.rows_for(name, kids, by_name))
                files.append(File.generated(config, index.page(folder, name), content=text))

            classes = [(each["name"], [member.path.rpartition(".")[2] for member in each["module"].members if member.kind in CONTAINERS]) for each in group]
            sections.append({index.LANGUAGES[language]: tree.build(classes, per, folder)})

        self.add_to_nav(config, sections)

        return files

    def folder_of(self, language:str) -> str:
        """
        Name the folder a language's pages go in.

        Args:
            language: a key of `index.LANGUAGES`

        Returns:
            The folder, under the docs folder.
        """
        return "{}/{}".format(self.config.folder, language)

    def language_at(self, page:str) -> str|None:
        """
        Tell which language a page documents.

        Args:
            page: the page's path under the docs folder

        Returns:
            A key of `index.LANGUAGES`, or None for any other page.
        """
        ret:str|None = None

        for language in index.LANGUAGES:
            if page.startswith(self.folder_of(language) + "/"):
                ret = language

        return ret

    def matches(self, reference:str, current:str|None) -> list[tuple[str, str]]:
        """
        Find the symbols a reference can mean.

        Args:
            reference: a dotted name, optionally after `language/`
            current: the language of the page or comment it is written in

        Returns:
            (language, dotted name) pairs. A name with no language means the
            current one if it has that name, and otherwise every language that
            does. More than one pair is ambiguous.
        """
        language, slash, name = reference.rpartition("/")
        ret:list[tuple[str, str]] = []

        if slash:
            ret = [each for each in [(language, name)] if each in self.where]
        elif (current, name) in self.where:
            ret = [(current, name)]
        else:
            ret = [(each, name) for each in index.LANGUAGES if (each, name) in self.where]

        return ret

    def rows_for(self, name:str, kids:dict, by_name:dict) -> list[dict]:
        """
        Describe what a package holds, for its page.

        Args:
            name: the package's dotted name
            kids: what each package holds, from `tree.children`
            by_name: the loaded modules by dotted name

        Returns:
            A dict for each child with `name`, `kind` and `summary` (the first
            sentence of its docs, if it is a module with any).
        """
        ret = []

        for child in kids.get(name, []):
            summary = ""
            kind = "module"

            if child in kids:
                kind = "package"

            if (child in by_name) and (by_name[child]["module"].doc is not None):
                summary = render.first_sentence(by_name[child]["module"].doc.summary)

            ret.append({"name": child, "kind": kind, "summary": summary})

        return ret

    def fix_docs(self, module:Symbol, language:str, root:Path, docs:Path) -> None:
        """
        Resolve the links in every doc comment of a module.

        A link to a Markdown file, written as the path to the page's source
        from the project's root, is turned into a link the page can follow.
        Entries of a `See also` section become links: to a page if the target
        is a Markdown file, to a symbol if it is a dotted name.

        Args:
            module: the module symbol
            language: the module's language
            root: the project's root folder
            docs: the docs folder
        """
        def address_from(folder:str, address:str, anchor:str) -> str|None:
            """
            Turn a path from the project's root into a link from a page in a
            folder, or None if there is no such page.
            """
            path = (root / address).resolve()
            ret = None

            if path.is_file() and (docs in path.parents):
                ret = posixpath.relpath(path.relative_to(docs).as_posix(), folder) + anchor
            else:
                LOG.warning("%s: link to %s, which is not a page of this site", module.path, address)

            return ret

        for symbol in provenance.walk(module):
            doc = symbol.doc

            if doc is None:
                continue

            resolve = partial(
                address_from,
                posixpath.dirname(self.where[(language, symbol.path)]),
            )

            doc.summary = links.rewrite_file_links(doc.summary, resolve)
            doc.body = links.rewrite_file_links(doc.body, resolve)

            for section in doc.sections:
                if section.name in SEE_ALSO:
                    section.entries = [self.see_entry(target, text, resolve) for target, text in section.entries]
                else:
                    section.text = links.rewrite_file_links(section.text, resolve)
                    section.entries = [(name, links.rewrite_file_links(text, resolve)) for name, text in section.entries]

    def see_entry(self, target:str, text:str, resolve) -> tuple[str, str]:
        """
        Turn an entry of a `See also` section into a link and a description.

        Args:
            target: a page's source path from the project's root, optionally
                with an anchor, or a symbol's dotted name, which may follow
                `language/`
            text: the description, or an empty string
            resolve: turns a page path into an address

        Returns:
            (Markdown link, description).
        """
        page, _, anchor = target.partition("#")
        shown = target

        # A language prefix chooses the target; it is not part of the name.
        if target.partition("/")[0] in index.LANGUAGES:
            shown = target.partition("/")[2]

        link = "[`{}`][{}]".format(shown, target)

        if page.endswith(".md"):
            address = resolve(page, "#" + anchor if anchor else "")
            link = target

            if address is not None:
                link = "[{}]({})".format(text or target, address)
                text = ""

        return (link, text)

    def find_backlinks(self, loaded:list[dict], files:Files) -> None:
        """
        Work out which pages link to which symbols, and record it on them.

        Links come from the site's own pages (by dotted name or by a link to
        an API page) and from other symbols' doc comments.

        Args:
            loaded: the loaded modules
            files: the project's files
        """
        # A page's own symbol is the one with the shortest path on it.
        subjects = {}

        for (language, name), page in sorted(self.where.items(), key=lambda item: -len(item[0][1])):
            subjects[page] = (language, name)

        found = {}

        for file in files.documentation_pages():
            text = file.content_string
            current = self.language_at(file.src_uri)
            hits = set()

            for reference in links.xrefs_in(text):
                meant = self.matches(reference, current)

                if len(meant) == 1:
                    hits.add(meant[0])

            for address, anchor in links.file_links_in(text):
                target = posixpath.normpath(posixpath.join(posixpath.dirname(file.src_uri), address))

                if target in subjects:
                    language, name = subjects[target]

                    if (language, anchor.lstrip("#")) in self.where:
                        name = anchor.lstrip("#")

                    hits.add((language, name))

            for each in sorted(hits):
                found.setdefault(each, []).append({
                    "title": links.title_of(text, file.src_uri),
                    "page": file.src_uri,
                    "anchor": "",
                })

        for each in loaded:
            language = each["language"]

            for symbol in provenance.walk(each["module"]):
                for reference in sorted(set(self.names_in(symbol))):
                    meant = self.matches(reference, language)

                    if (len(meant) == 1) and (meant[0] != (language, symbol.path)):
                        found.setdefault(meant[0], []).append({
                            "title": "`{}`".format(symbol.path),
                            "page": self.where[(language, symbol.path)],
                            "anchor": "#" + symbol.path,
                        })

        for each in loaded:
            language = each["language"]

            for symbol in provenance.walk(each["module"]):
                start = posixpath.dirname(self.where[(language, symbol.path)])
                symbol.linked_from = [
                    {
                        "title": entry["title"],
                        "href": posixpath.relpath(entry["page"], start) + entry["anchor"],
                    }
                    for entry in found.get((language, symbol.path), [])
                ]

    def names_in(self, symbol:Symbol) -> list[str]:
        """
        Find the symbols a symbol's doc comment links to by dotted name.

        Args:
            symbol: any symbol

        Returns:
            The dotted names.
        """
        ret = []

        if symbol.doc is not None:
            texts = [symbol.doc.summary, symbol.doc.body]

            for section in symbol.doc.sections:
                texts.append(section.text)

                for name, text in section.entries:
                    texts += [name, text]

            for text in texts:
                ret += links.xrefs_in(text)

        return ret

    def provenance_for(self, module:Symbol, path:Path, config:MkDocsConfig) -> str:
        """
        Work out the provenance data for a module's pages.

        Args:
            module: the module symbol
            path: the source file
            config: the project's configuration

        Returns:
            The text to put at the end of each of the module's pages, or an
            empty string if the file has no history.
        """
        pattern = blame.DEFAULT_MODEL_PATTERN
        icons = dict(attribution.DEFAULT_ICONS)
        other = config.plugins.get("provenance")

        if other is not None:
            pattern = other.config.model_pattern
            icons.update(other.config.icons)

        entries = None
        ret = ""

        # What is read from annotations has no lines to ask git about.
        if module.end_line:
            entries = provenance.symbols_by(
                module, path, pattern, attribution.people_of(config.extra),
            )

        if entries is not None:
            ret = provenance.trailer(entries, icons)

        return ret

    def add_to_nav(self, config:MkDocsConfig, entries:list) -> None:
        """
        Add the API pages to the navigation: a section for each language, and
        in it a tree of packages, modules and classes.

        Args:
            config: the project's configuration
            entries: the sections, in the form of MkDocs' `nav`
        """
        if (config.nav is None) or (not entries):
            return

        for item in config.nav:
            if isinstance(item, dict) and isinstance(item.get(self.config.nav_title), list):
                item[self.config.nav_title].extend(entries)

                return

        config.nav.append({self.config.nav_title: entries})

    def on_page_content(self, html:str, page:Page, config:MkDocsConfig, files:Files) -> str:
        """
        Fill in the links to symbols that the Markdown extension left.

        Args:
            html: the page's content
            page: the page
            config: the project's configuration
            files: the project's files

        Returns:
            The content, with each `[text][dotted.name]` a link. A name that
            is in several languages, or is not a symbol, is a warning (which fails a strict build) and is
            left as plain text.
        """
        def fill(match) -> str:
            """
            Make one link.
            """
            reference = match.group(1)
            meant = self.matches(reference, self.language_at(page.file.src_uri))
            name = ""
            target = None

            if len(meant) == 1:
                name = meant[0][1]
                target = files.get_file_from_path(self.where[meant[0]])

            if len(meant) > 1:
                LOG.warning(
                    "%s: '%s' is in more than one language; write %s",
                    page.file.src_uri, reference,
                    " or ".join("{}/{}".format(*each) for each in meant),
                )
                ret = '<span class="xref-broken">{}</span>'.format(match.group(2))
            elif target is None:
                LOG.warning("%s: no API symbol named '%s' to link to", page.file.src_uri, reference)
                ret = '<span class="xref-broken">{}</span>'.format(match.group(2))
            else:
                ret = '<a class="xref" href="{}#{}">{}</a>'.format(get_relative_url(target.url, page.url), name, match.group(2))

            return ret

        return XREF_HTML.sub(fill, html)

    def on_post_build(self, config:MkDocsConfig) -> None:
        """
        Write the symbol list, `objects.inv`, to the site's root.

        Args:
            config: the project's configuration
        """
        if self.where and (self.files is not None):
            entries = []

            names = [name for _, name, _ in self.roles]

            for language, name, role in self.roles:
                target = self.files.get_file_from_path(self.where[(language, name)])
                listed = name
                address = target.url + "#$"

                # A name two languages share is listed once for each.
                if names.count(name) > 1:
                    listed = "{}/{}".format(language, name)
                    address = target.url + "#" + name

                entries.append((listed, role, address))

            data = inventory.write(entries, config.site_name or "", "0.0.0")
            (Path(config.site_dir) / "objects.inv").write_bytes(data)
