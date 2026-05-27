# Walkthrough — How `deep-research` chains its 13 agents

A tour of the real ARS multi-agent pipeline.

## The skill's body declares the dispatch

`deep-research/SKILL.md:230-300` (the "Execution flow" section) lays out the phases:

```markdown
1. Scoping — Research question + methodology blueprint
   - research_question_agent
   - research_architect_agent

2. Investigation — Systematic literature search + source verification
   - bibliography_agent (with optional corpus reader)
   - source_verification_agent

3. Analysis — Cross-source synthesis + bias check
   - synthesis_agent
   - meta_analysis_agent (optional)
   - risk_of_bias_agent

4. Composition — Full APA 7.0 report
   - report_compiler_agent

5. Review — Editorial + ethics + vulnerability scan
   - editor_in_chief_agent
   - devils_advocate_agent
   - ethics_review_agent

6. Revision — Final polished report
```

Three things to internalize:

- **Phases are named**, not numbered alone. "Scoping", "Investigation", etc. — every Phase Boundary block refers to a phase by name.
- **Most phases have multiple agents.** The phase is a unit of work; the agents are concurrent sub-units. Where possible they run in parallel (real ARS does this for Stage 2 of academic-paper — `literature_strategist` and `visualization_agent` parallelize after the outline lands).
- **The dispatch list is human-readable.** The reader can scan it in 30 seconds and understand the shape of execution.

## Each agent declares its Phase Boundary

Open `deep-research/agents/bibliography_agent.md` and look at the Phase Boundary section. It will say something like:

> You are a single-phase agent assigned to **Phase 2 (Investigation)**.
> You MAY READ files in `phase1_*/` and `phase2_*/`.
> You MUST NOT WRITE files in `phase{M}_*/` directories where M ≠ 2.

Then look at `synthesis_agent.md`:

> You are a single-phase agent assigned to **Phase 3 (Analysis)**.
> You MAY READ files in `phase1_*/`, `phase2_*/`, and `phase3_*/`.

The pattern: **read your own phase + all upstream; write your own phase only**. It's a monotonic dependency, exactly like a topological sort of the pipeline.

## The handoff schemas glue the pipeline together

`shared/handoff_schemas.md:10-200` defines:

- Schema 1: RQ Brief — `research_question_agent` → `intake_agent` / `bibliography_agent`
- Schema 2: Bibliography — `bibliography_agent` → `synthesis_agent` / `literature_strategist_agent`
- Schema 3: Synthesis Report — `synthesis_agent` → `argument_builder_agent` / `report_compiler_agent`

Each schema is annotated with explicit Producer/Consumer markers. When `bibliography_agent` runs, it knows its output must satisfy Schema 2. When `synthesis_agent` runs, it knows its input *will* satisfy Schema 2 (because the orchestrator validates between phases). The agents never have to assume — the schemas are the assumption.

## What the orchestrator actually does

Read `academic-pipeline/agents/pipeline_orchestrator_agent.md:1-100`. The core capabilities:

1. **Intent Detection** — keyword/regex → entry stage.
2. **Material Detection** — does the user have a paper already? Bibliography? Reviewer comments?
3. **Mid-entry routing rules** — "user brings a paper and requests 'review' → go to Stage 2.5 (INTEGRITY) first, then Stage 3."
4. **Mode recommendation** — for each stage, pick a mode based on user signal.
5. **Dispatch** — invoke the appropriate skill.
6. **Transition** — wait for the user-confirmation checkpoint.
7. **Track** — record progress (in Material Passport, Module 10).

For `mini-ars` we collapse 1–3 into "regex-parse the user input." We collapse 4 into "use whatever mode the user said." We focus on 5–7.

## Parallelization (preview)

Real ARS does Stage 2 parallelization (`academic-paper/SKILL.md` Phase 1 + visualization_agent). The pattern: after the outline lands (sequential), Phase 1 (literature search) and visualization (figure generation) run concurrently, then `draft_writer_agent` waits for both.

For `mini-ars` we keep everything sequential. Parallelization is an optimization, not a correctness property — your pipeline must work sequentially first.

## What we leave out

Real ARS has:

- Cross-model verification (`ARS_CROSS_MODEL=1`) — invoke a second model for spot-checking.
- Score trajectory tracking — record per-rubric-dimension scores across revisions to catch regression.
- Collaboration depth observer (v3.5.0) — silently scores the user-AI interaction pattern.
- Passport reset boundaries (v3.6.3) — checkpoint hashes that let a fresh session resume.

These are Week 4 material (Module 10–13). For now, focus on the three-agent sequential pipeline and the validation-between-steps loop.
