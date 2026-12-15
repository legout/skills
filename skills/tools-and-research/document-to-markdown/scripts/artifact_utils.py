"""Small shared artifact/provenance helpers; no parsing or semantic certification."""

import hashlib
import json
import traceback
from datetime import UTC, datetime
from importlib.metadata import version


def require_pdf(parser, path):
    if not path.is_file() or path.suffix.lower() != ".pdf":
        parser.error("input must be an existing local .pdf file")
    return path.resolve()


def prepare_output(path):
    if path.exists() and (not path.is_dir() or any(path.iterdir())):
        raise SystemExit(
            f"Output is not an empty directory: {path}; choose a fresh path."
        )
    path.mkdir(parents=True, exist_ok=True)
    return path.resolve()


def source_hash(source):
    with source.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _write_run(output, source, engine, status, note, *, input_sha256=None, **fields):
    metadata = {
        "status": status,
        "source": str(source),
        "source_sha256": input_sha256 or source_hash(source),
        "recorded_at": datetime.now(UTC).isoformat(),
        "engine": engine,
        **fields,
        "remote_inference": False,
        "semantic_verification": "requires_source_review",
        "note": note,
    }
    (output / "run.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def write_run(output, source, engine, pages, seconds, settings, packages, *, files=(), input_sha256=None):
    _write_run(
        output,
        source,
        engine,
        "candidate",
        "Candidate extraction, not a verified transcription. Initialization/downloads are included in elapsed time.",
        input_sha256=input_sha256,
        page_count=pages,
        elapsed_seconds=round(seconds, 3),
        settings=settings,
        versions={name: version(name) for name in packages},
        **({"files": {name: source_hash(output / name) for name in files}} if files else {}),
    )


def fail_run(output, source, engine, error):
    """Record the interruption and stop; partial files are not a reading view."""
    _write_run(
        output,
        source,
        engine,
        "failed",
        "Incomplete conversion. Partial files are kept for diagnosis, not as a reading view. Fix the cause and rerun into a fresh directory.",
        error_type=type(error).__name__,
    )
    traceback.print_exc()
    raise SystemExit(
        f"{engine} candidate incomplete -> {output}; fix the cause and rerun into a fresh directory"
    )


def write_paged(output, pages):
    parts = []
    for page_no, markdown in pages:
        part = f"<!-- source page {page_no} -->\n\n{markdown}"
        (output / f"page-{page_no:03d}.md").write_text(part, encoding="utf-8")
        parts.append(part)
    (output / "document-paged.md").write_text(
        "\n\n---\n\n".join(parts), encoding="utf-8"
    )
