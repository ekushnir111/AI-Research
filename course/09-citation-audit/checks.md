# Quick checks — Module 09

## 1. Why three layers and not just one (ref) or two (ref + anchor)?

<details>
<summary>Answer</summary>

Each layer is a different verification problem. (1) Surface — the prose claim itself, which a human reader sees. (2) Ref — links the claim to a source in the bibliography; verifiable against Semantic Scholar / OpenAlex (Module 07). (3) Anchor — links the claim to a *passage* in that source; verifiable by fetching the source text. Three layers let you ask three different questions: does the source exist (M2 / Module 07), does the cited passage exist (anchor retrieval), and does the cited passage actually support the claim (the L3 judge). Two-layer wasn't enough — v3.7.1 shipped it, but v3.7.3 added anchors because "the source exists" doesn't prove "the source supports this claim."
</details>

## 2. Why is ANCHORLESS a HIGH-WARN class separate from UNSUPPORTED?

<details>
<summary>Answer</summary>

Different recovery paths. ANCHORLESS = "the producer didn't even tell us where in the source to look" — recovery is *re-emit the citation with an anchor*. UNSUPPORTED = "we looked at the cited passage and the source doesn't say that" — recovery is *change the claim or change the citation*. If you collapsed them into one class, the recovery instruction would be ambiguous and the fix would loop. The 8-row finalizer matrix in `claim_ref_alignment_audit_agent.md` exists precisely to enumerate these distinctions.
</details>

## 3. The audit is opt-in (`ARS_CLAIM_AUDIT=1`). Why not on by default?

<details>
<summary>Answer</summary>

Because the audit is an LLM-as-judge, and an uncalibrated LLM judge is theater. ARS ships a 20-tuple gold set with FNR<0.15 + FPR<0.10 acceptance thresholds; the audit goes default-on only after a calibration run on the deployed model demonstrates the thresholds hold. Until then, opt-in is the honest choice. The pattern: honesty primitives ship paired with calibration data; on-by-default is earned, not assumed.
</details>

## 4. The judge mocked in this module uses keyword overlap. What's wrong with that for production?

<details>
<summary>Answer</summary>

It misses semantic shifts. "Mentorship satisfaction is HIGHER in remote" and "Mentorship outcomes are universally worse in remote" share keywords (mentorship, remote, mentorship satisfaction has overlap) but make opposite claims. A keyword-overlap judge would call this AMBIGUOUS or even SUPPORTED. A real LLM judge reads the semantic content of both passages and can distinguish "supports" from "contradicts." The mock is for *test determinism only* — calibration measures the real LLM's behavior.
</details>

## 5. Same-source hallucination is the deepest threat. How does the L3 audit avoid it?

<details>
<summary>Answer</summary>

The L3 audit is structurally independent of the writer in three ways. (1) **Different prompt** — the judge prompt is `<claim> + <source_excerpt> → judgment`, not `<topic> → draft`. The cognitive task is different. (2) **Different inputs** — the judge sees only the fetched excerpt, not the writer's draft or training history. (3) **External anchor** — the excerpt comes from a real fetch (WebSearch / Crossref / paywall), not from the writer's memory. Together, these three break the failure mode where "the AI that wrote the claim and the AI verifying it share training data."

The audit is not perfect — cross-model verification (`ARS_CROSS_MODEL=1`) adds a fourth independence axis by using a different model entirely. But the three structural breaks are what make the L3 audit different from "ask the writer to grade its own work."
</details>
