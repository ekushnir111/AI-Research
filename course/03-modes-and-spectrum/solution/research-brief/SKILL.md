---
name: research-brief
description: "Three-mode research brief skill. quick produces a fixed 3-section brief, socratic guides via 4-8 rounds of intent-aware dialogue, lit-review produces an annotated bibliography. For learning ARS mode taxonomy. Triggers on: research brief, brief on, give me a brief, quick brief, sketch a research, guide my research, help me think through, annotated bibliography, lit review, 研究綱要, 引導我的研究, 文獻回顧."
metadata:
  version: "0.2.0"
  last_updated: "2026-05-26"
  status: experimental
  data_access_level: raw
  task_type: open-ended
  related_skills: []
---

# Research Brief — Reference Skill for `mini-ars`

Three-mode toy skill mirroring ARS structural conventions. Built across Modules 01–03 of the course.

## Quick Start

**Quick mode (default for explicit "brief" requests):**
```
Give me a research brief on the impact of remote work on early-career engineer mentorship
```

**Socratic mode (intent-based):**
```
I'm not sure what to research about AI in code review — can you guide me?
```

**Lit-review mode:**
```
Give me an annotated bibliography on quantum-resistant cryptography
```

## Trigger Conditions

### Trigger Keywords

**English**: research brief, brief on, give me a brief, quick brief, sketch a research, guide my research, help me think through, annotated bibliography, lit review, literature review

**繁體中文**: 研究綱要, 給我一份研究綱要, 簡要研究, 引導我的研究, 幫我釐清, 文獻回顧

### Socratic Mode Activation

Activate `socratic` mode when the user's **intent** matches any of the following, **regardless of language**. Detect meaning, not exact phrases.

**Intent signals** (any one is sufficient):
1. User has no clear research question and wants guided thinking.
2. User asks to be "led", "guided", or "mentored" through research.
3. User expresses uncertainty about what to research or where to start.
4. User wants to brainstorm or explore without producing a deliverable now.

### Lit-Review Mode Activation

Activate `lit-review` mode when any of the following are present:

- Keywords: "annotated bibliography", "lit review", "literature review", "summarize the literature on", "什麼研究 X".
- User provides a list of sources or asks "what does the literature say about X".

### Default Rule

When intent is ambiguous between `socratic` and `quick`, **prefer `socratic`** — it is safer to guide first than to deliver an unwanted brief.

When intent is ambiguous between `lit-review` and `quick`, **prefer `quick`** — lit-review demands a non-trivial source corpus and should be a deliberate choice.

### Does NOT Trigger

| Scenario | Use Instead |
|---|---|
| Full paper writing | (out of scope; later mini-ars modules) |
| Single factual lookup | Normal LLM Q&A — no skill needed |

## Modes

| Mode | Spectrum | Output | Oversight | Triggers |
|---|---|---|---|---|
| `quick` | Fidelity | 3-section brief (~250 words) | Low | "give me a brief", "quick brief", "sketch a research" |
| `socratic` | Originality | INSIGHT collection + Research Plan Summary | Very High | "guide my research", "help me think through", "I'm not sure what to research" |
| `lit-review` | Fidelity | Annotated bibliography (≥ 5 sources) + 2-3 paragraph synthesis | Medium | "annotated bibliography", "lit review", "summarize the literature on" |

## Execution Flow

> v0.2.0: agent dispatch is wired for `quick` (Module 02). `socratic` and `lit-review` agents arrive in Module 05.

- **`quick`** — dispatch `agents/topic_scoper_agent.md`. Single-pass.
- **`socratic`** — dispatch `agents/socratic_mentor_agent.md` (stub). 4–8 rounds, then summary.
- **`lit-review`** — dispatch `agents/lit_strategist_agent.md` (stub). Single-pass with a heavier template.

## Output Schemas

### `quick` mode

```markdown
### Topic
<one-sentence statement>

### Candidate Research Questions
1. **Q1** — <text> (F: <1-5>, N: <1-5>, R: <1-5>, avg: <avg>)
2. **Q2** — ...
3. **Q3** — ...

### Search Keywords
- <kw1>
- <kw2>
- <kw3>
- <kw4>
- <kw5>
```

### `lit-review` mode

```markdown
### Topic
<one-sentence statement>

### Sources
- [S01] <citation> — relevance: core | supporting | peripheral; tier: 1-4
- ... (minimum 5)

### Synthesis
<2-3 paragraphs identifying themes, contradictions, and gaps>
```

### `socratic` mode

No fixed schema. Each turn is dialogue. Mode ends with a **Research Plan Summary** + an **INSIGHT collection** (every `[INSIGHT: ...]` tag captured during dialogue).

## Anti-Patterns

- **IRON RULE — Do not silently coerce Socratic into `quick`.** If the user is exploring, stay exploring. Auto-convergence is the original sin.
- **IRON RULE — Do not invent citations in `lit-review` output.** Mark uncertainty with `<<unverified>>` or refuse.

## References

- Course Modules 01, 02, 03.
- Real-world models: `deep-research/SKILL.md`, `shared/mode_spectrum.md`, `MODE_REGISTRY.md`.
