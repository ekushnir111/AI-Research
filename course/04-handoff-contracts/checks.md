# Quick checks — Module 04

## 1. Why does ARS keep both `shared/handoff_schemas.md` (Markdown tables) AND `shared/contracts/*.schema.json` (JSON Schema)?

<details>
<summary>Answer</summary>

Two audiences, two formats. The Markdown layer is read by humans (in PRs, in code review, in design docs) and by the LLM (as part of agent reference material). The JSON Schema layer is read by tooling (`jsonschema`, CI lints). The Markdown layer lets you write prose explanation, examples, producer/consumer pointers, and design rationale — all things JSON Schema can't express. The JSON Schema layer enforces. Together they form a complete contract.
</details>

## 2. What's the rule for deciding whether a constraint lives in JSON Schema or in a Python lint?

<details>
<summary>Answer</summary>

If the constraint is **local to a single field or a fixed structural shape**, put it in JSON Schema (`pattern`, `enum`, `minItems`, `additionalProperties: false`). If the constraint is **relational** — referencing other fields, aggregating across array entries, or computing derived values — put it in a Python lint. The `claim_audit_result.schema.json` top-level description spells out exactly this division: "Cross-field invariants INV-1..INV-18 are lint-enforced in `scripts/check_claim_audit_consistency.py` — JSON Schema cannot express the conditional matrix relating (judgment, audit_status, defect_stage, ref_retrieval_method)."
</details>

## 3. Why `additionalProperties: false`?

<details>
<summary>Answer</summary>

To catch typos at validation time. Without it, a producer agent that writes `"claim_idi": "C-001"` (typo) instead of `"claim_id"` produces a valid JSON document that silently misses the required field — except the schema with `required: ["claim_id"]` *would* catch that. The deeper reason: `additionalProperties: false` makes the contract closed. If you want to add a field later, you bump the schema version. The lack of openness is the whole point — the schema captures every legitimate field as a deliberate decision.
</details>

## 4. The `parse_research_brief.py` parser is fragile by design. Why?

<details>
<summary>Answer</summary>

The parser refuses ambiguous input — it requires the exact Markdown shape the agent's Output Schema promised. If the agent ever drifts from that shape, the parser raises immediately. That's the correct behavior: we want to fail at the producer (the agent), not silently coerce broken output into structured form. A liberal parser would hide drift; a strict parser makes drift loud.
</details>

## 5. ARS does not use Pydantic. Why?

<details>
<summary>Answer</summary>

Three reasons. (1) JSON Schema is portable — adapters can be written in any language as long as their output validates, and the schema files themselves are usable by external tooling. Pydantic is Python-only. (2) The schemas are read by both code *and* the LLM (in agent prompts that reference the schema shape). Pydantic class definitions don't read well in prose context. (3) Pydantic adds a dependency without buying anything you can't already get from `jsonschema` + a thin parsing layer. The ARS choice trades a tiny syntactic convenience for portability and prompt-readability.
</details>
