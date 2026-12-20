"""
Turning a coverage.py JSON report into a page. No MkDocs in here, so it can
be tested on its own.
"""
import json


def ranges(numbers:list[int]) -> str:
    """
    Write line numbers as ranges.

    Args:
        numbers: line numbers, in any order

    Returns:
        For example `3-5, 9`. An empty list gives an empty string.
    """
    parts = []
    start = None
    previous = None

    for number in sorted(numbers):
        if start is None:
            start = number
        elif number != (previous + 1):
            parts.append(_span(start, previous))
            start = number

        previous = number

    if start is not None:
        parts.append(_span(start, previous))

    return ", ".join(parts)


def _span(start:int, end:int) -> str:
    """
    Write one run of line numbers.

    Args:
        start: the first line
        end: the last line

    Returns:
        `start`, or `start-end` for a run.
    """
    ret = str(start)

    if end != start:
        ret = "{}-{}".format(start, end)

    return ret


def meter(percent:float) -> str:
    """
    Write a coverage figure with a small bar.

    Args:
        percent: 0 to 100

    Returns:
        HTML for a table cell's content.
    """
    return '<meter min="0" max="100" low="60" high="85" optimum="100" value="{0:.1f}"></meter> {0:.1f}%'.format(percent)


def page(source:str, title:str, prefix:str) -> str:
    """
    Write the coverage page.

    Args:
        source: the text of coverage.py's JSON report
        title: the page's heading
        prefix: a path to strip from the front of each file name, or an
            empty string

    Returns:
        The Markdown: the total, then a table of files, worst first, with
        the lines each is missing.
    """
    data = json.loads(source)
    totals = data["totals"]
    lines = [
        "# {}".format(title),
        "",
        "Total: {}, {} of {} statements covered.".format(
            meter(totals["percent_covered"]),
            totals["covered_lines"],
            totals["num_statements"],
        ),
        "",
        "| File | Coverage | Statements | Missing lines |",
        "| --- | --- | ---: | --- |",
    ]
    files = sorted(data["files"].items(), key=lambda item: (item[1]["summary"]["percent_covered"], item[0]))

    for name, entry in files:
        shown = name.replace("\\", "/")

        if (prefix != "") and shown.startswith(prefix):
            shown = shown[len(prefix):].lstrip("/")

        summary = entry["summary"]

        lines.append("| `{}` | {} | {} | {} |".format(
            shown,
            meter(summary["percent_covered"]),
            summary["num_statements"],
            ranges(entry["missing_lines"]),
        ))

    return "\n".join(lines) + "\n"
