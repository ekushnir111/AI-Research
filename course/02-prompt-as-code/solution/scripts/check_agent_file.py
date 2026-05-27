#!/usr/bin/env python3
"""check_agent_file.py — Module 02 lint.

Validates that an agent Markdown file at <skill>/agents/<name>_agent.md:

  - has YAML frontmatter with `name` and `description`
  - has the required H2 sections
  - has a Phase Boundary section with both 'MUST NOT' and 'MAY READ' clauses
  - has at least one 'IRON RULE' marker in Anti-Patterns

Exit code 0 on pass, 1 on fail. Prints the first violation only.

Usage:
    python check_agent_file.py path/to/<name>_agent.md
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)

REQUIRED_H2_SECTIONS = [
    "Role Definition",
    "Phase Boundary",
    "Core Principles",
    "Process",
    "Output Schema",
    "Anti-Patterns",
]


def split_frontmatter(text: str) -> tuple[dict, str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        raise ValueError("agent file is missing a leading YAML frontmatter block")
    fm = yaml.safe_load(match.group(1)) or {}
    body = text[match.end() :]
    return fm, body


def find_section(body: str, name: str) -> str | None:
    """Return the body of the named H2 section, or None if missing."""
    pattern = rf"^##\s+{re.escape(name)}\b[^\n]*\n(.*?)(?=^##\s+|\Z)"
    m = re.search(pattern, body, re.MULTILINE | re.DOTALL)
    return m.group(1) if m else None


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

    for required_key in ("name", "description"):
        if required_key not in fm:
            print(f"ERROR: frontmatter missing required key '{required_key}'")
            return 1

    if not fm["description"] or len(fm["description"]) < 20:
        print("ERROR: frontmatter.description must be a meaningful sentence (>=20 chars)")
        return 1

    if not path.stem.endswith("_agent"):
        print(
            f"ERROR: agent filename must end with '_agent.md' (got '{path.name}')"
        )
        return 1

    if fm["name"] != path.stem:
        print(
            f"ERROR: frontmatter name='{fm['name']}' does not match filename "
            f"stem='{path.stem}'"
        )
        return 1

    for section in REQUIRED_H2_SECTIONS:
        if find_section(body, section) is None:
            print(f"ERROR: missing required section '## {section}'")
            return 1

    phase_section = find_section(body, "Phase Boundary") or ""
    if "MUST NOT" not in phase_section:
        print("ERROR: Phase Boundary section must contain a 'MUST NOT' block")
        return 1
    if "MAY READ" not in phase_section:
        print("ERROR: Phase Boundary section must contain a 'MAY READ' clause")
        return 1

    anti_section = find_section(body, "Anti-Patterns") or ""
    if "IRON RULE" not in anti_section:
        print("ERROR: Anti-Patterns section must contain at least one 'IRON RULE' marker")
        return 1

    print(f"OK: {path}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: check_agent_file.py path/to/<name>_agent.md")
        sys.exit(2)
    sys.exit(check(Path(sys.argv[1])))
