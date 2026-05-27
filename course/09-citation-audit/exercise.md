# Exercise — Three-layer parsing + L3 audit

## Goal

A working three-layer citation parser + an LLM-as-judge stub + an audit aggregator that flags HIGH-WARN classes.

## Steps

### 1. The citation marker syntax

A citation in a draft looks like:

```markdown
... claim text <!--ref:slug--><!--anchor:<kind>:<value>-->.
```

Where `<kind>` ∈ `{quote, page, section, paragraph, none}` and `<value>` is URL-encoded (for quotes).

### 2. The parser

`mini-ars/scripts/three_layer.py:extract_citations(draft: str) -> list[Citation]` where:

```python
@dataclass
class Citation:
    claim_text: str            # sentence containing the citation
    ref_slug: str
    anchor_kind: str
    anchor_value: str
```

Edge cases:
- A `<!--ref-->` without a following `<!--anchor-->` → emit ANCHORLESS (anchor_kind="none", anchor_value="").
- A sentence with multiple citations → emit one Citation per citation.

### 3. The judge

`mini-ars/scripts/judge.py:judge(claim_text: str, source_text: str) -> str` — returns one of `SUPPORTED`, `UNSUPPORTED`, `AMBIGUOUS`, `RETRIEVAL_FAILED`.

Deterministic mock heuristics:
- If `source_text` is empty / None → `RETRIEVAL_FAILED`.
- Compute keyword overlap between claim and source (>=4-char words, lowercased, stop-words excluded).
- Overlap ratio >= 0.30 → `SUPPORTED`.
- Overlap ratio 0.10–0.30 → `AMBIGUOUS`.
- Overlap ratio < 0.10 → `UNSUPPORTED`.

### 4. The audit aggregator

`mini-ars/scripts/claim_audit.py:audit(draft: str, source_corpus: dict[str, str]) -> dict`:

1. Extract all citations from the draft.
2. For each citation: look up `source_corpus[ref_slug]`. If missing → judgment=`UNSUPPORTED`, class=`FABRICATED-REFERENCE`.
3. If anchor_kind=`none` → class=`ANCHORLESS`.
4. Else: fetch the source excerpt around the anchor (mock: substring search) → invoke `judge(claim, excerpt)`.
5. Emit a `claim_audit_results[]` aggregate.
6. Compute HIGH-WARN list.

### 5. The schema

`mini-ars/contracts/claim_audit_result.schema.json` — simplified version of the real one. Required: `claim_id`, `ref_slug`, `anchor_kind`, `anchor_value`, `judgment`, `defect_class`. Enum for each.

### 6. Fixture corpus

`mini-ars/tests/fixtures/audit_corpus/`:
- `draft_supported.md` — citation whose source genuinely supports the claim.
- `draft_unsupported.md` — citation whose source contradicts the claim.
- `draft_ambiguous.md` — partial overlap.
- `draft_anchorless.md` — no anchor.
- `draft_fabricated.md` — ref_slug not in corpus.
- `sources.yaml` — the source corpus.

### 7. Tests

Each fixture → expected judgment + expected HIGH-WARN class.

## Validation

```bash
python solution/scripts/claim_audit.py --draft solution/tests/fixtures/audit_corpus/draft_unsupported.md \
                                       --sources solution/tests/fixtures/audit_corpus/sources.yaml
# → prints the audit result + HIGH-WARN list
```

## Stretch

Add an INV-1 lint to the audit aggregate: every `ref_slug` must appear at least once in `sources` (else flag FABRICATED-REFERENCE). Compare your implementation against `scripts/check_claim_audit_consistency.py:INV-15` in real ARS.

## Definition of done

- All 5 fixtures produce the expected verdict.
- ANCHORLESS and FABRICATED-REFERENCE are distinct HIGH-WARN classes.
- A draft with no HIGH-WARN passes; any HIGH-WARN refuses.
