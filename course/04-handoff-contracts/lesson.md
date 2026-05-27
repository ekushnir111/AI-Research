# Module 04 — Handoff Contracts: Schemas Before Agents

> Time: ~3 hours. Goal: write a JSON Schema for the research brief artifact and validate `topic_scoper_agent` output against it.

## Why schemas first?

Multi-agent pipelines die at the handoff. Agent A produces something close to what Agent B expected. Agent B does its best. Errors compound. Three agents later, the artifact is unrecognizable.

ARS prevents this by writing the schema first:

```mermaid
flowchart LR
    Spec["Spec doc<br/>(human readable)"]
    Schema["JSON Schema<br/>(machine readable)"]
    AgentA["Producer agent<br/>output must validate"]
    AgentB["Consumer agent<br/>input is validated"]
    Lint["CI lint<br/>cross-field invariants"]

    Spec --> Schema
    Schema --> AgentA
    Schema --> AgentB
    Schema --> Lint
    AgentA -- emits --> Artifact
    Artifact["artifact.yaml"] -- validates against --> Schema
    Artifact --> AgentB

    classDef contract fill:#fff7e6,stroke:#fa8c16
    class Schema,Artifact contract
```

The schema becomes the contract both sides write against. The discipline isn't enforced by an interpreter — it's enforced by CI lint that runs `jsonschema` validation on every artifact in `tests/fixtures/`.

## The two-layer pattern in ARS

ARS uses two layers of schema documentation:

### Layer 1: Markdown schemas (`shared/handoff_schemas.md`)

Markdown tables describing 14+ schemas in human terms. Read `shared/handoff_schemas.md:10-100` for Schemas 1–3:

- **Schema 1: RQ Brief** — `research_question_agent` → `intake_agent`. Fields like `research_question`, `sub_questions`, `finer_scores`, `scope`, etc.
- **Schema 2: Bibliography** — `bibliography_agent` → consumers. Source objects with `id`, `doi`, `evidence_tier`, `quality_tier`, `relevance`, `annotation`.
- **Schema 3: Synthesis Report** — `synthesis_agent` → `argument_builder_agent`. Themes, contradictions, gaps.

These exist for humans reading the codebase. They describe shape, intent, examples.

### Layer 2: JSON Schemas (`shared/contracts/`)

The machine-readable counterparts. Examples:

```
shared/contracts/passport/
├── claim_audit_result.schema.json
├── claim_intent_manifest.schema.json
├── citation_provenance.schema.json
├── literature_corpus_entry.schema.json
├── reset_ledger_entry.schema.json
└── ... 13 schemas
shared/contracts/reviewer/full.json
shared/contracts/writer/full.json
shared/contracts/evaluator/full.json
```

Every one of these is a `Draft 2020-12` JSON Schema. They are validated in CI; many have companion lints (`scripts/check_*.py`) that catch *cross-field* invariants JSON Schema can't express.

## Anatomy of a real ARS schema

Open `shared/contracts/passport/claim_audit_result.schema.json:1-40`. The pattern:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://github.com/Imbad0202/academic-research-skills/shared/contracts/passport/claim_audit_result.schema.json",
  "title": "Material Passport Claim Audit Result Entry",
  "description": "One entry in Material Passport Schema 9 claim_audit_results[] aggregate. ...",

  "type": "object",
  "additionalProperties": false,

  "required": [
    "claim_id",
    "scoped_manifest_id",
    "claim_text",
    "ref_slug",
    ...
  ],

  "properties": {
    "claim_id": {
      "type": "string",
      "pattern": "^C-[0-9]{3,}$",
      "description": "Per-claim identifier scoped by scoped_manifest_id..."
    },
    ...
  }
}
```

Key conventions to import into `mini-ars`:

1. **`$schema` and `$id`** — declared explicitly; `$id` lets you reference one schema from another via `$ref`.
2. **`additionalProperties: false`** — closed schemas. Unknown fields are errors. This catches typos at the producer.
3. **`required` list at the top** — the must-have fields, separated from the `properties` block that defines each field's shape.
4. **`description` on every field** — these are read by humans, not by `jsonschema`. They make the schema self-documenting.
5. **Pattern constraints** — IDs are regex-matched (`^C-[0-9]{3,}$`); this catches malformed identifiers at validation time.
6. **Cross-field invariants live in lint, not schema** — `claim_audit_result.schema.json` calls out that "Cross-field invariants INV-1..INV-18 are lint-enforced in `scripts/check_claim_audit_consistency.py` — JSON Schema cannot express the conditional matrix relating (judgment, audit_status, defect_stage, ref_retrieval_method)." Know the limit of your tool.

## When JSON Schema isn't enough

JSON Schema can't express:

- "If field A is `X`, then field B must be `Y` or `Z`" beyond simple `if/then/else`.
- "Field A must equal field B's slug." (Cross-reference.)
- "Across all entries in this array, no two `claim_id`s may collide for the same `scoped_manifest_id`." (Aggregate uniqueness.)

For those, ARS writes a Python lint script (`scripts/check_*.py`) that loads the artifact + the schema, runs JSON Schema validation first, then runs additional checks in Python. The lint is the *real* contract. Schema is just the typed core.

## Common pitfalls

- **Forgetting `additionalProperties: false`.** Open schemas miss typos. Producer types `"claim_idi"` instead of `"claim_id"`; consumer gets `None`; debug session ensues.
- **Putting all constraints in JSON Schema.** Soft constraint logic (length, regex) goes in the schema. Behavioral / relational constraints go in lint. Don't bend Schema syntax to fit relational logic — write Python.
- **Versioning by overwriting.** ARS keeps `$id` URLs stable; schema changes ship with migration scripts (`scripts/migrate_*.py`). Breaking changes get a new schema file.
- **Schema with no fixtures.** A schema you can't dry-run on real examples is a schema nobody trusts. Module 04 ships a fixture corpus alongside the schema.

## What you'll build in this module

- `mini-ars/contracts/research_brief.schema.json` — the JSON Schema for the 3-section output.
- `mini-ars/scripts/check_research_brief.py` — a lint that:
  1. parses the Markdown output emitted by `topic_scoper_agent`,
  2. converts it to a structured dict,
  3. validates against the schema,
  4. runs three Python-level invariants the schema can't express (avg FNR matches the per-dim scores; keyword count is exactly 5; questions are unique).
- `mini-ars/tests/fixtures/` — 4 fixture briefs (1 valid, 3 each-violating-one-rule).
- `mini-ars/tests/test_research_brief.py` — pytest harness.
