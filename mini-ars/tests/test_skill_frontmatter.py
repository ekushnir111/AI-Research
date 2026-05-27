"""pytest counterpart to scripts/check_skill_frontmatter.py.

Confirms:
  - the reference SKILL.md is valid
  - the validator catches each of the common failure modes
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

# When this test sits at <course>/01-hello-skill/solution/tests/, the script
# lives one directory up under scripts/.
HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

from check_skill_frontmatter import check  # noqa: E402


REFERENCE_SKILL = HERE.parent / "research-brief" / "SKILL.md"


def test_reference_skill_passes() -> None:
    assert check(REFERENCE_SKILL) == 0


def test_missing_data_access_level(tmp_path: Path) -> None:
    bad = tmp_path / "research-brief" / "SKILL.md"
    bad.parent.mkdir()
    bad.write_text(
        REFERENCE_SKILL.read_text().replace(
            "  data_access_level: raw\n", ""
        )
    )
    assert check(bad) == 1


def test_missing_triggers_on_substring(tmp_path: Path) -> None:
    bad = tmp_path / "research-brief" / "SKILL.md"
    bad.parent.mkdir()
    bad.write_text(
        REFERENCE_SKILL.read_text().replace("Triggers on:", "Keywords:")
    )
    assert check(bad) == 1


def test_missing_required_section(tmp_path: Path) -> None:
    bad = tmp_path / "research-brief" / "SKILL.md"
    bad.parent.mkdir()
    bad.write_text(
        REFERENCE_SKILL.read_text().replace("## Trigger Conditions", "## Conditions")
    )
    assert check(bad) == 1


def test_folder_name_must_match_frontmatter_name(tmp_path: Path) -> None:
    bad = tmp_path / "not-the-right-name" / "SKILL.md"
    bad.parent.mkdir()
    bad.write_text(REFERENCE_SKILL.read_text())
    assert check(bad) == 1


def test_bad_data_access_level_enum(tmp_path: Path) -> None:
    bad = tmp_path / "research-brief" / "SKILL.md"
    bad.parent.mkdir()
    bad.write_text(
        REFERENCE_SKILL.read_text().replace(
            "data_access_level: raw", "data_access_level: super-raw"
        )
    )
    assert check(bad) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])



