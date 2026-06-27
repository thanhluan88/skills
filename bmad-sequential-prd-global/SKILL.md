---
name: bmad-sequential-prd-global
description: Execute software delivery from a PRD using Sequential Thinking with BMAD skills, including optional brainstorming before analysis, then architecture, basic design, detail design, implementation, and QA. Use when the user asks to build from prd.md, run end-to-end delivery workflow, or requests Sequential Thinking + BMAD flow.
---
# BMAD Sequential PRD Global Workflow

## When to use

Use this skill when the user wants to develop software from a PRD with a disciplined step flow:

- Sequential Thinking steps
- BMAD skill per step
- analysis -> architecture -> **basic design** -> **detail design** -> code -> test -> final validation

## Required step order

Follow this order and keep `thoughtNumber` accurate:

1. **Thought 0 (optional but recommended)**: `bmad-brainstorming`
2. **Thought 1**: `bmad-analyst`
3. **Thought 2**: `bmad-create-architecture` (or `bmad-architect`, or `bmad-bmm-create-architecture` when the full BMM architecture workflow is required)
4. **Thought 3**: **Basic design** — `bmad-bmm-create-ux-design` when the product has a meaningful UI; for API/backend-only or headless systems, treat this thought as producing the **basic design** artifact using the same rigor (see Step intent below) and prefer `bmad-create-architecture` / `bmad-architect` to lock external behavior, boundaries, and contracts without UX screens.
5. **Thought 4**: **Detail design** — `bmad-quick-spec` (one or more quick tech specs per major slice, component, or epic) so implementation contracts, data shapes, error handling, and integration points are fixed before coding. If the work is already sliced into stories, `bmad-create-story` / `bmad-bmm-create-story` may be used here instead to produce story-level implementation-ready specs.
6. **Thought 5**: `bmad-quick-dev-new-preview` (or `bmad-dev`)
7. **Thought 6**: `bmad-qa` (optional `bmad-qa-generate-e2e-tests`)
8. **Final Thought**: coverage summary + done/partial/blocked

## Step intent

### Thought 0 - Brainstorming
- Expand options, constraints, and risks.
- Output a shortlist of recommended options.
- Convert outcomes into concrete PRD updates before Thought 1.

### Thought 1 - Analysis
- Extract goals, FR/NFR, AC, assumptions, dependencies.
- Identify ambiguities and convert them into actionable tasks.

### Thought 2 - Architecture
- Define component boundaries, data/API contracts, and migration strategy.
- Document trade-offs and selected approach.

### Thought 3 - Basic design
- **Purpose**: Bridge solution architecture and implementation — stable “what the system does” from the user or integrator perspective before internal structure is fully specified.
- **With UI**: Use `bmad-bmm-create-ux-design` — flows, information architecture, interaction patterns, responsive and accessibility considerations, and alignment with PRD AC.
- **Without UI**: Produce a basic design document — use cases or user journeys, system context, major sequences, external API or event surface, logical data entities, and non-functional expectations — using `bmad-create-architecture` / `bmad-architect` outputs tightened into implementable boundaries.
- **Exit criteria**: No open questions on scope of features, primary flows, or external contracts that would invalidate detail design or coding.

### Thought 4 - Detail design
- **Purpose**: Lock implementation-level decisions — what to build file-by-file and how pieces connect — without writing production code yet.
- Use `bmad-quick-spec` to produce quick tech specs for each major vertical slice, service, or risky integration (schemas, endpoints, state machines, failure modes, idempotency, security checks).
- Alternatively use `bmad-create-story` / `bmad-bmm-create-story` when delivery is story-driven; each story should carry enough technical detail to implement without rediscovering architecture.
- **Exit criteria**: Developers can implement Thought 5 from these artifacts without re-deriving core contracts; remaining unknowns are explicitly listed as spikes or follow-ups.

### Thought 5 - Development
- Implement file-by-file against AC and detail design / story specs.
- Keep mapping: changed file -> PRD AC (and -> quick spec or story id when applicable).
- Run local quality checks while implementing.

### Thought 6 - QA
- Produce test plan (unit/integration/e2e as needed).
- Run tests and report pass/fail + defects + residual risks.

### Final Thought - Validation
- Coverage matrix: implemented/tested/not covered.
- Final status: `done` / `partial` / `blocked`.

## Guardrails

- Do not jump to code before analysis, architecture, **basic design**, and **detail design** (or equivalent story/spec depth) are captured.
- Do not collapse basic design into architecture alone when UX or external contract clarity is required; do not skip detail design when multiple components or integrations make “implement from architecture” ambiguous.
- Keep outputs persistent between thoughts (no context loss).
- If PRD is incomplete, stop and patch PRD first.
- Always finish with explicit coverage and status.

## Prompt logging (required every run)

Create and maintain a run log file in the current project root:

- File path: `bmad-sequential-prompt-log.md`
- On each workflow run, append a new section with timestamp.
- For every thought, log:
  - thought number/name
  - exact prompt sent to that BMAD step (or sequential_thinking request)
  - concise result (1-3 bullets)
  - status: `done` / `partial` / `blocked`

Minimum structure:

```markdown
## Run: YYYY-MM-DD HH:mm:ss
- Workflow: bmad-sequential-prd-global
- Input: prd.md

### Thought 0 - Brainstorming
- Prompt: "..."
- Result:
  - ...
- Status: done

### Thought 1 - Analysis
- Prompt: "..."
- Result:
  - ...
- Status: done

### Thought 3 - Basic design
- Prompt: "..."
- Result:
  - ...
- Status: done

### Thought 4 - Detail design
- Prompt: "..."
- Result:
  - ...
- Status: done
```

Do not skip prompt logging, even when some thoughts are omitted.

## Quick execution template

Use this structure in Sequential Thinking requests:

```text
Please process prd.md with sequential_thinking.
Use BMAD skills by thought:
Thought 0 brainstorming, Thought 1 analyst, Thought 2 architecture,
Thought 3 basic design (UX skill when UI; otherwise architecture-locked basic design doc),
Thought 4 detail design (quick-spec per slice, or create-story when story-driven),
Thought 5 dev, Thought 6 qa, final validation.
Keep thoughtNumber accurate, nextThoughtNeeded=true until final thought.
At the end return coverage matrix and done/partial/blocked.
```
