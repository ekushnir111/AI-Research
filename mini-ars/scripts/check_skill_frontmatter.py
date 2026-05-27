#!/usr/bin/env python3
"""check_skill_frontmatter.py — Module 01 lint.

Validates a mini-ars SKILL.md against:
  - the frontmatter JSON schema (skill_frontmatter.schema.json)
  - the required body H2 section list

Exit code 0 on pass, 1 on fail. Prints the first violation only.

Usage:
    python check_skill_frontmatter.py path/to/SKILL.md
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker

REQUIRED_H2_SECTIONS = [
    "Quick Start",
    "Trigger Conditions",
    "Modes",
    "Execution Flow",
]

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def load_schema() -> dict:
    here = Path(__file__).resolve().parent
    schema_path = here.parent / "contracts" / "skill_frontmatter.schema.json"
    if not schema_path.exists():
        # When the solution is copied into mini-ars/, the schema lives one level up.
        schema_path = here.parents[1] / "contracts" / "skill_frontmatter.schema.json"
    return json.loads(schema_path.read_text())


def split_frontmatter(text: str) -> tuple[dict, str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        raise ValueError("file is missing a leading YAML frontmatter block")
    fm = yaml.safe_load(match.group(1)) or {}
    body = text[match.end() :]
    return fm, body


def check_body_sections(body: str) -> list[str]:
    missing: list[str] = []
    for name in REQUIRED_H2_SECTIONS:
        pattern = rf"^##\s+{re.escape(name)}\b"
        if not re.search(pattern, body, re.MULTILINE):
            missing.append(name)
    return missing


def check(path: Path) -> int:
    if not path.exists():
        print(f"ERROR: {path} does not exist")
        return 1

    text = path.read_text()
    try:
        fm, body = split_frontmatter(text)
    except ValueError as e:
        print(f"ERROR: {e}")
        return 1

    schema = load_schema()
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(fm), key=lambda e: list(e.absolute_path))
    if errors:
        e = errors[0]
        loc = ".".join(str(p) for p in e.absolute_path) or "<root>"
        print(f"ERROR (frontmatter at {loc}): {e.message}")
        return 1

    missing = check_body_sections(body)
    if missing:
        print(f"ERROR: SKILL.md body is missing required H2 sections: {missing}")
        return 1

    if fm["name"] != path.parent.name:
        print(
            f"ERROR: frontmatter name='{fm['name']}' does not match parent folder "
            f"name='{path.parent.name}'"
        )
        return 1

    print(f"OK: {path}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: check_skill_frontmatter.py path/to/SKILL.md")
        sys.exit(2)
    sys.exit(check(Path(sys.argv[1])))
