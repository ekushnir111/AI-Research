#!/usr/bin/env python3
"""check_modes_consistency.py — Module 03 lint.

Validates that:
  - mini-ars/MODE_REGISTRY.md exists and parses
  - the Modes table in <skill>/SKILL.md matches the registry row-for-row
  - Spectrum values are in {Fidelity, Balanced, Originality}
  - Oversight values are in {Low, Medium, High, Very High}
  - any mode tagged Originality has an Activation block in SKILL.md

Usage:
    python check_modes_consistency.py path/to/<skill>/
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SPECTRUM_VALUES = {"Fidelity", "Balanced", "Originality"}
OVERSIGHT_VALUES = {"Low", "Medium", "High", "Very High"}


def find_modes_table(text: str) -> list[dict]:
    """Extract rows from the first Modes table.

    The first table is identified by a header row containing both 'Mode' and
    'Spectrum'. Subsequent lines starting with '|' are rows; the divider row
    (only -, :, |, and spaces) is skipped. A blank or non-pipe line ends the
    table.
    """
    lines = text.splitlines()
    header_re = re.compile(r"^\|.*\bMode\b.*\|.*\bSpectrum\b.*\|", re.IGNORECASE)
    divider_re = re.compile(r"^\|[-:|\s]+\|\s*$")

    header_idx = None
    for i, line in enumerate(lines):
        if header_re.match(line):
            header_idx = i
            break
    if header_idx is None:
        return []

    rows: list[dict] = []
    for line in lines[header_idx + 1 :]:
        if not line.strip():
            break
        if not line.lstrip().startswith("|"):
            break
        if divider_re.match(line.rstrip()):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5:
            continue
        cells[0] = cells[0].strip("`")
        rows.append({
            "mode": cells[0],
            "spectrum": cells[1],
            "output": cells[2],
            "oversight": cells[3],
            "triggers": cells[4],
        })
    return rows


def check(skill_dir: Path) -> int:
    if not skill_dir.is_dir():
        print(f"ERROR: {skill_dir} is not a directory")
        return 1

    # Repo root = parent of <skill>/ — heuristic: where MODE_REGISTRY.md lives.
    registry = skill_dir.parent / "MODE_REGISTRY.md"
    if not registry.exists():
        print(f"ERROR: MODE_REGISTRY.md not found at {registry}")
        return 1

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        print(f"ERROR: SKILL.md not found at {skill_md}")
        return 1

    skill_modes = find_modes_table(skill_md.read_text())
    registry_modes = find_modes_table(registry.read_text())

    if not skill_modes:
        print(f"ERROR: no Modes table found in {skill_md}")
        return 1
    if not registry_modes:
        print(f"ERROR: no mode table found in {registry}")
        return 1

    skill_keys = {m["mode"] for m in skill_modes}
    registry_keys = {m["mode"] for m in registry_modes}

    if skill_keys != registry_keys:
        missing_in_skill = registry_keys - skill_keys
        missing_in_registry = skill_keys - registry_keys
        if missing_in_skill:
            print(f"ERROR: modes in registry but not in SKILL.md: {missing_in_skill}")
        if missing_in_registry:
            print(f"ERROR: modes in SKILL.md but not in registry: {missing_in_registry}")
        return 1

    for row in skill_modes:
        if row["spectrum"] not in SPECTRUM_VALUES:
            print(
                f"ERROR: mode '{row['mode']}' has invalid Spectrum "
                f"'{row['spectrum']}' (must be one of {SPECTRUM_VALUES})"
            )
            return 1
        if row["oversight"] not in OVERSIGHT_VALUES:
            print(
                f"ERROR: mode '{row['mode']}' has invalid Oversight "
                f"'{row['oversight']}' (must be one of {OVERSIGHT_VALUES})"
            )
            return 1

    # Originality modes need an Activation block.
    skill_text = skill_md.read_text()
    for row in skill_modes:
        if row["spectrum"] == "Originality":
            pattern = rf"###\s+{re.escape(row['mode'].title())}\s+Mode\s+Activation"
            if not re.search(pattern, skill_text, re.IGNORECASE):
                print(
                    f"ERROR: Originality mode '{row['mode']}' has no "
                    f"'### {row['mode'].title()} Mode Activation' block in SKILL.md"
                )
                return 1

    print(f"OK: {skill_dir} ({len(skill_modes)} modes consistent)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: check_modes_consistency.py path/to/<skill>/")
        sys.exit(2)
    sys.exit(check(Path(sys.argv[1])))
