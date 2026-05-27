# Exercise — Build the 3-agent pipeline

## Goal

A working `mini-ars/run_pipeline.py` that takes a topic string and produces three artifacts in three phase directories, validating each artifact before continuing.

## Steps

### 1. Add two agent Markdown files

- `mini-ars/research-brief/agents/bibliography_strategist_agent.md` — Phase 2 agent. Reads `phase1_scoping/rq_brief.md`; writes `phase2_search/bibliography.yaml`. Output is a list of mock source entries.
- `mini-ars/research-brief/agents/synthesist_agent.md` — Phase 3 agent. Reads phases 1 + 2; writes `phase3_synthesis/synthesis.md`. Output identifies themes, contradictions, and gaps.

Both files use the canonical 9-section template (Module 02). Each includes Phase Boundary, Output Schema, Anti-Patterns.

### 2. Add two schema files

- `mini-ars/contracts/bibliography.schema.json` — array of source entries (`id`, `citation`, `tier`, `relevance`).
- `mini-ars/contracts/synthesis.schema.json` — dict with `themes`, `contradictions`, `gaps`, each a list.

### 3. Add three fixture-driven agents (Python stubs)

In `mini-ars/scripts/agents/`:
- `topic_scoper.py:scope(topic: str) -> dict` (research brief)
- `bibliography_strategist.py:search(brief: dict) -> list[dict]` (mock sources)
- `synthesist.py:synthesize(brief: dict, sources: list[dict]) -> dict`

Keep each ~30 lines. These are *deterministic stand-ins* for live LLM generation — they produce schema-valid output without invoking an LLM.

### 4. Write the dispatcher

`mini-ars/scripts/run_pipeline.py` accepts a topic string and runs:

```
phase1_scoping/   ← topic_scoper output
phase2_search/    ← bibliography_strategist output
phase3_synthesis/ ← synthesist output
```

Between each phase: validate the artifact against its schema. On failure, raise with a clear error and the phase name.

### 5. Tests

`mini-ars/tests/test_pipeline.py` runs the dispatcher on a fixture topic and asserts:

- All three phase directories exist.
- Each artifact validates against its schema.
- An injected schema-violating fixture causes the dispatcher to halt at the correct phase.

## Validation

```bash
python solution/scripts/run_pipeline.py \
    --topic "remote mentorship of early-career engineers" \
    --out solution/.pipeline-run
ls solution/.pipeline-run/
# → phase1_scoping/  phase2_search/  phase3_synthesis/
```

## Stretch

Add a `--dry-run` flag that prints the dispatch plan without executing. (Mirrors real ARS's progress dashboard.)

## Definition of done

- The dispatcher runs end-to-end on a fixture topic.
- Each phase artifact is schema-valid.
- A deliberately broken upstream artifact halts the dispatcher with a clear error.
- `pytest solution/tests/test_pipeline.py` passes.
