"""Concession rate tracker.

Raises SycophancyWarning when the session's concession rate exceeds the limit.
"""
from __future__ import annotations

import warnings
from dataclasses import dataclass

from devils_advocate import DASession

MAX_CONCESSION_RATE = 0.40


class SycophancyWarning(UserWarning):
    pass


@dataclass
class TrackerReport:
    total_rounds: int
    concession_count: int
    concession_rate: float
    over_limit: bool


def check_session(session: DASession) -> TrackerReport:
    rate = session.concession_rate
    over = rate > MAX_CONCESSION_RATE
    if over:
        warnings.warn(
            f"concession rate {rate:.2%} exceeds {MAX_CONCESSION_RATE:.0%} — "
            f"possible sycophancy pattern",
            SycophancyWarning,
            stacklevel=2,
        )
    return TrackerReport(
        total_rounds=len(session.rounds),
        concession_count=session.concession_count,
        concession_rate=rate,
        over_limit=over,
    )
