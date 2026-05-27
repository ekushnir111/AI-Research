# Quick checks — Module 07

## 1. Why does ARS distinguish hard modes (M1/M3/M5/M6) from soft modes (M2/M4/M7)?

<details>
<summary>Answer</summary>

Recoverability. Hard modes affect the integrity of the *findings themselves* — an implementation bug, a hallucinated result, a fabricated methodology. There's no graceful degradation; either the claim is supported or it isn't. Soft modes affect *peripheral integrity* — a missing citation can be replaced, a thin bibliography can be supplemented, a frame-lock can be loosened. Override is allowed for soft modes because there's a recovery path; hard-mode override is allowed at Stage 2.5 but never at Stage 4.5.
</details>

## 2. Why is INSUFFICIENT_EVIDENCE not just SUSPECTED-in-disguise?

<details>
<summary>Answer</summary>

Because the verdicts have different recovery paths. SUSPECTED → the producer fixes the artifact. INSUFFICIENT_EVIDENCE → the verifier needs to be re-run (different API, different time), not the artifact. If we collapsed them, the producer would chase ghosts trying to "fix" issues that were really about verifier downtime. The taxonomy preserves the difference so the recovery is correct.
</details>

## 3. Why is M2 implemented with a Protocol + pluggable backends?

<details>
<summary>Answer</summary>

Three reasons. (1) Different backends have different coverage — Semantic Scholar misses some venues that OpenAlex catches and vice versa. Triangulation across multiple backends (real ARS v3.9) reduces false negatives. (2) Backends fail. A non-pluggable verifier dies when its single API is down; a Composite degrades gracefully. (3) Testability — `MockVerifier(corpus=[...])` lets you reproduce specific failure conditions deterministically in CI, without spinning up the real API.
</details>

## 4. The Lin et al. (2020) Mashup Fabrication escaped 3 rounds of integrity checking. What was the missing rule?

<details>
<summary>Answer</summary>

"Verify ALL metadata against ONE source." The mashup combined real authors (correct), a real venue (correct), a real-sounding subtitle (from a different real paper), and fabricated page numbers — each field individually plausible. The detection rule that catches this isn't "is each field real?" but "do all fields belong to *the same publication*?" That requires fetching the publisher page once and cross-referencing every field against it. ARS encodes this in the Anti-Hallucination Mandate at `integrity_verification_agent.md:14-25`.
</details>

## 5. Why don't we just ask an LLM "is this citation hallucinated?"

<details>
<summary>Answer</summary>

Same-source hallucination. The LLM that wrote the citation and the LLM verifying it share training data — fabricated references that "feel right" pass undetected. The fix is *non-LLM verification at the source layer*: WebSearch, Semantic Scholar API, Crossref. The LLM's job is to consume the verification result, not to perform the verification. This is the deepest architectural insight in ARS: the verifier must be epistemically independent of the producer, or the verification is theater.
</details>
