---
name: pptx-to-md
description: Convert PowerPoint .pptx files to Markdown with extracted text and embedded image links. Use when the user asks to convert PPTX/PPT to MD/Markdown, export slides to Markdown, or include slide images in Markdown.
---

# PPTX → Markdown (Obsidian)

**Global install:** `%USERPROFILE%\.cursor\skills\pptx-to-md\`. Script: `scripts/pptx_to_md.py`.

## Quick start

**Single PPTX (Windows global script):**

```powershell
python "$env:USERPROFILE\.cursor\skills\pptx-to-md\scripts\pptx_to_md.py" "path\to\slides.pptx"
```

**Batch folder into an Obsidian vault folder (nested PPTX files are flattened):**

```powershell
python "$env:USERPROFILE\.cursor\skills\pptx-to-md\scripts\pptx_to_md.py" "path\to\pptx-files" --out-dir "C:\Vault\Inbox"
```

**Explicit single-file output:**

```powershell
python "$env:USERPROFILE\.cursor\skills\pptx-to-md\scripts\pptx_to_md.py" "path\to\slides.pptx" --out "path\to\slides.md"
```

## What this skill outputs

- Markdown grouped strictly by slide (`## Slide N`)
- Text from text boxes and table content
- Images larger than 100×100 px saved to `<Note>.assets/` beside the note
- Obsidian wiki image embeds after each slide's text: `![[Slides.assets/slide-001-image-001.png]]`
- No YAML frontmatter or visible conversion metadata
- Decorative images below the size threshold are skipped silently

Example:

```md
## Slide 3

Some extracted text...

![[Slides.assets/slide-003-image-001.png]]
```

## CLI options

| Flag | Purpose |
|------|---------|
| `-o`, `--out` | Output `.md` path (single PPTX only) |
| `--out-dir` | Output folder for one or many PPTX files |
| `--overwrite` | Replace existing `.md` and `.assets` folders |
| `--suffix` | Append suffix to basename when output already exists |
| `--fail-fast` | Stop on first error in batch mode (default: continue) |
| `--min-image-size` | Minimum image width/height in px (default: 100) |

Collision policy: fail if the target `.md` or `.assets` folder already exists unless `--overwrite` or `--suffix` is provided.

## Workflow

1. Validate input file exists and extension is `.pptx`.
2. Run `scripts/pptx_to_md.py`.
3. Verify output `.md` exists and is UTF-8.
4. If images are expected, verify `<Note>.assets/` exists.
5. Briefly report slide count, image count, and output path.

## Dependency

Install once if missing:

```powershell
pip install python-pptx
```

## Limits

- Preserves content, not exact visual layout/positioning.
- Complex SmartArt/charts may not map cleanly to markdown text.
- Hidden slides are not specially flagged.
- Embedded package media that is not exposed as a picture shape is not exported.
