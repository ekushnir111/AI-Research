"""Tests for the full 7-mode failure checklist."""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

from integrity_checks import (  # noqa: E402
    check_m1, check_m2, check_m3, check_m4, check_m5, check_m6, check_m7,
    run_all, aggregate_verdict, HARD_MODES, SOFT_MODES,
)
from verifiers import MockVerifier, CompositeVerifier, VerifierUnavailable  # noqa: E402


CORPUS = yaml.safe_load((HERE / "fixtures" / "citation_corpus.yaml").read_text())


def _baseline() -> tuple[dict, list[dict], dict]:
    brief = {
        "topic": "T",
        "candidate_questions": [],
        "keywords": ["k1"],
    }
    sources = [
        {"id": "S01", "citation": "Patel, R. & Chen, L. (2024). Real.", "tier": 1, "relevance": "core"},
        {"id": "S02", "citation": "Chen, L. (2023). Real.", "tier": 2, "relevance": "supporting"},
        {"id": "S03", "citation": "Okafor, A. (2022). Real.", "tier": 1, "relevance": "core"},
    ]
    synthesis = {
        "topic": "T",
        "themes": [
            {"name": "Theme A", "supporting_sources": ["S01", "S02"]},
            {"name": "Theme B", "supporting_sources": ["S03"]},
        ],
        "contradictions": [],
        "gaps": ["Specific gap."],
    }
    return brief, sources, synthesis


# -- M1 ---------------------------------------------------------------------

def test_m1_clear() -> None:
    brief, sources, synthesis = _baseline()
    assert check_m1(brief, sources, synthesis)["verdict"] == "CLEAR"


def test_m1_suspected_when_adapters_disagree() -> None:
    brief, sources, synthesis = _baseline()
    synthesis["topic"] = "DIFFERENT"
    assert check_m1(brief, sources, synthesis)["verdict"] == "SUSPECTED"


# -- M2 ---------------------------------------------------------------------

def test_m2_clear() -> None:
    _, sources, _ = _baseline()
    v = MockVerifier(CORPUS)
    assert check_m2(sources, v)["verdict"] == "CLEAR"


def test_m2_suspected_when_citation_missing_from_corpus() -> None:
    _, sources, _ = _baseline()
    sources.append({"id": "S04", "citation": "FAKE PERSON (1999). Nope.", "tier": 1, "relevance": "core"})
    v = MockVerifier(CORPUS)
    assert check_m2(sources, v)["verdict"] == "SUSPECTED"


def test_m2_insufficient_evidence_when_verifier_unavailable() -> None:
    _, sources, _ = _baseline()
    v = MockVerifier(CORPUS, unavailable=True)
    r = check_m2(sources, v)
    assert r["verdict"] == "INSUFFICIENT_EVIDENCE"


# -- M3 ---------------------------------------------------------------------

def test_m3_clear_when_contradictions_cite_sources() -> None:
    _, _, synthesis = _baseline()
    synthesis["contradictions"] = ["S01 and S03 disagree by 25%"]
    assert check_m3(synthesis)["verdict"] == "CLEAR"


def test_m3_suspected_when_numbers_without_source() -> None:
    _, _, synthesis = _baseline()
    synthesis["contradictions"] = ["The effect size differs by 25% between groups"]
    assert check_m3(synthesis)["verdict"] == "SUSPECTED"


# -- M4 ---------------------------------------------------------------------

def test_m4_clear() -> None:
    _, sources, _ = _baseline()
    assert check_m4(sources)["verdict"] == "CLEAR"


def test_m4_suspected_when_no_tier1() -> None:
    _, sources, _ = _baseline()
    for s in sources:
        s["tier"] = 3
    assert check_m4(sources)["verdict"] == "SUSPECTED"


# -- M5 ---------------------------------------------------------------------

def test_m5_clear_when_no_novelty_claim() -> None:
    _, _, synthesis = _baseline()
    assert check_m5(synthesis)["verdict"] == "CLEAR"


def test_m5_suspected_when_novelty_on_thin_evidence() -> None:
    _, _, synthesis = _baseline()
    synthesis["themes"] = [
        {"name": "Novel finding A", "supporting_sources": ["S01"]},
        {"name": "Theme B", "supporting_sources": ["S02"]},
    ]
    assert check_m5(synthesis)["verdict"] == "SUSPECTED"


# -- M6 ---------------------------------------------------------------------

def test_m6_clear() -> None:
    brief, sources, _ = _baseline()
    assert check_m6(brief, sources)["verdict"] == "CLEAR"


def test_m6_suspected_when_prisma_claim_with_few_sources() -> None:
    brief, sources, _ = _baseline()
    brief["keywords"].append("PRISMA systematic review")
    assert check_m6(brief, sources)["verdict"] == "SUSPECTED"


# -- M7 ---------------------------------------------------------------------

def test_m7_clear() -> None:
    _, _, synthesis = _baseline()
    assert check_m7(synthesis)["verdict"] == "CLEAR"


def test_m7_suspected_when_frame_locked() -> None:
    _, _, synthesis = _baseline()
    synthesis["themes"] = [
        {"name": "A", "supporting_sources": ["S01"]},
        {"name": "B", "supporting_sources": ["S01"]},
    ]
    assert check_m7(synthesis)["verdict"] == "SUSPECTED"


# -- run_all aggregator -----------------------------------------------------

def test_run_all_emits_seven_results() -> None:
    brief, sources, synthesis = _baseline()
    results = run_all(brief, sources, synthesis, verifier=MockVerifier(CORPUS))
    assert [r["mode"] for r in results] == ["M1", "M2", "M3", "M4", "M5", "M6", "M7"]


# -- verdict ----------------------------------------------------------------

def test_aggregate_verdict_pass() -> None:
    mr = [{"mode": m, "verdict": "CLEAR", "findings": []} for m in
          ["M1", "M2", "M3", "M4", "M5", "M6", "M7"]]
    assert aggregate_verdict(mr, []) == "PASS"


def test_aggregate_verdict_fail_on_hard_mode() -> None:
    mr = [{"mode": m, "verdict": "CLEAR", "findings": []} for m in
          ["M1", "M2", "M3", "M4", "M5", "M6", "M7"]]
    mr[0]["verdict"] = "SUSPECTED"  # M1, hard
    assert aggregate_verdict(mr, []) == "FAIL"


def test_aggregate_verdict_overridden_on_soft_mode() -> None:
    mr = [{"mode": m, "verdict": "CLEAR", "findings": []} for m in
          ["M1", "M2", "M3", "M4", "M5", "M6", "M7"]]
    mr[1]["verdict"] = "SUSPECTED"  # M2, soft
    assert aggregate_verdict(mr, [{"mode": "M2"}]) == "OVERRIDDEN"


# -- CompositeVerifier ------------------------------------------------------

def test_composite_verifier_falls_through_on_outage() -> None:
    down = MockVerifier(CORPUS, unavailable=True)
    up = MockVerifier(CORPUS)
    cv = CompositeVerifier([down, up])
    assert cv.verify("Patel, R. & Chen, L. (2024). Real.") == "FOUND"


def test_composite_verifier_raises_when_all_down() -> None:
    cv = CompositeVerifier([
        MockVerifier(CORPUS, unavailable=True),
        MockVerifier(CORPUS, unavailable=True),
    ])
    import pytest
    with pytest.raises(VerifierUnavailable):
        cv.verify("anything")
