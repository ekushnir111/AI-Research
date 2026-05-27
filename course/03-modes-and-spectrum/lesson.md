# Module 03 — Modes and the Fidelity ↔ Originality Spectrum

> Time: ~2 hours. Goal: add two more modes (`socratic` Originality + `lit-review` Fidelity) to your `mini-ars/research-brief` skill, and place each correctly on the spectrum.

## Why modes exist

A skill is rarely one-shot. The same user wants different things in different contexts:

- *"Give me a quick brief on X"* → terse, structured output.
- *"Help me think through X — I'm not sure what to research"* → open-ended dialogue.
- *"PRISMA-style systematic review on X"* → strict protocol, predefined sections.

Three completely different behaviors. Same skill. The mode is what selects between them.

Each mode is **a separate set of trigger conditions + a separate execution flow + a separate output shape**. Modes don't share state — each is a closed contract.

## The Lu et al. (2026) finding

ARS doesn't pick modes at random. It draws on Lu et al. (2026, *Nature* 651:914-919, Figure 1c), which compared template-based vs template-free LLM research workflows:

- **Template-based** — higher mean quality, lower variance, more reproducible. Constraints help the model.
- **Template-free** — higher variance, lower mean quality, but higher ceiling on novelty. Constraints hurt exploration.

ARS encodes this as a spectrum:

```mermaid
flowchart LR
    F["<b>Fidelity</b><br/>heavy templates<br/>reproducible<br/>low variance"]
    B["<b>Balanced</b><br/>medium templates<br/>moderate variance"]
    O["<b>Originality</b><br/>light templates<br/>exploratory<br/>high variance"]
    F --- B --- O

    classDef f fill:#e6f4ff,stroke:#1677ff
    classDef b fill:#fff7e6,stroke:#fa8c16
    classDef o fill:#f6ffed,stroke:#52c41a
    class F f
    class B b
    class O o
```

The full table for ARS lives at `shared/mode_spectrum.md`. As of v3.2:

- 14 modes are Fidelity (56%) — `systematic-review`, `lit-review`, `fact-check`, `quick`, `revision`, `abstract-only`, `format-convert`, `citation-check`, `disclosure`, `re-review`, `methodology-focus`, `calibration`.
- 7 modes are Balanced (28%) — most `full` modes, `outline-only`, `revision-coach`.
- 4 modes are Originality (16%) — `socratic`, `plan`, `guided`.

## How a mode is encoded

Two halves: a body table in `SKILL.md` and a register in `MODE_REGISTRY.md`.

### Half 1: the body table in `SKILL.md`

Read `deep-research/SKILL.md` for the canonical:

```markdown
## Modes

| Mode | Spectrum | Output | Oversight | Triggers |
|---|---|---|---|---|
| `full` | Balanced | APA 7.0 report, 3,000-8,000 words | High | "research [topic]", "deep research", "academic analysis" |
| `quick` | Fidelity | Research brief, 500-1,500 words | Medium | "quick brief", "30 minute summary" |
| `socratic` | Originality | Research Plan Summary + INSIGHT collection | Very High | "guide my research", "help me think through" |
...
```

Five columns:

1. **Mode** — back-tick code, e.g. `` `quick` ``.
2. **Spectrum** — `Fidelity` / `Balanced` / `Originality`.
3. **Output** — what the mode produces, with rough size.
4. **Oversight** — `Low` / `Medium` / `High` / `Very High` — how much user confirmation is required.
5. **Triggers** — keyword phrases that route this mode within the skill.

### Half 2: `MODE_REGISTRY.md`

The repo-level register at `MODE_REGISTRY.md:1-100` is the single source of truth. Every entry there must match the body table. CI lint `scripts/check_spec_consistency.py` (in real ARS) enforces this.

For `mini-ars` we'll keep both halves but skip the explicit consistency lint until Module 13.

## Intent-based vs keyword-based mode activation

Most modes route on **keywords**. Some — notably `socratic` and `plan` — route on **intent signals**. The difference matters:

```markdown
### Socratic Mode Activation

Activate `socratic` mode when the user's **intent** matches any of the following patterns, **regardless of language**.

**Intent signals** (any one is sufficient):
1. User has no clear research question and wants guided thinking
2. User asks to be "led", "guided", or "mentored" through research
3. User expresses uncertainty about what to research or where to start
4. User wants to brainstorm, explore, or clarify a research direction
5. User describes a vague interest without a specific, answerable question
```

ARS uses intent signals when the trigger isn't reducible to a phrase. Anyone might say "I don't know what to research" in dozens of phrasings. Listing them all explodes the keyword table; describing the *signal* is a tighter spec.

**Default rule** (from `deep-research/SKILL.md:115`): when intent is ambiguous between `socratic` and `full`, **prefer `socratic`** — it's safer to guide first than to produce an unwanted report. Originality is a default-safe failure mode.

## Oversight as a separate axis

The Oversight column is orthogonal to the Spectrum:

| | Fidelity | Balanced | Originality |
|---|---|---|---|
| **Low oversight** | `format-convert` | (rare) | (rare) |
| **Medium oversight** | `quick`, `lit-review` | `revision-coach` | (rare) |
| **High oversight** | `revision` | `full`, `outline-only` | (none — Originality demands oversight) |
| **Very High oversight** | (none — Fidelity doesn't need it) | `re-review` (cap) | `socratic`, `plan`, `guided` |

A mode's oversight level is set by what *errors* would cost. Format conversion can be wrong silently and fixed quickly → Low. Socratic dialogue can go in the wrong direction for 20 turns → Very High.

## Common pitfalls

- **Letting `full` mode quietly become Originality.** If `full` is "the default mode," it should be Balanced — neither too rigid nor too loose. Originality is *opt-in*, not default.
- **Adding a mode without updating `MODE_REGISTRY.md`.** Drift kills the dispatcher. Always change both halves at once.
- **Putting a "guided" mode at Low oversight.** Originality + Low oversight = silent drift into hallucination. Originality is always paired with high oversight.
- **Triggering Originality on keywords like "plan".** "Plan a meeting" is not "plan a paper." Intent signals are the safer route.
