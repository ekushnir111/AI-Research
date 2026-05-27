"""Tests for integrity_gate.py and integrity_checks.py."""
from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

from integrity_checks import check_m2, check_m4, check_m7, run_all  # noqa: E402
from integrity_gate import _compute_verdict  # noqa: E402


def _make_pipeline(out: Path, *, sources=None, synthesis=None) -> Path:
    p1 = out / "phase1_scoping"
    p2 = out / "phase2_search"
    p3 = out / "phase3_synthesis"
    for p in (p1, p2, p3):
        p.mkdir(parents=True, exist_ok=True)
    brief = {
        "topic": "Test topic that is long enough to satisfy the schema constraint.",
        "candidate_questions": [
            {"id": "Q1", "text": "Question one.", "feasible": 4, "novel": 3, "relevant": 5, "avg": 4.0},
            {"id": "Q2", "text": "Question two.", "feasible": 4, "novel": 4, "relevant": 5, "avg": 4.33},
            {"id": "Q3", "text": "Question three.", "feasible": 3, "novel": 4, "relevant": 5, "avg": 4.0},
        ],
        "keywords": ["k1", "k2", "k3", "k4", "k5"],
    }
    default_sources = [
        {"id": "S01", "citation": "Patel, R. (2024). Real paper. Journal X, 1-20.", "tier": 1, "relevance": "core"},
        {"id": "S02", "citation": "Chen, L. (2023). Another. Journal Y, 50-70.", "tier": 2, "relevance": "supporting"},
        {"id": "S03", "citation": "Okafor, A. (2022). Third paper. Conf Z.", "tier": 1, "relevance": "core"},
    ]
    default_synthesis = {
        "topic": brief["topic"],
        "themes": [
            {"name": "Theme A", "supporting_sources": ["S01", "S02"]},
            {"name": "Theme B", "supporting_sources": ["S03"]},
        ],
        "contradictions": [],
        "gaps": ["Specific gap noted."],
    }
    (p1 / "rq_brief.yaml").write_text(yaml.safe_dump(brief))
    (p2 / "bibliography.yaml").write_text(yaml.safe_dump(sources or default_sources))
    (p3 / "synthesis.yaml").write_text(yaml.safe_dump(synthesis or default_synthesis))
    return out


def _run_cli(*args: str) -> tuple[int, str, str]:
    res = subprocess.run(
        [sys.executable, str(SCRIPTS / "integrity_gate.py"), *args],
        capture_output=True, text=True,
    )
    return res.returncode, res.stdout, res.stderr


def test_check_m2_clear_on_clean_sources() -> None:
    r = check_m2([{"id": "S01", "citation": "Smith, J. (2024). Title."}])
    assert r["verdict"] == "CLEAR"


def test_check_m2_suspected_on_placeholder() -> None:
    r = check_m2([{"id": "S01", "citation": "<<unverified>> something"}])
    assert r["verdict"] == "SUSPECTED"


def test_check_m4_clear_when_tier1_core_present() -> None:
    r = check_m4([
        {"id": "S01", "citation": "A.", "tier": 1, "relevance": "core"},
        {"id": "S02", "citation": "B.", "tier": 3, "relevance": "supporting"},
    ])
    assert r["verdict"] == "CLEAR"


def test_check_m4_suspected_when_no_tier1_core() -> None:
    r = check_m4([
        {"id": "S01", "citation": "A.", "tier": 2, "relevance": "core"},
        {"id": "S02", "citation": "B.", "tier": 3, "relevance": "supporting"},
    ])
    assert r["verdict"] == "SUSPECTED"


def test_check_m7_clear_with_diverse_sources() -> None:
    synth = {"themes": [
        {"name": "A", "supporting_sources": ["S01"]},
        {"name": "B", "supporting_sources": ["S02"]},
    ]}
    assert check_m7(synth, [])["verdict"] == "CLEAR"


def test_check_m7_suspected_when_frame_locked() -> None:
    synth = {"themes": [
        {"name": "A", "supporting_sources": ["S01"]},
        {"name": "B", "supporting_sources": ["S01"]},
    ]}
    assert check_m7(synth, [])["verdict"] == "SUSPECTED"


def test_compute_verdict() -> None:
    mr = [{"mode": "M2", "verdict": "CLEAR", "findings": []}]
    assert _compute_verdict(mr, []) == "PASS"
    mr2 = [{"mode": "M2", "verdict": "SUSPECTED", "findings": []}]
    assert _compute_verdict(mr2, []) == "FAIL"
    assert _compute_verdict(mr2, [{"mode": "M2"}]) == "OVERRIDDEN"


def test_cli_run_then_ack_pass(tmp_path: Path) -> None:
    pl = _make_pipeline(tmp_path / "ok")
    rc, out, _ = _run_cli("run", "--pipeline", str(pl))
    assert rc == 0
    assert "verdict: PASS" in out
    rc, out, _ = _run_cli("ack", "--report", str(pl / "integrity_report.yaml"), "--user", "tester")
    assert rc == 0
    report = yaml.safe_load((pl / "integrity_report.yaml").read_text())
    assert report["acknowledged_by"] == "tester"
    assert report["acknowledged_at"] is not None


def test_cli_run_catches_m2(tmp_path: Path) -> None:
    bad_sources = [
        {"id": "S01", "citation": "<<unverified>> placeholder", "tier": 1, "relevance": "core"},
        {"id": "S02", "citation": "Chen, L. (2023). Real.", "tier": 2, "relevance": "supporting"},
        {"id": "S03", "citation": "Okafor, A. (2022). Real.", "tier": 1, "relevance": "core"},
    ]
    pl = _make_pipeline(tmp_path / "m2", sources=bad_sources)
    rc, out, _ = _run_cli("run", "--pipeline", str(pl))
    assert rc == 0
    assert "verdict: FAIL" in out


def test_cli_override_path(tmp_path: Path) -> None:
    bad_sources = [
        {"id": "S01", "citation": "<<unverified>> placeholder", "tier": 1, "relevance": "core"},
        {"id": "S02", "citation": "Chen, L. (2023). Real.", "tier": 2, "relevance": "supporting"},
        {"id": "S03", "citation": "Okafor, A. (2022). Real.", "tier": 1, "relevance": "core"},
    ]
    pl = _make_pipeline(tmp_path / "ov", sources=bad_sources)
    _run_cli("run", "--pipeline", str(pl))
    rc, out, _ = _run_cli(
        "override", "--report", str(pl / "integrity_report.yaml"),
        "--mode", "M2",
        "--rationale", "Citation is in my Zotero — placeholder is intentional dev shorthand.",
        "--user", "tester",
    )
    assert rc == 0
    assert "OVERRIDDEN" in out
    rc, _, _ = _run_cli("ack", "--report", str(pl / "integrity_report.yaml"))
    assert rc == 0


def test_cli_ack_refused_on_fail(tmp_path: Path) -> None:
    bad_sources = [
        {"id": "S01", "citation": "<<unverified>>", "tier": 1, "relevance": "core"},
        {"id": "S02", "citation": "Real.", "tier": 2, "relevance": "supporting"},
        {"id": "S03", "citation": "Real.", "tier": 1, "relevance": "core"},
    ]
    pl = _make_pipeline(tmp_path / "fail", sources=bad_sources)
    _run_cli("run", "--pipeline", str(pl))
    rc, _, _ = _run_cli("ack", "--report", str(pl / "integrity_report.yaml"))
    assert rc == 1
