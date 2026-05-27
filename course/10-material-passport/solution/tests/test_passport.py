"""Tests for the Material Passport CLI + helpers."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
PASSPORT_SCRIPT = HERE.parent / "passport" / "passport.py"
sys.path.insert(0, str(PASSPORT_SCRIPT.parent))

from passport import compute_hash, _cross_entry_lints  # noqa: E402


def _cli(*args: str) -> tuple[int, str, str]:
    res = subprocess.run(
        [sys.executable, str(PASSPORT_SCRIPT), *args],
        capture_output=True, text=True,
    )
    return res.returncode, res.stdout, res.stderr


# -- hash determinism -------------------------------------------------------

def test_compute_hash_is_deterministic() -> None:
    entry = {
        "kind": "boundary",
        "generated_at": "2026-05-26T00:00:00Z",
        "stage": 2,
        "next": 3,
        "session_marker": "sess-1",
    }
    h1 = compute_hash(entry)
    h2 = compute_hash({**entry})
    assert h1 == h2
    assert len(h1) == 12


def test_compute_hash_changes_with_content() -> None:
    e1 = {"kind": "boundary", "stage": 2, "next": 3}
    e2 = {"kind": "boundary", "stage": 2, "next": 4}
    assert compute_hash(e1) != compute_hash(e2)


# -- CLI round-trip ---------------------------------------------------------

def test_init_creates_passport(tmp_path: Path) -> None:
    p = tmp_path / "p.yaml"
    rc, _, _ = _cli("init", str(p))
    assert rc == 0
    data = yaml.safe_load(p.read_text())
    assert data["schema_version"] == "9-mini"
    assert data["reset_boundary"] == []


def test_init_refuses_overwrite(tmp_path: Path) -> None:
    p = tmp_path / "p.yaml"
    _cli("init", str(p))
    rc, _, _ = _cli("init", str(p))
    assert rc == 1


def test_commit_boundary_appends_entry(tmp_path: Path) -> None:
    p = tmp_path / "p.yaml"
    _cli("init", str(p))
    rc, out, _ = _cli("commit-boundary", "--passport", str(p),
                       "--stage", "2", "--next", "3",
                       "--session-marker", "sess-1")
    assert rc == 0
    assert "hash=" in out
    data = yaml.safe_load(p.read_text())
    assert len(data["reset_boundary"]) == 1
    assert data["reset_boundary"][0]["kind"] == "boundary"


def test_resume_appends_resume_entry(tmp_path: Path) -> None:
    p = tmp_path / "p.yaml"
    _cli("init", str(p))
    _, out, _ = _cli("commit-boundary", "--passport", str(p),
                      "--stage", "2", "--next", "3",
                      "--session-marker", "sess-1")
    h = out.strip().split("=")[1]
    rc, out, _ = _cli("resume", "--passport", str(p), "--hash", h,
                       "--session-marker", "sess-2")
    assert rc == 0
    assert "next stage=3" in out
    data = yaml.safe_load(p.read_text())
    assert len(data["reset_boundary"]) == 2
    assert data["reset_boundary"][1]["kind"] == "resume"


def test_double_resume_refused(tmp_path: Path) -> None:
    p = tmp_path / "p.yaml"
    _cli("init", str(p))
    _, out, _ = _cli("commit-boundary", "--passport", str(p),
                      "--stage", "2", "--next", "3",
                      "--session-marker", "sess-1")
    h = out.strip().split("=")[1]
    rc1, _, _ = _cli("resume", "--passport", str(p), "--hash", h, "--session-marker", "sess-2")
    rc2, out2, _ = _cli("resume", "--passport", str(p), "--hash", h, "--session-marker", "sess-3")
    assert rc1 == 0
    assert rc2 == 1
    assert "already resumed" in out2


def test_resume_dry_run_does_not_append(tmp_path: Path) -> None:
    p = tmp_path / "p.yaml"
    _cli("init", str(p))
    _, out, _ = _cli("commit-boundary", "--passport", str(p),
                      "--stage", "2", "--next", "3",
                      "--session-marker", "sess-1")
    h = out.strip().split("=")[1]
    rc, _, _ = _cli("resume", "--passport", str(p), "--hash", h,
                     "--session-marker", "sess-2", "--dry-run")
    assert rc == 0
    data = yaml.safe_load(p.read_text())
    assert len(data["reset_boundary"]) == 1  # boundary only


def test_resume_unknown_hash_refused(tmp_path: Path) -> None:
    p = tmp_path / "p.yaml"
    _cli("init", str(p))
    rc, out, _ = _cli("resume", "--passport", str(p),
                       "--hash", "deadbeef0000",
                       "--session-marker", "sess-1")
    assert rc == 1
    assert "no boundary" in out


# -- cross-entry lints ------------------------------------------------------

def test_cross_entry_lint_catches_orphan_resume() -> None:
    passport = {
        "schema_version": "9-mini",
        "verification_status": "UNVERIFIED",
        "reset_boundary": [
            {"kind": "boundary", "hash": "aaa111aaa111", "generated_at": "2026-05-26T00:00:00Z",
             "stage": 2, "next": 3, "session_marker": "sess-1"},
            {"kind": "resume", "consumes_hash": "bbb222bbb222", "generated_at": "2026-05-26T01:00:00Z",
             "session_marker": "sess-2"},
        ],
    }
    errs = _cross_entry_lints(passport)
    assert any("does not match any boundary" in e for e in errs)


def test_cross_entry_lint_catches_double_resume() -> None:
    passport = {
        "schema_version": "9-mini",
        "verification_status": "UNVERIFIED",
        "reset_boundary": [
            {"kind": "boundary", "hash": "aaa111aaa111", "generated_at": "2026-05-26T00:00:00Z",
             "stage": 2, "next": 3, "session_marker": "sess-1"},
            {"kind": "resume", "consumes_hash": "aaa111aaa111", "generated_at": "2026-05-26T01:00:00Z",
             "session_marker": "sess-2"},
            {"kind": "resume", "consumes_hash": "aaa111aaa111", "generated_at": "2026-05-26T02:00:00Z",
             "session_marker": "sess-3"},
        ],
    }
    errs = _cross_entry_lints(passport)
    assert any("consumed by 2" in e for e in errs)
