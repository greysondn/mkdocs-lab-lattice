"""
The `provenance` MkDocs plugin.
"""
import json
from pathlib import Path

from mkdocs.config import base
from mkdocs.config import config_options
from mkdocs.config.defaults import MkDocsConfig
from mkdocs.plugins import BasePlugin
from mkdocs.plugins import get_plugin_logger
from mkdocs.structure.files import Files
from mkdocs.structure.pages import Page

from mkdocs_provenance import blame
from mkdocs_provenance import blocks

LOG = get_plugin_logger("provenance")
"""
Where messages go.
"""


class ProvenanceConfig(base.Config):
    """
    Options of the plugin.
    """

    model_pattern = config_options.Type(str, default=blame.DEFAULT_MODEL_PATTERN)
    """
    A regular expression for the names that are models, matched against a
    commit's author and its Co-Authored-By trailers.
    """

    icons = config_options.Type(dict, default={})
    """
    The fallback icon for `human`, `model` and `locked`, used when the person
    has no icon of their own. Each is a character or a short text, or an
    address of an image (anything with a `/` or starting with `data:`). A
    person's own icon and color come from `extra.people`, as for admonitions;
    add `git:` there, a list of the commit author names that are that person.
    """


DEFAULT_PEOPLE = ["greysondn", "claude"]
"""
The people the theme defines itself (see the admonitions feature), so a
model named Claude is matched without the project listing it.
"""

DEFAULT_ICONS = {"human": "\u270e", "model": "\u2726", "locked": "\U0001f512"}
"""
Used for any icon the site does not set.
"""


class ProvenancePlugin(BasePlugin[ProvenanceConfig]):
    """
    Records who wrote each block of each page, from `git blame`, so the theme
    can show it. A block is credited to a model when a model is the author or
    a Co-Authored-By trailer names one; the model comes first, then the person
    who committed for it. Text between `<!-- ai-lock -->` and
    `<!-- /ai-lock -->` is marked as one that models must not change.

    Pages that git does not track are left alone.
    """

    def on_config(self, config:MkDocsConfig) -> MkDocsConfig:
        """
        Prepare per-build state.

        Args:
            config: the project's configuration

        Returns:
            The configuration.
        """
        self.data = {}
        self.people = {name: {} for name in DEFAULT_PEOPLE}

        for name, entry in (config.extra.get("people") or {}).items():
            self.people.setdefault(name, {}).update(entry or {})

        return config

    def on_page_markdown(self, markdown:str, page:Page, config:MkDocsConfig, files:Files) -> str:
        """
        Find the blocks, credit them, and mark them for the page's script.

        Args:
            markdown: the page's Markdown, without its front matter
            page: the page
            config: the project's configuration
            files: the project's files

        Returns:
            The Markdown with a marker comment before each block, or the
            Markdown unchanged if the page has no history.
        """
        ret = markdown
        hashes = None
        path = None

        # Generated pages, such as the tag listings, have no file to blame.
        if page.file.abs_src_path is not None:
            path = Path(page.file.abs_src_path)
            hashes = blame.blame_file(path)

        if hashes is not None:
            raw = path.read_text(encoding="utf-8")
            offset = blocks.front_matter_lines(raw)
            lines = markdown.splitlines()
            found, locks, problems = blocks.split(lines)
            details = blame.commits(path.parent, sorted(set(hashes)))

            for problem in problems:
                LOG.warning("%s: %s", page.file.src_uri, problem)

            self.warn_locks(page, lines, locks, hashes, offset, details)
            self.data[page.file.src_uri] = [
                self.describe(each, blocks.is_locked(each, locks), locks, hashes, offset, details)
                for each in found
            ]
            ret = "\n".join(blocks.mark(lines, found)) + "\n"

        return ret

    def describe(self, block:dict, locked:bool, locks:list[dict], hashes:list[str], offset:int, details:dict) -> dict:
        """
        Describe one block for the page's script.

        Args:
            block: a block from `blocks.split`
            locked: whether it is inside a locked region
            locks: the locked regions
            hashes: the commit of each line of the file
            offset: the lines of front matter before the Markdown
            details: commit details by hash

        Returns:
            A dict with `by` (who wrote it, oldest first), `kind` (`model` if
            any author is a model), `person` (an id from `extra.people`, or
            an empty string), `locked` and `reason`.
        """
        counts = {}
        by = []
        reason = ""
        person = ""

        for number in range(block["start"], block["end"] + 1):
            index = number + offset - 1

            if index < len(hashes):
                counts[hashes[index]] = counts.get(hashes[index], 0) + 1

        # The commit that wrote most of the block speaks for it.
        main = ""

        if counts:
            main = max(counts, key=counts.get)

        for each in counts:
            commit = details.get(each)

            if commit is None:
                by.append({"label": "Uncommitted", "kind": "human", "date": "", "summary": "", "hash": ""})
            else:
                who = blame.credit(commit, self.config.model_pattern)

                by.append({"label": who["label"], "kind": who["kind"], "date": commit["date"], "summary": commit["summary"], "hash": each[:7]})

                if each == main:
                    person = blame.find_person(who["names"], self.people)

        by.sort(key=lambda item: item["date"])

        if locked:
            for lock in locks:
                if (lock["open"] < block["start"]) and (block["end"] < lock["close"]):
                    reason = lock["reason"]

        kind = "human"

        if any(item["kind"] == "model" for item in by):
            kind = "model"

        return {"by": by, "kind": kind, "person": person, "locked": locked, "reason": reason}

    def warn_locks(self, page:Page, lines:list[str], locks:list[dict], hashes:list[str], offset:int, details:dict) -> None:
        """
        Warn when a model changed locked text after the lock was written.

        Args:
            page: the page
            lines: the page's lines
            locks: the locked regions
            hashes: the commit of each line of the file
            offset: the lines of front matter before the Markdown
            details: commit details by hash
        """
        for lock in locks:
            opened = hashes[lock["open"] + offset - 1]
            when = details.get(opened, {}).get("iso", "")

            for number in range(lock["open"] + 1, lock["close"]):
                commit = details.get(hashes[number + offset - 1])

                if (commit is not None) and (hashes[number + offset - 1] != opened) and (commit["iso"] > when):
                    who = blame.credit(commit, self.config.model_pattern)

                    if who["kind"] == "model":
                        LOG.warning(
                            "%s: line %d is inside an ai-lock but was changed by %s in %s",
                            page.file.src_uri,
                            number + offset,
                            who["label"],
                            hashes[number + offset - 1][:7],
                        )

    def on_page_content(self, html:str, page:Page, config:MkDocsConfig, files:Files) -> str:
        """
        Put the block data in the page, for the page's script.

        Args:
            html: the rendered content
            page: the page
            config: the project's configuration
            files: the project's files

        Returns:
            The content with a JSON script at the end, if the page has data.
        """
        ret = html

        if page.file.src_uri in self.data:
            icons = dict(DEFAULT_ICONS)
            icons.update(self.config.icons)

            payload = json.dumps({"blocks": self.data[page.file.src_uri], "icons": icons}).replace("<", "\\u003c")
            ret = html + '\n<script type="application/json" class="provenance-data">{}</script>\n'.format(payload)

        return ret
