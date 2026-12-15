# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "pillow>=12.3.0",
#     "pypdfium2>=5.14.0",
# ]
# ///


"""Inspect native PDF content or render original pages locally, without OCR or models."""

import argparse
import json
import re
import time
from collections import Counter
from contextlib import closing, suppress
from importlib.metadata import version
from itertools import pairwise
from pathlib import Path

import pypdfium2 as pdfium
from artifact_utils import prepare_output, require_pdf, source_hash
from pypdfium2 import raw


def selected_pages(value, available, count):
    if value is None:
        return sorted(available)
    selected = set()
    for item in value.split(","):
        match = re.fullmatch(r"([0-9]+)(?:-([0-9]+))?", item)
        if not match:
            raise ValueError("--pages expects page numbers or ranges, e.g. 2-3,7")
        start = int(match[1])
        end = int(match[2] or match[1])
        if not 1 <= start <= end <= count:
            raise ValueError(f"--pages must be ascending within 1..{count}: {item}")
        selected.update(range(start, end + 1))
    if not selected.issubset(available):
        raise ValueError("--pages includes an original page missing from the subset")
    return sorted(selected)


def widget_count(page):
    # Form XObjects can be ordinary artwork. Interactive fields are annotations.
    count = raw.FPDFPage_GetAnnotCount(page)
    if count < 0:
        return None
    widgets = 0
    for index in range(count):
        annot = raw.FPDFPage_GetAnnot(page, index)
        if not annot:
            return None
        try:
            kind = raw.FPDFAnnot_GetSubtype(annot)
            if not kind:
                return None
            if kind in (raw.FPDF_ANNOT_WIDGET, raw.FPDF_ANNOT_XFAWIDGET):
                widgets += 1
        finally:
            raw.FPDFPage_CloseAnnot(annot)
    return widgets


def inspect_page(page, number, path):
    text = rects = images = paths = rotation = None
    with suppress(pdfium.PdfiumError), closing(page.get_textpage()) as native:
        text = native.get_text_bounded(errors="replace")
        rects = [native.get_rect(i) for i in range(native.count_rects())]
    with suppress(pdfium.PdfiumError):
        objects = Counter(obj.type for obj in page.get_objects())
        images = objects[raw.FPDF_PAGEOBJ_IMAGE]
        paths = objects[raw.FPDF_PAGEOBJ_PATH]
    with suppress(pdfium.PdfiumError):
        rotation = page.get_rotation()
    widgets = widget_count(page)
    review = []
    if None in (text, rects, images, paths, rotation, widgets):
        review.append("unknown")
    if text is not None and not text.strip():
        review.append("no_native_text")
    if images or widgets or paths:
        review.append("visual_content")
    # Side-by-side runs or a jump back up the page can interleave columns.
    for previous, current in pairwise(rects or []):
        x0, y0, x1, y1 = previous
        left, bottom, right, top = current
        gap = max(left - x1, x0 - right)
        if bottom > y1 or (top > y0 and gap > y1 - y0):
            review.append("reading_order")
            break
    with path.open("x", encoding="utf-8") as stream:
        data = {"page": number, "text": text, "text_rects": rects}
        json.dump(data, stream, ensure_ascii=False)
    return {
        "page": number,
        "native_chars": len(text) if text is not None else None,
        "images": images,
        "widgets": widgets,
        "paths": paths,
        "rotation": rotation,
        "size": page.get_size(),
        "review": review,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--pages", help="Original page numbers, e.g. 7,2-3 (default: all available)")
    parser.add_argument(
        "--subset-of", nargs=2, metavar=("ORIGINAL.pdf", "MAP"),
        help="For an excerpt, give its original PDF and one original number per input page, e.g. 7,8",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dpi", type=int, default=150, help="Render resolution (default: 150)")
    mode.add_argument(
        "--inspect",
        action="store_true",
        help="Save layout hints and page-NNN.json text instead of PNGs for "
        "assemble_markdown.py and check_markdown.py --native",
    )
    args = parser.parse_args()
    source = require_pdf(parser, args.pdf)
    if args.dpi <= 0:
        parser.error("dpi must be positive")

    start = time.perf_counter()
    with pdfium.PdfDocument(source) as pdf:
        if not args.inspect:
            pdf.init_forms()  # Otherwise PDFium omits interactive marks from the image.
        count = len(pdf)
        metadata = {}
        numbers = range(1, count + 1)
        if args.subset_of:
            original, mapping = args.subset_of
            original = require_pdf(parser, Path(original))
            with pdfium.PdfDocument(original) as full:
                count = len(full)
            if not re.fullmatch(r"[0-9]+(?:,[0-9]+)*", mapping):
                parser.error("--subset-of requires comma-separated original page numbers")
            numbers = list(map(int, mapping.split(",")))
            if (
                len(numbers) != len(pdf)
                or len(set(numbers)) != len(pdf)
                or not all(1 <= n <= count for n in numbers)
            ):
                parser.error(f"--subset-of requires {len(pdf)} distinct page numbers within 1..{count}")
            metadata["subset"] = {"source_sha256": source_hash(source), "original_pages": numbers}
            source = original
        indices = {number: i for i, number in enumerate(numbers)}
        try:
            selection = selected_pages(args.pages, indices, count)
        except ValueError as error:
            parser.error(str(error))
        output = prepare_output(args.output_dir)
        metadata.update(
            source=str(source),
            source_sha256=source_hash(source),
            page_count=count,
            selection=selection,
            engine="pdfium",
            versions={name: version(name) for name in ("pypdfium2", "pillow")},
            files={},
        )
        if args.inspect:
            suffix = ".json"
            metadata["pages"] = []
            metadata["text_rect_units"] = "PDF canvas units: left, bottom, right, top"
        else:
            suffix = ".png"
            metadata["dpi"] = args.dpi
        for number in selection:
            path = output / f"page-{number:03d}{suffix}"
            with closing(pdf[indices[number]]) as page:
                if args.inspect:
                    summary = inspect_page(page, number, path)
                    metadata["pages"].append(summary)
                else:
                    with (
                        closing(page.render(scale=args.dpi / 72)) as bitmap,
                        bitmap.to_pil() as image,
                        path.open("xb") as stream,
                    ):
                        image.save(stream, format="PNG")
            metadata["files"][path.name] = source_hash(path)
    metadata.update(status="candidate", elapsed_seconds=round(time.perf_counter() - start, 3))
    with (output / "source.json").open("x", encoding="utf-8") as stream:
        json.dump(metadata, stream, indent=2)
        stream.write("\n")
    if args.inspect:
        print(f"Inspected {len(selection)} source pages -> {output}")
    else:
        print(f"Rendered {len(selection)} source pages at {args.dpi} DPI -> {output}")


if __name__ == "__main__":
    main()
