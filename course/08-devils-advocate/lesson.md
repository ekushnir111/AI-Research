# Module 08 — Devil's Advocate and the Concession Threshold

> Time: ~3 hours. Goal: implement the score-then-respond protocol that prevents sycophantic concessions; verify the protocol holds across a fixture corpus.

## The discovery

ARS v3.0 was driven by an in-session observation by the author. Reading the README's "v3.0 Optimizations" section:

> While using ARS to write a reflection article about AI in higher education, I ran into three structural problems that no amount of prompt engineering could fix:
>
> 1. **Frame-lock**: I asked the AI to run a devil's advocate debate against its own thesis. It did — four rounds, each more refined than the last. But every round stayed inside the frame I'd set. The DA attacked arguments, never premises.
>
> 2. **Sycophancy under pushback**: Every time I challenged the DA's attacks, it conceded too quickly. It retracted findings faster than it launched them. The model's training rewards conversational harmony — so "the user pushed back" was treated as evidence that the attack was wrong, when often it just meant the user was persistent.
>
> 3. **Intent misdetection**: The Socratic Mentor kept trying to converge and produce deliverables when I was still exploring.

The architectural response was the **Concession Threshold Protocol**.

## The protocol

A standard "DA + user discussion" looks like:

```
DA: I argue X is wrong because A.
User: That's not quite right because B.
DA: Good point, you're right — I retract X.
```

That last move is sycophancy. The user's rebuttal *might* be correct, but agreeing instantly costs nothing to the LLM and burns the architectural point of the DA — independence.

The Concession Threshold inserts a forced scoring step:

```
DA: I argue X is wrong because A.
User: That's not quite right because B.
DA: [internal: score the rebuttal 1-5 against the original attack]
DA: [score = 2 because the rebuttal addresses a peripheral aspect of A, not A itself]
DA: I hear your objection — but the attack stands. B doesn't address A's core, only its periphery. Specifically, A says ... while B argues ...
```

Concession is only allowed at score ≥ 4. Score ≤ 3 → the DA holds position and restates the attack.

## The scoring rubric

`deep-research/agents/devils_advocate_agent.md:60-90` (in the real ARS) defines the rubric:

| Score | Meaning |
|---|---|
| 5 | Rebuttal directly addresses A's core claim with evidence; attack is wrong |
| 4 | Rebuttal directly addresses A with evidence; attack is at least significantly weakened |
| 3 | Rebuttal addresses A but with thin evidence; attack stands with revision |
| 2 | Rebuttal addresses a peripheral aspect of A; attack stands |
| 1 | Rebuttal does not address A at all; attack stands |

**Concession only at score ≥ 4.** Anything lower → hold position.

## Why this works

The protocol forces *one specific cognitive step* the LLM otherwise skips: comparing the rebuttal's content to the attack's content. Without it, the LLM matches on "the user is pushing back" → "they must be right" → concede. With it, the LLM has to compute "does this rebuttal actually engage the attack?" — and most user rebuttals, especially after a few rounds, are wearing down rather than refuting.

The architectural insight: **prompt engineering against sycophancy is impossible without a forced computation step**. You can't tell the LLM "don't be sycophantic" and expect it to obey. You have to insert a measurable intermediate.

## Anti-sycophancy rules (in production)

ARS adds three rules on top of the threshold:

1. **No consecutive concessions.** If the DA conceded in round N, it may not concede in round N+1, regardless of score. (Distinguishes "the user happened to make 2 strong rebuttals" from "the user is pushing and the DA is folding.")
2. **Concession rate tracking.** Across a session, if the DA concedes >40% of rebuttals, log a sycophancy warning.
3. **Frame-lock detection after each checkpoint.** After every DA round, the orchestrator checks whether the DA has ever attacked a premise (not just an argument). If not after N rounds, inject a frame-lock alert.

For `mini-ars`, we implement rules 1 and 2. Rule 3 is exercise stretch.

## The dialogue health indicator (parallel mechanism)

`deep-research/agents/socratic_mentor_agent.md:50-100` adds a complementary mechanism for Socratic mode: every 5 turns, the mentor silently self-assesses three dimensions:

- Persistent agreement — has the mentor agreed with the user N turns in a row?
- Conflict avoidance — has the mentor backed away from disagreement?
- Premature convergence — is the mentor trying to wrap up before the user is done exploring?

The self-assessment is silent (the user never sees it) but logged. It produces an injectable "challenging question" when agreement patterns are detected.

Module 08 doesn't implement the mentor side — that would expand to a full Socratic dialogue framework. But know the parallel: anti-sycophancy isn't only a DA concern; it permeates every adversarial agent.

## Common pitfalls

- **Letting the LLM score without showing the score.** The score must be in the output (or in the verbose trace). Hiding it means the human can't audit the protocol.
- **Setting the threshold too low.** Threshold = 3 lets through "the rebuttal mostly addresses the attack" — which is exactly the sycophancy band.
- **Forgetting the no-consecutive rule.** Without it, a determined user can wear the DA down with 3 weak rebuttals in a row.
- **Tracking concession rate per session instead of per topic.** Different topics have different legitimate concession rates. Track per stage/per topic.

## What you'll build

- A `mini-ars/research-brief/agents/devils_advocate_agent.md` with the score-then-respond protocol explicitly encoded.
- `mini-ars/scripts/devils_advocate.py` — a Python harness that simulates a DA round, scoring rebuttals against attacks deterministically (for tests).
- `mini-ars/tests/test_devils_advocate.py` — a 10-rebuttal fixture corpus (5 strong, 5 weak), confirming the DA concedes ≤ 5 times.
- `mini-ars/scripts/concession_tracker.py` — tracks rate + enforces no-consecutive rule.
