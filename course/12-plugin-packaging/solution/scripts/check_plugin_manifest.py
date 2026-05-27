#!/usr/bin/env python3
"""check_plugin_manifest.py — Module 12 lint.

Validates:
  - .claude-plugin/plugin.json schema
  - .claude-plugin/marketplace.json schema (name + plugins[])
  - commands/*.md frontmatter (description + model)
  - Each path referenced by hooks/hooks.json exists
  - Symlinks under skills/ resolve to a real SKILL.md

Usage:
    python check_plugin_manifest.py path/to/plugin_root/
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)

VALID_MODELS = {"opus", "sonnet", "haiku", "inherit"}


def check_plugin_json(root: Path) -> list[str]:
    p = root / ".claude-plugin" / "plugin.json"
    if not p.exists():
        return [f"missing {p.relative_to(root)}"]
    try:
        data = json.loads(p.read_text())
    except json.JSONDecodeError as e:
        return [f"{p.relative_to(root)}: invalid JSON — {e}"]
    errs: list[str] = []
    for key in ("name", "version", "description", "license"):
        if key not in data:
            errs.append(f"{p.relative_to(root)}: missing key '{key}'")
    if "version" in data and not re.match(r"^\d+\.\d+\.\d+$", data["version"]):
        errs.append(f"{p.relative_to(root)}: version must be semver (x.y.z)")
    if "name" in data and not re.match(r"^[a-z][a-z0-9\-]*$", data["name"]):
        errs.append(f"{p.relative_to(root)}: name must be kebab-case")
    return errs


def check_marketplace_json(root: Path) -> list[str]:
    p = root / ".claude-plugin" / "marketplace.json"
    if not p.exists():
        return [f"missing {p.relative_to(root)}"]
    try:
        data = json.loads(p.read_text())
    except json.JSONDecodeError as e:
        return [f"{p.relative_to(root)}: invalid JSON — {e}"]
    errs: list[str] = []
    for key in ("name", "owner", "plugins"):
        if key not in data:
            errs.append(f"{p.relative_to(root)}: missing key '{key}'")
    if "plugins" in data:
        if not isinstance(data["plugins"], list) or not data["plugins"]:
            errs.append(f"{p.relative_to(root)}: plugins[] must be a non-empty list")
        else:
            for i, plug in enumerate(data["plugins"]):
                for key in ("name", "source", "version", "license"):
                    if key not in plug:
                        errs.append(
                            f"{p.relative_to(root)}: plugins[{i}] missing '{key}'"
                        )
    return errs


def check_commands(root: Path) -> list[str]:
    cmds_dir = root / "commands"
    if not cmds_dir.is_dir():
        return []  # commands are optional
    errs: list[str] = []
    for cmd in sorted(cmds_dir.glob("*.md")):
        text = cmd.read_text()
        m = FRONTMATTER_RE.match(text)
        if not m:
            errs.append(f"{cmd.relative_to(root)}: missing frontmatter")
            continue
        try:
            fm = yaml.safe_load(m.group(1)) or {}
        except yaml.YAMLError as e:
            errs.append(f"{cmd.relative_to(root)}: invalid YAML frontmatter — {e}")
            continue
        for key in ("description", "model"):
            if key not in fm:
                errs.append(f"{cmd.relative_to(root)}: frontmatter missing '{key}'")
        if "model" in fm and fm["model"] not in VALID_MODELS:
            errs.append(
                f"{cmd.relative_to(root)}: model={fm['model']!r} not in {VALID_MODELS}"
            )
    return errs


def check_hooks(root: Path) -> list[str]:
    p = root / "hooks" / "hooks.json"
    if not p.exists():
        return []  # hooks are optional
    try:
        data = json.loads(p.read_text())
    except json.JSONDecodeError as e:
        return [f"{p.relative_to(root)}: invalid JSON — {e}"]
    errs: list[str] = []
    # Walk every "command" entry; extract referenced script paths.
    for events in data.get("hooks", {}).values():
        for event in events:
            for h in event.get("hooks", []):
                cmd = h.get("command", "")
                # crude: extract anything inside double quotes after ${CLAUDE_PLUGIN_ROOT}
                m = re.search(r'\$\{CLAUDE_PLUGIN_ROOT\}/([^"]+)', cmd)
                if m:
                    referenced = root / m.group(1)
                    if not referenced.exists():
                        errs.append(
                            f"hooks reference missing file: {m.group(1)}"
                        )
                # Quoting check: ${CLAUDE_PLUGIN_ROOT} should be inside double quotes
                if "${CLAUDE_PLUGIN_ROOT}" in cmd and '"${CLAUDE_PLUGIN_ROOT}' not in cmd:
                    errs.append(
                        "hooks: ${CLAUDE_PLUGIN_ROOT} must be inside double quotes"
                    )
    return errs


def check_skills(root: Path) -> list[str]:
    sk = root / "skills"
    if not sk.is_dir():
        return []  # skills dir optional
    errs: list[str] = []
    for child in sorted(sk.iterdir()):
        target = child.resolve()
        if not target.is_dir():
            errs.append(f"skills/{child.name}: does not resolve to a directory")
            continue
        skill_md = target / "SKILL.md"
        if not skill_md.exists():
            errs.append(f"skills/{child.name}: target has no SKILL.md")
    return errs


def check(root: Path) -> int:
    if not root.is_dir():
        print(f"ERROR: {root} is not a directory")
        return 1
    all_errors: list[str] = []
    for fn in (
        check_plugin_json,
        check_marketplace_json,
        check_commands,
        check_hooks,
        check_skills,
    ):
        all_errors.extend(fn(root))
    if all_errors:
        for e in all_errors:
            print(f"ERROR: {e}")
        return 1
    print(f"OK: {root}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: check_plugin_manifest.py path/to/plugin_root/")
        sys.exit(2)
    sys.exit(check(Path(sys.argv[1])))
