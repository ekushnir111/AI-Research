#!/usr/bin/env python3
"""orchestrator.py — Module 13 3-stage state machine.

Drives RESEARCH → WRITE → INTEGRITY → FINALIZE, with passport ledger entries
on every transition, max-3 retry budget on integrity failure, and resume from
a mid-run boundary.

CLI:
    orchestrator.py run     --topic "..." --out <dir> --passport <path>
    orchestrator.py resume  --hash <12-hex> --passport <path> --out <dir>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import yaml
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from intent import detect_entry_stage, extract_resume_hash  # noqa: E402

# Pull the toy agents from Module 05 and the 7-mode checks from Module 07.
# In a real installation these would be installed packages; here we walk up
# the course directory tree to load them.
COURSE_ROOT = HERE.parents[2]  # course/ (HERE = course/13-orchestrator/solution/orchestrator)
M05_SCRIPTS = COURSE_ROOT / "05-multi-agent-pipeline" / "solution" / "scripts"
M07_SCRIPTS = COURSE_ROOT / "07-failure-mode-checklist" / "solution" / "scripts"
M10_SCRIPTS = COURSE_ROOT / "10-material-passport" / "solution" / "passport"

for p in (M05_SCRIPTS, M07_SCRIPTS, M10_SCRIPTS):
    sys.path.insert(0, str(p))

from agents.topic_scoper import scope                       # noqa: E402
from agents.bibliography_strategist import search           # noqa: E402
from agents.synthesist import synthesize                    # noqa: E402
from integrity_checks import run_all as run_checks, aggregate_verdict  # noqa: E402
from verifiers import MockVerifier                          # noqa: E402
from passport import (                                       # noqa: E402
    compute_hash, _validate as validate_passport,
    _cross_entry_lints,
)


MAX_RETRIES = 3
# Matches the citation strings produced by Module 05's bibliography_strategist
# fixture (each entry is a substring; the MockVerifier returns FOUND when any
# entry is a substring of the citation under test).
MOCK_CORPUS = [
    "Patel, R. & Chen, L. (2024)",
    "Okafor, A. (2023)",
    "Yamamoto, K. et al. (2022)",
    "Singh, P. (2021)",
    "Khan, M. & Lee, J. (2025)",
]


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _load_passport(p: Path) -> dict:
    return yaml.safe_load(p.read_text()) or {}


def _save_passport(p: Path, data: dict) -> None:
    p.write_text(yaml.safe_dump(data, sort_keys=False))


def _ensure_passport(p: Path) -> None:
    if p.exists():
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    _save_passport(p, {
        "schema_version": "9-mini",
        "verification_status": "UNVERIFIED",
        "reset_boundary": [],
    })


def _append_boundary(p: Path, stage: int, next_stage: int, session_marker: str,
                     note: str = "") -> str:
    data = _load_passport(p)
    entry = {
        "kind": "boundary",
        "hash": "0" * 12,
        "generated_at": _now(),
        "stage": stage,
        "next": next_stage,
        "session_marker": session_marker,
    }
    entry["hash"] = compute_hash(entry)
    data.setdefault("reset_boundary", []).append(entry)
    validate_passport(data)
    errors = _cross_entry_lints(data)
    if errors:
        raise RuntimeError(f"passport invariant violations: {errors}")
    _save_passport(p, data)
    return entry["hash"]


def _append_resume(p: Path, hash_: str, session_marker: str) -> None:
    data = _load_passport(p)
    data.setdefault("reset_boundary", []).append({
        "kind": "resume",
        "consumes_hash": hash_,
        "generated_at": _now(),
        "session_marker": session_marker,
    })
    validate_passport(data)
    errors = _cross_entry_lints(data)
    if errors:
        raise RuntimeError(f"passport invariant violations: {errors}")
    _save_passport(p, data)


# -- the state machine -----------------------------------------------------

@dataclass
class RunResult:
    stage: str
    status: str  # "ok" | "fail"
    payload: dict = field(default_factory=dict)


class Orchestrator:
    """3-stage state machine: RESEARCH → WRITE → INTEGRITY → FINALIZE."""

    STAGE_NUMS = {"RESEARCH": 1, "WRITE": 2, "INTEGRITY": 3, "FINALIZE": 4}

    def __init__(self, out: Path, passport: Path, session_marker: str = "sess-1",
                 *, fail_integrity_n_times: int = 0,
                 auto_ack: bool = True) -> None:
        self.out = out
        self.passport = passport
        self.session_marker = session_marker
        self.fail_integrity_n_times = fail_integrity_n_times
        self.auto_ack = auto_ack
        self._brief: dict | None = None
        self._sources: list[dict] | None = None
        self._synthesis: dict | None = None
        self._integrity_failures = 0

    # -- stages ------------------------------------------------------------

    def _run_research(self, topic: str) -> RunResult:
        p1 = self.out / "phase1_scoping"
        p1.mkdir(parents=True, exist_ok=True)
        self._brief = scope(topic)
        (p1 / "rq_brief.yaml").write_text(yaml.safe_dump(self._brief, sort_keys=False))
        return RunResult("RESEARCH", "ok", {"phase": "phase1"})

    def _run_write(self) -> RunResult:
        if self._brief is None:
            return RunResult("WRITE", "fail", {"reason": "no brief"})
        p2 = self.out / "phase2_search"
        p3 = self.out / "phase3_synthesis"
        p2.mkdir(parents=True, exist_ok=True)
        p3.mkdir(parents=True, exist_ok=True)
        self._sources = search(self._brief)
        (p2 / "bibliography.yaml").write_text(yaml.safe_dump(self._sources, sort_keys=False))
        self._synthesis = synthesize(self._brief, self._sources)
        (p3 / "synthesis.yaml").write_text(yaml.safe_dump(self._synthesis, sort_keys=False))
        return RunResult("WRITE", "ok", {"phases": "phase2+phase3"})

    def _run_integrity(self) -> RunResult:
        if not self._brief or not self._sources or not self._synthesis:
            return RunResult("INTEGRITY", "fail", {"reason": "incomplete pipeline state"})
        # Optional forced failure for testing.
        if self._integrity_failures < self.fail_integrity_n_times:
            self._integrity_failures += 1
            return RunResult("INTEGRITY", "fail", {
                "reason": "forced-fail for test",
                "verdict": "FAIL",
            })
        verifier = MockVerifier(MOCK_CORPUS)
        results = run_checks(self._brief, self._sources, self._synthesis, verifier=verifier)
        verdict = aggregate_verdict(results, [])
        ok = verdict in ("PASS", "OVERRIDDEN")
        if ok and not self.auto_ack:
            # Real ARS would block here waiting for user input.
            return RunResult("INTEGRITY", "fail", {"reason": "no ACK", "verdict": verdict})
        return RunResult("INTEGRITY", "ok" if ok else "fail",
                         {"verdict": verdict, "checks": results})

    def _run_finalize(self) -> RunResult:
        data = _load_passport(self.passport)
        data["verification_status"] = "VERIFIED"
        _save_passport(self.passport, data)
        return RunResult("FINALIZE", "ok", {})

    # -- driver ------------------------------------------------------------

    def run(self, topic: str) -> str:
        _ensure_passport(self.passport)

        # RESEARCH → WRITE
        r1 = self._run_research(topic)
        _append_boundary(self.passport, 1, 2, self.session_marker)
        if r1.status != "ok":
            raise RuntimeError(f"RESEARCH failed: {r1.payload}")

        # WRITE → INTEGRITY (with retry budget on integrity)
        attempt = 0
        while True:
            r2 = self._run_write()
            _append_boundary(self.passport, 2, 3, self.session_marker,
                             note=f"attempt={attempt}")
            if r2.status != "ok":
                raise RuntimeError(f"WRITE failed: {r2.payload}")

            r3 = self._run_integrity()
            _append_boundary(self.passport, 3, 4 if r3.status == "ok" else 2,
                             self.session_marker, note=f"attempt={attempt}")
            if r3.status == "ok":
                break
            attempt += 1
            if attempt >= MAX_RETRIES:
                data = _load_passport(self.passport)
                data["retry_status"] = "RETRY_EXHAUSTED"
                _save_passport(self.passport, data)
                raise RuntimeError(
                    f"INTEGRITY FAIL after {MAX_RETRIES} retries: {r3.payload}"
                )

        # INTEGRITY → FINALIZE
        r4 = self._run_finalize()
        _append_boundary(self.passport, 4, 0, self.session_marker)
        return _load_passport(self.passport).get("verification_status", "UNKNOWN")

    def resume(self, hash_: str) -> int:
        data = _load_passport(self.passport)
        ledger = data.get("reset_boundary", [])
        boundary = next(
            (e for e in ledger if e["kind"] == "boundary" and e["hash"] == hash_),
            None,
        )
        if boundary is None:
            raise RuntimeError(f"no boundary with hash={hash_}")
        prior = next(
            (e for e in ledger if e["kind"] == "resume" and e["consumes_hash"] == hash_),
            None,
        )
        if prior is not None:
            raise RuntimeError(
                f"hash {hash_} was already resumed at {prior['generated_at']}"
            )
        _append_resume(self.passport, hash_, self.session_marker)
        next_stage = boundary["next"]
        print(f"### Resume Acknowledged")
        print(f"- Hash: {hash_}")
        print(f"- Recovered stage: {boundary['stage']}")
        print(f"- Next stage: {next_stage}")
        return next_stage


# -- CLI -------------------------------------------------------------------

def cmd_run(args) -> int:
    orch = Orchestrator(
        out=Path(args.out),
        passport=Path(args.passport),
        session_marker=args.session_marker,
    )
    verdict = orch.run(args.topic)
    print(f"final verification_status: {verdict}")
    return 0


def cmd_resume(args) -> int:
    orch = Orchestrator(
        out=Path(args.out),
        passport=Path(args.passport),
        session_marker=args.session_marker,
    )
    next_stage = orch.resume(args.hash)
    print(f"would resume at stage={next_stage}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    s_run = sub.add_parser("run")
    s_run.add_argument("--topic", required=True)
    s_run.add_argument("--out", required=True)
    s_run.add_argument("--passport", required=True)
    s_run.add_argument("--session-marker", default="sess-1")
    s_run.set_defaults(func=cmd_run)

    s_res = sub.add_parser("resume")
    s_res.add_argument("--hash", required=True)
    s_res.add_argument("--out", required=True)
    s_res.add_argument("--passport", required=True)
    s_res.add_argument("--session-marker", default="sess-2")
    s_res.set_defaults(func=cmd_resume)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
