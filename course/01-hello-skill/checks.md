# Quick checks — Module 01

## 1. The dispatcher decides which skill to load by reading what?

<details>
<summary>Answer</summary>

The `description` string in each skill's YAML frontmatter. It scans across all available skill descriptions and matches against the user's message. The body of every SKILL.md is *not* scanned at routing time — only after a skill is chosen. That's why every meaningful trigger keyword has to appear in the description.
</details>

## 2. Why does `deep-research/SKILL.md` list trigger keywords in both English and Traditional Chinese?

<details>
<summary>Answer</summary>

The dispatcher does literal substring matching before any embedding-based reasoning. Users who write in Traditional Chinese would not match an English-only trigger list. The intent-based block for Socratic mode (lines 130–160) is a deliberate exception — it matches *meaning* across languages — but for general routing, listing each language explicitly is the reliable path.
</details>

## 3. The lint `check_data_access_level.py` runs in CI. What does it actually check?

<details>
<summary>Answer</summary>

That every `SKILL.md` carries a `data_access_level` field with a value in the enum `{raw, redacted, verified_only}`. It is a *declarative* check — it does not inspect runtime context windows. The runtime enforcement actually happens at integrity gates (Stage 2.5 / 4.5), where machine verification + user acknowledgment together gatekeep the transition from `raw` → `redacted` → `verified_only`.
</details>

## 4. Could you put trigger keywords only in an agent file, not in `SKILL.md`?

<details>
<summary>Answer</summary>

No — and this is a common confusion. Agents are *internal* dispatch targets, invoked from within a skill body using the `Task` tool. They have no role in user-facing routing. The dispatcher never reads agent files when picking a skill. So an agent-only keyword wouldn't be matched.
</details>

## 5. The `description` strings in ARS skills are 1–3 sentences long and pack a lot in. What's the trade-off?

<details>
<summary>Answer</summary>

Longer descriptions match more trigger phrases (good for recall) but slow the dispatcher and burn context tokens (bad for cost). They also risk false positives — a keyword like "review" could match `deep-research` *or* `academic-paper-reviewer`. ARS handles this with explicit `### Does NOT Trigger` tables in the body, plus a `## Distinction from <peer>` table on the most-confusable pairs. The pattern: pack the description, then disambiguate in the body for the cases routing alone can't disentangle.
</details>
