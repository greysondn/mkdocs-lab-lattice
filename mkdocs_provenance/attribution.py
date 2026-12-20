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


def who_wrote(hashes:list[str], details:dict, pattern:str, people:dict) -> dict:
    """
    Describe who wrote a run of lines.

    Args:
        hashes: the commit of each line in the run
        details: commit details by hash, from `blame.commits`
        pattern: a regular expression for the names that are models
        people: the project's people, from `people_of`

    Returns:
        A dict with `by` (each contributor to the lines: their label and
        kind, and the number of lines they own, most lines first), `kind`
        (`model` if any author is a model) and `person` (the id of whoever
        wrote most of the lines, or an empty string if nobody matches).
    """
    counts = {}
    by = {}
    person = ""

    for each in hashes:
        counts[each] = counts.get(each, 0) + 1

    main = ""

    if counts:
        main = max(counts, key=counts.get)

    for each, number in counts.items():
        commit = details.get(each)
        label = "Uncommitted"
        kind = "human"

        if commit is not None:
            who = blame.credit(commit, pattern, people)
            label = who["label"]
            kind = who["kind"]

            if each == main:
                person = blame.find_person(who["names"], people, commit.get("emails", {}))

        # One entry for each contributor, with all the lines they own.
        kept = by.setdefault(label, {"label": label, "kind": kind, "lines": 0})
        kept["lines"] += number

    by = sorted(by.values(), key=lambda item: (-item["lines"], item["label"]))
    kind = "human"

    if any(item["kind"] == "model" for item in by):
        kind = "model"

    return {"by": by, "kind": kind, "person": person}
