"""Shared helpers for mini-ars adapters.

Mirrors scripts/adapters/_common.py in the real ARS, simplified.
"""
from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path

import yaml


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def make_citation_key(family: str, year: int, slug: str = "") -> str:
    """Return a stable, schema-valid citation_key.

    Schema: ^[a-z][a-z0-9_]*[0-9]{4}$. So lowercase, leading-letter, ending
    with the year.
    """
    family_norm = re.sub(r"[^a-z]", "", family.lower())
    if not family_norm:
        family_norm = "anon"
    return f"{family_norm}{year:04d}"


def path_to_file_uri(p: Path) -> str:
    return p.resolve().as_uri()


def write_passport(path: Path | str, entries: list[dict]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"literature_corpus": entries}
    path.write_text(yaml.safe_dump(data, sort_keys=False))


def write_rejection_log(path: Path | str, rejections: list[dict]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"rejections": rejections}
    path.write_text(yaml.safe_dump(data, sort_keys=False))
