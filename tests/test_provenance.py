"""
Tests for splitting pages into blocks and crediting commits.
"""
import unittest

from mkdocs_provenance import attribution
from mkdocs_provenance import blame
from mkdocs_provenance import blocks


def spans(text:str) -> list[tuple[int, int, str]]:
    """
    Split text and summarize the blocks.

    Args:
        text: Markdown

    Returns:
        (start, end, kind) for each block.
    """
    found, _, _ = blocks.split(text.split("\n"))

    return [(each["start"], each["end"], each["kind"]) for each in found]


class TestSplit(unittest.TestCase):
    """
    Finding blocks.
    """

    def test_paragraphs(self) -> None:
        """
        Blank lines separate blocks.
        """
        self.assertEqual(spans("# T\n\nOne\ntwo\n\nThree"), [(1, 1, "text"), (3, 4, "text"), (6, 6, "text")])

    def test_loose_list_is_one_block(self) -> None:
        """
        A list with blank lines between items is not split.
        """
        self.assertEqual(spans("- a\n\n- b\n\n    more\n\n- c"), [(1, 7, "list")])

    def test_fence_with_blank_lines(self) -> None:
        """
        Fenced code is one block, blank lines and all.
        """
        self.assertEqual(spans("```py\na\n\n\nb\n```\n\nafter"), [(1, 6, "fence"), (8, 8, "text")])

    def test_admonition_body_stays_with_it(self) -> None:
        """
        An indented body, even after a blank line, belongs to its admonition.
        """
        self.assertEqual(spans('!!! note "T"\n    one\n\n    two\n\nnext'), [(1, 4, "text"), (6, 6, "text")])

    def test_markers_belong_to_no_block(self) -> None:
        """
        Lock markers are not blocks, and the blocks between are locked.
        """
        lines = ["a", "", "<!-- ai-lock: why -->", "b", "", "c", "<!-- /ai-lock -->", "", "d"]
        found, locks, problems = blocks.split(lines)

        self.assertEqual([(each["start"], each["end"]) for each in found], [(1, 1), (4, 4), (6, 6), (9, 9)])
        self.assertEqual(locks, [{"open": 3, "close": 7, "reason": "why"}])
        self.assertEqual(problems, [])
        self.assertTrue(blocks.is_locked(found[1], locks))
        self.assertTrue(blocks.is_locked(found[2], locks))
        self.assertFalse(blocks.is_locked(found[0], locks))
        self.assertFalse(blocks.is_locked(found[3], locks))

    def test_unclosed_lock_is_a_problem(self) -> None:
        """
        A lock that never closes is reported.
        """
        _, _, problems = blocks.split(["<!-- ai-lock -->", "x"])

        self.assertEqual(len(problems), 1)

    def test_stray_close_is_a_problem(self) -> None:
        """
        A close with no open is reported.
        """
        _, _, problems = blocks.split(["<!-- /ai-lock -->"])

        self.assertEqual(len(problems), 1)


class TestMark(unittest.TestCase):
    """
    Inserting block markers.
    """

    def test_markers_go_before_each_block(self) -> None:
        """
        Each block gets a marker and a blank line before it.
        """
        lines = ["one", "", "two"]
        found, _, _ = blocks.split(lines)

        self.assertEqual(blocks.mark(lines, found), ["<!--prov:0-->", "", "one", "", "<!--prov:1-->", "", "two"])


class TestFrontMatter(unittest.TestCase):
    """
    Counting front matter.
    """

    def test_count(self) -> None:
        """
        The delimiters count as lines.
        """
        self.assertEqual(blocks.front_matter_lines("---\na: 1\n---\nbody\n"), 3)
        self.assertEqual(blocks.front_matter_lines("body\n"), 0)


class TestCredit(unittest.TestCase):
    """
    Crediting commits.
    """

    def test_model_via_human(self) -> None:
        """
        A model in a trailer takes precedence, with the committer as the human.
        """
        commit = {"author": "Ada", "committer": "Ada", "coauthors": ["Claude Sonnet 5.5"]}
        done = blame.credit(commit, blame.DEFAULT_MODEL_PATTERN)

        self.assertEqual(done, {"kind": "model", "label": "Claude Sonnet 5.5 (via Ada)", "names": ["Claude Sonnet 5.5", "Ada"]})

    def test_model_author_human_committer(self) -> None:
        """
        A model as author, committed by a person, reads the same way.
        """
        commit = {"author": "Claude (Sonnet 5)", "committer": "Ada", "coauthors": []}

        self.assertEqual(blame.credit(commit, blame.DEFAULT_MODEL_PATTERN)["label"], "Claude (Sonnet 5) (via Ada)")

    def test_human_only(self) -> None:
        """
        No model means the human gets the credit.
        """
        commit = {"author": "Ada", "committer": "Ada", "coauthors": []}

        self.assertEqual(blame.credit(commit, blame.DEFAULT_MODEL_PATTERN), {"kind": "human", "label": "Ada", "names": ["Ada"]})


