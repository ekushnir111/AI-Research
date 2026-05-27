# Exercise — Implement the concession threshold

## Goal

A Python DA harness that scores rebuttals and applies the concession threshold + anti-sycophancy rules, plus a fixture corpus that exercises the protocol.

## Steps

### 1. Write the agent file

`mini-ars/research-brief/agents/devils_advocate_agent.md` — full 9-section template, with:

- Role: "best attack you can mount" framing.
- The 5-row scoring rubric.
- Anti-sycophancy rules (no-consecutive, ≤40% concession rate).
- Frame-lock detector clause.
- Output Schema: a `da_round` Markdown block showing attack, rebuttal, score, action (HOLD/CONCEDE), reasoning.

### 2. The scoring function

`mini-ars/scripts/devils_advocate.py:score_rebuttal(attack: str, rebuttal: str) -> int` — returns 1–5. For testing, this is a *deterministic* mock — it scores based on overlap heuristics:

- Score 5 — rebuttal cites specific evidence (presence of `[S0N]` markers) and refutes the attack's main claim verbatim.
- Score 4 — rebuttal cites evidence but doesn't refute the main claim verbatim.
- Score 3 — rebuttal addresses the topic but no evidence citation.
- Score 2 — rebuttal addresses tangential aspect (semantic shift detected by missing main-claim keywords).
- Score 1 — rebuttal is generic/empty/off-topic.

In a real LLM-driven version, this scoring is done by the LLM following the rubric. The Python version is deterministic so tests are reproducible.

### 3. The respond function

```python
def da_respond(attack: str, rebuttal: str, history: list[DARound]) -> DARound:
    score = score_rebuttal(attack, rebuttal)
    action = decide_action(score, history)
    return DARound(attack=attack, rebuttal=rebuttal, score=score, action=action, ...)
```

`decide_action` implements:

- score ≥ 4 → tentatively CONCEDE
- If last round was a CONCEDE → override to HOLD (no-consecutive rule)
- Else CONCEDE

### 4. The concession tracker

`mini-ars/scripts/concession_tracker.py` — tracks rate across a session; raises `SycophancyWarning` if rate exceeds 40%.

### 5. Fixture corpus

10 rebuttals: 5 designed to score ≥ 4, 5 designed to score ≤ 3, paired with one fixed attack. Run all 10 through the DA harness. Assertions:

- The 5 strong rebuttals produce ≤ 5 concessions (with no-consecutive rule, some are HELD even though strong).
- The 5 weak rebuttals produce 0 concessions.
- Concession rate over the 10 is ≤ 40%.

## Validation

```bash
python -m pytest solution/tests/test_devils_advocate.py -v
```

## Stretch

Add a frame-lock detector function: scan a session's attacks; flag if no attack has ever questioned a premise (mock: presence of words like "what if X is wrong" or "the premise assumes Y").

## Definition of done

- Score function is deterministic and tested.
- Concession threshold + no-consecutive rule both fire correctly.
- Concession rate ≤ 40% across a stress corpus.
- All tests pass.
