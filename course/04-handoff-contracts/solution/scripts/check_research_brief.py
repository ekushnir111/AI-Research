#!/usr/bin/env python3
"""check_research_brief.py — Module 04 lint.

Pipeline:
  1. Parse the Markdown research brief into a dict (parse_research_brief.parse).
  2. Validate the dict against research_brief.schema.json (jsonschema).
  3. Run three Python invariants:
       INV-1  avg matches rounded mean of (F, N, R) within 0.05
       INV-2  exactly 5 keywords (also enforced by schema; lint surfaces it
              with a friendlier message)
       INV-3  no duplicate candidate-question texts (case-insensitive)

Exit code 0 on pass, 1 on fail.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from parse_research_brief import parse  # noqa: E402


def load_schema() -> dict:
    schema_path = HERE.parent / "contracts" / "research_brief.schema.json"
    return json.loads(schema_path.read_text())


def check_inv1(data: dict) -> str | None:
    for q in data["candidate_questions"]:
        expected = round((q["feasible"] + q["novel"] + q["relevant"]) / 3, 2)
        if abs(q["avg"] - expected) > 0.05:
            return (
                f"INV-1: question {q['id']} reported avg={q['avg']} but "
                f"actual mean is {expected} (F={q['feasible']}, "
                f"N={q['novel']}, R={q['relevant']})"
            )
    return None


def check_inv2(data: dict) -> str | None:
    if len(data["keywords"]) != 5:
        return f"INV-2: expected exactly 5 keywords, got {len(data['keywords'])}"
    return None


def check_inv3(data: dict) -> str | None:
    norm = [q["text"].lower().strip() for q in data["candidate_questions"]]
    if len(set(norm)) != len(norm):
        return "INV-3: duplicate candidate-question text detected"
    return None


def check(path: Path) -> int:
    if not path.exists():
        print(f"ERROR: {path} does not exist")
        return 1

    try:
        data = parse(path.read_text())
    except ValueError as e:
        print(f"ERROR: parse failed — {e}")
        return 1

    schema = load_schema()
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path))
    if errors:
        e = errors[0]
        loc = ".".join(str(p) for p in e.absolute_path) or "<root>"
        print(f"ERROR (schema at {loc}): {e.message}")
        return 1

    for inv in (check_inv1, check_inv2, check_inv3):
        msg = inv(data)
        if msg:
            print(f"ERROR: {msg}")
            return 1

    print(f"OK: {path}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: check_research_brief.py path/to/brief.md")
        sys.exit(2)
    sys.exit(check(Path(sys.argv[1])))
