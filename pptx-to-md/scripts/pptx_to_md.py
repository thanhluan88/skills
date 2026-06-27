#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Convert PowerPoint .pptx file(s) to Markdown with text and embedded images."""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.shapes.picture import Picture
from pptx.shapes.placeholder import PlaceholderPicture

DEFAULT_MIN_IMAGE_SIZE = 100


def md_escape_cell(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ").strip()


def _table_md(shape) -> str | None:
    if not getattr(shape, "has_table", False) or not shape.table:
        return None
    rows = []
    for row in shape.table.rows:
        cells = [md_escape_cell(c.text) for c in row.cells]
        rows.append("| " + " | ".join(cells) + " |")
    if not rows:
        return None
    ncol = len(shape.table.rows[0].cells)
    sep = "| " + " | ".join(["---"] * ncol) + " |"
    return "\n".join([rows[0], sep] + rows[1:])


def _text_blocks(shape) -> list[str]:
    out: list[str] = []
    if getattr(shape, "has_text_frame", False) and shape.text_frame:
        t = shape.text.strip()
        if t:
            out.append(t)
    tbl = _table_md(shape)
    if tbl:
        out.append(tbl)
    return out


def _shape_image(shape):
    if isinstance(shape, Picture):
        return shape.image
    if isinstance(shape, PlaceholderPicture):
        try:
            return shape.image
        except Exception:
            return None
    return None


def _image_dims(image) -> tuple[int, int]:
    try:
        width, height = image.size
        return int(width), int(height)
    except Exception:
        return (0, 0)


def collect_slide_content(shape, *, min_image_size: int, images: list) -> list[str]:
    """Recurse groups; return text blocks and collect meaningful images."""
    text_blocks: list[str] = []
    if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
        for child in shape.shapes:
            text_blocks.extend(collect_slide_content(child, min_image_size=min_image_size, images=images))
        return text_blocks

    image = _shape_image(shape)
    if image is not None:
        width, height = _image_dims(image)
        if width >= min_image_size and height >= min_image_size:
            images.append(image)

    text_blocks.extend(_text_blocks(shape))
    return text_blocks


def _normalize_ext(ext: str) -> str:
    ext = (ext or "png").lower().lstrip(".")
    return "jpg" if ext == "jpeg" else ext


def slide_to_md(
    slide,
    index: int,
    *,
    assets_dir: Path,
    note_stem: str,
    min_image_size: int,
) -> tuple[str, int]:
    images: list = []
    text_blocks: list[str] = []
    seen_text: set[str] = set()

    for shape in slide.shapes:
        for block in collect_slide_content(shape, min_image_size=min_image_size, images=images):
            key = block.strip()
            if not key or key in seen_text:
                continue
            seen_text.add(key)
            text_blocks.append(block)

    parts = [f"## Slide {index}", ""]
    for block in text_blocks:
        parts.append(block)
        parts.append("")

    saved = 0
    for image in images:
        saved += 1
        ext = _normalize_ext(image.ext)
        fname = f"slide-{index:03d}-image-{saved:03d}.{ext}"
        assets_dir.mkdir(parents=True, exist_ok=True)
        (assets_dir / fname).write_bytes(image.blob)
        parts.append(f"![[{note_stem}.assets/{fname}]]")
        parts.append("")

    return "\n".join(parts).rstrip() + "\n", saved


def _collect_pptx(input_path: Path) -> list[Path]:
    if input_path.is_file():
        if input_path.suffix.lower() != ".pptx":
            raise ValueError(f"Input must be a .pptx file: {input_path}")
        if input_path.name.startswith("~$"):
            return []
        return [input_path]
    if not input_path.is_dir():
        raise FileNotFoundError(f"Input not found: {input_path}")
    return sorted(p for p in input_path.rglob("*.pptx") if not p.name.startswith("~$"))


def _resolve_output_path(pptx_path: Path, *, explicit_out: Path | None, out_dir: Path | None) -> Path:
    if explicit_out is not None:
        return explicit_out
    if out_dir is not None:
        return out_dir / f"{pptx_path.stem}.md"
    return pptx_path.with_suffix(".md")


def _prepare_output_paths(out_path: Path, *, overwrite: bool, suffix: str | None) -> tuple[Path, Path]:
    assets_dir = out_path.with_name(f"{out_path.stem}.assets")
    if out_path.exists():
        if suffix:
            out_path = out_path.with_name(f"{out_path.stem}{suffix}{out_path.suffix}")
            assets_dir = out_path.with_name(f"{out_path.stem}.assets")
            if (out_path.exists() or assets_dir.exists()) and not overwrite:
                raise FileExistsError(
                    f"Output already exists after suffix: {out_path} (use --overwrite or a different --suffix)"
                )
        elif not overwrite:
            raise FileExistsError(f"Output already exists: {out_path} (use --overwrite or --suffix)")
        elif assets_dir.exists():
            shutil.rmtree(assets_dir)
    elif assets_dir.exists():
        if overwrite:
            shutil.rmtree(assets_dir)
        else:
            raise FileExistsError(f"Assets folder already exists: {assets_dir} (use --overwrite or --suffix)")
    return out_path, assets_dir


def convert_pptx(
    pptx_path: Path,
    *,
    explicit_out: Path | None,
    out_dir: Path | None,
    overwrite: bool,
    suffix: str | None,
    min_image_size: int,
) -> dict:
    out_path = _resolve_output_path(pptx_path, explicit_out=explicit_out, out_dir=out_dir)
    out_path, assets_dir = _prepare_output_paths(out_path, overwrite=overwrite, suffix=suffix)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    prs = Presentation(str(pptx_path))
    chunks: list[str] = []
    images_saved = 0
    for i, slide in enumerate(prs.slides, start=1):
        md, saved = slide_to_md(
            slide,
            i,
            assets_dir=assets_dir,
            note_stem=out_path.stem,
            min_image_size=min_image_size,
        )
        images_saved += saved
        chunks.append(md)
        chunks.append("")

    text = "\n".join(chunks).strip() + "\n"
    text = re.sub(r"\n{4,}", "\n\n\n", text)
    out_path.write_text(text, encoding="utf-8")

    if images_saved == 0 and assets_dir.exists() and not any(assets_dir.iterdir()):
        assets_dir.rmdir()

    return {
        "output": str(out_path),
        "slides": len(prs.slides),
        "images_saved": images_saved,
    }


def _print_message(msg: str) -> None:
    try:
        print(msg)
    except UnicodeEncodeError:
        print(msg.encode("utf-8", "backslashreplace").decode("utf-8"))


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    except Exception:
        pass

    parser = argparse.ArgumentParser(description="Convert PPTX file(s) to Markdown via python-pptx.")
    parser.add_argument("input", help="Path to a .pptx file or a folder containing .pptx files")
    parser.add_argument("-o", "--out", default=None, help="Output .md path (single PPTX only).")
    parser.add_argument("--out-dir", default=None, help="Output folder for .md files (batch flattens into it).")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing .md and .assets folders.")
    parser.add_argument("--suffix", default=None, help="Append suffix to basename when output already exists.")
    parser.add_argument("--fail-fast", action="store_true", help="Stop on first error in batch mode.")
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
        raise SystemExit("--out is only valid when input is a single PPTX file.")

    pptx_files = _collect_pptx(input_path)
    if not pptx_files:
        raise SystemExit(f"No .pptx files found under: {input_path}")

    failures: list[str] = []
    for pptx_path in pptx_files:
        per_file_out = explicit_out if len(pptx_files) == 1 else None
        try:
            stats = convert_pptx(
                pptx_path,
                explicit_out=per_file_out,
                out_dir=out_dir,
                overwrite=args.overwrite,
                suffix=args.suffix,
                min_image_size=args.min_image_size,
            )
            _print_message(
                f"Saved: {stats['output']} | slides={stats['slides']} images={stats['images_saved']}"
            )
        except Exception as exc:
            failures.append(f"{pptx_path}: {exc}")
            _print_message(f"Failed: {pptx_path}: {exc}")
            if args.fail_fast:
                return 1

    if failures:
        _print_message(f"Completed with {len(failures)} failure(s).")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
