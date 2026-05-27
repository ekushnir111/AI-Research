# Quick checks — Module 08

## 1. Why is the *forced scoring step* the key to anti-sycophancy?

<details>
<summary>Answer</summary>

Because sycophancy is a pattern-matched response: the LLM sees "user pushed back" → "agree." Inserting a measurable intermediate (a 1-5 score against an explicit rubric) breaks the pattern. The LLM has to compute "does this rebuttal actually engage the attack?" — a computation it skips when there's no scoring step. The score doesn't have to be perfect; it just has to be *present* and *visible*. Visibility makes the LLM compute it; presence makes the result auditable.
</details>

## 2. Why no-consecutive concessions?

<details>
<summary>Answer</summary>

Two strong rebuttals in a row look identical to a determined user wearing the DA down. The no-consecutive rule distinguishes "you've made two genuinely strong points" from "you've made one strong point and then a pushback that LLM-scoring is mis-rating." The user can still get the concession on round N+2 (the rule resets after one HOLD round). Real ARS extends this: after a single concession at score 4, the next round needs score 5 to concede.
</details>

## 3. The DA's score is visible in the output. Why?

<details>
<summary>Answer</summary>

Auditability. The score is the protocol's enforcement; hidden scores can't be checked. When a session looks suspicious in retrospect — "the DA conceded too easily on round 3" — the score is the evidence that lets you replay the decision. Visibility also keeps the LLM honest: if it knows the score will be inspected, it computes it more carefully than if the score were invisible.
</details>

## 4. The DA's role is "best attack you can mount," not "balanced reviewer." Why is balance the wrong framing?

<details>
<summary>Answer</summary>

Independence requires asymmetry. If the DA were "balanced," it would be the same agent as the synthesist with a different label — and the same training data would produce the same blind spots. By framing the DA as adversarial ("best attack"), the protocol pushes the LLM toward arguments it would otherwise self-censor. Balance gets you a polite second opinion; adversariality gets you a stress test. ARS wants the stress test.
</details>

## 5. The author's v3.0 discovery was about three problems at once (frame-lock, sycophancy, intent misdetection). Why list them together?

<details>
<summary>Answer</summary>

Because they share a root cause: the LLM's default training reward favors *conversational harmony*. Frame-lock = stay inside the user's framing because challenging it disturbs harmony. Sycophancy = concede because agreement is harmonious. Intent misdetection = converge prematurely because finishing is harmonious. The three are surface manifestations of the same gradient. ARS responds with three different protocols because the manifestations differ — but each protocol forces a measurable intermediate computation that breaks the harmony-seeking shortcut.
</details>
