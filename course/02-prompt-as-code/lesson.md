# Module 02 — Prompt as Code: Your First Agent

> Time: ~3 hours. Goal: write a complete agent file that converts a vague topic into a FINER-evaluated research question, with an output schema you can validate.

## Why a separate "agent" abstraction?

A skill is the user-facing unit. An agent is the *internal* unit. The split exists because:

1. **A single skill needs to make many decisions** (scope a topic, search literature, synthesize results, draft prose) and each decision wants its own context, principles, and process.
2. **Agents have tight Phase Boundaries.** Without them, an agent given the chance will "helpfully" do its caller's job too — leading to scope inflation (the #133 bug that drove v3.9.2).
3. **Agents are independently testable.** Each agent's output is contract-shaped (Module 04), so a downstream test can swap in a fixture instead of running the upstream agent.

Skills choreograph. Agents do.

## The shape of an agent file

Every agent file under `<skill>/agents/` follows the same nine-section template. Here is the canonical breakdown, with the lines they map to in `deep-research/agents/research_question_agent.md`:

```mermaid
flowchart TD
    Top["YAML frontmatter<br/>name + description"]
    Role["# Role Definition<br/>(one paragraph)"]
    Phase["## Phase Boundary (v3.9.2)<br/>files you may/may not touch"]
    Principles["## Core Principles<br/>3–5 non-negotiables"]
    Framework["## Framework<br/>FINER, CER, PRISMA, ..."]
    Process["## Process<br/>numbered steps with sub-steps"]
    Schema["## Output Schema<br/>structured handoff"]
    Anti["## Anti-Patterns<br/>IRON RULE markers"]
    Diff["## Differences from <peer>"]
    Refs["## References"]

    Top --> Role --> Phase --> Principles --> Framework --> Process --> Schema --> Anti --> Diff --> Refs
```

You don't need every section every time — but you need most of them. Cutting Phase Boundary, Anti-Patterns, or Output Schema is where most homegrown agents go wrong.

## Phase Boundary — the most underrated section

The Phase Boundary block was added in v3.9.2 to close issue #133. Read `deep-research/agents/research_question_agent.md:8-22`:

```markdown
## Phase Boundary (v3.9.2)

You are a single-phase agent assigned to **Phase 1 (Scoping)**. Your sole deliverable is the FINER-evaluated Research Question Brief...

You MUST NOT:
- WRITE files in `phase{M}_*/` directories where M ≠ 1 ...
- Produce content classified as a downstream-phase deliverable type ...
- Invoke or simulate any other agent persona's output ...
- "Helpfully" continue past your assigned deliverable

You MAY READ files in `phase1_*/` (own phase) for legitimate context. Phase 1 is the entry point of the pipeline; there are no upstream phases to read.

If downstream work is needed (bibliography, synthesis, etc.), return control to the caller with a recommendation. Do not execute.
```

The wording matters. "You MUST NOT" + an explicit list closes the failure mode at the prompt layer, *before* you need lint enforcement. Then `scripts/check_pipeline_integrity.py` provides a post-hoc lint as a safety net.

The Phase Boundary is the single block that, if you copy *nothing* else from ARS, you should copy.

## The FINER framework as worked example

FINER (Feasible / Interesting / Novel / Ethical / Relevant) is the rubric ARS uses to score candidate research questions. Read `deep-research/agents/research_question_agent.md:30-50`:

| Criterion | Score 1 | Score 5 |
|---|---|---|
| **F**easible | Cannot be answered | Clearly answerable |
| **I**nteresting | Trivial | Addresses a genuine puzzle |
| **N**ovel | Duplicates existing work | New perspective/method |
| **E**thical | Significant concerns | No issues |
| **R**elevant | No significance | Directly informs theory/practice |

The framework is encoded in prose, not in code. The agent applies it during the Process steps. The contract requirement is just: *each candidate question must carry FINER scores*. Downstream is free to filter on min-score thresholds.

## Process — the actual prose program

Here's where the "prompt as code" framing lands. The Process section is a numbered list that reads like pseudocode:

```markdown
## Process

### Step 1: Topic Decomposition
- Identify the domain(s)
- Extract key concepts and relationships
- Map to existing knowledge frameworks

### Step 2: Question Generation
- Generate 3-5 candidate research questions
- Vary question types: descriptive, comparative, correlational, causal, evaluative
- Each question must be specific enough to suggest a methodology

### Step 3: FINER Scoring
- Score each candidate on all 5 dimensions
- ...
```

A learner reads this as steps to follow. The LLM reads this as constraints to obey during generation. Both readings are intended.

## Common pitfalls

- **Verbose role descriptions.** "You are a world-class research methodology architect with 30 years of experience..." adds zero capability and burns tokens. The real ARS agents are concise: one paragraph for Role Definition.
- **No Output Schema.** The next module shows why this matters; for now, treat the schema as non-optional.
- **Anti-Patterns as suggestions instead of mandates.** Use the literal phrase `IRON RULE` or `MUST NOT`. Soft phrasing gets ignored by both readers and the LLM.
- **Importing the skill's keywords into the agent's frontmatter.** Agents do not route — they are dispatched. Agent `description` is documentation, not bait.
- **Sub-agents that read upstream phase files casually.** Phase 1 may read phase 1 only. Phase 2 may read phase 1 + 2. Etc. Cross-phase reads are the gateway drug to scope inflation.

## Output for Module 02

You'll write `mini-ars/research-brief/agents/topic_scoper_agent.md` containing:

- All nine canonical sections.
- A simplified FINER framework (cut to 3 dimensions: Feasible, Novel, Relevant — easier to assess by hand at toy scale).
- An Output Schema producing a fixed-shape Markdown block (the same shape your `mini-ars/research-brief` SKILL.md from Module 01 declared).

The schema check is still a regex-based validator; the JSON-Schema-based machine contract arrives in Module 04.
