# Walkthrough — `MODE_REGISTRY.md` and the mode spectrum tables

Open `MODE_REGISTRY.md` and `shared/mode_spectrum.md` side by side.

## `MODE_REGISTRY.md` — the single source of truth

`MODE_REGISTRY.md:1-10` opens with the rule:

```markdown
# Mode Registry

Single source of truth for all modes across the ARS suite. **25 modes** across 4 skills.

When adding or modifying modes, update this file first — SKILL.md files and CLAUDE.md should reference this registry.
```

The discipline is **registry-first**. You edit the registry → then propagate the change to `SKILL.md` body tables → then the lint confirms. Working the other way (editing SKILL.md first) is how drift happens.

## Per-skill blocks

`MODE_REGISTRY.md:13-25` for `deep-research`:

```markdown
## deep-research (7 modes)

| Mode | Spectrum | Output | Oversight | Triggers |
|------|----------|--------|-----------|----------|
| `full` | Balanced | APA 7.0 report, 3,000-8,000 words | High | "research [topic]", "deep research", "academic analysis" |
| `quick` | Fidelity | Research brief, 500-1,500 words | Medium | "quick brief", "30 minute summary" |
| `review` | Balanced | Reviewer report on provided text | High | "review this paper", "evaluate this paper" |
| `lit-review` | Fidelity | Annotated bibliography + synthesis | Medium | "literature review", "annotated bibliography" |
| `fact-check` | Fidelity | Claim-by-claim verification report | Medium | "verify claims", "fact-check" |
| `socratic` | Originality | Research Plan Summary + INSIGHT collection | Very High | "guide my research", "help me think through" |
| `systematic-review` | Fidelity | PRISMA 2020 report, 5,000-15,000 words | Medium | "systematic review", "meta-analysis", "PRISMA" |
```

All 7 deep-research modes in one place. The same five columns as in `SKILL.md`.

## `shared/mode_spectrum.md` — the design rationale

This file (`shared/mode_spectrum.md:1-60`) explains *why* the spectrum exists and links to Lu et al. (2026):

> Lu et al.'s template-based vs template-free comparison gives us a language for this trade-off: **fidelity** (reproducible, template-heavy, lower variance) vs **originality** (exploratory, template-light, higher variance, higher ceiling on novelty).

Then the canonical per-mode table:

```markdown
| Skill | Mode | Spectrum position | Template load | Rationale |
|---|---|---|---|---|
| deep-research | `systematic-review` | Fidelity | Heavy | PRISMA protocol, predefined search strategy |
| deep-research | `lit-review` | Fidelity | Heavy | Structured annotated bibliography |
| ...
```

Note the **template load** column — `Heavy` / `Medium` / `Light`. That's the lever you actually pull. Fidelity ≠ "you have to be careful"; Fidelity = "load templates heavily into context at mode start so the model has a strong shape to fill."

## Composition: how a SKILL.md routes between modes

In `deep-research/SKILL.md:90-130` you'll see the Trigger Keywords table feeding modes:

```markdown
### Trigger Keywords

**English**: research, deep research, literature review, systematic review, meta-analysis, PRISMA, evidence synthesis, fact-check, methodology, ...

### Socratic Mode Activation

Activate `socratic` mode when the user's intent matches any of the following patterns, regardless of language.
...
```

Two-tier matching: keywords route to the skill; then keywords + intent route to a specific mode within the skill. The within-skill routing is part of the skill body (read by Claude *after* the skill is loaded).

## Three patterns for adding a mode

When you write your `socratic` and `lit-review` modes in this module's exercise, follow this pattern:

1. **Add the row in `mini-ars/MODE_REGISTRY.md`.** Don't have one yet? Create it.
2. **Add the row in `mini-ars/research-brief/SKILL.md`'s Modes table.**
3. **Write a Mode Activation block** in SKILL.md, especially for Originality modes (keyword-only routing is too coarse).
4. **Update the spectrum table** in `mini-ars/shared/mode_spectrum.md` (or its tiny equivalent).
5. **Sketch the agent dispatch** — which agent file would handle this mode? (You'll implement the agents in Module 05.)

The lint we ship in this module will check (1) and (2) line up.
