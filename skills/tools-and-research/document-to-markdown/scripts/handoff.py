# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Bind one local PDF artifact to its run, or verify it without invoking a parser."""

import argparse
import hashlib
import json
from pathlib import Path

from artifact_utils import source_hash
from assemble_markdown import PAGE, read_record


def local(path, *, new=False):
    # Never open paths taken from a receipt, parser export or document.
    if path.anchor or ".." in path.parts or ":" in str(path) or "\\" in path.as_posix():
        raise ValueError(f"Expected a relative workspace path: {path}")
    for component in (*reversed(path.parents), path):
        if component.is_symlink():
            raise ValueError(f"No symlinks in handoff paths: {component}")
    if not new and not path.is_file():
        raise ValueError(f"Missing local file: {path}")
    return path


def decode_record(data, path):
    try:
        return json.loads(data)
    except ValueError as error:
        raise ValueError(f"Invalid record {path}: {error}") from error


def read_run(path, engine, source, proof):
    data = local(path).read_bytes()
    run = decode_record(data, path)
    package = "pypdfium2" if engine == "pdfium" else engine
    if run.get("status") != "candidate" or run.get("engine") != engine or not run["versions"][package]:
        raise ValueError(f"Missing or incompatible {engine} candidate run: {path}")
    if run["source_sha256"] != source:
        raise ValueError(f"Changed original or wrong parent for {path}")
    proof["runs"][path.as_posix()] = hashlib.sha256(data).hexdigest()
    return run


def match_file(run, path, digest):
    if run.get("files", {}).get(path.name) != digest:
        raise ValueError(f"Missing or mismatched output hash for {path}")


def check_pages(pages, count):
    if (type(count) is not int or not pages or len(set(pages)) != len(pages)
            or not all(type(n) is int and 1 <= n <= count for n in pages)):
        raise ValueError("Invalid original page selection or subset mapping")


def docling(args, proof, data):
    source = proof["source_sha256"]
    mapped = read_run(args.mapping, "pdfium", source, proof) if args.mapping else None
    if mapped is not None:
        source = mapped["subset"]["source_sha256"]
    run = read_run(args.artifact.with_name("run.json"), "docling", source, proof)
    match_file(run, args.artifact, proof["sha256"])
    count = run["page_count"]
    if mapped is not None:
        count = mapped["page_count"]
        proof["subset"] = mapped["subset"]
        numbers = mapped["subset"]["original_pages"]
        check_pages(numbers, count)
        if len(numbers) != run["page_count"]:
            raise ValueError("Docling excerpt and page map differ in length")
    else:
        numbers = range(1, count + 1)
    settings = run["settings"]
    ocr = settings["ocr_options"]
    table = settings["table_structure_options"]
    if (run["remote_inference"] is not False or settings["enable_remote_services"] is not False
            or not settings["do_table_structure"] or not table["do_cell_matching"]
            or table["mode"] != "accurate" or not ocr["lang"]
            or ocr["mode"] != ("default" if args.native_text else "full_page")):
        raise ValueError("Incompatible Docling settings; check OCR mode and table settings")
    doc = decode_record(data, args.artifact)
    if (doc["schema_name"], doc["version"]) != ("DoclingDocument", "1.10.0"):
        raise ValueError("Unsupported Docling document format or version")
    if (len(doc["pages"]) != len(numbers)
            or any(doc["pages"][str(i)]["page_no"] != i for i in range(1, len(numbers) + 1))):
        raise ValueError("Docling page identities do not match the run")
    requested = set(args.pages)
    locations = {}
    for position, item in enumerate(doc["tables"]):
        for origin in item["prov"]:
            index = origin["page_no"]
            check_pages([index], len(numbers))
            page = numbers[index - 1]
            if page in requested and item["data"]["grid"]:
                if item["self_ref"] != f"#/tables/{position}":
                    raise ValueError(f"Wrong Docling table reference on original page {page}")
                locations.setdefault(page, []).append(item["self_ref"])
    if missing := requested - locations.keys():
        raise ValueError(f"Missing mapped Docling table on original pages {sorted(missing)}")
    proof.update(kind="docling", format=doc["schema_name"], version=doc["version"],
                 tables=locations, ocr=ocr, original_pages=count)


def page_text(data):
    # Match read_text(encoding="utf-8") without normalizing the bytes used for SHA-256.
    return data.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")


