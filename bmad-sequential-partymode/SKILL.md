---
name: bmad-sequential-partymode
description: >-
  Extends bmad-sequential-prd-global. Same PRD-driven Sequential Thinking order,
  but every thought runs a Party Triad first—three BMAD agents (from agent-manifest)
  dialogue in-character, then the primary BMAD skill output is produced. Writes one
  professional-format step markdown per thought (no party transcript in step files); party
  dialogue excerpt stays in the prompt log only. Use when the
  user wants Sequential Thinking + BMAD with multi-agent party discussion per phase,
  tri-dialogue per thought, or "sequential party mode".
---

# BMAD Sequential Party Mode

## When to use

- Same goals as **`bmad-sequential-prd-global`**: deliver from `prd.md` with Sequential Thinking, BMAD skills per thought, and guardrails through basic design, detail design, implementation, and QA.
- **Additional requirement**: each numbered thought must include a **Party Triad**—exactly **three** agents from `_bmad/_config/agent-manifest.csv` who **speak to each other in turn** (cross-talk), then the facilitator merges their discussion into that thought’s artifact, and **persists one professional step markdown file** plus a **concise chat step summary** (no party script in those outputs—see **Per-step outputs** below).

If the user only wants linear BMAD steps without tri-dialogue, use `bmad-sequential-prd-global` instead.

## Relationship to other skills

- **Extends** `bmad-sequential-prd-global`: same thought order, step intents, exit criteria, and “no code before detail design” guardrails.
- **Party behavior** aligns with `bmad-party-mode` (personas, cross-talk, manifest-driven roles). You do not need to load the full party roster—only the **triad** for the current thought.
- Use the **`sequentialthinking`** MCP tool to keep `thoughtNumber`, revisions, and branches consistent with the global workflow.

## Party Triad protocol (required every thought)

### Setup

1. Resolve project paths from `_bmad/core/config.yaml` when present (`communication_language`, `document_output_language`, `output_folder`).
2. Load **`_bmad/_config/agent-manifest.csv`**. For each triad member, use **canonicalId**, **displayName**, **role**, **identity**, **communicationStyle**, and **principles** so responses stay in character.
3. Optionally deepen persona from the `path` column (agent markdown) if a thought is high-risk or blocked.

### Triad selection

**Default triads by thought** (override if the user names three `canonicalId` values):

| Thought | Primary BMAD skill (same as global) | Default triad (canonicalId) | Triad focus |
|--------|----------------------------------------|-----------------------------|-------------|
| 0 | `bmad-brainstorming` | `bmad-pm`, `bmad-analyst`, `bmad-ux-designer` | Jobs-to-be-done, evidence, experience risks |
| 1 | `bmad-analyst` | `bmad-analyst`, `bmad-pm`, `bmad-architect` | Requirements vs scope vs feasibility |
| 2 | `bmad-create-architecture` / `bmad-architect` / `bmad-bmm-create-architecture` | `bmad-architect`, `bmad-analyst`, `bmad-dev` | Boundaries, trade-offs, buildability |
| 3 | `bmad-bmm-create-ux-design` or architecture-locked basic design | `bmad-ux-designer`, `bmad-pm`, `bmad-architect` | Flows, scope, constraints |
| 4 | `bmad-quick-spec` or `bmad-create-story` / `bmad-bmm-create-story` | `bmad-sm`, `bmad-dev`, `bmad-architect` | Slices, AC, contracts, dependencies |
| 5 | `bmad-quick-dev-new-preview` or `bmad-dev` | `bmad-dev`, `bmad-qa`, `bmad-architect` | Implementation, tests, consistency |
| 6 | `bmad-qa` (+ optional `bmad-qa-generate-e2e-tests`) | `bmad-qa`, `bmad-dev`, `bmad-sm` | Coverage, regressions, acceptance |
| Final (validation) | (coverage matrix + status) | `bmad-pm`, `bmad-qa`, `bmad-analyst` | Ship readiness vs requirements vs quality |

### Dialogue structure (minimum)

Within **one** facilitator turn for that Sequential thought (before executing the primary BMAD skill work):

1. **Cycle 1 — speak in order**  
   **Agent 1** opens with 1–3 short paragraphs on the thought’s topic, addressing the user goal and `prd.md` context.  
   **Agent 2** responds **to Agent 1** by name: challenge, extend, or ask a clarifying question.  
   **Agent 3** responds **to both**: synthesize, or play devil’s advocate with concrete criteria (risk, NFR, ambiguity).

