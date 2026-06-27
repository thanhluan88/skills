---
name: git-commit-message
description: >-
  Git commit message rules for all agents. Use when creating commits, amending
  commits, rewriting history, or when the user asks about commit message format.
  Prevents Co-authored-by trailers and bash heredoc on Windows PowerShell.
---

# Git Commit Message Rules

Follow the canonical rules in `~/.agents/rules/git-commit-message.md`.

## Quick checklist

1. Never add `Co-authored-by:` for Cursor, Copilot, or any AI agent
2. Never use bash heredoc (`cat <<'EOF'`) in commit commands on Windows
3. Use `git commit -m "subject"` or `git commit -m "subject" -m "body"`
4. On PowerShell quoting issues, use `git commit -F <file>`
5. Do not commit unless the user explicitly asks
6. Do not commit `.env` or other secrets

## Cursor CLI

Ensure `~/.cursor/cli-config.json` has `attribution.attributeCommitsToAgent: false`.
