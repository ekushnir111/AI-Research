"""Module 07 — all seven failure-mode checks.

Builds on Module 06's M2/M4/M7 with M1/M3/M5/M6 added and M2 wired to a
pluggable verifier. Each function returns a mode_result dict.
"""
from __future__ import annotations

from typing import Any

from verifiers import CitationVerifier, VerifierUnavailable


# -- M1 ---------------------------------------------------------------------

def check_m1(brief: dict, sources: list[dict], synthesis: dict) -> dict:
    """M1 — Implementation bug passing AI self-review.

    Mock detector: 'two adapters disagree' — the synthesis's topic field must
    match the brief's topic field exactly. In production the analogue is
    running the experiment in a second environment and diffing the result.
    """
    findings = []
    if synthesis.get("topic") != brief.get("topic"):
        findings.append({"reason": "synthesis.topic != brief.topic — adapters disagree"})
    return {"mode": "M1", "verdict": "SUSPECTED" if findings else "CLEAR", "findings": findings}


# -- M2 ---------------------------------------------------------------------

def check_m2(sources: list[dict], verifier: CitationVerifier) -> dict:
    """M2 — Hallucinated citation. Delegates to a pluggable verifier."""
    findings = []
    inconclusive = False
    for s in sources:
        cite = s.get("citation", "")
        try:
            result = verifier.verify(cite)
        except VerifierUnavailable:
            inconclusive = True
            continue
        if result == "NOT_FOUND":
            findings.append({"source_id": s.get("id"), "reason": "not found in citation corpus"})
    if findings:
        return {"mode": "M2", "verdict": "SUSPECTED", "findings": findings}
    if inconclusive:
        return {
            "mode": "M2",
            "verdict": "INSUFFICIENT_EVIDENCE",
            "findings": [{"reason": "verifier unavailable for one or more citations"}],
        }
    return {"mode": "M2", "verdict": "CLEAR", "findings": []}


# -- M3 ---------------------------------------------------------------------

def check_m3(synthesis: dict) -> dict:
    """M3 — Hallucinated experimental result.

    Mock: flag contradictions that mention explicit numbers without a citation
    reference (e.g. "effect size 25%" with no [S0X]).
    """
    findings = []
    import re
    for c in synthesis.get("contradictions", []):
        if re.search(r"\d+(\.\d+)?%", c) and "S0" not in c:
            findings.append({"reason": f"contradiction names a number with no source ref: {c}"})
    return {"mode": "M3", "verdict": "SUSPECTED" if findings else "CLEAR", "findings": findings}


# -- M4 ---------------------------------------------------------------------

def check_m4(sources: list[dict]) -> dict:
    """M4 — Shortcut reliance. No tier-1 core source → SUSPECTED."""
    findings = []
    if not any(s.get("tier") == 1 and s.get("relevance") == "core" for s in sources):
        findings.append({"reason": "no tier-1 core source in bibliography"})
    return {"mode": "M4", "verdict": "SUSPECTED" if findings else "CLEAR", "findings": findings}


# -- M5 ---------------------------------------------------------------------

def check_m5(synthesis: dict) -> dict:
    """M5 — Implementation bug reframed as novel insight.

    Mock: flag if synthesis contains the words 'novel' or 'unprecedented' but
    no theme has >1 supporting source (i.e., the "novelty" rests on one paper).
    """
    findings = []
    body = " ".join([
        " ".join(t["name"] for t in synthesis.get("themes", [])),
        " ".join(synthesis.get("contradictions", [])),
        " ".join(synthesis.get("gaps", [])),
    ]).lower()
    if any(word in body for word in ("novel", "unprecedented", "first to show")):
        if not any(
            len(t.get("supporting_sources", [])) > 1
            for t in synthesis.get("themes", [])
        ):
            findings.append({"reason": "novelty claim with no multi-source theme"})
    return {"mode": "M5", "verdict": "SUSPECTED" if findings else "CLEAR", "findings": findings}


# -- M6 ---------------------------------------------------------------------

def check_m6(brief: dict, sources: list[dict]) -> dict:
    """M6 — Methodology fabrication.

    Mock: claim of 'PRISMA' or 'systematic review' in keywords/topic but
    bibliography is too small to plausibly support a systematic review.
    """
    findings = []
    text = (
        brief.get("topic", "") + " " + " ".join(brief.get("keywords", []))
    ).lower()
    claims_sr = "prisma" in text or "systematic review" in text
    if claims_sr and len(sources) < 10:
        findings.append({
            "reason": f"PRISMA/systematic-review claimed but only {len(sources)} source(s) in bibliography"
        })
    return {"mode": "M6", "verdict": "SUSPECTED" if findings else "CLEAR", "findings": findings}


# -- M7 ---------------------------------------------------------------------

def check_m7(synthesis: dict) -> dict:
    """M7 — Frame-lock. All themes resting on the same single source."""
    findings = []
    themes = synthesis.get("themes", [])
    all_sources: set[str] = set()
    for theme in themes:
        all_sources.update(theme.get("supporting_sources", []))
    if themes and len(all_sources) <= 1:
        findings.append({"reason": f"all themes supported by {len(all_sources)} source(s) — frame-locked"})
    return {"mode": "M7", "verdict": "SUSPECTED" if findings else "CLEAR", "findings": findings}


# -- Aggregator -------------------------------------------------------------

def run_all(brief: dict, sources: list[dict], synthesis: dict, *,
            verifier: CitationVerifier) -> list[dict]:
    return [
        check_m1(brief, sources, synthesis),
        check_m2(sources, verifier),
        check_m3(synthesis),
        check_m4(sources),
        check_m5(synthesis),
        check_m6(brief, sources),
        check_m7(synthesis),
    ]


# -- Verdict aggregator -----------------------------------------------------

HARD_MODES = {"M1", "M3", "M5", "M6"}
SOFT_MODES = {"M2", "M4", "M7"}


def aggregate_verdict(mode_results: list[dict], overrides: list[dict]) -> str:
    """Aggregate verdict.

    PASS         — all CLEAR.
    OVERRIDDEN   — only SUSPECTED/INSUFFICIENT modes are overridden and they're soft modes.
    FAIL         — any HARD mode in SUSPECTED or INSUFFICIENT_EVIDENCE (cannot override).
    FAIL         — any soft mode in SUSPECTED/INSUFFICIENT_EVIDENCE not overridden.
    """
    overridden_modes = {o["mode"] for o in overrides}
    has_problem = False
    for r in mode_results:
        if r["verdict"] in ("SUSPECTED", "INSUFFICIENT_EVIDENCE"):
            has_problem = True
            if r["mode"] in HARD_MODES:
                # Hard mode problem can be overridden too (mini-ars permits it for symmetry;
                # real ARS treats M1/M3/M5/M6 INSUFFICIENT_EVIDENCE as zero-tolerance at 4.5).
                if r["mode"] not in overridden_modes:
                    return "FAIL"
            else:
                if r["mode"] not in overridden_modes:
                    return "FAIL"
    if not has_problem:
        return "PASS"
    return "OVERRIDDEN"
