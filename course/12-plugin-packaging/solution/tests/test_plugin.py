"""Tests for the plugin manifest lint."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

from check_plugin_manifest import check  # noqa: E402

SOLUTION_ROOT = HERE.parent


def _copy_tree(src: Path, dst: Path) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    for item in src.rglob("*"):
        if item.is_dir():
            continue
        rel = item.relative_to(src)
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(item.read_bytes())


def test_reference_passes() -> None:
    assert check(SOLUTION_ROOT) == 0


def test_missing_plugin_json(tmp_path: Path) -> None:
    _copy_tree(SOLUTION_ROOT, tmp_path)
    (tmp_path / ".claude-plugin" / "plugin.json").unlink()
    assert check(tmp_path) == 1


def test_bad_version_format(tmp_path: Path) -> None:
    _copy_tree(SOLUTION_ROOT, tmp_path)
    p = tmp_path / ".claude-plugin" / "plugin.json"
    data = json.loads(p.read_text())
    data["version"] = "v1"
    p.write_text(json.dumps(data))
    assert check(tmp_path) == 1


def test_command_missing_model(tmp_path: Path) -> None:
    _copy_tree(SOLUTION_ROOT, tmp_path)
    cmd = tmp_path / "commands" / "mini-brief.md"
    cmd.write_text(cmd.read_text().replace("model: sonnet\n", ""))
    assert check(tmp_path) == 1


def test_command_bad_model(tmp_path: Path) -> None:
    _copy_tree(SOLUTION_ROOT, tmp_path)
    cmd = tmp_path / "commands" / "mini-brief.md"
    cmd.write_text(cmd.read_text().replace("model: sonnet", "model: gpt-5"))
    assert check(tmp_path) == 1


def test_hook_references_missing_script(tmp_path: Path) -> None:
    _copy_tree(SOLUTION_ROOT, tmp_path)
    (tmp_path / "scripts" / "announce-mini-ars.sh").unlink()
    assert check(tmp_path) == 1


def test_hook_unquoted_variable(tmp_path: Path) -> None:
    _copy_tree(SOLUTION_ROOT, tmp_path)
    h = tmp_path / "hooks" / "hooks.json"
    h.write_text(
        h.read_text().replace('"${CLAUDE_PLUGIN_ROOT}', '${CLAUDE_PLUGIN_ROOT}')
    )
    # NOTE: this may also fail referenced-file lookup; we check the lint produces ≥1 error.
    assert check(tmp_path) == 1


def test_marketplace_missing_plugins(tmp_path: Path) -> None:
    _copy_tree(SOLUTION_ROOT, tmp_path)
    p = tmp_path / ".claude-plugin" / "marketplace.json"
    data = json.loads(p.read_text())
    data["plugins"] = []
    p.write_text(json.dumps(data))
    assert check(tmp_path) == 1
