# Academic Research Skills — Build-It-From-Scratch Course

> A 4-week, 14-module course that teaches the architecture of [`Imbad0202/academic-research-skills`](https://github.com/Imbad0202/academic-research-skills) by **rebuilding a miniature version of it from the ground up**. By the end you will have a working Claude Code plugin in the same shape as ARS — and the conceptual toolkit to extend ARS itself.

## Audience

Intermediate AI builders. Assumed background:
- Comfortable with Python (3.10+), the shell, and Markdown.
- Has used an LLM API at least once and understands the prompt-completion loop.
- Familiar with JSON Schema, YAML, and at least one test framework (pytest preferred).
- *Not* assumed: prior experience with Claude Code, agents, RAG systems, or academic publishing workflows.

## Outcome

After completing the course, a learner will be able to:

1. **Author** a Claude Code skill from scratch — SKILL.md frontmatter, trigger keywords, modes, agent dispatch.
2. **Design** a multi-agent pipeline with strict Phase Boundaries and a typed handoff contract.
3. **Implement** the honesty primitives ARS uses: concession threshold, three-layer citation emission, claim-ref alignment audit, anti-leakage.
4. **Build** a Material Passport — a versioned, resumeable state object that crosses session boundaries.
5. **Package** a plugin: marketplace + slash commands + SessionStart hooks.
6. **Apply** the same architecture to a *different* domain (capstone).

## Depth bias

Balanced: tours every part of ARS, with deep dives on the three highest-value subsystems — **handoff contracts**, **integrity gates**, and **the Material Passport**.

## Time budget

~30–40 hours total over 4 weeks. ~2–3 hours per module + ~6 hours for the capstone.

## Course conventions

- Every walkthrough cites `path/to/file:LINE` from the real ARS repo.
- Every exercise ships with `tests/` (pytest) so you can run `make check` and verify.
- Diagrams are Mermaid.
- Modules build a parallel toy project called **`mini-ars`** that mirrors ARS structure at ~10% scale.
- Each module ends with 3–5 quick-check questions (answers behind `<details>` tags).

---

## Progression at a glance

```mermaid
flowchart TD
    M0[00-setup] --> M1
    M1[01-hello-skill<br/>SKILL.md from scratch] --> M2
    M2[02-prompt-as-code<br/>your first agent] --> M3
    M3[03-modes-and-spectrum<br/>fidelity vs originality] --> M4
    M4[04-handoff-contracts<br/>schemas before agents] --> M5
    M5[05-multi-agent-pipeline<br/>three agents in a row] --> M6
    M6[06-quality-gates<br/>machine + human ack] --> M7
    M7[07-failure-mode-checklist<br/>7-mode audit] --> M8
    M8[08-devils-advocate<br/>concession threshold] --> M9
    M9[09-citation-audit<br/>3-layer emission + L3 audit] --> M10
    M10[10-material-passport<br/>state across sessions] --> M11
    M11[11-adapters<br/>literature_corpus input port] --> M12
    M12[12-plugin-packaging<br/>marketplace + commands + hooks] --> M13
    M13[13-orchestrator<br/>10-stage state machine] --> CAP
    CAP[Capstone<br/>port mini-ars to a new domain]

    classDef week1 fill:#e6f4ff,stroke:#1677ff
    classDef week2 fill:#f6ffed,stroke:#52c41a
    classDef week3 fill:#fff7e6,stroke:#fa8c16
    classDef week4 fill:#f9f0ff,stroke:#722ed1
    classDef cap fill:#fff1f0,stroke:#cf1322,stroke-width:2px

    class M0,M1,M2,M3 week1
    class M4,M5,M6 week2
    class M7,M8,M9 week3
    class M10,M11,M12,M13 week4
    class CAP cap
```

---

## Week 1 — Foundations (one skill, one agent, one mode)

### Module 00 — Setup
- **Time:** 30 min
- **Goal:** Working Claude Code install, ARS cloned, repo lint suite running locally.
- **Deliverables:** A confirmed `pytest` run on a clean ARS checkout; a `mini-ars/` folder scaffold.
- **Files touched:** `requirements-dev.txt`, `conftest.py`.

### Module 01 — Hello Skill
- **Time:** 2 h
- **Concept:** A skill is a single `SKILL.md` with YAML frontmatter. Claude Code routes to it by matching the `description`'s trigger keywords against the user's message.
- **Walkthrough:** `deep-research/SKILL.md:1-50` — frontmatter, description, trigger keyword table.
- **Exercise:** Write `mini-ars/research-brief/SKILL.md` that triggers on "give me a research brief on X" and prints a placeholder.
- **Test:** `tests/test_skill_frontmatter.py` validates required keys + `data_access_level` enum.

### Module 02 — Prompt-as-Code: Your First Agent
- **Time:** 3 h
- **Concept:** An agent is a single Markdown file under `agents/`. It encodes a role, principles, a process, and an output schema. The "API" is Markdown all the way down.
- **Walkthrough:** `deep-research/agents/research_question_agent.md:1-80` — Role / Phase Boundary / Core Principles / Process / Anti-Patterns.
- **Exercise:** Implement `mini-ars/research-brief/agents/topic_scoper_agent.md` that takes a vague topic and emits a scoped research question using a simplified FINER framework.
- **Test:** Schema check — the agent's output section conforms to a minimal `rq_brief.schema.json` you write alongside it.

### Module 03 — Modes and the Fidelity ↔ Originality Spectrum
- **Time:** 2 h
- **Concept:** A single skill has many modes; modes sit on a fidelity-originality axis (Lu et al. 2026). Template-heavy modes are reproducible; template-light modes leave room for exploration.
- **Walkthrough:** `MODE_REGISTRY.md`, `shared/mode_spectrum.md`, and the 7 modes in `deep-research/SKILL.md`.
- **Exercise:** Add two modes to `mini-ars/research-brief`: a Fidelity `quick` mode (fixed 3-section output) and an Originality `socratic` mode (5 questions, no template).
- **Test:** A linter that confirms each mode has the required frontmatter fields and the spectrum table entry.

---

## Week 2 — Contracts and orchestration

### Module 04 — Handoff Contracts (schemas before agents)
- **Time:** 3 h
- **Concept:** Multi-agent pipelines fail at the handoff. ARS solves this by writing the schema *first* and treating every agent as a producer/consumer of typed artifacts.
- **Walkthrough:** `shared/handoff_schemas.md` Schemas 1–3 + `shared/contracts/passport/literature_corpus_entry.schema.json`.
- **Exercise:** Write `mini-ars/contracts/rq_brief.schema.json` (JSON Schema draft 2020-12) for your `topic_scoper_agent` output. Update the agent to emit conformant output.
- **Test:** `jsonschema` validation in pytest; a deliberate corruption case must fail.

### Module 05 — Multi-Agent Pipeline (three agents in a row)
- **Time:** 4 h
- **Concept:** Add two more agents — a `bibliography_agent` (mocked) and a `synthesis_agent`. The pipeline is the *composition*: agent N reads agent N-1's contract-conformant output.
- **Walkthrough:** `deep-research/agents/research_architect_agent.md`, `bibliography_agent.md`, `synthesis_agent.md`. Pay attention to the Phase Boundary clauses (v3.9.2).
- **Exercise:** Build `mini-ars/research-brief/run_pipeline.py` — a tiny dispatcher that runs the 3 agents in order and emits intermediate artifacts to `phaseN_*/` directories.
- **Test:** Pipeline runs end-to-end on a fixture topic; each phase output validates against its schema.

### Module 06 — Quality Gates (machine + human ack)
- **Time:** 3 h
- **Concept:** Quality is not asked for; it is *gated*. Two classes of gate: decision-heavy (user chooses) and integrity (machine verifies, user acknowledges). The integrity gate is the unique architectural idea — see `docs/ARCHITECTURE.md` §1 + §7.
- **Walkthrough:** `academic-pipeline/agents/integrity_verification_agent.md:1-80`, the 7-mode failure checklist in `academic-pipeline/references/ai_research_failure_modes.md`.
- **Exercise:** Add a `mini-ars/gates/integrity_gate.py` that runs a 3-mode subset of the checklist on your pipeline output and emits a Markdown `integrity_report.md`. Pipeline halts unless the user prints `ACK`.
- **Test:** Inject a planted citation hallucination; gate must catch it. Inject nothing; gate must pass.

---

## Week 3 — Honesty primitives (the differentiator)

### Module 07 — The 7-Mode Failure Checklist
- **Time:** 3 h
- **Concept:** The 7 failure modes (M1–M7) inherited from Lu et al. 2026's analysis of *The AI Scientist*. Each mode has a detection strategy; together they form the canonical Stage 2.5 / 4.5 audit.
- **Walkthrough:** `academic-pipeline/references/ai_research_failure_modes.md` (canonical order); the matrix in `docs/ARCHITECTURE.md` §3 Stage 2.5 row.
- **Exercise:** Extend `integrity_gate.py` to cover all 7 modes; for M2 (hallucinated citation), wire it to a real `WebSearch` lookup (or a mock test double if you don't have the API).
- **Test:** A fixture corpus with 1 fabricated cite + 1 real cite; the gate must flag exactly 1.

### Module 08 — Devil's Advocate and the Concession Threshold
- **Time:** 3 h
- **Concept:** Sycophancy is the default LLM failure mode. ARS counters it with a forced score-then-respond protocol: the DA scores every user rebuttal 1–5; concessions are forbidden below 4.
- **Walkthrough:** `deep-research/agents/devils_advocate_agent.md`, README v3.0 optimizations section (the *frame-lock + sycophancy + intent misdetection* discovery).
- **Exercise:** Add `mini-ars/research-brief/agents/devils_advocate_agent.md` with the score-then-respond protocol. Build a smoke test that pushes back on a DA verdict and confirms the DA scores ≤3 before holding position.
- **Test:** A deterministic "rebuttal corpus" of 10 items (5 strong, 5 weak) — DA should concede ≤5 times across the 10.

### Module 09 — Citation Audit (3-layer emission + L3 alignment)
- **Time:** 4 h
- **Concept:** The big one. Citations carry three layers: `<!--ref:slug-->` (the source), `<!--anchor:<kind>:<value>-->` (the locator), and the surface text (the prose). The L3 audit takes a sample of citations, fetches the source at the anchor, and asks an LLM-as-judge whether the claim is actually supported.
- **Walkthrough:** `academic-pipeline/agents/claim_ref_alignment_audit_agent.md` + `shared/contracts/passport/claim_audit_result.schema.json` + the 8-row finalizer matrix.
- **Exercise:** Implement `mini-ars/audit/three_layer.py` — parse a draft, extract `(claim, ref, anchor)` triples, validate the anchor against a corpus of fixtures, emit a `claim_audit_result.yaml`.
- **Test:** 4 fixture cases: SUPPORTED, UNSUPPORTED, AMBIGUOUS, RETRIEVAL_FAILED. The audit must produce the correct judgment for each.

---

## Week 4 — Orchestration, scale, distribution

### Module 10 — The Material Passport (state across sessions)
- **Time:** 3 h
- **Concept:** The passport is the single state object that crosses every stage and survives session boundaries. Append-only `reset_boundary[]` ledger; `resume_from_passport=<hash>` lets a fresh Claude session pick up where the last one left off.
- **Walkthrough:** `academic-pipeline/references/passport_as_reset_boundary.md`, `shared/contracts/passport/reset_ledger_entry.schema.json`, the resume mode contract in `pipeline_orchestrator_agent.md`.
- **Exercise:** Build `mini-ars/passport/passport.py` — a CLI that opens a passport, validates the schema, appends a boundary entry on `commit`, and refuses double-resume on `resume`.
- **Test:** Round-trip an emit + resume; assert the ledger contains one `kind: boundary` + one `kind: resume`. Attempt a second resume; assert hard error.

### Module 11 — Adapters (the input port)
- **Time:** 2 h
- **Concept:** Skills should be open at the edges. ARS adapters consume external corpora (folder of PDFs, Zotero, Obsidian) and emit passport-conformant `literature_corpus[]`. Adapters are *language-neutral* — any language works as long as the output passes schema validation.
- **Walkthrough:** `scripts/adapters/folder_scan.py:1-80`, `scripts/adapters/_common.py`, `academic-pipeline/references/literature_corpus_consumers.md`.
- **Exercise:** Write `mini-ars/adapters/bibtex_adapter.py` — consumes a `.bib` file and emits `literature_corpus[]` entries. Adopt the 4 Iron Rules for downstream consumers.
- **Test:** A `references.bib` fixture with 5 entries → 5 passport entries with valid `citation_key`, `family`, `year`.

### Module 12 — Plugin Packaging
- **Time:** 3 h
- **Concept:** Once the skills work, package them for distribution. Marketplace + plugin manifest + slash commands + a SessionStart hook that announces the plugin on load.
- **Walkthrough:** `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `commands/ars-full.md`, `hooks/hooks.json`, `scripts/announce-ars-loaded.sh`.
- **Exercise:** Package `mini-ars` as a plugin: add `.claude-plugin/`, a `commands/mini-brief.md` slash command (with `model: sonnet` frontmatter), and an announce hook.
- **Test:** Static check that the plugin manifest validates and all referenced files exist.

### Module 13 — Orchestrator (the 10-stage state machine, miniature)
- **Time:** 4 h
- **Concept:** The orchestrator is the lightest part of ARS — it does no substantive work. It only detects intent, recommends modes, dispatches skills, manages transitions, and runs gates. Build a miniature version (3 stages: RESEARCH → WRITE → INTEGRITY).
- **Walkthrough:** `academic-pipeline/agents/pipeline_orchestrator_agent.md:1-80`, the `pipeline_state_machine.md` reference, the routing table in §1.
- **Exercise:** Write `mini-ars/orchestrator/orchestrator.py` — a state machine with intent detection (regex-based), per-stage dispatch, passport append on each transition, and integrity gate at the WRITE→FINALIZE boundary.
- **Test:** End-to-end: pipeline runs RESEARCH → WRITE → INTEGRITY → FINALIZE on a fixture topic and produces a passport with 4 ledger entries.

---

## Capstone — Port mini-ars to a different domain

- **Time:** 6 h
- **Brief:** Pick a non-academic domain that has a similar shape — many sources of evidence, structured deliverable, integrity-sensitive. Candidates: legal brief preparation, due-diligence reports, security incident post-mortems, grant applications, investigative journalism research.
- **Required:**
  - At least one new skill folder (`<skill>/SKILL.md` + ≥3 agents).
  - At least one new handoff schema, conformant to JSON Schema draft 2020-12.
  - At least one domain-specific integrity check (analogous to the 5-type citation taxonomy).
  - A Material Passport with one new field.
  - A working plugin manifest.
- **Deliverable:** A pull-request-shaped package: README, SKILL.md, agents, tests, mini-ARCHITECTURE.md. Submit by writing a self-review using the ARS-style multi-perspective rubric.

---

## Tooling expectations

By the end of the course you will be comfortable with:

- **Claude Code CLI** + plugin/skill loading
- **JSON Schema draft 2020-12** (validation via `jsonschema[format]`)
- **Mermaid** (architecture + state diagrams)
- **PyYAML / ruamel.yaml** (Material Passport read/write)
- **pytest** (schema + lint + behavioral tests; the ARS pattern)
- **Markdown frontmatter** as a configuration mechanism

## Extras included

- ✅ **Mermaid diagrams** in every module — architecture, flow, state.
- ✅ **Automated pytest tests** for every exercise — `make check` runs the full suite.
- ❌ Lecture/video scripts — *omitted* to keep the deliverable focused; structured speaker notes can be added later if needed.

## What this course does *not* cover

- The full v3.9 cross-index triangulation gate (S2 + OpenAlex + Crossref) — covered conceptually in Module 9, but implementation deferred to optional reading.
- Sprint Contracts / generator-evaluator dual-track (v3.6.6) — referenced in Module 8, full mechanism left as further reading.
- LaTeX/Pandoc output mechanics — out of scope (it's mechanical conversion, not architecture).
- Chinese citation rules — referenced but not exercised.

---

## How to use this syllabus

1. Read `00-repo-map.md` first.
2. Work modules in order — every later module assumes the `mini-ars` scaffolding from earlier modules.
3. Run `make check` at the end of every module.
4. Don't skip the failure-mode modules in Week 3. They're the heart of ARS.

**Approval gate:** Please review this syllabus. Once you confirm — or request edits — I will generate the per-module content (lesson.md + walkthrough.md + exercise.md + solution/ + checks.md for each).
