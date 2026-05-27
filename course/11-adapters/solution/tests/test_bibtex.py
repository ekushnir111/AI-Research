"""Tests for the BibTeX adapter."""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ADAPTERS = HERE.parent / "adapters"
sys.path.insert(0, str(ADAPTERS))

from bibtex import parse_bibtex, validate_entry, ADAPTER_NAME  # noqa: E402

FIX = HERE / "fixtures" / "references.bib"


def test_five_valid_entries() -> None:
    text = FIX.read_text()
    entries, rejections = parse_bibtex(text)
    assert len(entries) == 5
    assert len(rejections) == 2


def test_rejection_reasons_are_descriptive() -> None:
    text = FIX.read_text()
    _, rejections = parse_bibtex(text)
    reasons = {r["reason"] for r in rejections}
    assert any("year" in r for r in reasons)
    assert any("author" in r for r in reasons)


def test_citation_keys_are_schema_valid() -> None:
    text = FIX.read_text()
    entries, _ = parse_bibtex(text)
    for e in entries:
        errs = validate_entry(e)
        assert not errs, errs


def test_entries_carry_provenance() -> None:
    text = FIX.read_text()
    entries, _ = parse_bibtex(text)
    for e in entries:
        assert ADAPTER_NAME in e["obtained_via"]
        assert e["obtained_at"]


def test_empty_input() -> None:
    entries, rejections = parse_bibtex("")
    assert entries == []
    assert rejections == []


def test_first_author_extracted_correctly() -> None:
    text = FIX.read_text()
    entries, _ = parse_bibtex(text)
    families = {e["citation_key"]: e["family"] for e in entries}
    assert families["patel2024"] == "Patel"
    assert families["singh2021"] == "Singh"  # first of "Singh, P. and Yamamoto, K."


def test_doi_promoted_to_source_pointer() -> None:
    text = FIX.read_text()
    entries, _ = parse_bibtex(text)
    patel = next(e for e in entries if e["citation_key"] == "patel2024")
    assert patel["source_pointer"].startswith("doi:")
    chen = next(e for e in entries if e["citation_key"] == "chen2023")
    assert chen["source_pointer"].startswith("bibtex:")  # no doi → fallback


def test_run_is_deterministic_modulo_timestamp() -> None:
    """Same input → same entries (citation keys + content), with only obtained_at varying."""
    text = FIX.read_text()
    entries_a, _ = parse_bibtex(text)
    entries_b, _ = parse_bibtex(text)
    keys_a = [(e["citation_key"], e["title"], e["family"], e["year"]) for e in entries_a]
    keys_b = [(e["citation_key"], e["title"], e["family"], e["year"]) for e in entries_b]
    assert keys_a == keys_b
