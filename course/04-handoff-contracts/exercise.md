# Exercise — Write the research brief schema + lint

## Goal

Convert the prose Output Schema from Module 02 into a real JSON Schema + lint, with 4 fixture cases.

## Steps

1. **Define the structured shape.** A research brief output, after parsing, is a dict:
   ```python
   {
     "topic": "<string>",
     "candidate_questions": [
       {"id": "Q1", "text": "...", "feasible": 4, "novel": 3, "relevant": 5, "avg": 4.0},
       ...  # exactly 3 entries
     ],
     "keywords": ["...", ...],   # exactly 5
   }
   ```

2. **Write `mini-ars/contracts/research_brief.schema.json`** — JSON Schema draft 2020-12, `additionalProperties: false`, every field has a `description`.

3. **Write `mini-ars/scripts/parse_research_brief.py`** — a tiny Markdown → dict parser. It takes the 3-section text output and produces the structured dict above.

4. **Write `mini-ars/scripts/check_research_brief.py`** — the lint. It:
   - parses the Markdown,
   - validates against the schema (catches shape + enum + pattern violations),
   - runs three Python invariants:
     - `INV-1` average FNR equals the rounded mean of (F, N, R) within 0.05,
     - `INV-2` exactly 5 keywords,
     - `INV-3` no duplicate candidate questions (case-insensitive substring check).

5. **Write four fixtures** at `mini-ars/tests/fixtures/`:
   - `brief_valid.md` — passes everything.
   - `brief_bad_avg.md` — `INV-1` violation.
   - `brief_only_four_keywords.md` — `INV-2` violation.
   - `brief_duplicate_questions.md` — `INV-3` violation.

6. **Write `mini-ars/tests/test_research_brief.py`** — pytest covering all 4 fixtures.

## Validation

Run:
```bash
python solution/scripts/check_research_brief.py \
    solution/tests/fixtures/brief_valid.md
# → OK
python solution/scripts/check_research_brief.py \
    solution/tests/fixtures/brief_bad_avg.md
# → ERROR (INV-1)
```

## Stretch

Add a `$ref` from the candidate-question entry to a separate `candidate_question.schema.json` and confirm the validator dereferences it. This is how the real ARS organizes complex schemas (e.g., `claim_audit_result` references sibling schemas like `claim_intent_manifest` by `$ref`).

## Definition of done

- Schema validates the valid fixture.
- Each invariant is independently testable: removing one violation from a bad fixture makes it pass.
- `pytest solution/tests/test_research_brief.py` passes.
- You can explain to a colleague which constraints belong in schema vs. in lint.
