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


class TestTitle(unittest.TestCase):
    """
    A marker may not go before the page's title.
    """

    def test_title_is_found(self) -> None:
        """
        A block that starts with a level one heading is the title.
        """
        lines = ["# Title", "", "text"]
        found, _, _ = blocks.split(lines)

        self.assertTrue(blocks.is_title(lines, found[0]))
        self.assertFalse(blocks.is_title(lines, found[1]))

    def test_skipped_block_gets_no_marker(self) -> None:
        """
        A skipped block has no marker, and the others keep their numbers.
        """
        lines = ["# Title", "", "text"]
        found, _, _ = blocks.split(lines)

        self.assertEqual(blocks.mark(lines, found, {0}), ["# Title", "", "<!--prov:1-->", "", "text"])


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

    def commit(self, author:str, email:str, coauthors:list[tuple[str, str]] = ()) -> dict:
        """
        Make a commit's details.

        Args:
            author: the author and committer's name
            email: their email
            coauthors: (name, email) of each Co-Authored-By trailer
        """
        emails = {author: email}
        emails.update(dict(coauthors))

        return {"author": author, "committer": author, "coauthors": [name for name, _ in coauthors], "date": "2026-01-01", "iso": "2026-01-01T00:00:00+00:00", "summary": "s", "emails": emails}

    def test_main_contributor_and_line_counts(self) -> None:
        """
        The person who wrote most lines speaks for the run, and every
        contributor is listed with their line count, most lines first.
        """
        details = {
            "a" * 40: self.commit("Ada", "ada@example.invalid"),
            "b" * 40: self.commit("Ada", "ada@example.invalid", [("Claude Sonnet 5.5", "noreply@example.invalid")]),
        }
        people = {"ada": {"emails": ["ada@example.invalid"]}, "claude": {}}
        got = attribution.who_wrote(["a" * 40, "b" * 40, "b" * 40], details, blame.DEFAULT_MODEL_PATTERN, people)

        self.assertEqual(got["person"], "claude")
        self.assertEqual(got["kind"], "model")
        self.assertEqual([(each["label"], each["lines"]) for each in got["by"]], [("Claude Sonnet 5.5 (via Ada)", 2), ("Ada", 1)])

    def test_one_entry_per_contributor(self) -> None:
        """
        Many commits by one person are one entry with all their lines.
        """
        details = {"a" * 40: self.commit("Ada", "a@x.invalid"), "b" * 40: self.commit("Ada", "a@x.invalid")}
        got = attribution.who_wrote(["a" * 40, "b" * 40, "a" * 40], details, blame.DEFAULT_MODEL_PATTERN, {})

        self.assertEqual(got["by"], [{"label": "Ada", "kind": "human", "lines": 3}])

    def test_display_name_by_email(self) -> None:
        """
        A person's `name` replaces the name on commits made with one of their
        emails, and a name with another email is shown as it is.
        """
        details = {
            "a" * 40: self.commit("ada-l", "Ada@Example.invalid"),
            "b" * 40: self.commit("Someone", "someone@example.invalid"),
        }
        people = {"ada": {"emails": ["ada@example.invalid"], "name": "Ada Lovelace"}}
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
        got = attribution.people_of({"people": {"claude": {"emails": ["c@x.invalid"]}, "new": {}}})

        self.assertEqual(got["claude"], {"emails": ["c@x.invalid"]})
        self.assertIn("greysondn", got)
        self.assertIn("new", got)


class TestParseEmails(unittest.TestCase):
    """
    Reading the email of each name from the log.
    """

    def test_emails(self) -> None:
        """
        Author, committer and trailer names each get their email.
        """
        record = "\x1f".join(["h" * 40, "Ada", "Bob", "2026-01-01T00:00:00+00:00", "subject", "subject\n\nCo-Authored-By: Claude <c@x.invalid>\n", "ada@x.invalid", "bob@x.invalid"]) + "\x1e"
        got = blame.parse_log(record)["h" * 40]

        self.assertEqual(got["emails"], {"Ada": "ada@x.invalid", "Bob": "bob@x.invalid", "Claude": "c@x.invalid"})
        self.assertEqual(got["coauthors"], ["Claude"])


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
