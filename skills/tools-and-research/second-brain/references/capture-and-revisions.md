# Source capture and revision safeguards

## Read and preserve evidence

The CLI neither fetches URLs nor extracts PDF/Office text: read the original with the right tool first. Read `personal/` files only when the owner asks; the CLI never writes there. Never store secrets in text, archived originals or metadata. A generated summary is not the original source.

```bash
uv run <skill-dir>/scripts/sb.py --vault knowledge capture "Existing document" \
  --source file:///path/to/project/document.pdf --body-file /path/to/excerpt.md --scope excerpt
```

A `file://` source is hashed and linked in place. The hash identifies the observed version; it does not preserve the bytes. When old local versions matter, rely on the owner's backup or version control.

## Archive newly acquired originals

Use `--original <file> --archive-original` only for an attachment received in this workflow or a download without a reliable project location; the task context, not a path guess, decides that. The copy goes to `_raw/`; preserved bytes are reused, never duplicated.

```bash
uv run <skill-dir>/scripts/sb.py --vault knowledge capture "Downloaded paper" \
  --source https://example.org/paper.pdf --body-file /path/to/excerpt.md \
  --original /path/to/downloaded.pdf --archive-original --scope excerpt
```

## Honest scope

- Repeating an identical `capture` returns the existing snapshot; any change creates a linked new one. Hashes identify what was captured; they do not prove authenticity, completeness or present availability.
- `--scope excerpt` is the default; pass `full` only for complete text. For a URL you have not read, write a labeled draft pointer with `add --status draft`, never a capture.
- `sources/` records what one source says; maintained pages hold the current source-grounded synthesis. Compare supporting, narrowing and contradicting material before compiling, and keep provenance beside each material claim.

## Revise the right surface

- **Atomic claim:** `add --supersedes <note>`; the old note stays readable as `deprecated`. Compiling a note into a page is no reason to deprecate it.
- **Maintained page:** `page` with the complete body, `--expect-sha256` and `--reason`. The CLI keeps status, evidence and owner metadata unless you change them, archives the prior bytes in `.history/`, logs the reason and resets verification. It refuses slug-changing retitles.
- **Source capture:** never revised; record review with `verify` instead.

## Status and verification

Uncertain or contested content stays `draft`; promotion to `stable` is an explicit choice. Record `verify --by human:<id>` only after a real human review, otherwise `agent:<id>`. Date time-sensitive observations and recheck them before reuse.
