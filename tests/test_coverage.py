"""
Tests for the coverage page.
"""
import json
import unittest

from mkdocs_coverage import report


def sample() -> str:
    """
    A small coverage.py JSON report.

    Returns:
        Its text.
    """
    return json.dumps({
        "totals": {"percent_covered": 75.0, "covered_lines": 3, "num_statements": 4},
        "files": {
            "src\\a.py": {"summary": {"percent_covered": 100.0, "num_statements": 2}, "missing_lines": []},
            "src\\b.py": {"summary": {"percent_covered": 50.0, "num_statements": 2}, "missing_lines": [7, 8, 9, 12]},
        },
    })


class TestRanges(unittest.TestCase):
    """
    Writing line numbers as ranges.
    """

    def test_runs_and_singles(self) -> None:
        """
        Runs are collapsed and singles stay.
        """
        self.assertEqual(report.ranges([12, 7, 8, 9]), "7-9, 12")

    def test_empty(self) -> None:
        """
        No lines give an empty string.
        """
        self.assertEqual(report.ranges([]), "")


class TestPage(unittest.TestCase):
    """
    The page.
    """

    def test_worst_first_and_stripped(self) -> None:
        """
        The least covered file comes first, with the prefix cut.
        """
        text = report.page(sample(), "Coverage", "src")
        first = text.index("`b.py`")
        second = text.index("`a.py`")

        self.assertLess(first, second)
        self.assertIn("7-9, 12", text)
        self.assertIn("3 of 4 statements", text)


if __name__ == "__main__":
    unittest.main()
