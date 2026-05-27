#!/usr/bin/env python3
"""claim_audit.py — Module 09 L3 claim-ref alignment audit.

For each citation in the draft:
  1. Look up the source by ref_slug.
  2. If missing → defect_class = FABRICATED-REFERENCE.
  3. If anchor_kind == 'none' → defect_class = ANCHORLESS.
  4. Else: extract excerpt at anchor; invoke judge.
  5. Map judgment → defect_class.

Emits a list of claim_audit_results dicts. Prints HIGH-WARN summary.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from three_layer import extract_citations, Citation  # noqa: E402
from judge import judge  # noqa: E402

SCHEMA_PATH = HERE.parent / "contracts" / "claim_audit_result.schema.json"

HIGH_WARN_CLASSES = {"CLAIM-NOT-SUPPORTED", "ANCHORLESS", "FABRICATED-REFERENCE"}


def _excerpt(source_text: str, kind: str, value: str) -> str | None:
    """Return the source excerpt indicated by the anchor.

    Mock: for quote anchors, returns the substring of source_text around the
    quoted value (case-insensitive). For page/section/paragraph anchors, returns
    the full source text (toy version). For 'none' kind, returns None.
    """
    if kind == "none":
        return None
    if not source_text:
        return None
    if kind == "quote" and value:
        idx = source_text.lower().find(value.lower())
        if idx < 0:
            # Couldn't find the quote in the source — retrieval failed.
            return None
        return source_text[max(0, idx - 100): idx + len(value) + 100]
    return source_text  # page/section/paragraph: return whole source


def _judgment_to_defect(judgment: str) -> str:
    return {
        "SUPPORTED": "OK",
        "UNSUPPORTED": "CLAIM-NOT-SUPPORTED",
        "AMBIGUOUS": "OK",  # ambiguous is LOW-WARN; not HIGH
        "RETRIEVAL_FAILED": "RETRIEVAL_FAILED",
    }[judgment]


def audit(draft: str, sources: dict[str, str]) -> list[dict]:
    """Run the audit. Returns a list of claim_audit_result dicts."""
    results: list[dict] = []
    citations = extract_citations(draft)
    schema = json.loads(SCHEMA_PATH.read_text())
    validator = Draft202012Validator(schema, format_checker=FormatChecker())

    for i, cite in enumerate(citations, start=1):
        claim_id = f"C-{i:03d}"
        if cite.ref_slug not in sources:
            entry = {
                "claim_id": claim_id,
                "claim_text": cite.claim_text,
                "ref_slug": cite.ref_slug,
                "anchor_kind": cite.anchor_kind,
                "anchor_value": cite.anchor_value,
                "judgment": "UNSUPPORTED",
                "defect_class": "FABRICATED-REFERENCE",
            }
        elif cite.anchor_kind == "none":
            entry = {
                "claim_id": claim_id,
                "claim_text": cite.claim_text,
                "ref_slug": cite.ref_slug,
                "anchor_kind": "none",
                "anchor_value": "",
                "judgment": "UNSUPPORTED",
                "defect_class": "ANCHORLESS",
            }
        else:
            excerpt = _excerpt(sources[cite.ref_slug], cite.anchor_kind, cite.anchor_value)
            judgment = judge(cite.claim_text, excerpt)
            entry = {
                "claim_id": claim_id,
                "claim_text": cite.claim_text,
                "ref_slug": cite.ref_slug,
                "anchor_kind": cite.anchor_kind,
                "anchor_value": cite.anchor_value,
                "judgment": judgment,
                "defect_class": _judgment_to_defect(judgment),
            }
        validator.validate(entry)
        results.append(entry)
    return results


def high_warn_summary(results: list[dict]) -> list[dict]:
    return [r for r in results if r["defect_class"] in HIGH_WARN_CLASSES]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--draft", required=True)
    ap.add_argument("--sources", required=True)
    args = ap.parse_args()

    draft = Path(args.draft).read_text()
    sources = yaml.safe_load(Path(args.sources).read_text())
    results = audit(draft, sources)
    high = high_warn_summary(results)
    print(f"audited {len(results)} citations; {len(high)} HIGH-WARN")
    for r in results:
        print(f"  {r['claim_id']}  {r['ref_slug']:<20} {r['judgment']:<18} {r['defect_class']}")
    return 1 if high else 0


if __name__ == "__main__":
    sys.exit(main())
