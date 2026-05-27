# Glossary

Terms introduced in this course, ordered by first appearance.

| Term | Definition |
|---|---|
| **Skill** | Module 01. A folder of Markdown files that Claude Code reads as instructions; entry point is `SKILL.md`. The user-facing unit of the plugin. |
| **`description` (frontmatter)** | Module 01. The routing string scanned by Claude Code's dispatcher when picking which skill to load. Must include `Triggers on:` keywords. |
| **Trigger Keyword** | Module 01. A literal substring matched at dispatch time to route a user message to a skill. Bilingual (EN + zh-TW) in ARS. |
| **`data_access_level`** | Module 01. Declarative annotation on a skill — one of `raw` / `redacted` / `verified_only`. Enforced by `scripts/check_data_access_level.py`. |
| **Agent** | Module 02. A single Markdown file under `<skill>/agents/`. Internal dispatch target, invoked by the skill body. Has a Role, a Phase Boundary, Core Principles, a Process, and an Output Schema. |
| **Phase Boundary** | Module 02. The clause in every agent file specifying which phase directories it MAY READ and which it MUST NOT WRITE. Added in v3.9.2 to close issue #133 (scope inflation). |
| **`IRON RULE`** | Module 02. The literal phrasing convention for Anti-Patterns. Grep-able by CI lint; carries through generation more reliably than soft phrasing. |
| **Mode** | Module 03. A within-skill behavior selector — a separate set of trigger conditions + execution flow + output shape. ARS ships 25 modes across 4 skills. |
| **Fidelity / Balanced / Originality** | Module 03. The mode spectrum from Lu et al. (2026). Fidelity = template-heavy reproducible output; Originality = template-light exploratory output. |
| **Oversight Level** | Module 03. `Low` / `Medium` / `High` / `Very High` — how many user-confirmation checkpoints a mode requires. Orthogonal to the Spectrum. |
| **Handoff Schema** | Module 04. The typed contract between two agents. ARS keeps two layers: a Markdown spec (`shared/handoff_schemas.md`) and a JSON Schema (`shared/contracts/*.schema.json`). |
| **`additionalProperties: false`** | Module 04. The closed-schema convention. Catches typos at validation time; makes the contract a deliberate set of fields, not a soft suggestion. |
| **Cross-field invariant** | Module 04. A constraint relating multiple fields or aggregating across array entries. JSON Schema can't express most of these; a Python lint does. |
| **Phase-scoped directory** | Module 05. The `phaseN_*/` directory convention that makes Phase Boundary clauses concrete. Agent N reads `phaseM_*/` for M ≤ N; writes only its own. |
| **Dispatcher** | Module 05. The pipeline driver. Real ARS uses `pipeline_orchestrator_agent.md`; `mini-ars` uses Python. Does detection + dispatch + validation between phases. |
| **Quality Gate** | Module 06. A stage boundary that requires both machine verification *and* explicit user acknowledgment. Stage 2.5 and 4.5 in real ARS. |
| **Decision-heavy checkpoint** | Module 06. User chooses a branch (RQ approval, editorial decision, format selection). Marked 🧑 in `docs/ARCHITECTURE.md` §1. |
| **Integrity gate** | Module 06. Machine verification + user acknowledgment. Marked ✓. Cannot be skipped. |
| **Override** | Module 06. A user-logged exception to a gate verdict. Captures `mode`, `rationale`, `user`, `at`. Allowed for soft modes (M2/M4/M7) at Stage 2.5; never at 4.5. |
| **7-mode AI Failure Checklist** | Module 07. M1–M7. Taken from Lu et al. (2026) *The AI Scientist*'s Limitations section. The canonical Stage 2.5 / 4.5 audit. |
| **`CLEAR / SUSPECTED / INSUFFICIENT_EVIDENCE`** | Module 07. The three verdict states per mode. INSUFFICIENT_EVIDENCE is a *halting state*, not a passing state. |
| **Hard mode / Soft mode** | Module 07. Hard (M1/M3/M5/M6) — integrity of the findings; no override at 4.5. Soft (M2/M4/M7) — peripheral; override allowed with logged rationale. |
| **`VerifierUnavailable`** | Module 07. The degradation signal raised by a citation verifier (Semantic Scholar / OpenAlex / Crossref) when its backend is down. Triggers INSUFFICIENT_EVIDENCE. |
| **CompositeVerifier** | Module 07. Pattern: try multiple verifier backends in order; fall through on Unavailable; raise only when all are down. Mirrors v3.9 cross-index triangulation. |
| **5-type citation hallucination taxonomy** | Module 07. TF / PAC / IH / PH / SH from GPTZero × NeurIPS 2025 + Adams et al. 2026. Drives `integrity_verification_agent`'s detection strategies. |
| **Mashup Fabrication (PH)** | Module 07. The Lin et al. (2020) case in `integrity_verification_agent.md` — real elements from different sources blended into one fake reference. ~18% of hallucinations. |
| **Same-source hallucination** | Module 07 + 09. The failure mode where the AI that wrote a claim and the AI verifying it share training data; fabrications that "feel right" pass undetected. |
| **Devil's Advocate (DA)** | Module 08. The adversarial agent. Role is "best attack you can mount," not "balanced reviewer." Independence over harmony. |
| **Concession Threshold Protocol** | Module 08. DA must score every user rebuttal 1–5 before responding; concession only at score ≥ 4. Prevents sycophantic agreement. |
| **No-consecutive concession** | Module 08. After a concession, the next round must HOLD regardless of score. Distinguishes legitimate strong rebuttals from sustained user pushback. |
| **Frame-lock** | Module 08. The failure mode where the DA only attacks arguments within the user's framing, never the premise. Detector flags absence of premise-attacks after N rounds. |
| **Dialogue Health Indicator** | Module 08 (parallel mechanism). Socratic-mode self-assessment every 5 turns. Silent introspection; logged but invisible to user. |
| **Three-Layer Citation Emission** | Module 09. `<surface text> <!--ref:slug--><!--anchor:<kind>:<value>-->`. Adds locators (quote / page / section / paragraph) on top of refs. v3.7.3. |
| **L3 Audit** | Module 09. Claim-faithfulness audit. LLM-as-judge that fetches the source at the anchor and judges whether the cited passage supports the claim. v3.8, opt-in. |
| **`SUPPORTED / UNSUPPORTED / AMBIGUOUS / RETRIEVAL_FAILED`** | Module 09. The four judgment verdicts in `claim_audit_result.schema.json`. |
| **HIGH-WARN class** | Module 09. Defect classes that gate-refuse output via the formatter REFUSE rules 6–10. `CLAIM-NOT-SUPPORTED`, `ANCHORLESS`, `FABRICATED-REFERENCE`, etc. |
| **Calibration runner** | Module 09. The gold-set evaluator (`scripts/test_claim_audit_calibration.py`) that gates the L3 audit's deployment. FNR < 0.15, FPR < 0.10. |
| **Material Passport** | Module 10. The single cross-stage state object. `passport.yaml`. Schema 9 in `shared/handoff_schemas.md`. Carries verification_status, ledger, audit results. |
| **Reset Boundary** | Module 10. An append-only ledger entry recording a checkpoint state with a content-addressable hash. v3.6.3. |
| **`resume_from_passport=<hash>`** | Module 10. The CLI invocation that lets a fresh Claude session continue from a recorded boundary. Refuses double-resume. |
| **Canonical placeholder hash** | Module 10. The pattern of replacing the `hash` field with `"000000000000"` before computing the hash — solves self-referential circularity without losing identity. |
| **Adapter** | Module 11. A producer that consumes an external corpus (Zotero / Obsidian / PDFs / `.bib`) and emits `passport.yaml` + `rejection_log.yaml`. Runs out-of-band. |
| **Iron Rules (4)** | Module 11. Same criteria / No silent skip / No corpus mutation / Graceful parse failure. Govern Phase 1 consumers of `literature_corpus[]`. |
| **`rejection_log.yaml`** | Module 11. Always emitted alongside `passport.yaml`. Every dropped entry gets a logged reason. Empty file is acceptable; missing file is not. |
| **Plugin manifest** | Module 12. `.claude-plugin/plugin.json` + `marketplace.json`. ~30 lines. Lets a single GitHub repo serve both the marketplace listing and the plugin source. |
| **Slash command** | Module 12. `commands/<slug>.md` — Markdown file with frontmatter pinning the model (opus / sonnet / inherit; never haiku). |
| **SessionStart hook** | Module 12. `hooks/hooks.json` event source. Runs an announce script that injects `additionalContext` into the LLM's first turn. |
| **Bash 3.2 / POSIX-sh compatibility** | Module 12. Constraint for portable announce scripts — macOS ships bash 3.2 by default. |
| **Orchestrator** | Module 13. The state machine that detects intent, dispatches skills, runs gates, manages transitions, writes ledger entries. Does no substantive work. |
| **`### Resume Acknowledged`** | Module 13. The user-visible block the orchestrator prints when resuming from a passport. Auditable; never silent. |
| **Retry budget** | Module 13. Max retries on integrity-gate failure (3 in real ARS). On exhaustion: `RETRY_EXHAUSTED`, halt loudly. Silent advancement is the failure mode. |
| **Dispatch envelope** | Module 13. The structured artifact describing a planned skill invocation. Auditable before execution; enables replay. |
