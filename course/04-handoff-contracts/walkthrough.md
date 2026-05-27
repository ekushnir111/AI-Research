# Walkthrough — Three real ARS contracts

A tour of three schemas in the real repo. Pair with the files open.

## File 1: `shared/handoff_schemas.md` (Schema 1: RQ Brief)

Lines 14–60. The Markdown-layer schema. Tables of:

| Field | Type | Description |
|---|---|---|
| `research_question` | string | The finalized research question |
| `sub_questions` | list[string] | 2-5 decomposed sub-questions |
| `finer_scores` | object | `{feasible: 1-10, ...}` |
| `scope` | object | `{in_scope, out_of_scope, domain, ...}` |
| ... | ... | ... |

Then an `## Example` block with a real worked instance. This is what a *consumer agent* reads: the example tells the LLM what valid output looks like. The table tells it which fields are required.

ARS schemas never appear in production *only* as JSON. The Markdown layer is the documentation; the JSON layer is the enforcement.

## File 2: `shared/contracts/passport/literature_corpus_entry.schema.json`

This is the input-port schema for the corpus adapters (Module 11). Open it next to `scripts/adapters/folder_scan.py`.

Two things to notice:

- **`$id` is a URL** pointing into the GitHub repo. This makes the schema discoverable by `$ref` and by external tooling.
- **`description` fields are extensive** — every property has a paragraph. Schemas are documentation as much as validation.

Skim the `properties` block to internalize: `citation_key`, `family`, `year`, `title`, `source_pointer`, `obtained_via`, `obtained_at`, `contamination_signals`. The last one (`contamination_signals`) is what v3.7.3 added — an optional sub-object that the producer (`bibliography_agent`) populates if it can.

The pattern: **optional fields with semantic meaning are fine in JSON Schema**. The constraint "if `contamination_signals` is present, it must conform to sub-shape X" is expressed via a nested `properties` block + `required` inside `contamination_signals`.

## File 3: `shared/contracts/passport/claim_audit_result.schema.json`

The most intricate schema in the repo. v3.8.0 added it; v3.8.2 hardened it.

Open and look at:

- **The top-level `description`** (lines 4–6) — names every cross-field invariant the schema can't express (`INV-1..INV-18`) and points at the lint that does. This is the *honesty primitive at the schema layer* — telling the reader where the schema stops.
- **`enum` fields** (`judgment`, `audit_status`, `defect_stage`) — closed sets. The agent cannot invent a new judgment label.
- **`pattern` fields** (`claim_id: ^C-[0-9]{3,}$`, `scoped_manifest_id: ^M-[0-9]{4}-[0-9]{2}-[0-9]{2}T...`) — IDs are typed by regex.

If you ever wondered what an "enterprise-grade" LLM artifact contract looks like — this is it. It's enforced from three sides: JSON Schema for shape, Python lint for invariants, prompt-level IRON RULEs in `claim_ref_alignment_audit_agent.md` for behavior.

## The producer/consumer pattern

`shared/handoff_schemas.md:10-12` opens every schema with:

```markdown
**Producer**: `deep-research/research_question_agent` | `deep-research/socratic_mentor_agent`
**Consumer**: `deep-research/research_architect_agent` | `academic-paper/intake_agent`
```

Two lines. Tells you exactly which agents emit and consume. When you write your own schemas in `mini-ars`, keep this header. It's the cheapest cross-reference you can offer your future self.

## What ARS does *not* do

It does not use Pydantic or attrs. It uses JSON Schema directly because:

- The schemas are read by both Python tooling (`jsonschema`) and the LLM (in agent prompts).
- JSON Schema is portable across languages — adapters can be written in any language as long as their output validates.
- Pydantic adds a Python-only dependency without buying anything the schema doesn't already give you for free.

This is a deliberate choice. Don't reach for an ORM where a schema will do.