class TestFindPerson(unittest.TestCase):
    """
    Matching git names to people.
    """

    def test_git_list(self) -> None:
        """
        A name in a person's `git` list is that person.
        """
        people = {"ada": {"git": ["Ada L."]}, "claude": {}}

        self.assertEqual(blame.find_person(["Ada L."], people), "ada")

    def test_id_as_word(self) -> None:
        """
        A person's id matches a model name that contains it.
        """
        self.assertEqual(blame.find_person(["Claude Sonnet 5.5"], {"claude": {}}), "claude")

    def test_model_wins_over_human(self) -> None:
        """
        Names are tried in order, so the model is found before the human.
        """
        people = {"ada": {"git": ["Ada L."]}, "claude": {}}

        self.assertEqual(blame.find_person(["Claude Sonnet 5.5", "Ada L."], people), "claude")

    def test_nobody(self) -> None:
        """
        An unknown name gives an empty string.
        """
        self.assertEqual(blame.find_person(["Zed"], {"ada": {}}), "")


class TestWhoWrote(unittest.TestCase):
    """
    Crediting a run of lines.
    """

    def test_main_contributor_and_line_counts(self) -> None:
        """
        The person who wrote most lines speaks for the run, and every
        contributor is listed with their line count, most lines first.
        """
        details = {
            "a" * 40: {"author": "Ada", "committer": "Ada", "coauthors": [], "date": "2026-01-01", "iso": "2026-01-01T00:00:00+00:00", "summary": "first"},
            "b" * 40: {"author": "Ada", "committer": "Ada", "coauthors": ["Claude Sonnet 5.5"], "date": "2026-02-01", "iso": "2026-02-01T00:00:00+00:00", "summary": "second"},
        }
        people = {"ada": {"git": ["Ada"]}, "claude": {}}
        got = attribution.who_wrote(["a" * 40, "b" * 40, "b" * 40], details, blame.DEFAULT_MODEL_PATTERN, people)

        self.assertEqual(got["person"], "claude")
        self.assertEqual(got["kind"], "model")
        self.assertEqual([(each["hash"], each["lines"]) for each in got["by"]], [("bbbbbbb", 2), ("aaaaaaa", 1)])

    def test_one_entry_per_contributor(self) -> None:
        """
        Many commits by one person are one entry: their latest commit that
        still owns a line, and all their lines.
        """
        def commit(date:str, summary:str) -> dict:
            """
            Make a commit by Ada.
            """
            return {"author": "Ada", "committer": "Ada", "coauthors": [], "date": date, "iso": date + "T00:00:00+00:00", "summary": summary}

        details = {"a" * 40: commit("2026-01-01", "old"), "b" * 40: commit("2026-03-01", "new")}
        got = attribution.who_wrote(["a" * 40, "b" * 40, "a" * 40], details, blame.DEFAULT_MODEL_PATTERN, {})

        self.assertEqual(len(got["by"]), 1)
        self.assertEqual((got["by"][0]["lines"], got["by"][0]["hash"], got["by"][0]["summary"]), (3, "bbbbbbb", "new"))

    def test_display_name(self) -> None:
        """
        A person's `name` replaces their listed git names, and a git name
        nobody lists is shown as it is.
        """
        details = {
            "a" * 40: {"author": "ada-l", "committer": "ada-l", "coauthors": [], "date": "2026-01-01", "iso": "2026-01-01T00:00:00+00:00", "summary": "s"},
            "b" * 40: {"author": "Someone", "committer": "Someone", "coauthors": [], "date": "2026-01-02", "iso": "2026-01-02T00:00:00+00:00", "summary": "s"},
        }
        people = {"ada": {"git": ["ada-l"], "name": "Ada Lovelace"}}
        got = attribution.who_wrote(["a" * 40, "b" * 40], details, blame.DEFAULT_MODEL_PATTERN, people)

        self.assertEqual(sorted(item["label"] for item in got["by"]), ["Ada Lovelace", "Someone"])
        self.assertEqual(got["person"], "ada")

    def test_uncommitted(self) -> None:
        """
        Lines git does not know are credited to nobody.
        """
        got = attribution.who_wrote(["0" * 40], {}, blame.DEFAULT_MODEL_PATTERN, {})

        self.assertEqual(got["by"][0]["label"], "Uncommitted")
        self.assertEqual(got["person"], "")

    def test_people_merge(self) -> None:
        """
        A project's people merge into the theme's defaults.
        """
        got = attribution.people_of({"people": {"claude": {"git": ["C"]}, "new": {}}})

        self.assertEqual(got["claude"], {"git": ["C"]})
        self.assertIn("greysondn", got)
        self.assertIn("new", got)


class TestParse(unittest.TestCase):
    """
    Reading git's output.
    """

    def test_blame(self) -> None:
        """
        One hash per line comes out of the porcelain format.
        """
        a = "a" * 40
        b = "b" * 40
        output = "{} 1 1 1\nauthor X\n\tline\n{} 2 2\nauthor Y\n\tline2\n".format(a, b)

        self.assertEqual(blame.parse_blame(output), [a, b])

    def test_log_trailers(self) -> None:
        """
        Co-authors come from trailers, case-insensitively.
        """
        record = "\x1f".join(["h" * 40, "Ada", "Ada", "2026-12-20T09:00:00+00:00", "Subject", "Subject\n\nBody\n\nco-authored-by: Claude <x@y>\n"]) + "\x1e"
        parsed = blame.parse_log(record)

        self.assertEqual(parsed["h" * 40]["coauthors"], ["Claude"])
        self.assertEqual(parsed["h" * 40]["date"], "2026-12-20")


if __name__ == "__main__":
    unittest.main()
