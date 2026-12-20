"""
Splitting a page's Markdown into top-level blocks, and finding the regions a
model must not change. No MkDocs and no git in here.
"""
import re

LOCK = re.compile(r"^\s*<!--\s*(/?)ai-lock\b\s*:?\s*(.*?)\s*-->\s*$")
"""
A lock marker line: `<!-- ai-lock -->`, `<!-- ai-lock: why -->` or
`<!-- /ai-lock -->`, alone on its line.
"""

FENCE = re.compile(r"^(`{3,}|~{3,})")
"""
The start of a fenced block at the left edge.
"""

LIST_ITEM = re.compile(r"^(?:[-*+]|\d+[.)])\s")
"""
The start of a list item at the left edge.
"""


def front_matter_lines(text:str) -> int:
    """
    Count the lines a page's front matter takes, delimiters included.

    Args:
        text: the file's text

    Returns:
        The number of lines, or 0 if the file has none.
    """
    ret = 0
    match = re.match(r"\A---\r?\n.*?\r?\n---\r?\n", text, re.DOTALL)

    if match:
        ret = match.group(0).count("\n")

    return ret


def split(lines:list[str]) -> tuple[list[dict], list[dict], list[str]]:
    """
    Find the blocks and the locked regions of a page.

    A block starts at a line at the left edge after a blank line, except
    that an indented line, or the next item of a list, or the next line of
    a quote, continues the block before it. Fenced code is one block however
    many blank lines it holds. Lock markers belong to no block.

    Args:
        lines: the page's lines, without line endings, front matter removed

    Returns:
        A tuple of blocks (dicts with 1-based `start` and `end` lines and a
        `kind` of text, list, quote or fence), locked regions (dicts with
        `open`, `close` and `reason`) and a list of problems found, such as
        a lock that is never closed.
    """
    blocks = []
    locks = []
    problems = []
    current = None
    after_blank = False
    fence = None
    open_lock = None

    for number, line in enumerate(lines, start=1):
        marker = LOCK.match(line)

        if fence is not None:
            current["end"] = number

            if line.startswith(fence) and (line.strip(fence[0]) == ""):
                fence = None
        elif marker:
            current = None
            after_blank = False

            if marker.group(1) == "":
                if open_lock is not None:
                    problems.append("line {}: ai-lock opened inside the lock from line {}".format(number, open_lock["open"]))
                else:
                    open_lock = {"open": number, "close": None, "reason": marker.group(2)}
            elif open_lock is None:
                problems.append("line {}: /ai-lock with no ai-lock before it".format(number))
            else:
                open_lock["close"] = number
                locks.append(open_lock)
                open_lock = None
        elif line.strip() == "":
            after_blank = True
        else:
            indented = line[0] in " \t"
            continues = (
                (current is not None)
                and ((not after_blank) or indented
                     or ((current["kind"] == "list") and bool(LIST_ITEM.match(line)))
                     or ((current["kind"] == "quote") and line.startswith(">")))
            )

            if continues:
                current["end"] = number
            else:
                kind = "text"

                if FENCE.match(line):
                    kind = "fence"
                elif LIST_ITEM.match(line):
                    kind = "list"
                elif line.startswith(">"):
                    kind = "quote"

                current = {"start": number, "end": number, "kind": kind}
                blocks.append(current)

            after_blank = False

            # A fence at the left edge holds everything until its closing line.
            if (not indented) and FENCE.match(line):
                fence = FENCE.match(line).group(1)

    if open_lock is not None:
        problems.append("line {}: ai-lock is never closed".format(open_lock["open"]))

    return (blocks, locks, problems)


def is_locked(block:dict, locks:list[dict]) -> bool:
    """
    Tell whether a block lies inside a locked region.

    Args:
        block: a block from `split`
        locks: the regions from `split`

    Returns:
        True if the block is between a lock's markers.
    """
    return any((lock["open"] < block["start"]) and (block["end"] < lock["close"]) for lock in locks)


def is_title(lines:list[str], block:dict) -> bool:
    """
    Tell whether a block is a page's title: a level one heading.

    MkDocs takes a page's title from its first element, and only if that is
    a level one heading, so a marker may not go before it.

    Args:
        lines: the page's lines
        block: a block from `split`

    Returns:
        True if the block starts with `# `.
    """
    return lines[block["start"] - 1].startswith("# ")


def mark(lines:list[str], blocks:list[dict], skip:set[int]|None = None) -> list[str]:
    """
    Put a marker comment before each block, for the page's script to find.

    Args:
        lines: the page's lines
        blocks: the blocks from `split`
        skip: positions in `blocks` that get no marker

    Returns:
        New lines. Each block is preceded by `<!--prov:N-->` and a blank line,
        where N is the block's position in `blocks`.
    """
    ret = list(lines)
    leave = skip or set()

    for index in range(len(blocks) - 1, -1, -1):
        at = blocks[index]["start"] - 1

        if index not in leave:
            ret[at:at] = ["<!--prov:{}-->".format(index), ""]

    return ret