2. **Cycle 2 (recommended)** for Thoughts **0, 2, 4**, and whenever Thought status would be `partial` / `blocked` after Cycle 1:  
   **Agent 1** replies to the thread (resolve or concede one tension).  
   **Agent 2** and **Agent 3** each add **one** short follow-up (no new topics).

3. **Facilitator merge** (still in the same thought):  
   - Bullet list **Party outcomes** (decisions, open questions, explicit disagreements carried forward).  
   - Then produce the **primary BMAD deliverable** for that thought, **consistent** with the triad discussion (do not ignore a valid objection from the triad).

### Quality rules

- **Productive disagreement**: At least **one** substantive tension (trade-off, risk, or scope challenge) in Thoughts **2** and **4** unless the user explicitly waives it.
- **No circular chatter**: If the triad repeats itself, stop after Cycle 1 and summarize.
- **User questions**: If any triad member asks the **user** a blocking question, stop the party thread for that thought, surface the question prominently, and set status `blocked` until answered.
- **Language**: Match `communication_language` / `document_output_language` from config when set; otherwise match the user’s language.

## Required step order

Same as **bmad-sequential-prd-global** (Thought 0 optional but recommended through Thought 6, then final validation). **Party Triad runs inside each thought** before the BMAD skill output for that thought.

1. **Thought 0**: Party Triad → `bmad-brainstorming`
2. **Thought 1**: Party Triad → `bmad-analyst`
3. **Thought 2**: Party Triad → architecture skill (as in global)
4. **Thought 3**: Party Triad → basic design (UX or headless basic design)
5. **Thought 4**: Party Triad → detail design (`bmad-quick-spec` and/or story skills)
6. **Thought 5**: Party Triad → `bmad-quick-dev-new-preview` or `bmad-dev`
7. **Thought 6**: Party Triad → `bmad-qa` (optional e2e skill)
8. **Final thought**: Party Triad (short) → coverage matrix + `done` / `partial` / `blocked`

## Per-step outputs (required)

Besides the global prompt log, **each** thought must produce **one dedicated step markdown file** on disk and a **matching in-chat step section** so every phase has a stable, reviewable artifact.

### Run folder (create once per run)

At the **start** of the workflow, create:

`{output_folder}/sequential-partymode/runs/{run_id}/`

- **`{output_folder}`**: from `_bmad/core/config.yaml` (`output_folder`). If the file or key is missing, use `_bmad-output`.
- **`{run_id}`**: `YYYY-MM-DD_HHmmss` using the same timezone you state in `step-00-brainstorming.md` (first file), or a short slug the user supplied for this run.

All step files for that run live in this folder.

### Step filenames (one file per thought)

| Thought | Step file |
|---------|-----------|
| 0 | `step-00-brainstorming.md` |
| 1 | `step-01-analyst.md` |
| 2 | `step-02-architecture.md` |
| 3 | `step-03-basic-design.md` |
| 4 | `step-04-detail-design.md` |
| 5 | `step-05-implementation.md` |
| 6 | `step-06-qa.md` |
| Final (validation) | `step-final-validation.md` |

### Step file format (professional — no party transcript)

**Do not** put in-character Party Triad dialogue, role-play lines, or “Agent X said …” quotes in step markdown files. Those belong **only** in `bmad-sequential-partymode-prompt-log.md` under **Party excerpt** (audit). Step files are **handoff-ready** engineering / product documents: neutral voice, third person or imperative where appropriate, same language as `document_output_language` / user when config is silent.

Use this **fixed section order** (level-2 headings recommended):

| Section | Content |
|---------|---------|
| **Document control** | Title: `Step {N}: <phase name>`; table or bullets: `Run ID`, `PRD / inputs`, `Date`, `Status`, `Primary BMAD skill`, `Triad (canonicalId)` as labels only—not dialogue. |
| **Objective** | 1 short paragraph: what this step must accomplish against `prd.md` / prior artifacts. |
| **Triad synthesis** | 1–3 short paragraphs of **neutral summary**: which perspectives were applied, main tensions, what was concluded. No personas, no quoted cross-talk. |
| **Decisions** | Numbered or table: decision statement, rationale, optional impact tag (scope, NFR, risk). |
| **Open questions & risks** | Bullets; each risk: likelihood/impact if known, else “TBD”. Empty section = explicit “None”. |
| **Deliverables** | Table: `Artifact` \| `Path` \| `Summary or version note`. Include links/paths to canonical large docs or code; inline **full** text here only when the deliverable is short (e.g. short spec, tight QA summary, validation matrix). |
| **Traceability** | How triad synthesis and decisions **constrained or changed** the primary deliverable (bullets). |
| **References** | Paths to prompt-log run section (anchor or file + heading), related step files, external docs. |

