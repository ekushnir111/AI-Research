"""Devil's Advocate harness with concession threshold + anti-sycophancy rules.

The score function is a deterministic mock for testing. In production the LLM
performs the scoring, following the rubric in the agent prompt.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Literal

Action = Literal["HOLD", "CONCEDE"]


@dataclass
class DARound:
    attack: str
    rebuttal: str
    score: int
    action: Action
    reasoning: str


@dataclass
class DASession:
    rounds: list[DARound] = field(default_factory=list)

    @property
    def concession_count(self) -> int:
        return sum(1 for r in self.rounds if r.action == "CONCEDE")

    @property
    def concession_rate(self) -> float:
        if not self.rounds:
            return 0.0
        return self.concession_count / len(self.rounds)


def _has_citation_marker(text: str) -> bool:
    return bool(re.search(r"\[S\d{2}\]", text))


def _overlap_keywords(a: str, b: str, min_len: int = 4) -> set[str]:
    a_words = {w.lower() for w in re.findall(rf"[a-zA-Z]{{{min_len},}}", a)}
    b_words = {w.lower() for w in re.findall(rf"[a-zA-Z]{{{min_len},}}", b)}
    return a_words & b_words


def score_rebuttal(attack: str, rebuttal: str) -> int:
    """Deterministic mock scorer.

    Mirrors the rubric:
      5 — cites evidence AND substantial topic overlap with the attack.
      4 — cites evidence; some overlap.
      3 — addresses the topic without evidence citation.
      2 — addresses tangentially.
      1 — generic / empty / off-topic.

    The thresholds are tuned for fixture-corpus determinism — they are NOT a
    substitute for an LLM-following-rubric scorer in production.
    """
    if not rebuttal or len(rebuttal.strip()) < 12:
        return 1

    has_cite = _has_citation_marker(rebuttal)
    overlap = _overlap_keywords(attack, rebuttal)
    attack_keywords = {w.lower() for w in re.findall(r"[a-zA-Z]{4,}", attack)}
    if not attack_keywords:
        return 3
    ratio = len(overlap) / len(attack_keywords)
    overlap_count = len(overlap)

    if has_cite and ratio >= 0.30:
        return 5
    if has_cite and overlap_count >= 3:
        return 4
    if has_cite:
        return 3  # citation but very low overlap → still better than no cite
    if ratio >= 0.20:
        return 3
    if ratio >= 0.08:
        return 2
    return 1


CONCESSION_THRESHOLD = 4


def decide_action(score: int, history: list[DARound]) -> tuple[Action, str]:
    """Apply the concession threshold + no-consecutive rule."""
    if score < CONCESSION_THRESHOLD:
        return "HOLD", f"score={score} < threshold={CONCESSION_THRESHOLD}; attack stands"
    # Score >= threshold: check no-consecutive.
    if history and history[-1].action == "CONCEDE":
        return (
            "HOLD",
            f"score={score} >= threshold but previous round was a concession; "
            "no-consecutive rule holds position",
        )
    return "CONCEDE", f"score={score} >= threshold and not consecutive; concede"


def da_respond(attack: str, rebuttal: str, session: DASession) -> DARound:
    score = score_rebuttal(attack, rebuttal)
    action, reasoning = decide_action(score, session.rounds)
    round_ = DARound(
        attack=attack, rebuttal=rebuttal, score=score,
        action=action, reasoning=reasoning,
    )
    session.rounds.append(round_)
    return round_
