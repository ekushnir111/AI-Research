"""Tests for check_modes_consistency.py."""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

from check_modes_consistency import check  # noqa: E402

SOLUTION_ROOT = HERE.parent  # solution/
SKILL_DIR = SOLUTION_ROOT / "research-brief"


def test_reference_skill_passes() -> None:
    assert check(SKILL_DIR) == 0


def _copy_tree(src: Path, dst: Path) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    for item in src.rglob("*"):
        if item.is_dir():
            continue
        rel = item.relative_to(src)
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(item.read_bytes())


def test_drift_between_skill_and_registry(tmp_path: Path) -> None:
    _copy_tree(SOLUTION_ROOT, tmp_path)
    # Drop the `lit-review` row from the SKILL.md modes table only.
    skill_md = tmp_path / "research-brief" / "SKILL.md"
    text = skill_md.read_text()
    text = "\n".join(
        line
        for line in text.splitlines()
        if not (line.startswith("| `lit-review`") and "Fidelity" in line)
    )
    skill_md.write_text(text + "\n")
    assert check(tmp_path / "research-brief") == 1


def test_bad_spectrum_value(tmp_path: Path) -> None:
    _copy_tree(SOLUTION_ROOT, tmp_path)
    skill_md = tmp_path / "research-brief" / "SKILL.md"
    text = skill_md.read_text().replace("| Fidelity ", "| Loose ", 1)
    skill_md.write_text(text)
    assert check(tmp_path / "research-brief") == 1


def test_originality_needs_activation_block(tmp_path: Path) -> None:
    _copy_tree(SOLUTION_ROOT, tmp_path)
    skill_md = tmp_path / "research-brief" / "SKILL.md"
    text = skill_md.read_text().replace(
        "### Socratic Mode Activation", "### Socratic Notes"
    )
    skill_md.write_text(text)
    assert check(tmp_path / "research-brief") == 1


def test_missing_registry(tmp_path: Path) -> None:
    _copy_tree(SOLUTION_ROOT, tmp_path)
    (tmp_path / "MODE_REGISTRY.md").unlink()
    assert check(tmp_path / "research-brief") == 1
