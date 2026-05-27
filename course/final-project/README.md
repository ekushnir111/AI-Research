# Capstone — Port `mini-ars` to a New Domain

> Time: ~6 hours. Goal: take everything you built across Modules 00–13 and apply the same architecture to a *different* domain. Result: a working plugin that demonstrates you internalized the ARS pattern rather than just imitated it.

## The brief

Pick one domain from this list (or propose your own):

- **Legal brief preparation** — case research → argument outline → draft brief → opposing-counsel review → integrity check.
- **Due diligence reports** — target research → financial+ops outline → draft report → red-team review → fact-check.
- **Security incident post-mortems** — timeline reconstruction → root-cause analysis → draft report → blameless review → claim verification.
- **Grant applications** — call-for-proposals research → outline against rubric → draft → reviewer simulation → eligibility check.
- **Investigative journalism** — source canvass → fact-graph construction → draft → editorial review → citation audit.
- **Medical guideline synthesis** — evidence search → grading (GRADE) → recommendation draft → peer review → integrity check.
- **Your domain** — anything that has many sources, a structured deliverable, and integrity-sensitive output.

The shape repeats: many sources of evidence → structured deliverable → integrity-sensitive output → multi-perspective review. If your candidate domain doesn't fit this shape, pick a different one.

## Required deliverables

A `<domain>-ars/` repo with:

### 1. At least one new skill

```
<domain>-ars/<skill-name>/SKILL.md      ← full frontmatter, ≥3 modes
<domain>-ars/<skill-name>/agents/       ← ≥3 agent files (Module 02 shape)
<domain>-ars/<skill-name>/references/   ← any domain glossaries
<domain>-ars/<skill-name>/templates/    ← output skeletons
```

### 2. At least one new handoff schema

- JSON Schema draft 2020-12.
- `additionalProperties: false`.
- `$id` pointing at your repo.
- Producer/Consumer markers in the corresponding Markdown spec.

### 3. At least one domain-specific integrity check

Analogous to the 5-type citation hallucination taxonomy in `integrity_verification_agent.md`. Examples:

- **Legal** — citation-to-decision verification: every case cite must match a real court + docket.
- **Due diligence** — financial-figure cross-check: every dollar amount must trace to a primary source.
- **Post-mortem** — timeline coherence: every claim of "X caused Y" must be temporally consistent.
- **Grant** — eligibility cross-check: every claim of "we meet criterion X" must cite an evidence pointer.

Write this as a `mode_result`-shaped check, like Module 07.

### 4. A Material Passport with one new field

Extend Module 10's schema with a domain field — e.g. `compliance_history` for legal, `audit_trail` for due diligence. Add it to the schema with `additionalProperties: false`, write a lint that catches malformed entries.

### 5. A working plugin manifest

Following Module 12: `.claude-plugin/plugin.json` + `marketplace.json` + at least one slash command + a SessionStart announce hook.

### 6. A mini-ARCHITECTURE.md

Mirror the `docs/ARCHITECTURE.md` shape from real ARS. ~200 words + 1 flow diagram (Mermaid). Cover:

- Stages and skills (your equivalent of the 10-stage pipeline).
- Data-access levels (raw / redacted / verified_only).
- Quality gates (what blocks advancement?).
- Where the orchestrator lives.

### 7. A README

Cover: install, prerequisites, full mode list, one worked example, license.

## Submission

Push to GitHub. Open an issue on this repo (or, for self-study, write a self-review) using a multi-perspective rubric drawn from ARS's reviewer suite:

| Reviewer | Question |
|---|---|
| **EIC** | Does the architecture compose? Could you extend this to a 4th skill without reorganizing? |
| **Methodology Reviewer** | Are the gates real gates (machine + ack), or are they decorative? |
| **Domain Reviewer** | Does the domain-specific integrity check actually catch domain-specific failure modes? Cite an example. |
| **Devil's Advocate** | Is the *easiest* hallucination pattern in your domain detected? If not, why isn't that the first integrity check you'd add? |
| **Synthesist** | Where in your repo would I find: a handoff schema, an integrity gate, a passport entry? Are the names predictable? |

If three of five answers are "yes" or "see line X," the capstone is done. If two or more are "no" or "I'd need to think," fix the gap before shipping.

## Time budget

- ~1 h scoping the domain + sketching the 2-3 stages.
- ~1.5 h writing the SKILL.md + agents.
- ~1.5 h schema + integrity check + lint.
- ~1 h plugin manifest + commands + hook.
- ~1 h README + ARCHITECTURE.md + self-review.

If you blow past the budget, the most common cause is trying to ship a domain-equivalent of the full ARS instead of the minimum demonstrative slice. Cut scope — three stages, three agents, one gate is enough.

## Suggested checkpoints

Send your scope (after 1 h) to a peer or write a self-evaluation answering: "What is the simplest deliverable that demonstrates the pattern in my domain?" Scope creep is the only real risk.

After the build, write a 1-paragraph **What I learned that wasn't in the course** note. The course teaches the pattern; the capstone surfaces the *application-specific* lessons.

## What's NOT in scope

- A live LLM integration (fixture agents are sufficient).
- Web/API integrations beyond what your domain check needs (mock them).
- Multiple skill suites.
- A production-ready integrity check — the toy version is fine.
- An accuracy gold set (real ARS ships one; defer for your capstone).

## Pedagogical reflection (mandatory)

Add `final-project/REFLECTION.md` answering:

1. Which honesty primitive did you adapt most directly? Which one didn't fit your domain?
2. What was the hardest schema decision?
3. What would you change about the course's sequencing now that you've built something at the end of it?

This file is the artifact that proves you read the course as a curriculum, not as a checklist.