Optional **appendix** (only if useful): acceptance-style checklist for this phase—still no party script.

### Skipped thoughts

If a thought is skipped, still create its step file with `status: skipped`, a one-line **reason**, and the same section headings populated with “Skipped — see reason above” or “N/A” so structure stays consistent.

### Step file skeleton (copy structure)

```markdown
# Step 0: Brainstorming

## Document control
| Field | Value |
|------|--------|
| Run ID | … |
| Input | prd.md (path) |
| Date | … |
| Status | done |
| Primary skill | bmad-brainstorming |
| Triad | bmad-pm, bmad-analyst, bmad-ux-designer |

## Objective
…

## Triad synthesis
…

## Decisions
1. …
2. …

## Open questions & risks
- …

## Deliverables
| Artifact | Path | Summary |
|----------|------|---------|
| … | … | … |

## Traceability
- …

## References
- Prompt log: `bmad-sequential-partymode-prompt-log.md` → Run … → Thought 0
```

### In-chat output after every step

Immediately after finishing each thought, post a **visible step block** in the assistant message—**same professional stance** as the step file (summary bullets only, **no** party dialogue):

- A level-2 heading: `## Step {N} — {human-readable name}` (use `## Step Final — Validation` for the last thought).
- One line: **Status** and **path** to the step file (full path string).
- **Executive summary**: 3–8 bullets (decisions, deliverables, risks/open questions).

Do not collapse multiple thoughts into one chat message without separate step blocks—each completed thought gets its own block.

## Step intent

Reuse the **Step intent**, **Exit criteria**, and **Guardrails** from `bmad-sequential-prd-global`. Add only this: **the authoritative artifact for each thought must state how Party Triad conclusions were applied** (one short subsection or bullet block is enough).

## Prompt logging (required every run)

Maintain **`bmad-sequential-partymode-prompt-log.md`** in the project root (append per run with timestamp). This log is the **audit trail** (includes **Party excerpt**); the **per-step files** under `{output_folder}/sequential-partymode/runs/{run_id}/` are the **primary handoff documents**—professional format **without** party transcripts.

For **each** thought, log:

- Thought number / name  
- **Triad**: three `canonicalId` values  
- **Party prompt** (or the exact instruction block used to run Cycle 1 / Cycle 2)  
- **Party excerpt**: 5–12 lines max of the in-character dialogue (enough to audit disagreement and synthesis)  
- **Primary BMAD skill** and **artifact path(s)** updated or created  
- **Merge note**: 1–3 bullets on how triad outcomes fed the deliverable  
- **Status**: `done` / `partial` / `blocked`  
- **Step file path**: full path to the corresponding `step-*.md` for that thought

Minimum structure:

```markdown
## Run: YYYY-MM-DD HH:mm:ss
- Workflow: bmad-sequential-partymode
- Input: prd.md

### Thought 0 - Brainstorming
- Triad: bmad-pm, bmad-analyst, bmad-ux-designer
- Party prompt: "..."
- Party excerpt:
  - ...
- Primary skill: bmad-brainstorming
- Artifacts: ...
- Merge note:
  - ...
- Status: done
- Step file: _bmad-output/sequential-partymode/runs/2026-05-03_143022/step-00-brainstorming.md
```

Do not skip logging, even if a thought is skipped (log `skipped` with reason).

## Quick execution template

Use when invoking Sequential Thinking:

```text
Run bmad-sequential-partymode on prd.md with sequential_thinking.
Create {output_folder}/sequential-partymode/runs/{run_id}/ and write step-00 … step-final-validation.md per thought (full structure in skill).
For EVERY thought (0–6 and final): run Party Triad (3 agents from manifest, default roster per skill table unless I specify overrides), minimum 1 dialogue cycle (2 for thoughts 0,2,4), then run the BMAD skill for that thought as in bmad-sequential-prd-global.
After each thought: post a chat "## Step …" block (professional bullets only, no party script) with status, path to the step file, and 3–8 bullet summary.
Thought 0 brainstorming, 1 analyst, 2 architecture, 3 basic design, 4 detail design, 5 dev, 6 qa, final validation with coverage matrix.
Keep thoughtNumber accurate; nextThoughtNeeded=true until the final thought.
Append full run to bmad-sequential-partymode-prompt-log.md (include step file path per thought).
```

## Optional: deepen party behavior

If the discussion needs richer persona grounding, load `./workflow.md` from `bmad-party-mode` for facilitation tone and cross-talk norms—still keep only **three** active speakers per thought unless the user expands the triad (then document the exception in the log).
