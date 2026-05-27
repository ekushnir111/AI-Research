# Module 01 — Hello Skill

**Time:** ~2 hours.

## What you'll learn

By the end of this lesson you will be able to:

1. **Write** the YAML frontmatter block for a new Claude Code skill.
2. **Name** the six required fields and explain what each one controls.
3. **Distinguish** the *routing* role of `description` from the *operating* role of the body.

## What you'll do

In `exercise.md` you will create `mini-ars/research-brief/SKILL.md` — a one-mode toy skill — and a Python lint will tell you when it's valid. The lint enforces exactly what this lesson teaches.

## What's *not* in scope yet

This lesson teaches the **shape** of a skill, not the **craft** of writing a good one. You will not yet learn:

- How to choose effective trigger keywords (Module 03).
- How to design modes and a Fidelity ↔ Originality spectrum (Module 03).
- How to disambiguate confusable skills with `### Does NOT Trigger` tables (Module 07).
- How to wire a skill to its agents (Module 02).

For Module 01 the bar is: *a file that the schema lint accepts and that follows the structural conventions every ARS skill follows.*

---

## Concept 1 — A skill is two documents in one

A Claude Code *skill* is a folder Claude can choose to read into context when it decides the user's request matches. The decision is made at runtime by scanning every available skill's `description` field. A `SKILL.md` is therefore two documents sharing one file:

1. **Routing bait** — the `description` (in frontmatter) is read by the dispatcher when picking which skill to load.
2. **Operating instructions** — the body is read by Claude *after* the skill is chosen, telling it how to execute the task.

The frontmatter is the seam between the two audiences.

```mermaid
flowchart LR
    User["User message"]
    Dispatcher["Claude Code<br/>dispatcher"]
    Skills["all SKILL.md<br/>descriptions"]
    Chosen["Chosen SKILL.md<br/>body"]
    Agents["agents/*.md<br/>(loaded on demand, Module 02)"]

    User --> Dispatcher
    Dispatcher -- "scans" --> Skills
    Skills -- "best trigger match" --> Chosen
    Chosen -- "dispatches" --> Agents

    classDef bait fill:#fff7e6,stroke:#fa8c16
    classDef body fill:#e6f4ff,stroke:#1677ff
    class Skills bait
    class Chosen,Agents body
```

**Why this matters for the exercise:** every trigger keyword you want the dispatcher to match must appear in `description`. The body is invisible to the dispatcher.

---

## Concept 2 — The frontmatter contract

Open `ars/deep-research/SKILL.md` and look at lines 1–13:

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

These six fields are required by the Module 01 lint. The seventh (`related_skills`) is optional.

| Field | Purpose | Allowed values |
|---|---|---|
| `name` | Identifier. Must match the parent folder name. | kebab-case string |
| `description` | The routing string. Must contain the substring `Triggers on:` followed by a keyword list. | string, ≥80 chars |
| `metadata.version` | Semver. Tests pin behavior to versions. | `MAJOR.MINOR.PATCH` |
| `metadata.last_updated` | ISO date. CI uses this to flag stale skills. | `YYYY-MM-DD` |
| `metadata.status` | Lifecycle stage. | `active` \| `experimental` \| `deprecated` |
| `metadata.data_access_level` | What kind of input this skill is allowed to consume. | `raw` \| `redacted` \| `verified_only` |
| `metadata.task_type` | Whether the output can be auto-graded. | `open-ended` \| `outcome-gradable` |

**Why this matters for the exercise:** the lint runs each value against this table. Miss one and you get a specific error pointing at the offending field.

---

## Concept 3 — The body has a conventional shape

There's no schema for the body, but every ARS skill follows the same H2 outline because every ARS skill ate the same lessons getting there. For Module 01 the lint requires four H2 sections:

- `## Quick Start` — minimal example user messages.
- `## Trigger Conditions` — keyword tables and "does NOT trigger" cases.
- `## Modes` — table of operating modes (your toy skill will have one).
- `## Execution Flow` — phases (which would reference agents; for Module 01, a TODO is fine).

A complete real-world `SKILL.md` is ~400–600 lines (deep-research is 506). Yours will be ~80–120 lines — minimum viable.

---

## Common pitfalls

These are the four most common ways a learner fails the lint on the first try:

- **Forgetting `metadata.data_access_level`.** Not optional. The lint will reject the file.
- **Putting trigger keywords *only* in the body, not in `description`.** The body isn't scanned at routing time. If the keyword isn't in the description, it doesn't route.
- **`name` doesn't match the folder.** Folder is `research-brief/`, frontmatter says `name: research_brief` → fails.
- **Conflating skills and agents.** A skill is the user-facing unit (one per folder). Agents are internal — they don't have a `description` for the dispatcher and you don't put trigger keywords in them. Agents are Module 02.

---

## Success signal

You're ready for the exercise when you can answer, without scrolling back:

- *Which field does the dispatcher read?*
- *Which fields are required by the lint?*
- *What's the difference between a skill and an agent?*

If any of those are fuzzy, re-read the relevant concept above. Then open `exercise.md`.
