"""Tests for the L3 claim-ref alignment audit."""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

from claim_audit import audit, high_warn_summary  # noqa: E402
from three_layer import extract_citations  # noqa: E402
from judge import judge  # noqa: E402

FIX = HERE / "fixtures" / "audit_corpus"
SOURCES = yaml.safe_load((FIX / "sources.yaml").read_text())


def _read(name: str) -> str:
    return (FIX / name).read_text()


# -- Parser -----------------------------------------------------------------

def test_parser_finds_ref_and_anchor() -> None:
    draft = _read("draft_supported.md")
    cites = extract_citations(draft)
    assert len(cites) == 1
    c = cites[0]
    assert c.ref_slug == "patel2024"
    assert c.anchor_kind == "quote"
    assert "informal interactions" in c.anchor_value


def test_parser_handles_anchorless() -> None:
    draft = _read("draft_anchorless.md")
    cites = extract_citations(draft)
    assert len(cites) == 1
    assert cites[0].anchor_kind == "none"
    assert cites[0].anchor_value == ""


# -- Judge ------------------------------------------------------------------

def test_judge_supported() -> None:
    assert judge(
        "informal mentorship interactions decreased by 31% in remote cohorts",
        "weekly informal interactions decreased by 31% in remote cohorts compared to in-office controls",
    ) == "SUPPORTED"


def test_judge_unsupported() -> None:
    # claim and source about totally different facets
    assert judge(
        "promotion rates equalise within 18 months of remote onboarding",
        "Survey methodology requires careful sampling.",
    ) == "UNSUPPORTED"


def test_judge_retrieval_failed_on_empty_source() -> None:
    assert judge("any claim", "") == "RETRIEVAL_FAILED"
    assert judge("any claim", None) == "RETRIEVAL_FAILED"


# -- Audit ------------------------------------------------------------------

def test_audit_supported_draft() -> None:
    results = audit(_read("draft_supported.md"), SOURCES)
    assert len(results) == 1
    assert results[0]["judgment"] == "SUPPORTED"
    assert results[0]["defect_class"] == "OK"
    assert high_warn_summary(results) == []


def test_audit_unsupported_draft_flags_high_warn() -> None:
    results = audit(_read("draft_unsupported.md"), SOURCES)
    assert results[0]["judgment"] in ("UNSUPPORTED", "AMBIGUOUS")
    if results[0]["judgment"] == "UNSUPPORTED":
        assert results[0]["defect_class"] == "CLAIM-NOT-SUPPORTED"
        assert high_warn_summary(results)


def test_audit_anchorless_draft_flags_high_warn() -> None:
    results = audit(_read("draft_anchorless.md"), SOURCES)
    assert results[0]["defect_class"] == "ANCHORLESS"
    assert high_warn_summary(results)


def test_audit_fabricated_ref_flags_high_warn() -> None:
    results = audit(_read("draft_fabricated.md"), SOURCES)
    assert results[0]["defect_class"] == "FABRICATED-REFERENCE"
    assert high_warn_summary(results)


def test_audit_results_validate_against_schema() -> None:
    """The audit function already validates internally; this test confirms
    no fixture trips the schema."""
    for fixture in ("draft_supported.md", "draft_unsupported.md",
                    "draft_anchorless.md", "draft_fabricated.md"):
        audit(_read(fixture), SOURCES)
