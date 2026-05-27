#!/usr/bin/env python3
"""bibtex.py — Module 11 BibTeX adapter for mini-ars.

Reads a .bib file; emits passport.yaml (literature_corpus[]) + rejection_log.yaml.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from _common import make_citation_key, now_iso, write_passport, write_rejection_log  # noqa: E402

ADAPTER_NAME = "bibtex.py"
ADAPTER_VERSION = "0.1.0"

SCHEMA_PATH = HERE.parent / "contracts" / "literature_corpus_entry.schema.json"


# -- BibTeX parsing --------------------------------------------------------

# Minimal: matches `@type{key, key1=value1, ...}`
ENTRY_RE = re.compile(
    r"@(?P<type>[a-zA-Z]+)\s*\{\s*(?P<key>[A-Za-z0-9_:\-]+)\s*,(?P<body>.*?)\n\}",
    re.DOTALL,
)
FIELD_RE = re.compile(
    r"(?P<name>[a-zA-Z]+)\s*=\s*(?:\{(?P<braced>[^{}]*)\}|\"(?P<quoted>[^\"]*)\"|(?P<bare>[^,\n]+))\s*,?",
)


def _parse_fields(body: str) -> dict[str, str]:
    fields = {}
    for m in FIELD_RE.finditer(body):
        name = m.group("name").lower()
        value = m.group("braced") or m.group("quoted") or m.group("bare") or ""
        fields[name] = value.strip().rstrip(",").strip()
    return fields


def _first_author_family(authors_raw: str) -> str:
    """Extract first author's family/surname from a BibTeX author string."""
    first = authors_raw.split(" and ")[0].strip()
    if "," in first:
        return first.split(",")[0].strip()
    # "First Last" or "First Middle Last" → last token is family
    tokens = first.split()
    if tokens:
        return tokens[-1]
    return ""


def parse_bibtex(text: str) -> tuple[list[dict], list[dict]]:
    """Return (entries, rejections)."""
    entries: list[dict] = []
    rejections: list[dict] = []
    seen_keys: set[str] = set()
    timestamp = now_iso()

    for m in ENTRY_RE.finditer(text):
        bib_key = m.group("key")
        fields = _parse_fields(m.group("body"))

        # Required fields
        author = fields.get("author")
        year_raw = fields.get("year")
        title = fields.get("title")
        missing = [name for name, v in
                   (("author", author), ("year", year_raw), ("title", title))
                   if not v]
        if missing:
            rejections.append({
                "bibtex_key": bib_key,
                "reason": f"missing required field(s): {', '.join(missing)}",
            })
            continue

        try:
            year = int(year_raw)
        except (TypeError, ValueError):
            rejections.append({
                "bibtex_key": bib_key,
                "reason": f"year field {year_raw!r} is not an integer",
            })
            continue

        family = _first_author_family(author)
        if not family:
            rejections.append({
                "bibtex_key": bib_key,
                "reason": "could not extract family name from author field",
            })
            continue

        citation_key = make_citation_key(family, year)
        if citation_key in seen_keys:
            # Disambiguate with the bibtex key suffix (collision uncommon at toy scale)
            rejections.append({
                "bibtex_key": bib_key,
                "reason": f"duplicate citation_key {citation_key!r} (already seen)",
            })
            continue
        seen_keys.add(citation_key)

        doi = fields.get("doi")
        url = fields.get("url")
        if doi:
            source_pointer = f"doi:{doi}"
        elif url:
            source_pointer = url
        else:
            source_pointer = f"bibtex:{bib_key}"

        entry = {
            "citation_key": citation_key,
            "family": family,
            "year": year,
            "title": title,
            "source_pointer": source_pointer,
            "obtained_via": f"{ADAPTER_NAME}@{ADAPTER_VERSION}",
            "obtained_at": timestamp,
        }
        if doi:
            entry["doi"] = doi
        if fields.get("journal") or fields.get("booktitle"):
            entry["venue"] = fields.get("journal") or fields.get("booktitle")

        entries.append(entry)

    return entries, rejections


# -- Validation -------------------------------------------------------------

def validate_entry(entry: dict) -> list[str]:
    schema = json.loads(SCHEMA_PATH.read_text())
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    return [e.message for e in validator.iter_errors(entry)]


# -- CLI --------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--passport", required=True)
    ap.add_argument("--rejection-log", required=True)
    args = ap.parse_args()

    text = Path(args.input).read_text()
    entries, rejections = parse_bibtex(text)

    # Validate; entries that fail schema → moved to rejection log.
    valid_entries = []
    for e in entries:
        errs = validate_entry(e)
        if errs:
            rejections.append({
                "bibtex_key": e["citation_key"],
                "reason": f"schema validation failed: {errs[0]}",
            })
        else:
            valid_entries.append(e)

    write_passport(args.passport, valid_entries)
    write_rejection_log(args.rejection_log, rejections)
    print(
        f"adapted {len(valid_entries)} entr(ies); rejected {len(rejections)} — "
        f"passport={args.passport}, log={args.rejection_log}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
