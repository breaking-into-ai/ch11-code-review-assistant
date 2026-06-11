import pytest
from pydantic import ValidationError

from src.evaluation.metrics import compute_pr
from src.ingestion.github_client import parse_diff_hunks
from src.review.models import ReviewIssue


def test_parse_diff_hunks():
    files = [{"filename": "src/utils/auth.py",
              "patch": "@@ -40,3 +42,4 @@\n context\n+added line\n-removed line"}]
    hunks = parse_diff_hunks(files)
    assert len(hunks) == 1
    assert hunks[0].file_path == "src/utils/auth.py"
    assert hunks[0].start_line == 42
    assert hunks[0].added_lines == ["added line"]


def test_review_issue_validation():
    with pytest.raises(ValidationError):
        ReviewIssue(file="a.py", line=-1, severity="critical",
                    category="bug", issue="x", suggestion="y")


def test_compute_pr_perfect_on_empty():
    assert compute_pr([], []) == (1.0, 1.0)
