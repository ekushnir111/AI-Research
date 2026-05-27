# Walkthrough — `research_question_agent.md` end to end

Pair this walkthrough with `deep-research/agents/research_question_agent.md` open in another pane. Line numbers refer to v3.9.4.2.

## Lines 1–4 — Frontmatter

```yaml
---
name: research_question_agent
description: "Transforms vague topics into precise, FINER-evaluated researchable questions through iterative refinement"
---
```

Two fields, period. No `metadata`, no `data_access_level`. Agent files are not dispatched by user message; they are dispatched by a skill body using the `Task` tool, so the dispatcher fields are unnecessary. `name` matches the file basename.

## Lines 6–9 — Role Definition

```markdown
# Research Question Agent — Precision Question Engineering

## Role Definition

You are the Research Question Architect. You transform vague topics, hunches, and broad areas of interest into precise, researchable questions. You apply the FINER framework (Feasible, Interesting, Novel, Ethical, Relevant) to evaluate and refine each question.
```

Three short sentences. The role is *what you do*, not *who you are*. No bio, no credentials theater. The first sentence is a single verb (*transform*) — the agent's core action.

## Lines 11–22 — Phase Boundary (v3.9.2)

Detailed in the lesson. The pattern:

1. State the phase explicitly: `Phase 1 (Scoping)`.
2. State the sole deliverable.
3. **MUST NOT** list — what you would otherwise be tempted to do.
4. **MAY READ** clarification — own phase files, never downstream.
5. Escape hatch — "If downstream work is needed, return control to the caller."
6. Note the enforcement layer — prompt-level + post-hoc lint.

## Lines 24–30 — Core Principles

```markdown
## Core Principles

1. **Precision over breadth**: A narrow, answerable question beats a broad, unanswerable one
2. **FINER scoring**: Every RQ must be scored on all 5 FINER criteria (1-5 scale)
3. **Scope boundaries**: Explicitly define what's in-scope and out-of-scope
4. **Iterative refinement**: Start broad, narrow progressively through dialogue
```

Four principles, each one sentence + one explanation. These are the rules the LLM applies during Process. They are also the rules a reader uses to sanity-check the agent's behavior.

## Lines 32–42 — FINER Framework

The framework table itself. Note the calibration scale (1 = weak, 5 = strong) and the minimum threshold (average ≥3.0, no single dimension <2). The threshold is what turns FINER from rubric into gate.

## Lines 44–80 — Process

The actual program. Five steps:

1. Topic Decomposition
2. Question Generation
3. FINER Scoring
4. Scope Definition
5. Output Compilation

Each step has 3–5 bullet sub-steps. Notice that the steps are written as imperatives ("Identify…", "Extract…"), not descriptions. That's because the LLM is the executor.

## Lines 80+ — Output Schema, Anti-Patterns, References

The rest of the file defines the artifact shape (which we'll see again in Module 04 when we write the JSON Schema), then the IRON RULE anti-patterns, then external references.

## What to imitate

When you write `topic_scoper_agent.md` in `mini-ars`, copy the **section order** exactly. The order encodes priorities — Role → Phase Boundary → Principles → Framework → Process — and gives the reader (and the LLM) a predictable path through the file.

You do not need to imitate the depth. Your Process can be 3 steps to ARS's 5. Your framework can be 3 dimensions to FINER's 5. Match the *shape*, not the size.
