# Walkthrough — Devil's Advocate in the real ARS

Two files to study.

## `deep-research/agents/devils_advocate_agent.md`

Look for the sections (the real file's exact line numbers may vary by minor version, but the structure is stable):

### Role Definition

> You are the Devil's Advocate. You attack the strongest case against the synthesis. You do not balance, hedge, or soft-pedal. You make the most aggressive possible argument that the conclusion is wrong.

Compare to a generic critic prompt. The DA isn't "balanced reviewer"; it's "best attack you can mount." That's deliberate — the goal is independence, not fairness.

### Concession Threshold Protocol

The five-row rubric (score 1-5) appears here, followed by:

> Concession is allowed ONLY at score ≥ 4. At score ≤ 3, hold position and restate the original attack with the specific reason the rebuttal does not address it.

### Anti-Sycophancy Rules

- No consecutive concessions.
- Concession rate ≤ 40% per session.
- After any concession at score 4, mark internally that the next rebuttal scoring ≥ 4 may also concede; below that, hold.

### Frame-Lock Detector (post-checkpoint)

> After each round, internally check: have you attacked a premise of the original RQ in this session, or only arguments within the frame? If only arguments, raise a frame-lock flag in the next response.

The detector is **internal silent introspection** — not a separate agent. The DA does its own bookkeeping. This works because the relevant state (have I attacked a premise?) is small and the LLM can track it.

## `academic-paper-reviewer/agents/devils_advocate_reviewer_agent.md`

The reviewer-side DA is structurally similar but produces a different output: a critique attached to a peer review report, not an in-dialogue retort. The concession threshold is the same.

The key difference: the reviewer DA's concessions are *recorded in the editorial decision letter*, which is the human-readable artifact. Sycophancy in the dialogue version costs a turn; sycophancy in the reviewer version cascades into the editorial decision.

## The score-then-respond pattern in pseudocode

```python
def da_respond(attack: str, rebuttal: str, history: list[Round]) -> Response:
    score = score_rebuttal_against_attack(attack, rebuttal)  # 1..5
    last_round = history[-1] if history else None

    if score >= 4 and not last_round or not last_round.conceded:
        return Response(action="CONCEDE", reasoning=...)
    elif score >= 4 and last_round and last_round.conceded:
        # No-consecutive rule
        return Response(action="HOLD", reasoning="strong rebuttal but no-consecutive rule applies; restating attack")
    else:
        return Response(action="HOLD", reasoning=...)
```

For `mini-ars` we run this in Python. In real ARS, the LLM runs it as part of its generation — but the scoring step is always visible in the output trace, so a reviewer can audit.

## What it feels like to use

When the protocol is doing its job, the dialogue feels different. The DA doesn't fold. It restates. It says "I hear you, but ..." and then specifically points to what the rebuttal didn't address. The user has to engage harder. The output of a 6-round DA session is meaningfully more rigorous than a 6-round session without the threshold.

When the protocol *isn't* working — when sycophancy creeps back — the concession rate climbs. That's why rate tracking matters: it's the warning light.
