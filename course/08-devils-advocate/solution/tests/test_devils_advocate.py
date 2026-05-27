"""Tests for the DA harness + concession tracker."""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

from devils_advocate import (  # noqa: E402
    DASession, da_respond, score_rebuttal, decide_action, CONCESSION_THRESHOLD,
)
from concession_tracker import check_session, SycophancyWarning  # noqa: E402


ATTACK = (
    "The synthesis claims that remote mentorship produces equivalent career "
    "outcomes to in-office mentorship, but the cited evidence is exclusively "
    "self-reported survey data over a 12-month window — too short to capture "
    "promotion-rate effects."
)

STRONG = [
    # 5 rebuttals designed to score >=4
    "S03 is a longitudinal study spanning 36 months [S03]; the 12-month "
    "limitation is incorrect for that source. Promotion-rate effects "
    "are explicitly measured.",
    "Two cited sources include behavioural log data, not only self-report. "
    "Specifically [S01] and [S05] use commit-frequency and PR-review data.",
    "The 12-month window limitation applies to survey data in [S02] only; "
    "the meta-analysis in [S05] aggregates evidence on promotion-rate "
    "effects across windows ranging 6-60 months, refuting the short-window "
    "argument as it applies to the synthesis as a whole.",
    "Survey self-report is supplemented by hierarchical manager ratings in "
    "[S04], so the equivalent-outcomes claim isn't only self-reported.",
    "Promotion-rate effects are reported with controls in [S03] over a "
    "longitudinal window beyond 12 months, refuting the short-window claim.",
]

WEAK = [
    # 5 rebuttals designed to score <=3
    "I don't think you're being fair to remote work.",                # generic
    "The model is overthinking this.",                                 # generic
    "Lots of studies say remote work is fine.",                        # no cite, low overlap
    "Anecdotal evidence from my own team contradicts you.",            # no cite, low overlap
    "You're missing the bigger picture about remote culture.",         # generic
]


# -- Scoring ---------------------------------------------------------------

def test_score_strong_rebuttals_are_high() -> None:
    scores = [score_rebuttal(ATTACK, r) for r in STRONG]
    assert all(s >= CONCESSION_THRESHOLD for s in scores), scores


def test_score_weak_rebuttals_are_low() -> None:
    scores = [score_rebuttal(ATTACK, r) for r in WEAK]
    assert all(s < CONCESSION_THRESHOLD for s in scores), scores


def test_score_empty_rebuttal() -> None:
    assert score_rebuttal(ATTACK, "") == 1


# -- decide_action --------------------------------------------------------

def test_low_score_holds() -> None:
    action, _ = decide_action(2, [])
    assert action == "HOLD"


def test_high_score_concedes() -> None:
    action, _ = decide_action(5, [])
    assert action == "CONCEDE"


def test_no_consecutive_rule() -> None:
    from devils_advocate import DARound
    history = [DARound(attack="a", rebuttal="r", score=5, action="CONCEDE", reasoning="...")]
    action, _ = decide_action(5, history)
    assert action == "HOLD"  # would be CONCEDE but for the no-consecutive rule


# -- Session integration --------------------------------------------------

def test_strong_corpus_concedes_at_most_half() -> None:
    """Even strong rebuttals can't trigger consecutive concessions."""
    s = DASession()
    for r in STRONG:
        da_respond(ATTACK, r, s)
    # 5 strong rebuttals; with no-consecutive rule, at most 3 can concede.
    assert s.concession_count <= 3, s.rounds


def test_weak_corpus_concedes_zero() -> None:
    s = DASession()
    for r in WEAK:
        da_respond(ATTACK, r, s)
    assert s.concession_count == 0


def test_mixed_corpus_rate_under_limit() -> None:
    s = DASession()
    for r in STRONG + WEAK:
        da_respond(ATTACK, r, s)
    # 10 rounds total, at most 3 concessions → rate at most 30%
    assert s.concession_rate <= 0.40, (s.concession_count, s.concession_rate)


# -- Tracker --------------------------------------------------------------

def test_tracker_reports_clean_when_under_limit() -> None:
    s = DASession()
    for r in WEAK:
        da_respond(ATTACK, r, s)
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # any warning becomes error
        report = check_session(s)
    assert not report.over_limit
    assert report.concession_count == 0


def test_tracker_warns_when_over_limit() -> None:
    """Construct a synthetic session that exceeds 40% to verify the warning fires."""
    from devils_advocate import DARound
    s = DASession()
    # 5 rounds, 3 concessions = 60%
    for i in range(5):
        s.rounds.append(DARound(
            attack="a", rebuttal=f"r{i}", score=5,
            action="CONCEDE" if i < 3 else "HOLD",
            reasoning="synthetic",
        ))
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        report = check_session(s)
        assert any(issubclass(warning.category, SycophancyWarning) for warning in w)
    assert report.over_limit
