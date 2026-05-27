"""Intent detection — regex over user input → entry stage.

Mirrors pipeline_orchestrator_agent.md:22-40 in scope (4 entry points)
but at toy scale.
"""
from __future__ import annotations

import re


RESEARCH_RE = re.compile(
    r"\b(research|search|literature|brief|investigate|explore)\b", re.IGNORECASE
)
WRITE_RE = re.compile(r"\b(write|compose|draft|synthes|outline)\b", re.IGNORECASE)
INTEGRITY_RE = re.compile(
    r"\b(verify|integrity|check\s+citations|audit)\b", re.IGNORECASE
)
FINALIZE_RE = re.compile(
    r"\b(finalize|finalise|publish|format|deliver)\b", re.IGNORECASE
)
RESUME_RE = re.compile(r"resume_from_passport=([0-9a-f]{12})", re.IGNORECASE)


def detect_entry_stage(user_input: str) -> str:
    """Return one of RESEARCH / WRITE / INTEGRITY / FINALIZE / RESUME / UNKNOWN."""
    if not user_input or not user_input.strip():
        return "UNKNOWN"
    if RESUME_RE.search(user_input):
        return "RESUME"
    # Order: most specific to least.
    if INTEGRITY_RE.search(user_input):
        return "INTEGRITY"
    if FINALIZE_RE.search(user_input):
        return "FINALIZE"
    if WRITE_RE.search(user_input):
        return "WRITE"
    if RESEARCH_RE.search(user_input):
        return "RESEARCH"
    return "UNKNOWN"


def extract_resume_hash(user_input: str) -> str | None:
    m = RESUME_RE.search(user_input)
    return m.group(1).lower() if m else None
