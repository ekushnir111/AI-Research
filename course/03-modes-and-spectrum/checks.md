# Quick checks — Module 03

## 1. Why does ARS separate "spectrum" (Fidelity/Balanced/Originality) from "oversight" (Low → Very High)?

<details>
<summary>Answer</summary>

They measure different things. Spectrum is about how much template structure you push into the model's context at mode start (Lu et al. 2026 — heavy templates produce lower-variance higher-mean output; light templates produce higher-variance higher-ceiling output). Oversight is about how many user-confirmation checkpoints the mode requires. Both matter, but for different reasons. A `lit-review` is Fidelity + Medium oversight — heavy template, but a human still has to sanity-check the source list. A `socratic` mode is Originality + Very High oversight — light template, but the human is in the loop every turn anyway.
</details>

## 2. Why is every Originality mode also Very High oversight?

<details>
<summary>Answer</summary>

Because Originality means the template doesn't constrain the model — the model can drift far from intent. Without high oversight, that freedom becomes silent hallucination. The pairing is structural: Originality modes only make sense when the human is the steering wheel. You will not find a Low-oversight Originality mode anywhere in ARS, and you shouldn't add one to `mini-ars`.
</details>

## 3. What's the "default rule" between `socratic` and `quick` in `deep-research/SKILL.md`, and why is it specifically this direction?

<details>
<summary>Answer</summary>

"When intent is ambiguous between `socratic` and `full`, prefer `socratic`." The reason is asymmetric cost: if you guess `socratic` wrong, the user gets two clarifying questions and then says "just give me the brief" — minor cost. If you guess `full` wrong, you produce 3,000 words the user didn't want and burn ~$0.50 of inference. Cheap recoverable error beats expensive irrecoverable error. The same logic applies in `mini-ars` between `socratic` and `quick`.
</details>

## 4. The lit-review mode is Fidelity. What's the template that gets loaded?

<details>
<summary>Answer</summary>

A combination of `deep-research/templates/literature_matrix_template.md` (the source-by-attribute grid) and the Schema 2 (Bibliography) handoff schema shape (`shared/handoff_schemas.md` line ~80). Loading these into the agent's context at mode start gives the LLM strong structural priors — every source must have an `id`, `doi`, `evidence_tier`, `quality_tier`, `relevance`, `annotation`. The "heavy template" isn't a single file; it's the *bundle* of templates + schema + protocols pulled in by the agent's references list. We'll start writing those in Module 04.
</details>

## 5. You added a mode but forgot to update `MODE_REGISTRY.md`. What goes wrong?

<details>
<summary>Answer</summary>

Two things, both subtle. (1) Drift — if someone else later modifies the SKILL.md table without checking the registry, you end up with two sources of truth that disagree, and the dispatcher's behavior depends on which one Claude picks up first. (2) Documentation and intent disappear — the registry is the file that tells outside contributors "these are the modes; this is the design." If you only update SKILL.md, the next reader has to reverse-engineer the choice. The CI lint (real ARS `check_spec_consistency.py`, course `check_modes_consistency.py`) exists to catch this exact failure.
</details>
