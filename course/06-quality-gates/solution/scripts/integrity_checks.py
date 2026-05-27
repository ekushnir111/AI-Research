"""Three integrity checks — M2, M4, M7. Module 06 subset of the 7-mode list.

Each check function takes the pipeline artifacts as dicts and returns a
mode_result dict with `mode`, `verdict`, and `findings`.
"""
from __future__ import annotations


def check_m2(sources: list[dict]) -> dict:
    """M2 — Hallucinated citation.

    Flags any source whose citation contains a placeholder marker or
    obviously malformed text.
    """
    findings = []
    for s in sources:
        cite = s.get("citation", "")
        if "<<unverified>>" in cite or "[FAKE]" in cite or "TODO" in cite.upper():
            findings.append({"source_id": s.get("id"), "reason": "placeholder marker in citation"})
        elif not cite or not cite[:1].isupper():
            findings.append({"source_id": s.get("id"), "reason": "citation does not begin with capital letter"})
    verdict = "SUSPECTED" if findings else "CLEAR"
    return {"mode": "M2", "verdict": verdict, "findings": findings}


def check_m4(sources: list[dict]) -> dict:
    """M4 — Shortcut reliance.

    Flag when no tier-1 source is present (synthesis would lean entirely on
    weaker venues).
    """
    findings = []
    has_tier1_core = any(
        s.get("tier") == 1 and s.get("relevance") == "core" for s in sources
    )
    if not has_tier1_core:
        findings.append({"reason": "no tier-1 core source in bibliography"})
    verdict = "SUSPECTED" if findings else "CLEAR"
    return {"mode": "M4", "verdict": verdict, "findings": findings}


def check_m7(synthesis: dict, sources: list[dict]) -> dict:
    """M7 — Frame-lock.

    Flag when every theme is supported by the same single source — the
    synthesis is locked to one viewpoint.
    """
    findings = []
    themes = synthesis.get("themes", [])
    if themes:
        all_sources = set()
        for theme in themes:
            all_sources.update(theme.get("supporting_sources", []))
        if len(all_sources) <= 1:
            findings.append({"reason": f"all themes supported by {len(all_sources)} source(s) — frame-locked"})
    verdict = "SUSPECTED" if findings else "CLEAR"
    return {"mode": "M7", "verdict": verdict, "findings": findings}


def run_all(brief: dict, sources: list[dict], synthesis: dict) -> list[dict]:
    return [
        check_m2(sources),
        check_m4(sources),
        check_m7(synthesis, sources),
    ]
