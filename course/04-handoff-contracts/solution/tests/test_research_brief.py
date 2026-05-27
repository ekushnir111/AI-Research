"""Tests for the research-brief schema + lint."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

from check_research_brief import check  # noqa: E402

FIX = HERE / "fixtures"


def test_valid_brief_passes() -> None:
    assert check(FIX / "brief_valid.md") == 0


def test_inv1_avg_mismatch_fails() -> None:
    assert check(FIX / "brief_bad_avg.md") == 1


def test_inv2_wrong_keyword_count_fails() -> None:
    assert check(FIX / "brief_only_four_keywords.md") == 1


def test_inv3_duplicate_question_fails() -> None:
    assert check(FIX / "brief_duplicate_questions.md") == 1


def test_missing_file() -> None:
    assert check(FIX / "no-such-file.md") == 1
