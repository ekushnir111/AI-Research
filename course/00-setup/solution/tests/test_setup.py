"""Smoke test for Module 00 — confirms the dev environment is wired up.

Runs from mini-ars/ root after `pip install -r requirements-dev.txt`.
"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path


def test_python_version() -> None:
    assert sys.version_info >= (3, 10), "ARS targets Python 3.10+"


def test_required_packages_importable() -> None:
    """Mirror requirements-dev.txt from the real repo."""
    for pkg in ("yaml", "ruamel.yaml", "jsonschema"):
        importlib.import_module(pkg)


def test_jsonschema_format_extras_present() -> None:
    """The [format] extra is required by several ARS schemas.

    rfc3339-validator is installed by `jsonschema[format]`.
    """
    importlib.import_module("rfc3339_validator")


def test_mini_ars_layout() -> None:
    """The scaffold from exercise.md exists and has the expected dirs."""
    root = Path(__file__).resolve().parents[1]  # mini-ars/
    expected = [
        "research-brief/agents",
        "research-brief/references",
        "research-brief/templates",
        "contracts",
        "scripts",
        "tests/fixtures",
    ]
    for p in expected:
        assert (root / p).is_dir(), f"missing mini-ars/{p}"


def test_conftest_inserts_root() -> None:
    """conftest.py should have put mini-ars root on sys.path."""
    root = Path(__file__).resolve().parents[1]
    assert str(root) in sys.path, "mini-ars conftest.py did not insert root on sys.path"
