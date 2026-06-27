---
name: create-skill
description: >-
  Create agent skills for any LLM (Cursor, Claude Code, etc.). Use when authoring
  a new skill, asking about SKILL.md structure, or choosing where to store skills.
---
# Creating Global Agent Skills

Skills are markdown workflows in `SKILL.md` files. Store **personal** skills in the global location so every agent sees them.

## Storage (global)

| Type | Path | Scope |
|------|------|-------|
| **Global (preferred)** | `~/.agents/skills/<name>/` | Cursor + Claude Code via junction |
| Project | `.agents/skills/<name>/` or `.cursor/skills/<name>/` | This repo only |

`~/.cursor/skills/` and `~/.claude/skills/` are junctions to `~/.agents/skills/`. **Always create or edit skills under `~/.agents/skills/`.**

Do not use `~/.cursor/skills-cursor/` (Cursor built-ins).

## SKILL.md template

```markdown
---
name: my-skill-name
description: What it does and when to use it (third person, include trigger terms).
disable-model-invocation: true
---

# My Skill

## Steps
1. ...
```

- `name`: lowercase, hyphens, max 64 chars
- `description`: WHAT + WHEN; third person
- `disable-model-invocation: true` unless the agent should auto-invoke

## Workflow

1. Gather purpose, triggers, output format
2. `mkdir ~/.agents/skills/<name>`
3. Write `SKILL.md` (keep under ~500 lines; use `reference.md` for detail)
4. Restart agent session if the skill does not appear

## Install from registry

```bash
npx skills add <owner/repo@skill> -g -a cursor -a claude-code -y
```

See [~/.agents/README.md](../../README.md) for junction restore on Windows.
