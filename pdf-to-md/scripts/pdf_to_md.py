#!/usr/bin/env python
# -*- coding: utf-8 -*-

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from pdf_text_clean import clean_pdf_text  # noqa: E402

DEFAULT_MIN_IMAGE_SIZE = 100


def _normalize_image_ext(ext: str) -> str:
    ext = ext.lower().lstrip(".")
    if ext == "jpeg":
        return "jpg"
    return ext or "png"


def _collect_pdfs(input_path: Path) -> list[Path]:
    if input_path.is_file():
        return [input_path]
    if not input_path.is_dir():
        raise FileNotFoundError(f"Input not found: {input_path}")
    return sorted(input_path.rglob("*.pdf"))


def _resolve_output_path(
    pdf_path: Path,
    *,
    explicit_out: Path | None,
    out_dir: Path | None,
) -> Path:
    if explicit_out is not None:
        base = explicit_out
    elif out_dir is not None:
        base = out_dir / f"{pdf_path.stem}.md"
    else:
        base = pdf_path.with_suffix(".md")

    return base


def _prepare_output_paths(out_path: Path, *, overwrite: bool, suffix: str | None) -> tuple[Path, Path]:
    assets_dir = out_path.with_name(f"{out_path.stem}.assets")
    if out_path.exists():
        if suffix:
            out_path = out_path.with_name(f"{out_path.stem}{suffix}{out_path.suffix}")
            assets_dir = out_path.with_name(f"{out_path.stem}.assets")
        elif not overwrite:
            raise FileExistsError(f"Output already exists: {out_path} (use --overwrite or --suffix)")
        else:
            if assets_dir.exists():
                shutil.rmtree(assets_dir)
    elif assets_dir.exists() and overwrite:
        shutil.rmtree(assets_dir)
    return out_path, assets_dir


def _extract_page_images(
    doc,
    page,
    *,
    page_num: int,
    assets_dir: Path,
    note_stem: str,
    min_image_size: int,
) -> list[str]:
    embeds: list[str] = []
    image_index = 0
    for img_info in page.get_images(full=True):
        xref = img_info[0]
        try:
            base = doc.extract_image(xref)
        except Exception:
            continue

        width = int(base.get("width") or 0)
        height = int(base.get("height") or 0)
        if width < min_image_size or height < min_image_size:
            continue

        image_index += 1
        ext = _normalize_image_ext(str(base.get("ext") or "png"))
        filename = f"page-{page_num:03d}-image-{image_index:03d}.{ext}"
        (assets_dir / filename).write_bytes(base["image"])
        embeds.append(f"![[{note_stem}.assets/{filename}]]")
    return embeds


def build_markdown(
    pdf_path: Path,
    *,
    assets_dir: Path,
    note_stem: str,
    min_image_size: int,
) -> tuple[str, dict]:
    import fitz  # PyMuPDF

    doc = fitz.open(str(pdf_path))
    page_text_lengths: list[int] = []
    images_saved = 0

    parts: list[str] = []

    for page_index in range(len(doc)):
        page = doc[page_index]
        page_num = page_index + 1

        text = page.get_text() or ""
        text = clean_pdf_text(text.strip())
        page_text_lengths.append(len(text))

        parts.append(f"## Page {page_num}\n\n")
        if text:
            parts.append(text + "\n\n")

        page_embeds = _extract_page_images(
            doc,
            page,
            page_num=page_num,
            assets_dir=assets_dir,
            note_stem=note_stem,
            min_image_size=min_image_size,
        )
        if page_embeds:
            images_saved += len(page_embeds)
            parts.extend(line + "\n\n" for line in page_embeds)

    doc.close()

    stats = {
        "pages": len(page_text_lengths),
        "total_chars": sum(page_text_lengths),
        "empty_pages": sum(1 for n in page_text_lengths if n == 0),
        "images_saved": images_saved,
    }
    return "".join(parts), stats


