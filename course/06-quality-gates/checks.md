# Quick checks — Module 06

## 1. Why is the acknowledgment a *separate* step from the machine verdict?

<details>
<summary>Answer</summary>

Because the machine verdict (PASS) is what the tool says; the acknowledgment is what the human says. If the machine auto-advanced on PASS, the user would never look at the report — and the report is the whole point. The friction of typing `ACK` is the design lever that turns a printout into a checkpoint. The same logic applies to ARS at Stage 2.5 and Stage 4.5: the report is machine-generated; the gate only opens when the user explicitly acknowledges it.
</details>

## 2. What's the difference between SUSPECTED and INSUFFICIENT_EVIDENCE?

<details>
<summary>Answer</summary>

SUSPECTED means the check ran and found a positive signal that something is wrong — flag it. INSUFFICIENT_EVIDENCE means the check could not run reliably — no API access, no source text, etc. The distinction matters: SUSPECTED triggers a producer-side retry; INSUFFICIENT_EVIDENCE for some modes (M1/M3/M5/M6) is a soft fail (the user can choose to advance), and for other modes (M2/M7) it can advance with logged override. The taxonomy is in `academic-pipeline/references/ai_research_failure_modes.md`.
</details>

## 3. Why does ARS allow user override at Stage 2.5 but not at Stage 4.5?

<details>
<summary>Answer</summary>

Stage 2.5 is the *first* integrity check — there is still room downstream to catch a misjudgment. Stage 4.5 is the final check before publication; zero-tolerance is appropriate because there's no further safety net. The asymmetry is deliberate: be permissive when you have follow-up; be strict when you don't. For `mini-ars` we collapse to a single gate, but the principle would apply: the *last* gate is the one that refuses override.
</details>

## 4. The override log captures `rationale`, `user`, and `at`. Why all three?

<details>
<summary>Answer</summary>

- `rationale` answers "why did we override?" — used in post-mortems and in the Stage 6 Process Summary to show where human judgment overrode machine verdict.
- `user` answers "who decided?" — even in single-user mode, it makes the record self-attesting.
- `at` answers "when?" — lets you correlate overrides with other timeline events (a paper rejected for a citation issue maps back to "we overrode M2 on March 5").

Together they make the override *auditable*. Real ARS extends this into the Material Passport ledger so cross-session audits are possible.
</details>

## 5. The mode checks are deterministic. Could they instead ask an LLM "does this look hallucinated to you"?

<details>
<summary>Answer</summary>

They could, and real ARS does — for harder modes like M3 (hallucinated experimental result). But the architecture insists on two properties: (1) the verdict must be reproducible, and (2) the verdict must be cheap to recompute. LLM-as-judge calls satisfy neither: they vary across runs and cost money. The pattern in real ARS is deterministic checks for the cheap modes (M2 via Semantic Scholar API; M4 via tier audit) plus LLM-as-judge for the modes that require deep reading (M3, M7), with calibration data (FNR<0.15, FPR<0.10) governing the LLM judge's deployment. Determinism first; intelligence where you must.
</details>
