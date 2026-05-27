"""Fixture-driven synthesist agent.

Reads research brief (phase 1) + bibliography (phase 2); emits a synthesis
identifying themes, contradictions, and gaps.
"""
from __future__ import annotations


def synthesize(brief: dict, sources: list[dict]) -> dict:
    if not sources:
        raise ValueError("synthesist cannot run with empty bibliography")
    core_ids = [s["id"] for s in sources if s["relevance"] == "core"]
    supporting_ids = [s["id"] for s in sources if s["relevance"] == "supporting"]
    if not core_ids:
        raise ValueError("at least one core source is required for synthesis")

    themes = [
        {
            "name": "Outcome variation by context",
            "supporting_sources": core_ids[:2] or core_ids,
        },
        {
            "name": "Methodological tension between survey and longitudinal designs",
            "supporting_sources": supporting_ids or core_ids,
        },
    ]
    contradictions = [
        "S01 and S03 disagree on effect size: survey-based estimates exceed "
        "longitudinal estimates by roughly 25%.",
    ]
    gaps = [
        "No cited source examines outcomes beyond a two-year window.",
        "Only one source uses mixed methods; remainder rely on survey or "
        "qualitative-only designs.",
    ]
    return {
        "topic": brief["topic"],
        "themes": themes,
        "contradictions": contradictions,
        "gaps": gaps,
    }
