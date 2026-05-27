# Walkthrough — Reading `deep-research/SKILL.md`

Read `deep-research/SKILL.md` end to end with this annotated tour. Line numbers refer to the real ARS repo at v3.9.4.2.

## Lines 1–17 — Frontmatter

```yaml
---
name: deep-research
description: "Universal deep research agent team. 13-agent pipeline for rigorous academic research on any topic. 7 modes: full research, quick brief, paper review, lit-review, fact-check, Socratic guided research dialogue, and systematic review with optional meta-analysis. ... Triggers on: research, deep research, literature review, systematic review, meta-analysis, PRISMA, evidence synthesis, fact-check, guide my research, help me think through, 研究, 深度研究, 文獻回顧, 文獻探討, 系統性回顧, 後設分析, 事實查核, 引導我的研究, 幫我釐清, 幫我想想, 我不確定要研究什麼, 研究方向, 研究主題."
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

Notice:

- **One-paragraph description**, not a tagline. It packs purpose + capability summary + trigger inventory into a single string. The `Triggers on:` substring is conventional — `check_data_access_level.py` doesn't require it, but the human reader needs it.
- `data_access_level: raw` — this skill consumes layer-1 data (arbitrary, possibly adversarial). Compare to `academic-paper-reviewer/SKILL.md:11` which is `verified_only`.
- `task_type: open-ended` — there is no automated grader for a research report. All four ARS skills are `open-ended`; this is *not* a placeholder, it's a deliberate declaration that this skill is not in the evaluation loop.
- `related_skills` — used by the dispatcher when the chosen skill's body refers to "hand off to academic-paper" — Claude pre-loads the related skills so the handoff is cheap.

## Lines 22–37 — Tagline + Version note

```markdown
# Deep Research — Universal Academic Research Agent Team

Universal deep research tool — a domain-agnostic 13-agent team for rigorous academic research on any topic.

**v2.4** adds writing quality improvements to the report compiler:
- **Style Profile consumption** (optional) — ...
- **Writing Quality Check** — ...
```

The "what's new" block at the top is a pragmatic choice: a returning user wants to see what changed without scrolling to a changelog. It's not architecturally required.

## Lines 39–48 — Routing discipline pointer

```markdown
> **Routing discipline (v3.9.2):** see `.claude/CLAUDE.md` "Routing Discipline (v3.9.2)" + `shared/references/intent_clarification_protocol.md` for cross-skill routing rules.
```

This is a *pointer*, not the protocol itself. The protocol lives in `shared/references/` so it can be updated in one place. Every SKILL.md cites it.

## Lines 50–80 — Quick Start

```markdown
**Minimal command:**
```
Research the impact of AI on higher education quality assurance
```
```

The minimal command shows the *expected* shape of a user message. Multiple Quick Start examples cover the dominant modes.

## Lines 90–130 — Trigger Conditions

```markdown
### Trigger Keywords

**English**: research, deep research, literature review, ...

**繁體中文**: 研究, 深度研究, 文獻回顧, ...
```

This block exists for human readers and for the dispatcher. The dispatcher already has the keywords from the description; the in-body table makes the routing intent legible.

## Lines 130–160 — Intent-based activation

```markdown
### Socratic Mode Activation

Activate `socratic` mode when the user's **intent** matches any of the following patterns, **regardless of language**. Detect meaning, not exact keywords.

**Intent signals** (any one is sufficient):
1. User has no clear research question and wants guided thinking
...

**Default rule**: When intent is ambiguous between `socratic` and `full`, **prefer `socratic`**...
```

This is the key innovation. Trigger keywords are language-specific; intent signals are not. The mentor decides between Socratic vs full mode *after* the skill has been selected, based on meaning rather than keywords.

## Lines 170–200 — Disambiguation table

```markdown
### Does NOT Trigger

| Scenario | Use Instead |
|----------|-------------|
| Writing a paper (not researching) | `academic-paper` |
| Reviewing a paper (structured review) | `academic-paper-reviewer` |
| Full research-to-paper pipeline | `academic-pipeline` |
```

Tells the dispatcher (and the reader) what *not* to use this skill for. Catches the common confusion cases up front.

## Lines 220+ — Modes, agents, references

The remainder of the file lays out the 7 modes, references the 13 agents (each by relative path), and points at the protocols in `shared/`. We will deconstruct mode tables in Module 03.

## Takeaways

- The frontmatter is small but structurally critical. Every key has a CI lint behind it.
- The description string is doing real work — it is the routing key.
- The body is dense by design: every section serves a purpose (Quick Start for humans, Trigger Conditions for the dispatcher, disambiguation tables for both).
- There is no template enforcement for the body — but every ARS skill follows the same structure because every ARS skill ate the same lessons getting there.
