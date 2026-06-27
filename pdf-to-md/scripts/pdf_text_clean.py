# -*- coding: utf-8 -*-
"""Normalize PDF extract text before Markdown export or RAG chunking."""

from __future__ import annotations

import re

# Stray lines that are only a misread bullet glyph (PyMuPDF / font mapping).
_DROP_ONLY = frozenset(
    {
        "u",
        "uu",
        "uuu",
        "n",
        "nn",
        "nnn",
        "m",
        "mm",
        "mmm",
    }
)


def _list_body_after_glyph_prefix(rest: str) -> bool:
    """Heuristic: after 'u ' / 'n ', treat as list item (not English prose like 'n is ...')."""
    r = rest.lstrip()
    if not r:
        return False
    c0 = r[0]
    if c0.isupper() or c0.isdigit():
        return True
    if c0 in "•([{\"'‘«":
        return True
    # Long lines are almost always real list rows, not a sentence starting with 'n is'
    if len(r) >= 48:
        return True
    return False


def fix_hyphenated_line_breaks(text: str) -> str:
    """Join words split across lines with a trailing hyphen."""
    if not text:
        return text
    lines = text.splitlines()
    if len(lines) < 2:
        return text

    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if i + 1 < len(lines):
            stripped = line.rstrip()
            nxt = lines[i + 1]
            if (
                stripped.endswith("-")
                and not stripped.endswith("--")
                and nxt
                and nxt[:1].isalpha()
                and nxt[0].islower()
            ):
                merged = stripped[:-1] + nxt.lstrip()
                out.append(merged)
                i += 2
                continue
        out.append(line)
        i += 1
    return "\n".join(out)


def clean_pdf_text(text: str) -> str:
    """
    Moderate cleanup for PDF text extraction:
    - Drop lines that are only bullet glyphs misread as single letters: u, n, m.
    - Turn leading **u** / **n** / **m** + space + list body into **•** lines.
    - Fix hyphenated line breaks and collapse excessive blank lines.
    """
    if not text:
        return text
    out_lines: list[str] = []
    for line in text.splitlines():
        st = line.strip()
        if st in _DROP_ONLY:
            continue
        if re.fullmatch(r"[\s\u00a0]*[unm]{1,3}[\s\u00a0]*", line):
            continue

        m = re.match(r"^(\s*)[unm]\s+(\S.*)$", line)
        if m:
            indent, rest = m.group(1), m.group(2).strip()
            if rest and _list_body_after_glyph_prefix(rest):
                line = f"{indent}• {rest}"
        out_lines.append(line)

    merged = "\n".join(out_lines)
    merged = fix_hyphenated_line_breaks(merged)
    merged = re.sub(r"\n{3,}", "\n\n", merged)
    return merged.strip()
