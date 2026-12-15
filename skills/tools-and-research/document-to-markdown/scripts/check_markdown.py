# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Check Markdown structure and optionally flag differences from inspected PDF text."""

import argparse
import json
import re
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import unquote, urlparse

from assemble_markdown import PAGE, native_index, native_text, read_record

# Keep signs, decimal separators, literal identifiers and repeated occurrences.
TOKEN = re.compile(r"[+−-]?\w+(?:[.,:/-]\w+)*|[^\s]")


def tokens(lines, first=1, *, markdown=False):
    words, locations = [], []
    for number, line in enumerate(lines, first):
        if markdown:
            if re.fullmatch(r"\s*---\s*|\s*\|(?:\s*:?-+:?\s*\|)+\s*", line):
                continue
            line = re.sub(r"^\s*#{1,6}\s+", "", line)
            line = re.sub(r"\\([\\<\[])", r"\1", line)
            line = line.replace("**", "").replace("`", "").replace("|", " ")
        for word in TOKEN.findall(line):
            words.append(word)
            locations.append(number)
    return words, locations


def differences(number, text, lines, first):
    source, src_lines = tokens(text.splitlines())
    draft, md_lines = tokens(lines, first, markdown=True)
    if source == draft:
        return
    for op, i, j, k, end in SequenceMatcher(None, source, draft, autojunk=False).get_opcodes():
        if op != "equal":
            yield {
                "page": number,
                "source_line": src_lines[i] if i < j else None,
                "markdown_line": md_lines[k] if k < end else None,
                "source": " ".join(source[i:j]),
                "markdown": " ".join(draft[k:end]),
            }


def rendered_pages(folders, info):
    images = set()
    for folder in folders:
        record = read_record(folder / "source.json")
        if record["source_sha256"] != info["source_sha256"] or "dpi" not in record:
            raise ValueError(f"Not a render of the inspected PDF: {folder}")
        for number in record["selection"]:
            if (
                type(number) is not int
                or not 1 <= number <= info["page_count"]
                or not (folder / f"page-{number:03d}.png").is_file()
            ):
                raise ValueError(f"Incomplete render: {folder}")
            images.add(number)
    return images


def coverage(text, native, rendered, viewed):
    info, pages = native_index(native)
    lines = text.splitlines()
    starts = {}
    for index, line in enumerate(lines):
        marker = PAGE.fullmatch(line)
        if marker:
            number = int(marker[1])
            if number <= 0 or number in starts or number > info["page_count"]:
                raise ValueError(f"Invalid or duplicate original page marker: {number}")
            starts[number] = index
    missing = pages.keys() - starts.keys()
    if missing:
        raise ValueError(f"Missing <!-- source page N --> lines for pages {sorted(missing)}")
    compared, gaps, changes = [], [], []
    ends = list(starts.values())[1:] + [len(lines)]
    for (number, start), stop in zip(starts.items(), ends, strict=True):
        if number not in pages:
            gaps.append({"page": number, "reason": "not_inspected"})
            continue
        source = native_text(native / f"page-{number:03d}.json", number, pages[number])
        if not source or not source.strip():
            reason = "unknown" if source is None else "no_native_text"
            gaps.append({"page": number, "reason": reason})
            continue
        compared.append(number)
        changes.extend(differences(number, source, lines[start + 1 : stop], start + 2))

    images = rendered_pages(rendered, info)
    if not set(viewed) <= images.intersection(starts):
        raise ValueError("--viewed requires corresponding rendered and marked pages")
    return {
        "text_compared": compared,
        "uncompared": gaps,
        "differences": changes,
        "review_hints": [
            {"page": n, "reasons": row["review"]} for n, row in pages.items() if row["review"]
        ],
        "rendered": sorted(images),
        "visually_checked_reported": sorted(set(viewed)),
    }


def inspect(path, expected_pages=None, *, native=None, rendered=(), viewed=()):
    text = path.read_text(encoding="utf-8")
    # Code examples/technical strings are not Markdown image or table syntax.
    prose = re.sub(r"(?ms)^```[^\n]*\n.*?^```\s*$", "", text)
    errors = []
    if not text.strip():
        errors.append("empty Markdown candidate")
    pages = [int(n) for n in re.findall(r"(?<!\\)<!--\s*source page (\d+)\s*-->", text)]
    if expected_pages is not None and sorted(pages) != list(
        range(1, expected_pages + 1)
    ):
        errors.append(f"page coverage: expected 1..{expected_pages}, found {pages}")
    images = re.findall(r"!\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s)]+))[^)]*\)", prose)
    local_images = 0
    for angle, plain in images:
        target = angle or plain
        parsed = urlparse(target)
        if parsed.scheme:
            continue
        local_images += 1
        destination = path.parent / unquote(parsed.path)
        if not destination.is_file():
            errors.append(f"missing local image: {target}")
    width = None
    tables = 0
    for line in prose.splitlines():
        if not line.strip().startswith("|"):
            width = None
            continue
        cells = re.split(r"(?<!\\)\|", line.strip())[1:]
        if cells[-1] == "":
            cells = cells[:-1]
        if width is None:
            width = len(cells)
            tables += 1
        elif len(cells) != width:
            errors.append(
                f"table column count: expected {width}, found {len(cells)} in {line}"
            )
    report = {
        "structural_checks_passed": not errors,
        "semantic_verification": "requires_source_review",
        "source_page_markers": pages,
        "local_images": local_images,
        "gfm_table_blocks": tables,
        "checkboxes": {
            "selected": len(re.findall(r"(?m)^\s*- \[[xX]\]", prose))
            + prose.count("☒"),
            "unselected": len(re.findall(r"(?m)^\s*- \[ \]", prose)) + prose.count("☐"),
        },
        "warnings": ["unresolved image placeholder"]
        if "<!-- image -->" in text
        else [],
        "errors": errors,
    }
    if native is not None:
        report["coverage"] = coverage(text, native, rendered, viewed)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("markdown", type=Path)
    parser.add_argument("--expected-pages", type=int)
    parser.add_argument(
        "--native", type=Path, help="Compare marked pages to a render_pdf.py --inspect directory"
    )
    parser.add_argument(
        "--rendered", type=Path, action="append", default=[],
        help="Render directory for this PDF (repeatable)",
    )
    parser.add_argument(
        "--viewed", type=int, nargs="+", default=[],
        help="Rendered pages actually checked visually; self-report only",
    )
    args = parser.parse_args()
    if not args.markdown.is_file():
        parser.error("markdown must be an existing local file")
    if args.expected_pages is not None and args.expected_pages <= 0:
        parser.error("expected-pages must be positive")
    if (args.rendered or args.viewed) and args.native is None:
        parser.error("--rendered and --viewed require --native")
    try:
        report = inspect(
            args.markdown, args.expected_pages, native=args.native,
            rendered=args.rendered, viewed=args.viewed,
        )
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(f"Cannot check candidate: {error}")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report["structural_checks_passed"] else 1)


if __name__ == "__main__":
    main()
