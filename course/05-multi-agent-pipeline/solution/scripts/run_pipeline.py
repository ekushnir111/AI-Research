#!/usr/bin/env python3
"""run_pipeline.py — Module 05 dispatcher.

Drives 3 fixture-driven agents through 3 phase-scoped directories,
validating each artifact against its JSON Schema between phases.

Usage:
    python run_pipeline.py --topic "..." --out ./out [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from agents.topic_scoper import scope  # noqa: E402
from agents.bibliography_strategist import search  # noqa: E402
from agents.synthesist import synthesize  # noqa: E402

CONTRACTS = HERE.parent / "contracts"

SCHEMAS = {
    "research_brief": CONTRACTS / "research_brief.schema.json",
    "bibliography":   CONTRACTS / "bibliography.schema.json",
    "synthesis":      CONTRACTS / "synthesis.schema.json",
}


def validate(name: str, data) -> None:
    schema_path = SCHEMAS[name]
    schema = json.loads(schema_path.read_text())
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path))
    if errors:
        e = errors[0]
        loc = ".".join(str(p) for p in e.absolute_path) or "<root>"
        raise RuntimeError(f"[validate {name}] at {loc}: {e.message}")


def run(topic: str, out: Path, dry_run: bool = False) -> dict:
    """Run the 3-agent pipeline. Returns the synthesis dict on success."""
    phase1 = out / "phase1_scoping"
    phase2 = out / "phase2_search"
    phase3 = out / "phase3_synthesis"
    for p in (phase1, phase2, phase3):
        p.mkdir(parents=True, exist_ok=True)

    if dry_run:
        print("[dry-run]")
        print("  Phase 1: topic_scoper.scope(topic)")
        print("  Phase 2: bibliography_strategist.search(brief)")
        print("  Phase 3: synthesist.synthesize(brief, sources)")
        return {}

    # Phase 1
    print(f"[phase 1] scoping topic: {topic!r}")
    brief = scope(topic)
    validate("research_brief", brief)
    (phase1 / "rq_brief.yaml").write_text(yaml.safe_dump(brief, sort_keys=False))

    # Phase 2 — consumer reads phase1 from disk in real ARS; here we pass dict.
    print("[phase 2] searching literature")
    sources = search(brief)
    validate("bibliography", sources)
    (phase2 / "bibliography.yaml").write_text(yaml.safe_dump(sources, sort_keys=False))

    # Phase 3
    print("[phase 3] synthesising")
    synthesis = synthesize(brief, sources)
    validate("synthesis", synthesis)
    (phase3 / "synthesis.yaml").write_text(yaml.safe_dump(synthesis, sort_keys=False))

    print("[done] pipeline complete")
    return synthesis


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", required=True)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    try:
        run(args.topic, args.out, dry_run=args.dry_run)
    except (RuntimeError, ValueError) as e:
        print(f"PIPELINE HALTED: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
