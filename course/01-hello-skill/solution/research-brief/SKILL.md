---
name: research-brief
description: "Two-page research brief generator. Single Fidelity mode produces a fixed 3-section brief (topic statement + 3 candidate research questions + 5 search keywords) from a vague topic. For learning ARS-style skill architecture. Triggers on: research brief, brief on, give me a brief, quick brief, sketch a research, 研究綱要, 給我一份研究綱要, 簡要研究."
metadata:
  version: "0.1.0"
  last_updated: "2026-05-26"
  status: experimental
  data_access_level: raw
  task_type: open-ended
  related_skills: []
---

# Research Brief — Reference Skill for `mini-ars`

A toy single-mode skill that takes a vague topic and emits a fixed-shape research brief. Built as the Module 01 deliverable in the ARS course; mirrors the structural conventions of `deep-research/SKILL.md`.

## Quick Start

**Minimal command:**
```
Give me a research brief on the impact of remote work on early-career engineer mentorship
```

**Stretch command:**
```
Brief on quantum-resistant cryptography for embedded automotive systems
```

Both produce the same 3-section structure. No mode dispatch yet — Module 03 will add modes; for now there is only one.

## Trigger Conditions

### Trigger Keywords

**English**: research brief, brief on, give me a brief, quick brief, sketch a research, sketch a brief, research outline brief

**繁體中文**: 研究綱要, 給我一份研究綱要, 簡要研究, 研究簡報

### Intent signals

Activate when the user describes a topic and explicitly asks for a short structured summary. Do NOT auto-engage on general "what do you know about X" questions — those are a knowledge-recall task, not a research brief.

### Does NOT Trigger

| Scenario | Use Instead |
|---|---|
| Full literature review | (out of scope for `mini-ars/research-brief`; later modules add `lit-review`) |
| Writing a paper | (out of scope; later modules add `mini-ars/paper`) |
| Reviewing an existing paper | (out of scope; later modules add `mini-ars/reviewer`) |
| Single factual lookup | Normal LLM Q&A — no skill needed |

## Modes

| Mode | Spectrum | Output | Oversight | Triggers |
|---|---|---|---|---|
| `quick` | Fidelity | 3-section brief (~250 words) | Low | (default; activated by any trigger keyword above) |

Only one mode in this version. Module 03 will add `socratic` (Originality) and `lit-review` (Fidelity) modes.

## Execution Flow

> v0.1.0: agent dispatch is a stub. Module 02 implements `agents/topic_scoper_agent.md` and wires this skill to it.

1. **Scope** — parse the user's topic into a one-sentence research statement. (Module 02 will dispatch `topic_scoper_agent`.)
2. **Generate** — emit 3 candidate research questions, scored on a simplified FINER framework.
3. **Suggest** — emit 5 keywords usable in a literature search.

## Output Schema

The brief output is a Markdown block with exactly three sections in this order:

```markdown
### Topic
<one-sentence research statement>

### Candidate Research Questions
1. <Q1>
2. <Q2>
3. <Q3>

### Search Keywords
- <kw1>
- <kw2>
- <kw3>
- <kw4>
- <kw5>
```

Conformance to this schema is checked by `mini-ars/scripts/check_research_brief_output.py` (added in Module 04).

## Anti-Patterns

- **Do not invent papers.** If the brief needs an example citation, mark it as `<<illustrative — not a real citation>>`.
- **Do not exceed the section structure.** A "research brief" with 7 sections is not a brief.
- **Do not return a brief if the topic is too narrow for 3 distinct candidate questions.** Ask the user to broaden.

## References

- Course Module 01 — this file's pedagogical origin.
- Real-world model: `deep-research/SKILL.md:1-200` in the ARS repo.

## Routing discipline

This is a toy skill; there is no cross-skill routing yet. From Module 13 onwards, `mini-ars/orchestrator/` will own routing across multiple skills.
