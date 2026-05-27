"""End-to-end tests for the 3-agent pipeline."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

from run_pipeline import run, validate  # noqa: E402
from agents.topic_scoper import scope  # noqa: E402
from agents.bibliography_strategist import search  # noqa: E402
from agents.synthesist import synthesize  # noqa: E402


def test_pipeline_end_to_end(tmp_path: Path) -> None:
    out = tmp_path / "pipeline-run"
    synthesis = run("remote mentorship of early-career engineers", out)
    assert (out / "phase1_scoping" / "rq_brief.yaml").exists()
    assert (out / "phase2_search" / "bibliography.yaml").exists()
    assert (out / "phase3_synthesis" / "synthesis.yaml").exists()
    assert synthesis["themes"]
    assert synthesis["gaps"]


def test_topic_scoper_emits_schema_valid_brief() -> None:
    brief = scope("AI in code review")
    validate("research_brief", brief)


def test_bibliography_strategist_emits_schema_valid_bibliography() -> None:
    brief = scope("AI in code review")
    sources = search(brief)
    validate("bibliography", sources)
    assert len(sources) >= 3


def test_synthesist_emits_schema_valid_synthesis() -> None:
    brief = scope("AI in code review")
    sources = search(brief)
    synthesis = synthesize(brief, sources)
    validate("synthesis", synthesis)


def test_pipeline_halts_when_brief_is_short() -> None:
    with pytest.raises(ValueError):
        scope("AI")  # topic too short, scope raises


def test_pipeline_halts_when_bibliography_is_empty() -> None:
    brief = scope("AI in code review")
    with pytest.raises(ValueError):
        synthesize(brief, [])