def pdfium(args, proof, data):
    path = args.parent or args.artifact
    manifest = args.from_run or path.with_name("source.json")
    run = read_run(manifest, "pdfium", proof["source_sha256"], proof)
    count = proof["original_pages"] = run["page_count"]
    check_pages(run["selection"], count)
    if "subset" in run:
        proof["subset"] = run["subset"]
        numbers = run["subset"]["original_pages"]
        check_pages(numbers, count)
        if not set(run["selection"]) <= set(numbers):
            raise ValueError("Selection outside the original page map")
    if not set(args.pages) <= set(run["selection"]):
        raise ValueError("Requested original page missing from the run")
    if args.from_run:
        markers = PAGE.findall(page_text(data)) if data is not None else []
        if path.suffix != ".md" or list(map(int, markers)) != args.pages or "pages" not in run:
            raise ValueError("Expected marked Markdown matching the inspected original pages")
        proof.update(kind="markdown")
        return
    image = "dpi" in run
    suffix = ".png" if image else ".json"
    if len(args.pages) != 1 or path.name != f"page-{args.pages[0]:03d}{suffix}":
        raise ValueError("Expected one matching page-NNN render or native inspection")
    digest = source_hash(local(path)) if args.parent else proof["sha256"]
    match_file(run, path, digest)
    if not image:
        try:
            matches = not args.parent and json.loads(page_text(data))["page"] == args.pages[0]
        except ValueError as error:
            raise ValueError(f"Cannot read {path}: {error}") from error
        if not matches:
            raise ValueError("Wrong native page or crop parent")
        proof.update(kind="native")
        return
    if not args.dpi or args.dpi <= 0 or run["dpi"] != args.dpi:
        raise ValueError(f"Render is {run['dpi']} DPI; supply matching --dpi")
    proof.update(kind="render", dpi=args.dpi)
    if args.parent:
        crop = read_run(args.artifact.with_suffix(".png.json"), "pillow", digest, proof)
        match_file(crop, args.artifact, proof["sha256"])
        left, top, right, bottom = crop["box"]
        if crop["units"] != "px-top-left" or not (0 <= left < right and 0 <= top < bottom):
            raise ValueError("Invalid crop coordinates")
        proof.update(kind="crop", parent=path.as_posix(), parent_sha256=digest,
                     box=crop["box"], units=crop["units"])


def handoff(args):
    data = None
    if args.check:
        receipt, expected = args.check
        data = local(Path(receipt)).read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("Receipt does not match the approved SHA-256")
        review = decode_record(data, receipt)["review"]
    else:
        review = read_record(local(args.review)) if args.review else []
    artifact = local(args.artifact)
    content = artifact.read_bytes() if artifact.suffix in (".json", ".md") else None
    proof = {
        "source_sha256": source_hash(local(args.pdf)), "selection": args.pages,
        "file": artifact.as_posix(),
        "sha256": hashlib.sha256(content).hexdigest() if content is not None else source_hash(artifact),
        "runs": {}, "review": review, "semantic_verification": "requires_source_review",
    }
    if artifact.name == "document.json":
        if args.parent or args.from_run or args.dpi is not None:
            raise ValueError("Unexpected image or Markdown options for Docling")
        docling(args, proof, content)
    else:
        if args.mapping or args.native_text or (args.dpi is not None and args.artifact.suffix != ".png"):
            raise ValueError("Incompatible options for this artifact")
        pdfium(args, proof, content)
    check_pages(args.pages, proof["original_pages"])
    if not isinstance(review, list):
        raise TypeError("Expected a list of review observations")
    for row in review:
        if (row["page"] not in args.pages or not row["region"].strip()
                or row["method"] not in ("text", "visual", "session", "internal")
                or not isinstance(row["unresolved"], list)
                or (row["method"] in ("session", "internal") and not row.get("route", "").strip())):
            raise ValueError("Review needs a selected page, region, method, vision route and unresolved list")
    encoded = (json.dumps(proof, ensure_ascii=False, indent=2) + "\n").encode()
    if data is not None:
        if encoded != data:
            raise ValueError("Changed artifact, run or selection; prior review does not apply")
        print(encoded.decode(), end="")
    else:
        with local(args.record, new=True).open("xb") as stream:
            stream.write(encoded)
        print(hashlib.sha256(encoded).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--authorized", required=True, action="store_true",
                        help="Confirm permission for this audience, workspace, original and operation")
    parser.add_argument("pdf", type=Path, help="Approved original; all paths relative to current directory")
    parser.add_argument("artifact", type=Path, help="document.json, inspected page, render, crop or marked .md")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--record", type=Path, help="Create a new local receipt and print its SHA-256")
    action.add_argument("--check", nargs=2, metavar=("RECEIPT", "SHA256"), help="Verify against the approved digest")
    parser.add_argument("--pages", required=True, nargs="+", type=int, help="Original page numbers, e.g. 4 5")
    parser.add_argument("--native-text", action="store_true", help="Require Docling hybrid OCR instead of full-page")
    parser.add_argument("--mapping", type=Path, help="Docling excerpt: PDFium --subset-of source.json")
    parser.add_argument("--dpi", type=int, help="Required resolution for a render or crop")
    extra = parser.add_mutually_exclusive_group()
    extra.add_argument("--parent", type=Path, help="Crop: original render used by crop_image.py --record")
    extra.add_argument("--from-run", type=Path, help="Marked Markdown: originating inspection source.json")
    parser.add_argument("--review", type=Path, help="With --record: JSON list of actual review observations")
    args = parser.parse_args()
    if args.review and args.check:
        parser.error("--check never adds observations")
    try:
        handoff(args)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        parser.error(f"Cannot use handoff: {error}")


if __name__ == "__main__":
    main()
