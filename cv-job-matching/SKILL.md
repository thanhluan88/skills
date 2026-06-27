---
name: cv-job-matching
description: Compare a CV or resume against job postings, especially Excel-based Japanese CV and job list files, and produce a ranked Japanese fit analysis. Use when the user asks to match a CV to jobs, compare job requirements to a resume, score CV-job fit, review `xlsx`/`xls` hiring sheets, or identify gaps and CV improvement suggestions.
---

# CV Job Matching

## Purpose

Use this skill to evaluate how well a candidate CV matches one or more job postings and return a practical Japanese recommendation.

## Default behavior

Prefer this workflow:

1. Confirm the CV source and the job source.
2. If the current workspace contains `matcher_agent.py`, prefer running it from the workspace root.
3. If the script is not available, perform a manual comparison from the provided files or pasted text.
4. Return the result in Japanese unless the user asks otherwise.

## Inputs to gather

Collect or confirm:

- CV file path
- Job list file path or target job description
- Whether to evaluate all jobs or only a subset
- Desired output language
- Whether the user wants ranking only, ranking plus reasons, or ranking plus CV improvement suggestions

If the user already provided these, do not ask again.

## Script-first workflow

Use this path when the workspace includes `matcher_agent.py`.

1. Read `README.md` if present to confirm command usage.
2. Run the script with explicit paths when available.
3. Prefer:

```bash
python matcher_agent.py --cv "<cv-file>" --jobs "<jobs-file>"
```

4. If the user wants the repo defaults, use:

```bash
python matcher_agent.py --self-check
```

5. Read `reports/latest_match_report.md` after the run and summarize the important results.
6. If the run fails because of missing Python packages, install the documented dependencies only if appropriate for the workspace and user request.

## Manual fallback workflow

Use this when the script is unavailable or the user wants a lightweight analysis only.

1. Extract the candidate profile:
- total development years
- roles
- phases
- domains
- languages
- technologies and tools
- communication or leadership signals

2. Extract each job's:
- title
- role
- must requirements
- want requirements
- location or work style
- domain
- tech stack

3. Score with transparent categories:
- must overlap
- skills and tools overlap
- role and phase overlap
- domain overlap
- language and communication fit
- work style fit

4. For each strong or medium match, add:
- why it matches
- key gaps
- concrete CV improvement suggestions

## Output format

Use this structure unless the user asks for something else:

```markdown
## Matching Summary

- Top matches:
- Overall recommendation:

## Ranked Jobs

1. Job title - score
- Fit reasons
- Gaps
- CV improvement suggestions
```

## Review rules

- Be explicit when a score is heuristic.
- Separate confirmed evidence from inference.
- Do not overwrite or edit the user's source Excel files.
- Prefer quoting the exact MUST requirement when calling out a gap.
- If multiple jobs are very similar, mention that they cluster together rather than pretending the ranking is exact.

## MatchingCV workspace hint

If the active workspace is the MatchingCV tool project and contains these files:

- `matcher_agent.py`
- `README.md`
- `reports/latest_match_report.md`

then use the script-first workflow and summarize the generated report for the user instead of redoing all matching manually.
