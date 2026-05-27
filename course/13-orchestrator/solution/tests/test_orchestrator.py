"""End-to-end tests for the 3-stage orchestrator."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

HERE = Path(__file__).resolve().parent
ORCH_DIR = HERE.parent / "orchestrator"
sys.path.insert(0, str(ORCH_DIR))

from orchestrator import Orchestrator, MAX_RETRIES  # noqa: E402
from intent import detect_entry_stage, extract_resume_hash  # noqa: E402


# -- intent detection --------------------------------------------------------

def test_intent_research() -> None:
    assert detect_entry_stage("research the impact of remote work") == "RESEARCH"


def test_intent_write() -> None:
    assert detect_entry_stage("write a draft of the synthesis") == "WRITE"


def test_intent_integrity() -> None:
    assert detect_entry_stage("verify the citations") == "INTEGRITY"


def test_intent_finalize() -> None:
    assert detect_entry_stage("publish the final report") == "FINALIZE"


def test_intent_resume() -> None:
    assert detect_entry_stage("resume_from_passport=abc123def012") == "RESUME"
    assert extract_resume_hash("resume_from_passport=abc123def012") == "abc123def012"


def test_intent_unknown() -> None:
    assert detect_entry_stage("hello") == "UNKNOWN"


# -- happy path -------------------------------------------------------------

def test_happy_path(tmp_path: Path) -> None:
    out = tmp_path / "run"
    pp = tmp_path / "passport.yaml"
    orch = Orchestrator(out=out, passport=pp)
    verdict = orch.run("remote mentorship of early-career engineers")
    assert verdict == "VERIFIED"
    data = yaml.safe_load(pp.read_text())
    boundaries = [e for e in data["reset_boundary"] if e["kind"] == "boundary"]
    # 4 transitions: RESEARCH→WRITE, WRITE→INTEGRITY, INTEGRITY→FINALIZE, FINALIZE→done
    assert len(boundaries) == 4
    assert boundaries[-1]["stage"] == 4


# -- retry path -------------------------------------------------------------

def test_one_failed_integrity_recovers(tmp_path: Path) -> None:
    out = tmp_path / "run"
    pp = tmp_path / "passport.yaml"
    orch = Orchestrator(out=out, passport=pp, fail_integrity_n_times=1)
    verdict = orch.run("remote mentorship of early-career engineers")
    assert verdict == "VERIFIED"
    data = yaml.safe_load(pp.read_text())
    # One additional pair (write + integrity) for the retry
    assert len(data["reset_boundary"]) >= 5


def test_retry_exhaustion_halts(tmp_path: Path) -> None:
    out = tmp_path / "run"
    pp = tmp_path / "passport.yaml"
    orch = Orchestrator(out=out, passport=pp, fail_integrity_n_times=MAX_RETRIES + 1)
    with pytest.raises(RuntimeError, match="RETRY_EXHAUSTED|INTEGRITY FAIL"):
        orch.run("remote mentorship of early-career engineers")
    data = yaml.safe_load(pp.read_text())
    assert data.get("retry_status") == "RETRY_EXHAUSTED"


# -- resume ----------------------------------------------------------------

def test_resume_continues_from_boundary(tmp_path: Path) -> None:
    out = tmp_path / "run"
    pp = tmp_path / "passport.yaml"
    orch = Orchestrator(out=out, passport=pp)
    orch.run("remote mentorship of early-career engineers")
    data = yaml.safe_load(pp.read_text())
    # Pick the WRITE→INTEGRITY boundary as a target for resume.
    target = next(b for b in data["reset_boundary"]
                  if b["kind"] == "boundary" and b["stage"] == 2)
    # Fresh orchestrator (new session)
    orch2 = Orchestrator(out=out, passport=pp, session_marker="sess-2")
    next_stage = orch2.resume(target["hash"])
    assert next_stage == 3


def test_double_resume_refused(tmp_path: Path) -> None:
    out = tmp_path / "run"
    pp = tmp_path / "passport.yaml"
    orch = Orchestrator(out=out, passport=pp)
    orch.run("remote mentorship of early-career engineers")
    data = yaml.safe_load(pp.read_text())
    target = next(b for b in data["reset_boundary"] if b["kind"] == "boundary")
    orch2 = Orchestrator(out=out, passport=pp, session_marker="sess-2")
    orch2.resume(target["hash"])
    orch3 = Orchestrator(out=out, passport=pp, session_marker="sess-3")
    with pytest.raises(RuntimeError, match="already resumed"):
        orch3.resume(target["hash"])