def convert_pdf(
    pdf_path: Path,
    *,
    explicit_out: Path | None,
    out_dir: Path | None,
    overwrite: bool,
    suffix: str | None,
    min_image_size: int,
) -> dict:
    out_path = _resolve_output_path(pdf_path, explicit_out=explicit_out, out_dir=out_dir)
    out_path, assets_dir = _prepare_output_paths(out_path, overwrite=overwrite, suffix=suffix)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    had_assets_before = assets_dir.exists()
    assets_dir.mkdir(parents=True, exist_ok=True)

    md, stats = build_markdown(
        pdf_path,
        assets_dir=assets_dir,
        note_stem=out_path.stem,
        min_image_size=min_image_size,
    )
    out_path.write_text(md, encoding="utf-8")

    if stats["images_saved"] == 0 and had_assets_before and assets_dir.exists():
        shutil.rmtree(assets_dir)
    elif stats["images_saved"] == 0 and assets_dir.exists() and not any(assets_dir.iterdir()):
        assets_dir.rmdir()

    stats["output"] = str(out_path)
    return stats


def _print_message(msg: str) -> None:
    try:
        print(msg)
    except UnicodeEncodeError:
        print(msg.encode("utf-8", "backslashreplace").decode("utf-8"))


def _maybe_warn_scanned(stats: dict) -> None:
    pages = stats.get("pages", 0)
    empty_pages = stats.get("empty_pages", 0)
    if pages > 0 and empty_pages / pages >= 0.6:
        _print_message(
            "Note: Many pages have no extractable text. This PDF may be scanned (image-only) and may require OCR."
        )


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    except Exception:
        pass

    parser = argparse.ArgumentParser(description="Convert PDF file(s) to Markdown (.md) via PyMuPDF.")
    parser.add_argument("input", help="Path to a PDF file or a folder containing PDFs")
    parser.add_argument(
        "-o",
        "--out",
        default=None,
        help="Output .md path (single PDF only; default: same folder, same basename).",
    )
    parser.add_argument(
        "--out-dir",
        default=None,
        help="Output folder for .md files (batch mode flattens nested PDFs into this folder).",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing output .md and assets folders.",
    )
    parser.add_argument(
        "--suffix",
        default=None,
        help="Append suffix to output basename when the target .md already exists.",
    )
    parser.add_argument(
        "--fail-fast",
        action="store_true",
        help="Stop on the first conversion error when processing a folder.",
    )
    parser.add_argument(
        "--min-image-size",
        type=int,
        default=DEFAULT_MIN_IMAGE_SIZE,
        help=f"Skip images smaller than this width/height in pixels (default: {DEFAULT_MIN_IMAGE_SIZE}).",
    )
    args = parser.parse_args()

    input_path = Path(args.input).expanduser().resolve()
    if not input_path.exists():
        raise SystemExit(f"Input not found: {input_path}")

    explicit_out = Path(args.out).expanduser().resolve() if args.out else None
    out_dir = Path(args.out_dir).expanduser().resolve() if args.out_dir else None

    if explicit_out is not None and input_path.is_dir():
        raise SystemExit("--out is only valid when input is a single PDF file.")

    pdfs = _collect_pdfs(input_path)
    if not pdfs:
        raise SystemExit(f"No PDF files found under: {input_path}")

    if len(pdfs) == 1 and explicit_out is not None:
        batch_explicit_out = explicit_out
    else:
        batch_explicit_out = None

    failures: list[str] = []
    last_stats: dict | None = None

    for pdf_path in pdfs:
        per_file_out = batch_explicit_out if len(pdfs) == 1 else None
        try:
            stats = convert_pdf(
                pdf_path,
                explicit_out=per_file_out,
                out_dir=out_dir,
                overwrite=args.overwrite,
                suffix=args.suffix,
                min_image_size=args.min_image_size,
            )
            last_stats = stats
            msg = (
                f"Saved: {stats['output']} | pages={stats['pages']} chars={stats['total_chars']} "
                f"empty_pages={stats['empty_pages']} images={stats['images_saved']}"
            )
            _print_message(msg)
            _maybe_warn_scanned(stats)
        except Exception as exc:
            failures.append(f"{pdf_path}: {exc}")
            _print_message(f"Failed to {pdf_path}: {exc}")
            if args.fail_fast:
                return 1

    if failures:
        _print_message(f"Completed with {len(failures)} failure(s).")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
