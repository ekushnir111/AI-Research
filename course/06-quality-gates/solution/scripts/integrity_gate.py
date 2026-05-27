#!/usr/bin/env python3
"""integrity_gate.py — Module 06 gate.

Sub-commands:
  run       — execute checks against a pipeline output dir; write report.
  ack       — set acknowledged_at + acknowledged_by; exit 0 on PASS/OVERRIDDEN.
  override  — append an override entry; recompute verdict.

Usage:
    python integrity_gate.py run      --pipeline <dir>
    python integrity_gate.py ack      --report <path> [--user <name>]
    python integrity_gate.py override --report <path> --mode M2 \
                                      --rationale "<...>" [--user <name>]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from integrity_checks import run_all  # noqa: E402

SCHEMA_PATH = HERE.parent / "contracts" / "integrity_report.schema.json"


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _load_yaml(path: Path) -> dict | list:
    return yaml.safe_load(path.read_text())


def _save_yaml(path: Path, data) -> None:
    path.write_text(yaml.safe_dump(data, sort_keys=False))


def _compute_verdict(mode_results: list[dict], overrides: list[dict]) -> str:
    suspected_modes = {r["mode"] for r in mode_results if r["verdict"] == "SUSPECTED"}
    if not suspected_modes:
        return "PASS"
    overridden_modes = {o["mode"] for o in overrides}
    if suspected_modes <= overridden_modes:
        return "OVERRIDDEN"
    return "FAIL"


def _validate(report: dict) -> None:
    schema = json.loads(SCHEMA_PATH.read_text())
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(report)


def cmd_run(args) -> int:
    pl = Path(args.pipeline)
    brief = _load_yaml(pl / "phase1_scoping" / "rq_brief.yaml")
    sources = _load_yaml(pl / "phase2_search" / "bibliography.yaml")
    synthesis = _load_yaml(pl / "phase3_synthesis" / "synthesis.yaml")
    mode_results = run_all(brief, sources, synthesis)
    overrides: list[dict] = []
    report = {
        "pipeline_root": str(pl),
        "verdict": _compute_verdict(mode_results, overrides),
        "mode_results": mode_results,
        "overrides": overrides,
        "acknowledged_at": None,
        "acknowledged_by": None,
    }
    _validate(report)
    out = pl / "integrity_report.yaml"
    _save_yaml(out, report)
    print(f"verdict: {report['verdict']}")
    print(f"report:  {out}")
    return 0


def cmd_ack(args) -> int:
    report_path = Path(args.report)
    report = _load_yaml(report_path)
    if report["verdict"] not in ("PASS", "OVERRIDDEN"):
        print(f"REFUSED: cannot ACK a report with verdict={report['verdict']}")
        return 1
    report["acknowledged_at"] = _now()
    report["acknowledged_by"] = args.user or os.environ.get("USER", "anonymous")
    _validate(report)
    _save_yaml(report_path, report)
    print(f"acknowledged: {report['acknowledged_by']} at {report['acknowledged_at']}")
    return 0


def cmd_override(args) -> int:
    report_path = Path(args.report)
    report = _load_yaml(report_path)
    suspected = {r["mode"] for r in report["mode_results"] if r["verdict"] == "SUSPECTED"}
    if args.mode not in suspected:
        print(f"REFUSED: mode {args.mode} is not SUSPECTED; nothing to override")
        return 1
    report["overrides"].append({
        "mode": args.mode,
        "rationale": args.rationale,
        "user": args.user or os.environ.get("USER", "anonymous"),
        "at": _now(),
    })
    report["verdict"] = _compute_verdict(report["mode_results"], report["overrides"])
    _validate(report)
    _save_yaml(report_path, report)
    print(f"override added for {args.mode}; new verdict: {report['verdict']}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    s_run = sub.add_parser("run")
    s_run.add_argument("--pipeline", required=True)
    s_run.set_defaults(func=cmd_run)

    s_ack = sub.add_parser("ack")
    s_ack.add_argument("--report", required=True)
    s_ack.add_argument("--user")
    s_ack.set_defaults(func=cmd_ack)

    s_over = sub.add_parser("override")
    s_over.add_argument("--report", required=True)
    s_over.add_argument("--mode", required=True)
    s_over.add_argument("--rationale", required=True)
    s_over.add_argument("--user")
    s_over.set_defaults(func=cmd_override)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
