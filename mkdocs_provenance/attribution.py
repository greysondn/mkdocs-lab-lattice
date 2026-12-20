"""
Deciding who wrote a run of lines, from blame. Used for blocks of a page and
for symbols in source code, so both are credited the same way.
"""
from mkdocs_provenance import blame

DEFAULT_PEOPLE = ["greysondn", "claude"]
"""
The people the theme defines itself (see the admonitions feature), so a
model named Claude is matched without the project listing it.
"""

DEFAULT_ICONS = {"human": "\u270e", "model": "\u2726", "locked": "\U0001f512"}
"""
Used for any icon the site does not set.
"""


def people_of(extra:dict) -> dict:
    """
    Collect the people a project knows: the theme's own, with the project's
    `extra.people` merged in field by field.

    Args:
        extra: the project's `extra` setting

    Returns:
        A dict from person id to a dict of their settings.
    """
    ret = {name: {} for name in DEFAULT_PEOPLE}

    for name, entry in (extra.get("people") or {}).items():
        ret.setdefault(name, {}).update(entry or {})

    return ret


def aliases_of(people:dict) -> dict[str, str]:
    """
    Collect the display names people have chosen.

    A person with a `name` shows under it wherever one of their `git` names
    would have been shown. A person with no `name` is shown by their git name.

    Args:
        people: the project's people, from `people_of`

    Returns:
        A dict from lowercase git name to display name.
    """
    ret = {}

    for entry in people.values():
        if entry.get("name"):
            for each in entry.get("git", []):
                ret[each.lower()] = entry["name"]

    return ret


def who_wrote(hashes:list[str], details:dict, pattern:str, people:dict) -> dict:
    """
    Describe who wrote a run of lines.

    Args:
        hashes: the commit of each line in the run
        details: commit details by hash, from `blame.commits`
        pattern: a regular expression for the names that are models
        people: the project's people, from `people_of`

    Returns:
        A dict with `by` (each contributor to the lines: their
        label, kind, and the date, summary and short hash of their latest
        commit that still owns a line, with the number of lines they own,
        most lines first), `kind` (`model` if any author is a model) and
        `person` (the id of whoever wrote most of the lines, or an empty
        string if nobody matches).
    """
    counts = {}
    by = {}
    person = ""
    aliases = aliases_of(people)

    for each in hashes:
        counts[each] = counts.get(each, 0) + 1

    main = ""

    if counts:
        main = max(counts, key=counts.get)

    for each, number in counts.items():
        commit = details.get(each)

        if commit is None:
            entry = {"label": "Uncommitted", "kind": "human", "date": "", "iso": "", "summary": "", "hash": "", "lines": 0}
        else:
            who = blame.credit(commit, pattern, aliases)
            entry = {"label": who["label"], "kind": who["kind"], "date": commit["date"], "iso": commit["iso"], "summary": commit["summary"], "hash": each[:7], "lines": 0}

            if each == main:
                person = blame.find_person(who["names"], people)

        # One entry for each contributor: their latest commit that still
        # owns a line of the run, and all the lines they own.
        kept = by.setdefault(entry["label"], entry)
        kept["lines"] += number

        if entry["iso"] > kept["iso"]:
            kept.update({key: entry[key] for key in ("date", "iso", "summary", "hash")})

    by = sorted(by.values(), key=lambda item: (-item["lines"], item["label"]))

    for item in by:
        del item["iso"]

    kind = "human"

    if any(item["kind"] == "model" for item in by):
        kind = "model"

    return {"by": by, "kind": kind, "person": person}
