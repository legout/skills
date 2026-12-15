# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Join explicitly selected native or marked Markdown pages into a new working draft."""

import argparse
import json
import re
from pathlib import Path

PAGE = re.compile(r"(?m)^[ \t]*<!-- source page ([0-9]+) -->[ \t]*\r?$")


def read_record(path):
    if path.is_symlink():
        raise ValueError(f"Expected a local inspection file: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(f"Cannot read {path}: {error}") from error


def native_index(directory):
    info = read_record(directory / "source.json")
    pages = {row["page"]: row for row in info["pages"]}
    if (
        not pages
        or not re.fullmatch(r"[a-f0-9]{64}", info["source_sha256"])
        or list(pages) != info["selection"]
        or len(pages) != len(info["pages"])
        or not all(type(n) is int and 1 <= n <= info["page_count"] for n in pages)
    ):
        raise ValueError(f"Invalid inspection selection in {directory}")
    return info, pages


def native_text(path, number, summary):
    data = read_record(path)
    text = data["text"]
    if text is not None and not isinstance(text, str):
        raise ValueError(f"Invalid native text in {path}")
    length = len(text) if text is not None else None
    if data["page"] != number or length != summary["native_chars"]:
        raise ValueError(f"Native page does not match inspection: {path}")
    return text


def assemble(paths):
    parts = []
    last = 0
    inspections = {}
    original = None
    for path in paths:
        if path.suffix == ".json":
            match = re.fullmatch(r"page-([0-9]+)\.json", path.name)
            if not match:
                raise ValueError(f"Expected an inspected page-NNN.json: {path}")
            number = int(match[1])
            if path.parent not in inspections:
                info, pages = native_index(path.parent)
                if original is not None and original != info["source_sha256"]:
                    raise ValueError(f"Native pages from different PDFs: {path}")
                original = info["source_sha256"]
                inspections[path.parent] = pages
            text = native_text(path, number, inspections[path.parent][number])
            if not text or not text.strip():
                raise ValueError(f"Page {number}: no native text; supply a reviewed Markdown page")
            # Keep source links and HTML inert in the working draft.
            text = re.sub(r"([\\<\[])", r"\\\1", text)
            part = f"<!-- source page {number} -->\n\n{text}"
        elif path.suffix == ".md":
            part = path.read_bytes().decode("utf-8")
            marker = PAGE.match(part)
            if not marker or PAGE.search(part, marker.end()):
                raise ValueError(f"Expected one leading <!-- source page N --> in {path}")
            number = int(marker[1])
        else:
            raise ValueError(f"Expected a native .json or marked .md page: {path}")
        if number <= last:
            raise ValueError(f"Supply each original page once in ascending order: {number} after {last}")
        parts.append(part)
        last = number
    return "\n\n---\n\n".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("draft", type=Path, help="New Markdown file; never overwritten")
    parser.add_argument("pages", nargs="+", type=Path, help="page-NNN.json or marked .md, in original order")
    args = parser.parse_args()
    try:
        draft = assemble(args.pages)
        with args.draft.open("xb") as stream:
            stream.write(draft.encode("utf-8"))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(f"Cannot assemble draft: {error}")
    print(f"Draft from {len(args.pages)} pages; requires source review: {args.draft}")


if __name__ == "__main__":
    main()
