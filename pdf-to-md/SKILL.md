---
name: pdf-to-md
description: Convert PDF files to Markdown notes inside an Obsidian vault by extracting per-page text with PyMuPDF. Use when the user asks to convert PDF to MD/Markdown, extract PDF text, or import PDFs into Obsidian as .md.
---

# PDF → Markdown (Obsidian)

**Global install:** this skill lives at `%USERPROFILE%\.cursor\skills\pdf-to-md\`. Scripts: `scripts/pdf_to_md.py` and `scripts/pdf_text_clean.py`.

## Quick start

**Single PDF (Windows global script):**

```powershell
python "$env:USERPROFILE\.cursor\skills\pdf-to-md\scripts\pdf_to_md.py" "path\to\file.pdf"
```

**Batch folder into an Obsidian vault folder (nested PDFs are flattened):**

```powershell
python "$env:USERPROFILE\.cursor\skills\pdf-to-md\scripts\pdf_to_md.py" "path\to\pdfs" --out-dir "C:\Vault\Inbox"
```

**From the skill folder:**

```bash
python "scripts/pdf_to_md.py" "path/to/file.pdf"
python "scripts/pdf_to_md.py" "path/to/pdfs" --out-dir "/path/to/vault/Inbox"
```

After conversion:

1. Verify output `.md` exists and is UTF-8.
2. If many pages have no extractable text, report that the PDF is likely scanned and requires OCR (not included in this skill).

## Output conventions

- Default output: **same folder as PDF**, same base name, `.md` extension.
- Content is split by page with `## Page N` headings only (no YAML frontmatter or conversion header).
- Images larger than 100×100 px are saved to `<Note>.assets/` beside the note and embedded as Obsidian wiki links after each page’s text.
- Decorative images below the size threshold are skipped silently.

Example:

```md
## Page 3

Some extracted text...

![[Some Book.assets/page-003-image-001.png]]
```

## CLI options

| Flag | Purpose |
|------|---------|
| `-o`, `--out` | Output `.md` path (single PDF only) |
| `--out-dir` | Output folder for one or many PDFs |
| `--overwrite` | Replace existing `.md` and `.assets` folders |
| `--suffix` | Append suffix to basename when output already exists |
| `--fail-fast` | Stop on first error in batch mode (default: continue) |
| `--min-image-size` | Minimum image width/height in px (default: 100) |

Collision policy: fail if the target `.md` already exists unless `--overwrite` or `--suffix` is provided.

## Text cleanup

Each page passes through `scripts/pdf_text_clean.py` (`clean_pdf_text`):

- Fix common PMBOK/PMI bullet glyph artifacts (`u` / `n` / `m` → `•`)
- Join hyphenated line breaks across lines
- Collapse excessive blank lines

Keep this file identical to `rag_langchain/pdf_text_clean.py` when that copy exists, to avoid drift for RAG workflows.

## Dependencies

- Python 3.10+
- `pymupdf` (`fitz`)

```bash
pip install pymupdf
```

## Limits

- Layout, tables, and slide formatting are not preserved perfectly.
- Scanned/image-only PDFs need an external OCR tool; this skill only detects and warns.
- No OCR, no YAML metadata, no image deduplication beyond size filtering.

## Recipes (PMBOK / PMP vault)

### PMBOK bullet artifacts

PyMuPDF often misreads bullet glyphs from PMBOK-style PDFs as standalone `u` / `n` / `m` lines or list prefixes. `clean_pdf_text` normalizes these automatically during conversion.

**Clean an existing large guide `.md` in place (optional):** import `clean_pdf_text` from `scripts/` and run it on the full file text, then write UTF-8 back.

### Split combined export (PMP vault)

After `PMBOK6_GuideAgilePG.md`, run `split_pmbok_guide_and_agile_md.py` to get `PMBOK6_Guide/PMBOK6_Guide.md` and `Agile_Practice_Guide/Agile_Practice_Guide.md`.

### Regenerate ITTO notes

From vault root `C:\MyWork\PMP`:

```powershell
python "For Mentee\0.Materials\Giáo trình chính (bắt buộc đọc hết)\generate_pmbok6_itto_detail_notes.py" --source guide
python "For Mentee\0.Materials\Giáo trình chính (bắt buộc đọc hết)\generate_pmbok6_itto_detail_notes.py" --source agile
```

### Regenerate PMBOK6 process canvases from PDF

```powershell
python "PMBOK6_processes_canvas\regenerate_from_pdf.py"
```

Use this when the source `.md` may contain stale PDF-conversion artifacts.
