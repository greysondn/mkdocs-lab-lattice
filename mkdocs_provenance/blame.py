"""
Reading git blame, and deciding who a commit is credited to.
"""
from pathlib import Path
import re
import subprocess

UNCOMMITTED = "0" * 40
"""
The hash git blame gives to lines that are not committed yet.
"""

DEFAULT_MODEL_PATTERN = r"(?i)\b(claude|gpt|chatgpt|openai|gemini|copilot|codex|llama|mistral)\b"
"""
Names that count as a model. A project can replace it.
"""

HEADER = re.compile(r"^([0-9a-f]{40}) \d+ \d+")
"""
The first line of a blame record.
"""


def parse_blame(output:str) -> list[str]:
    """
    Read `git blame --line-porcelain` output.

    Args:
        output: the command's output

    Returns:
        One commit hash per line of the file, in order.
    """
    ret = []

    for line in output.splitlines():
        match = HEADER.match(line)

        if match:
            ret.append(match.group(1))

    return ret


def parse_log(output:str) -> dict[str, dict]:
    """
    Read the commit details the log command writes.

    Args:
        output: records of `hash, author, committer, date, subject, message`
            separated by 0x1f, each ending with 0x1e

    Returns:
        A dict from hash to `author`, `committer`, `date`, `summary` and
        `coauthors` (names from Co-Authored-By trailers).
    """
    ret = {}

    for record in output.split("\x1e"):
        fields = record.strip("\n").split("\x1f")

        if len(fields) >= 6:
            ret[fields[0].strip()] = {
                "author": fields[1],
                "committer": fields[2],
                "date": fields[3][:10],
                "iso": fields[3],
                "summary": fields[4],
                "coauthors": re.findall(r"(?im)^co-authored-by:\s*(.+?)\s*<", fields[5]),
            }

    return ret


def credit(commit:dict, pattern:str) -> dict:
    """
    Decide who a commit is credited to. A model takes precedence over the
    person who committed for it.

    Args:
        commit: one value from `parse_log`
        pattern: a regular expression for names that are models

    Returns:
        A dict with `kind` (`model` or `human`) and `label`, which reads
        `Model (via Human)` when both are known.
    """
    is_model = re.compile(pattern).search
    names = [commit["author"]] + commit["coauthors"]
    models = [name for name in names if is_model(name)]
    humans = [name for name in names if not is_model(name)]

    if is_model(commit["author"]) and (not is_model(commit["committer"])):
        humans.append(commit["committer"])

    humans = list(dict.fromkeys(humans))
    models = list(dict.fromkeys(models))
    kind = "human"
    label = ", ".join(humans)

    if models:
        kind = "model"
        label = ", ".join(models)

        if humans:
            label = "{} (via {})".format(label, ", ".join(humans))

    return {"kind": kind, "label": label}


def run(folder:Path, *arguments:str) -> str|None:
    """
    Run git in a folder.

    Args:
        folder: where to run it
        arguments: its arguments

    Returns:
        The output, or None if git failed or is not installed.
    """
    ret = None

    try:
        done = subprocess.run(
            ["git", "-C", str(folder), *arguments],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

        if done.returncode == 0:
            ret = done.stdout
    except OSError:
        pass

    return ret


def blame_file(path:Path) -> list[str]|None:
    """
    Get the commit for every line of a file.

    Args:
        path: the file

    Returns:
        One hash per line, or None if the file is not tracked or git is not
        available.
    """
    ret = None
    output = run(path.parent, "blame", "--line-porcelain", "--", path.name)

    if output is not None:
        ret = parse_blame(output)

    return ret


def commits(folder:Path, hashes:list[str]) -> dict[str, dict]:
    """
    Get the details of some commits.

    Args:
        folder: a folder inside the repository
        hashes: commit hashes; uncommitted ones are skipped

    Returns:
        The result of `parse_log`, or an empty dict if there is nothing to ask.
    """
    ret = {}
    real = [each for each in hashes if each != UNCOMMITTED]

    if real:
        output = run(folder, "log", "--no-walk=unsorted", "--format=%H%x1f%an%x1f%cn%x1f%aI%x1f%s%x1f%B%x1e", *real)

        if output is not None:
            ret = parse_log(output)

    return ret
