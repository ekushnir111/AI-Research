"""Smoke test for live DeepSeek integration.

Skipped automatically when DEEPSEEK_API_KEY is not set, so CI stays free + offline.
Run locally with the key exported to exercise the live path.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))


pytestmark = pytest.mark.skipif(
    not os.environ.get("DEEPSEEK_API_KEY"),
    reason="DEEPSEEK_API_KEY not set — skipping live smoke test",
)


def test_scope_returns_schema_valid_brief() -> None:
    from live_agents import scope
    brief = scope("AI in code review tooling for junior engineers")
    assert isinstance(brief, dict)
    assert "topic" in brief
    assert "candidate_questions" in brief
    assert len(brief["candidate_questions"]) == 3
    assert "keywords" in brief
    assert len(brief["keywords"]) == 5


def test_full_pipeline_runs() -> None:
    from live_agents import scope, search, synthesize
    brief = scope("AI in code review tooling for junior engineers")
    sources = search(brief)
    assert len(sources) >= 3
    synth = synthesize(brief, sources)
    assert "themes" in synth
    assert len(synth["themes"]) >= 2
    assert "gaps" in synth
