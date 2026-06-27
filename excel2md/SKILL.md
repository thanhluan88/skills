---
name: excel2md
description: Convert Excel workbooks (.xlsx/.xlsm) to Markdown using the excel2md Python package. Use when the user asks to convert Excel/xlsx/xlsm to Markdown, export sheets to .md, or turn spreadsheet tables into Markdown tables.
disable-model-invocation: true
license: MIT
metadata:
  upstream: https://github.com/elvezjp/excel2md
  pypi: https://pypi.org/project/excel2md/
---

# Excel to Markdown (excel2md)

Wrapper skill around the [`excel2md`](https://github.com/elvezjp/excel2md) PyPI package
(installed as a Python library + CLI). Use it whenever the user wants spreadsheet
content as Markdown.

## Prerequisites

- Python 3.10+
- Package installed: `pip install excel2md`
- The console entry point is `excel2md.cli:main`. On Windows, invoke it as a module
  (most reliable across environments):

```powershell
python -m excel2md.cli --help
```

## Quick start

Convert an `.xlsx`/`.xlsm` to a single standard Markdown file:

```powershell
python -m excel2md.cli "path\to\file.xlsx" -o "path\to\file.md" --no-csv-markdown-enabled
```

Important: in `excel2md` 2.2.1, CSV-markdown output is enabled by default and
takes precedence over `-o`. Add `--no-csv-markdown-enabled` when the user wants
the `-o` file. Without that flag, the primary output is usually `<input>_csv.md`
or `<output-stem>_csv.md`.

## Common recipes

- **One Markdown file per sheet:**

```powershell
python -m excel2md.cli "book.xlsx" --split-by-sheet
```

- **Generate Mermaid flowcharts from shapes/tables:**

```powershell
python -m excel2md.cli "book.xlsx" -o "book.md" --mermaid-enabled --no-csv-markdown-enabled
```

- **Plain Markdown only (skip CSV-markdown + image extraction):**

```powershell
python -m excel2md.cli "book.xlsx" -o "book.md" --no-csv-markdown-enabled --no-image-extraction
```

- **Use formulas instead of displayed values:**

```powershell
python -m excel2md.cli "book.xlsx" -o "book.md" --value-mode formula --no-csv-markdown-enabled
```

## Use as a library

```python
from excel2md import convert_to_markdown

result = convert_to_markdown("book.xlsx", mermaid_enabled=True, split_by_sheet=True)
# result is a dict with the generated markdown / metadata
```

For repeated conversions sharing config, use `ConversionConfig` + `ExcelConverter`.

## Key options (see `--help` for full list)

| Option | Default | Purpose |
| ------ | ------- | ------- |
| `-o, --output` | - | Output `.md` path for standard Markdown |
| `--split-by-sheet` | false | One file per sheet |
| `--mermaid-enabled` | false | Emit Mermaid diagrams |
| `--value-mode {display,formula,both}` | display | Cell value source |
| `--merge-policy {expand,repeat,warn,top_left_only}` | - | Merged-cell handling |
| `--hyperlink-mode {inline,inline_plain,footnote,both,text_only}` | inline | Link rendering |
| `--csv-markdown-enabled` / `--no-csv-markdown-enabled` | true | CSV-style sheet export; disable it to honor `-o` |
| `--image-extraction` / `--no-image-extraction` | true | Extract embedded images |

## Workflow

1. Confirm the input path is `.xlsx` or `.xlsm`.
2. For a single `.md`, run the CLI with `-o <output>.md --no-csv-markdown-enabled`.
3. For AI-friendly CSV Markdown, keep the default CSV mode and use `--csv-output-dir <dir>` if needed.
4. Verify the generated `.md` file exists and is UTF-8.
5. Report generated files (Markdown, any extracted images, per-sheet files).

## Notes / limits

- Complex formatting, charts, and exotic layouts may not map cleanly to Markdown.
- Very large workbooks: consider `--max-sheet-count` / `--max-cells-per-table`.
- Verify CSV-markdown output with `python -m excel2md.verify_csv_markdown <file>`.
