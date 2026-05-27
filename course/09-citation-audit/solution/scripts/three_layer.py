"""Three-layer citation parser.

Extracts (claim_text, ref_slug, anchor_kind, anchor_value) tuples from a
draft Markdown document with v3.7.3-style citation markers:

    ... claim sentence <!--ref:slug--><!--anchor:<kind>:<value>-->.

Anchorless citations (no anchor marker) emit anchor_kind="none".
"""
from __future__ import annotations

import re
import urllib.parse
from dataclasses import dataclass


@dataclass
class Citation:
    claim_text: str
    ref_slug: str
    anchor_kind: str
    anchor_value: str


REF_RE = re.compile(r"<!--ref:([a-z0-9_\-]+)-->")
ANCHOR_RE = re.compile(r"<!--anchor:(quote|page|section|paragraph|none):(.*?)-->")
# Sentence boundary: split on `. `, `! `, `? ` followed by capital or end of string.
SENTENCE_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")


def _find_sentence_for(draft: str, pos: int) -> str:
    """Return the sentence containing the character offset `pos`."""
    start = 0
    for m in SENTENCE_RE.finditer(draft):
        if m.end() > pos:
            break
        start = m.end()
    end_match = SENTENCE_RE.search(draft, pos)
    end = end_match.start() if end_match else len(draft)
    sent = draft[start:end].strip()
    # Strip trailing markers so the claim_text is clean prose.
    sent = REF_RE.sub("", sent)
    sent = ANCHOR_RE.sub("", sent)
    return re.sub(r"\s+", " ", sent).strip()


def extract_citations(draft: str) -> list[Citation]:
    """Walk the draft; for each <!--ref--> emit one Citation."""
    citations: list[Citation] = []
    for ref_match in REF_RE.finditer(draft):
        ref_slug = ref_match.group(1)
        ref_end = ref_match.end()
        # Look for an anchor immediately following the ref marker
        # (allowing only whitespace between).
        tail = draft[ref_end : ref_end + 200]
        anchor_match = re.match(r"\s*" + ANCHOR_RE.pattern, tail)
        if anchor_match:
            kind = anchor_match.group(1)
            value = urllib.parse.unquote(anchor_match.group(2)).strip().strip('"')
        else:
            kind = "none"
            value = ""
        claim_text = _find_sentence_for(draft, ref_match.start())
        citations.append(Citation(claim_text, ref_slug, kind, value))
    return citations
