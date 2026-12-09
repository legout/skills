# Source capture and revision safeguards

## Read and preserve evidence

The CLI neither fetches URLs nor extracts PDF/Office text: read the original with the right tool first. Read `personal/` files only when the owner asks. Never store secrets in text, archived originals or metadata; if one slipped in, `sb.py retract` is the remedy ([retract a secret](maintenance-and-retrieval.md#retract-a-secret)). A generated summary is not the original source.

```bash
uv run <skill-dir>/scripts/sb.py --vault knowledge capture "Existing document" \
  --source file:///path/to/project/document.pdf --body-file /path/to/excerpt.md --scope excerpt
```

Existing project files, including files under `data/`, stay where they are: a `file://` source is hashed and linked in place. The hash identifies the observed version; it does not preserve the bytes. When old local versions matter, rely on the owner's backup or version control.

## Archive newly acquired originals

Use `--original <file> --archive-original` only for an attachment received in this workflow or a download without a reliable project location; the task context, not a path guess, decides that. The copy goes to `_raw/`; preserved bytes are reused, never duplicated.

```bash
uv run <skill-dir>/scripts/sb.py --vault knowledge capture "Downloaded paper" \
  --source https://example.org/paper.pdf --body-file /path/to/excerpt.md \
  --original /path/to/downloaded.pdf --archive-original --scope excerpt
```

## Honest scope

- A capture with the same source URI, text, scope, original bytes and origin projects returns the existing snapshot (with `--archive-original`, only one that already references a verified preserved copy). Otherwise it creates a new snapshot, linked to the latest earlier capture of the same URI; a different URI starts a new history. Hashes identify what was captured; they do not prove authenticity, completeness or present availability.
- `--scope excerpt` is the default; pass `full` only for complete text. Older captures without `capture_scope` have unknown scope; never treat them as complete. For a URL you have not read, write a labeled draft pointer with `add --status draft`, never a capture.
- `sources/` records what one source says; maintained pages hold the current source-grounded synthesis. Compare supporting, narrowing and contradicting material before compiling, and keep provenance beside each material claim.

## Refresh a changed source

Re-read the source; if it changed, `capture` it again — identical text returns the existing snapshot, changed text becomes a linked one. Compare the owning page's material claims against the newest snapshot and sort each as unchanged, updated, contradicted or unreachable. Then revise the page with `page`, supersede an atomic claim that is now wrong with `add --supersedes`, or leave the page `draft` and record the open question. A failed fetch is an evidence gap, not a falsity. `lint` lists pages that still cite a superseded snapshot.

## Revise the right surface

- **Atomic claim:** `add --supersedes <note>`; the old note stays readable as `deprecated`. Compiling a note into a page is no reason to deprecate it.
- **Maintained page:** revise with `page` as SKILL.md describes. The CLI refuses a revision that drops evidence (unless `--drop-evidence`) or changes nothing; it keeps the status and owner metadata unless you change them, archives the prior bytes in `.history/`, logs the reason, resets verification and refuses slug-changing retitles.
- **Source capture:** never revised — only `retract` may rewrite one, to remove a secret; record review with `verify` instead.

## Status and verification

Uncertain or contested content stays `draft`; compiling is not verification, so promote to `--status stable` only as an explicit choice. Record `verify --by human:<id>` only after a real human review, otherwise `agent:<id>`. Date time-sensitive observations and recheck them before reuse.
