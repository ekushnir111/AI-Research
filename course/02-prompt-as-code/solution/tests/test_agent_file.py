"""Tests for check_agent_file.py."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

from check_agent_file import check  # noqa: E402


REFERENCE = (
    HERE.parent / "research-brief" / "agents" / "topic_scoper_agent.md"
)


def test_reference_agent_passes() -> None:
    assert check(REFERENCE) == 0


def test_filename_must_end_with_agent(tmp_path: Path) -> None:
    bad = tmp_path / "topic_scoper.md"
    bad.write_text(REFERENCE.read_text())
    assert check(bad) == 1


def test_missing_phase_boundary_section(tmp_path: Path) -> None:
    bad = tmp_path / "topic_scoper_agent.md"
    bad.write_text(REFERENCE.read_text().replace("## Phase Boundary", "## Boundary"))
    assert check(bad) == 1


def test_phase_boundary_missing_must_not(tmp_path: Path) -> None:
    bad = tmp_path / "topic_scoper_agent.md"
    bad.write_text(
        REFERENCE.read_text().replace("You MUST NOT:", "You must not:")
    )
    assert check(bad) == 1


def test_phase_boundary_missing_may_read(tmp_path: Path) -> None:
    bad = tmp_path / "topic_scoper_agent.md"
    bad.write_text(
        REFERENCE.read_text().replace("You MAY READ", "You may read")
    )
    assert check(bad) == 1


def test_anti_patterns_missing_iron_rule(tmp_path: Path) -> None:
    bad = tmp_path / "topic_scoper_agent.md"
    bad.write_text(
        REFERENCE.read_text().replace("IRON RULE", "rule of thumb")
    )
    assert check(bad) == 1


def test_frontmatter_name_must_match_filename(tmp_path: Path) -> None:
    bad = tmp_path / "topic_scoper_agent.md"
    bad.write_text(
        REFERENCE.read_text().replace(
            "name: topic_scoper_agent", "name: different_agent"
        )
    )
    assert check(bad) == 1
