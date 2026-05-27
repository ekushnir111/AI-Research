# 00 — Repo Map: Academic Research Skills (ARS)

> Synthesis of the [`Imbad0202/academic-research-skills`](https://github.com/Imbad0202/academic-research-skills) repository at v3.9.4.2 (2026-05-19). This document is the reference baseline for the rest of the course — every later module cites files from this map.

---

## 1. What is this repo, really?

ARS is **not** a Python application. It is a **prompt-as-code** distribution: a Claude Code plugin made up of four cooperating *skills*, where every skill is a folder of Markdown files that Claude reads and executes as instructions.

The shape it ships in:

```
academic-research-skills/             ← the plugin
├── .claude-plugin/                   ← plugin manifest + marketplace entry
├── commands/                         ← 13 /ars-* slash commands
├── hooks/                            ← SessionStart announce hook
├── agents/                           ← 3 symlinked agent prompts
├── skills/                           ← symlinks to the 4 skill dirs
│
├── deep-research/                    ← Skill 1: research methodology
├── academic-paper/                   ← Skill 2: paper writing
├── academic-paper-reviewer/          ← Skill 3: peer review
├── academic-pipeline/                ← Skill 4: orchestrator
│
├── shared/                           ← cross-skill contracts + protocols
├── scripts/                          ← CI lints + adapters + audit tools (Python)
├── tests/                            ← pytest fixtures + regression suite
├── docs/                             ← ARCHITECTURE.md, design specs, migrations
└── examples/                         ← real pipeline output + compliance fixtures
```

Each of the four skills follows the same internal shape:

```
<skill>/
├── SKILL.md                          ← entry point: frontmatter + triggers + modes
├── agents/                           ← one Markdown file per agent role
├── references/                       ← protocols, glossaries, rubrics
├── templates/                        ← output skeletons (APA, IMRaD, etc.)
└── examples/                         ← worked examples
```

So the artifact you ship is text, not bytecode — but it's text under a strict contract.

---

## 2. The four skills

| Skill | Version | Agents | Modes | Data level | Role |
|---|---|---|---|---|---|
| `deep-research` | v2.9.4 | 13 | 7 | `raw` | Research-question formulation → literature search → synthesis |
| `academic-paper` | v3.1.2 | 12 | 10 | `redacted` | Outline → draft → bilingual abstract → citation conversion |
| `academic-paper-reviewer` | v1.9.1 | 7 | 6 | `verified_only` | EIC + 3 reviewers + Devil's Advocate → editorial decision |
| `academic-pipeline` | v3.9.4.2 | 5 | 1 + resume | `verified_only` | Orchestrator: detects intent, dispatches skills, manages 10 stages, runs integrity gates |

The `data_access_level` (`raw` / `redacted` / `verified_only`) is a *declarative* annotation enforced by CI lint (`scripts/check_data_access_level.py`) — not a runtime sandbox. It documents the data-flow expectation that Stage 2.5 / 4.5 integrity gates are the real enforcement points.

---

## 3. The 10-stage pipeline

The orchestrator's state machine — every stage ends in a user-confirmation checkpoint:

```mermaid
flowchart TD
    Start([User input]) --> S1[1. RESEARCH<br/>deep-research]
    S1 --> S2[2. WRITE<br/>academic-paper]
    S2 --> G25{{2.5 INTEGRITY<br/>7-mode failure checklist}}
    G25 -- PASS --> S3[3. REVIEW<br/>academic-paper-reviewer]
    G25 -- FAIL × ≤3 --> S2
    S3 --> D3{Decision}
    D3 -- Accept --> G45
    D3 -- Reject --> End([Done])
    D3 -- Minor/Major --> RC[3→4 Revision Coaching<br/>EIC Socratic, max 8 rounds]
    RC --> S4[4. REVISE<br/>academic-paper]
    S4 --> S3p[3'. RE-REVIEW]
    S3p --> D3p{Decision}
    D3p -- Major --> RS[3'→4' Residual Coaching]
    D3p -- Accept/Minor --> G45
    RS --> S4p[4'. RE-REVISE<br/>content frozen]
    S4p --> G45{{4.5 FINAL INTEGRITY<br/>Mode 2 deep check, 0-tolerance}}
    G45 -- PASS --> S5[5. FINALIZE<br/>MD/DOCX/LaTeX/PDF]
    G45 -- FAIL --> S4p
    S5 --> S6[6. PROCESS SUMMARY] --> End

    classDef gate fill:#fff4e6,stroke:#d48806,stroke-width:2px
    classDef stage fill:#e6f4ff,stroke:#1677ff
    class G25,G45 gate
    class S1,S2,S3,S4,S3p,S4p,S5,S6 stage
```

**Two classes of checkpoint** (see `docs/ARCHITECTURE.md` §1):

1. **Decision-heavy (🧑)** — user chooses a branch (RQ approval, editorial decision, format selection).
2. **Integrity (✓)** — machine runs 7-mode failure checklist, then the user *acknowledges* the report. Never skipped.

The hard cap: **max 2 revision loops** across Stages 4 + 4′. Anything unfixed after that becomes an "Acknowledged Limitation" rather than triggering another loop.

---

## 4. Anatomy of a skill (`SKILL.md`)

Every skill's entry point is a single `SKILL.md` file at the skill root. The first ~30 lines are a YAML frontmatter block; Claude Code uses these to decide *when to load the skill*:

```yaml
---
name: deep-research
description: "Universal deep research agent team. 13-agent pipeline ... Triggers on: research, deep research, ..."
metadata:
  version: "2.9.4"
  last_updated: "2026-05-18"
  status: active
  data_access_level: raw
  task_type: open-ended
  related_skills:
    - academic-paper
    - academic-pipeline
---
```

Key fields:
- `description` is the **selection bait** — when a user message arrives, Claude scans descriptions across all available skills and picks the one whose triggers match. Keywords listed in the description double as both human documentation and routing signal.
- `data_access_level` and `task_type` are lint-enforced by `scripts/check_data_access_level.py` and `scripts/check_task_type.py`.

The body of each `SKILL.md` follows a consistent skeleton:

1. **Quick Start** — minimal command examples
2. **Trigger Conditions** — keywords (EN + zh-TW), intent signals, non-trigger scenarios
3. **Mode list** — table mapping mode → output → oversight level
4. **Execution flow** — phases referenced to agent files
5. **Routing discipline** — pointer to `shared/references/intent_clarification_protocol.md`

See `deep-research/SKILL.md:1-80` for the canonical pattern.

---

## 5. Anatomy of an agent

An *agent* is a single `<role>_agent.md` file under `<skill>/agents/`. It is read by Claude Code's `Task` tool when dispatched. Every agent file follows roughly the same nine-section template:

```
---
name: research_question_agent
description: "Transforms vague topics into precise, FINER-evaluated researchable questions"
---

# Role Definition           — who you are, one paragraph
## Phase Boundary           — what files you may/may not read or write
## Core Principles          — 3–5 non-negotiable rules
## Framework                — domain heuristic (FINER, CER, etc.)
## Process                  — numbered steps with sub-steps
## Output Schema            — structured spec for the handoff artifact
## Anti-Patterns            — IRON RULE markers; the mistakes to avoid
## Differences from <peer>  — disambiguation table
## References               — pointers to deeper protocols
```

Canonical examples to study:
- `deep-research/agents/research_question_agent.md:1-80` — the FINER framework + phase boundary pattern
- `deep-research/agents/socratic_mentor_agent.md:1-100` — intent detection + concession threshold
- `academic-pipeline/agents/integrity_verification_agent.md:1-80` — anti-hallucination mandate + 5-type citation taxonomy

Agents are *not* Python functions — they are prompts. Their "API" is the input/output schema defined in `shared/handoff_schemas.md`.

---

## 6. Handoff schemas (the contracts)

`shared/handoff_schemas.md` is the single source of truth for what every cross-agent artifact must contain. There are ~14 numbered schemas. The first three set the pattern:

| Schema | Producer → Consumer | Required fields |
|---|---|---|
| **Schema 1: RQ Brief** | `research_question_agent` → `intake_agent` | `research_question`, `sub_questions`, `finer_scores`, `scope`, `methodology_type`, `theoretical_framework`, `keywords` |
| **Schema 2: Bibliography** | `bibliography_agent` → `synthesis_agent` + `literature_strategist_agent` | `sources[]` (each with `id`, `doi`, `evidence_tier`, `quality_tier`, `relevance`, `annotation`), `search_strategy`, `coverage_assessment` |
| **Schema 3: Synthesis Report** | `synthesis_agent` → `argument_builder_agent` | Cross-source themes, contradictions, gaps |

Schemas are documented in Markdown, but the **machine-readable contracts** live in `shared/contracts/`:

```
shared/contracts/
├── passport/
│   ├── reset_ledger_entry.schema.json
│   ├── literature_corpus_entry.schema.json
│   ├── claim_audit_result.schema.json
│   ├── claim_intent_manifest.schema.json
│   ├── citation_provenance.schema.json
│   ├── timeline.schema.json
│   └── ... (13 schemas total)
├── reviewer/
│   ├── full.json                   ← Sprint Contract template (panel 5)
│   └── methodology_focus.json
├── writer/full.json                ← Schema 13.1 writer contract
└── evaluator/full.json             ← Schema 13.1 evaluator contract
```

Validation: `scripts/check_sprint_contract.py`, `scripts/check_claim_audit_consistency.py`, etc.

---

## 7. The Material Passport (state machine)

The cross-stage state object is a single `passport.yaml` file (Schema 9). It accumulates as the pipeline progresses:

- `verification_status` — `UNVERIFIED` → `SUSPECTED` → `VERIFIED`
- `literature_corpus[]` — optional user-curated source list (v3.6.4 input port)
- `claim_audit_results[]`, `claim_drifts[]`, `uncited_assertions[]`, `constraint_violations[]` — emitted by `claim_ref_alignment_audit_agent` when `ARS_CLAIM_AUDIT=1`
- `reset_boundary[]` — append-only ledger of FULL checkpoint hashes (v3.6.3); enables `resume_from_passport=<hash>` in a fresh session
- `repro_lock` — optional, populated or explicit `null` (honest opt-out)
- `collaboration_depth_history[]` — observer reports from each checkpoint

The passport is the **only thing that crosses session boundaries**. Resume semantics: a fresh Claude session can load it via `resume_from_passport=<12-hex>` (see `academic-pipeline/references/passport_as_reset_boundary.md`).

---

## 8. The honesty primitives (failure-mode defenses)

The whole architecture is shaped around five recurring failure modes documented in the README and `academic-pipeline/references/ai_research_failure_modes.md`:

### 7-Mode AI Failure Checklist (Stage 2.5 + 4.5)

| Mode | Pattern | Detection |
|---|---|---|
| M1 | Implementation bug passing AI self-review | Cross-tool execution |
| M2 | Hallucinated citation | WebSearch verification of every reference |
| M3 | Hallucinated experimental result | Statistical sanity + reproducibility check |
| M4 | Shortcut reliance | Source-tier check, depth-of-evidence audit |
| M5 | Implementation bug reframed as novel insight | Methodology vs. result alignment |
| M6 | Methodology fabrication | Compare claimed method against actual execution |
| M7 | Frame-lock at early pipeline stage | DA concession threshold + Mentor health monitor |

### 5-Type Citation Hallucination Taxonomy (`integrity_verification_agent`)

| Code | % of cases | Description |
|---|---|---|
| TF — Total Fabrication | ~28% | Paper doesn't exist |
| PAC — Plausible Author/Conference | ~23% | Real scholars + fake paper |
| IH — Incomplete Hallucination | ~19% | Missing DOI/volume/pages |
| PH — Partial Hallucination | ~18% | Mashup of real elements |
| SH — Subtle Hallucination | ~12% | Wrong year, swapped venue |

### Other primitives

- **Concession Threshold Protocol** (DA score 1-5, no concede below 4) — `deep-research/agents/devils_advocate_agent.md`
- **Intent Detection Layer** (exploratory vs goal-oriented) — `socratic_mentor_agent.md:50-100`
- **Anti-leakage Protocol** — `academic-paper/references/anti_leakage_protocol.md` (no parametric fill; missing material = `[MATERIAL GAP]` tag)
- **Three-Layer Citation Emission** (v3.7.3) — every cite carries `<!--ref:slug-->` + `<!--anchor:<kind>:<value>-->`
- **L3 Claim-Ref Alignment Audit** (v3.8, opt-in `ARS_CLAIM_AUDIT=1`) — LLM-as-judge against the retrieved excerpt
- **Cross-Index Triangulation** (v3.9, S2 + OpenAlex + Crossref) — k-out-of-3 advisory severity matrix

---

## 9. Plugin packaging (v3.7.0+)

The `.claude-plugin/` directory turns the repo into a one-line install:

```
.claude-plugin/
├── plugin.json         ← metadata + version
└── marketplace.json    ← marketplace listing pointing at ./
```

The plugin contributes four top-level surfaces:

- `commands/ars-*.md` — 13 slash commands (e.g. `/ars-full`, `/ars-plan`, `/ars-reviewer`). Each is a Markdown file with frontmatter pinning the model (opus for `full` + `revision-coach`, sonnet for the rest, never haiku).
- `agents/<name>_agent.md` — relative symlinks to selected downstream agents that should be globally invocable.
- `hooks/hooks.json` — `SessionStart` hook that runs `scripts/announce-ars-loaded.sh` to inject the available commands into the session context.
- `skills/` — relative symlinks (`./skills/deep-research → ../deep-research`, etc.) so Claude Code's skill discovery finds them.

Install:
```text
/plugin marketplace add Imbad0202/academic-research-skills
/plugin install academic-research-skills
```

---

## 10. Adapters (the input port)

`scripts/adapters/` provides reference Python adapters that consume an external source (a folder of PDFs, a Zotero library, an Obsidian vault) and emit `passport.yaml` with `literature_corpus[]` populated, plus a parallel `rejection_log.yaml`:

```
scripts/adapters/
├── _common.py          ← shared helpers (citation_key, file URI, write_passport)
├── folder_scan.py      ← Family_Year_title.pdf → passport entry
├── zotero.py           ← Zotero export → passport
├── obsidian.py         ← Obsidian markdown vault → passport
├── examples/
├── tests/
└── README.md
```

Adapters run **out-of-band** (before the ARS session). The contract is language-neutral — users write adapters in any language, as long as the output passes `scripts/check_literature_corpus_schema.py`.

When the passport carries a non-empty `literature_corpus[]`, Phase 1 agents (`bibliography_agent`, `literature_strategist_agent`) auto-engage the **corpus-first / search-fills-gap** flow with 4 Iron Rules (same criteria / no silent skip / no corpus mutation / graceful parse-failure fallback). See `academic-pipeline/references/literature_corpus_consumers.md`.

---

## 11. Modes and the fidelity ↔ originality spectrum

25 modes across the 4 skills, classified along a Fidelity ↔ Originality axis (`shared/mode_spectrum.md`):

- **Fidelity** (14 modes, 56%) — heavy templates, reproducible, low variance: `systematic-review`, `lit-review`, `fact-check`, `quick`, `revision`, `abstract-only`, `format-convert`, `citation-check`, `disclosure`, `re-review`, `methodology-focus`, `calibration`, …
- **Balanced** (7 modes, 28%) — medium templates: `full` (deep-research / academic-paper / reviewer), `outline-only`, `revision-coach`, `review`.
- **Originality** (4 modes, 16%) — light templates, exploratory: `socratic` (deep-research), `plan` (academic-paper), `guided` (reviewer).

Source: Lu et al. (2026, *Nature* 651:914-919) Figure 1c — template-heavy modes produce higher-quality lower-variance outputs; template-light modes produce more diverse but higher-variance outputs. ARS makes the trade-off explicit so the user can pick deliberately.

The full registry: `MODE_REGISTRY.md`.

---

## 12. CI / lint infrastructure (`scripts/`)

~80 Python scripts enforce the contracts. The patterns to know:

| Script | Enforces |
|---|---|
| `check_data_access_level.py` | Every SKILL.md frontmatter carries valid `data_access_level` |
| `check_task_type.py` | Every SKILL.md carries `task_type` ∈ {`open-ended`, `outcome-gradable`} |
| `check_sprint_contract.py` | Schema 13 Sprint Contract validates against `shared/sprint_contract.schema.json` |
| `check_claim_audit_consistency.py` | INV-1..INV-18 cross-field invariants on `claim_audit_results[]` |
| `check_repro_lock.py` | `repro_lock` block in passport is well-formed when populated |
| `check_v3_7_3_three_layer_citation.py` | Cite emission carries the required anchor markers |
| `check_corpus_consumer_protocol.py` | 9 invariants L1-L9 on PRE-SCREENED block |
| `check_pipeline_integrity.py` | Phase-boundary violations detected post-hoc |
| `check_v3_6_7_pattern_protection.py` | Manifest-confined Clause 1 inversion |

The pattern: **prose-level rule** in the agent prompt + **machine-checked lint** that proves the rule is honored. The lints don't run inside Claude — they run in CI and during local development.

---

## 13. Testing strategy

- `pytest` driven, with `conftest.py` at the repo root inserting the repo into `sys.path`.
- `tests/` holds regression fixtures (`tests/v3.9.4-temporal/`, `tests/v3_6_7_pattern_eval/`, `tests/issue_133_routing/`).
- 1561 tests at v3.9.4.1.
- Dev deps: `pyyaml`, `ruamel.yaml`, `jsonschema[format]` (`requirements-dev.txt`).
- No LLM is invoked in CI — tests check **schemas, lints, and code paths**, not generation quality. Generation quality is gated by the calibration runner (`scripts/test_claim_audit_calibration.py`) with FNR < 0.15 + FPR < 0.10 thresholds on a 20-tuple gold set.

---

## 14. What is *actually* worth teaching

Pedagogically, the load-bearing concepts that pay rent across every later module:

1. **Prompt as code, Markdown as contract.** Skills are Markdown; agents are Markdown; templates are Markdown; even the "API" is Markdown. The discipline comes from CI lints, not from a compiler.
2. **One agent = one decision.** Every agent has a tight Phase Boundary. Inflation is the failure mode the architecture is built to prevent.
3. **Schemas before agents.** The handoff schema is written first; agents conform to it. CI proves the conformance.
4. **Gates over guidance.** Quality is not asked for; it is gate-checked. Machine verification + human ack.
5. **Honesty primitives are the differentiator.** The repo's intellectual contribution isn't "an agent team" — it's the catalog of failure modes and the primitives that surface (not hide) them.
6. **State lives in one passport, not in the conversation.** The Material Passport is what makes resume-from-passport possible and what gives integrity gates something to verify.
7. **Plugin packaging is the last 10%.** Slash commands, hooks, marketplace — once your skills work, this turns them into a distributable product.

The course will be sequenced around these seven ideas, in roughly that order. See `SYLLABUS.md`.
