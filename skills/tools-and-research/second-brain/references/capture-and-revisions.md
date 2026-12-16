# Source capture and revision safeguards

## Read and preserve evidence

The CLI neither fetches URLs nor extracts PDF/Office text: read the original with the right tool first. Read `personal/` files only when the owner asks. Never store secrets in text, archived originals or metadata; if one slipped in, `retract` is the remedy ([retract a secret](maintenance-and-retrieval.md#retract-a-secret)). A generated summary is not the original source.

```bash
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge capture "Existing document" \
  --source file:///path/to/project/document.pdf --body-file /path/to/excerpt.md --scope excerpt
```

Existing project files, including files under `data/`, stay where they are: a `file://` source is hashed and linked in place. The hash identifies the observed version; it does not preserve the bytes. When old local versions matter, rely on the owner's backup or version control.

## Web pages

Use one capture per successfully read page. Pass its stable HTTPS address as
`--source` and the checked Markdown as `--body-file`. Never strip a query or
fragment if that changes the document; ask for a stable address instead.
Keep page headings distinct for passage citations. On refresh reuse the same
source identity and compare versions. A crawler's link list is not evidence.

## Portable captures for shared bundles

A `file://` source only works on the machine that captured it. When the bundle is shared through Git or used from several checkouts, capture with a source ID and a portable address ([formats](formats.md)):

```bash
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge capture "Assembly rules" \
  --source-id assembly-rules --source repo:docs/rules.pdf --body-file /path/to/text.md --scope full
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge capture "Supplier manual" \
  --source-id supplier-manual --source s3://team-docs/manuals/m.pdf --source-version <VersionId> \
  --original /tmp/download/m.pdf --body-file /path/to/text.md
```

- Choose the ID deliberately and reuse it for every version of the same document; ask the owner when unsure. Never derive it from a file name, path or hash. A moved document keeps its ID; a different document gets its own, even with identical bytes.
- `repo:` paths are relative to the project root, by default the bundle's parent folder (`repo/knowledge/`); pass `--project-root` for another layout. It is never stored.
- `--original` is only a local working copy to hash (and archive with `--archive-original`); its path is never stored. A synced local folder is working material, not the address.
- **OneDrive, SharePoint, S3:** the CLI never contacts a cloud and needs no provider SDK. An already authorized tool of the host fetches the bytes and the reading text into a temporary folder; pass that file as `--original`, the durable address (`msgraph:drives/<drive>/items/<item>` or `s3://bucket/key`) as `--source`, and the version the provider reports (S3 `VersionId`, Graph version ID) as `--source-version`. A presigned or download URL is never the address; an ETag is no content proof; a store without versions is not guaranteed recoverable. Moving a document between drives or buckets keeps its `--source-id` only when the owner confirms it is the same document. If access or release is unclear, do not read.
- The CLI refuses signed or temporary links, URLs with credentials, queries or fragments, and paths leaving the project, before writing anything.
- Existing captures are not migrated by `capture`; only an owner-confirmed `repair` gives them portable twins ([maintenance](maintenance-and-retrieval.md#migrate-legacy-chains-with-repair)); [which capture is new and which chain it joins](#honest-scope) is decided by the ID.

## Archive newly acquired originals

Use `--original <file> --archive-original` only for an attachment received in this workflow or a download without a reliable project location; the task context, not a path guess, decides that. The copy goes to `_raw/`; preserved bytes are reused, never duplicated.

```bash
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge capture "Downloaded paper" \
  --source https://example.org/paper.pdf --body-file /path/to/excerpt.md \
  --original /path/to/downloaded.pdf --archive-original --scope excerpt
```

## Honest scope

- **Same capture:** the same source ID (or no ID), source address or URI, version, text, scope, original bytes and origin projects return the existing snapshot; with `--archive-original`, only one that already references a verified preserved copy.
- **New snapshot, same chain:** anything else creates a snapshot linked to the latest earlier capture of its chain. With an ID the chain is that ID, so a moved document under the same ID, even with identical bytes, becomes a successor at its new address. Without an ID the chain is the URI, so a new URI starts another chain.
- Chains with and without an ID never merge, and a different ID always starts its own. Hashes identify what was captured; they do not prove authenticity, completeness or present availability.
- `--scope excerpt` is the default; decide the scope before writing and pass `full` only for complete text. A shortened table, an omitted language column, a selection or a summary is an excerpt, even when you judge it equivalent: state at the top of the captured text what it covers and what it leaves out. When extraction loses something that carries meaning (a checked box, a diagram, a legend, a highlighted cell), describe it in the capture or name the gap, as for image content you cannot resolve. A summary never replaces the original. An unreachable original is an evidence gap, not evidence against a claim. Older captures without `capture_scope` have unknown scope; never treat them as complete. For a URL you have not read, write a labeled draft pointer with `add --status draft`, never a capture.
- Cite the exact passage, not just the capture: link `capture.md#heading-anchor` and add the original location in plain text (`p. 4, Tabelle 2`); see [evidence anchors](formats.md#evidence-anchor). Separate source statement, dated observation, inference (name its premises) and open contradiction (cite both passages). A valid anchor proves only that the heading exists; whether it supports the claim is a reading check, and `verify --by` records a review, not truth.
- `sources/` records what one source says; maintained pages hold the current source-grounded synthesis. Compare supporting, narrowing and contradicting material before compiling, and keep provenance beside each material claim.

## Refresh a changed source

Re-read the source and `capture` it again with the same ID or URI; [honest scope](#honest-scope) decides whether that returns the existing snapshot or adds a linked one. Compare the previously cited version with the now authoritative one, and sort each material claim of the owning reference and of the playbooks that depend on it as unchanged, updated, contradicted or unreachable; check changed rules and exceptions that still hold in both. Then revise the page with `page`, supersede an atomic claim that is now wrong with `add --supersedes`, or leave the page `draft` and record the open question. A failed fetch is an evidence gap, not a falsity. `lint` lists pages that still cite a superseded snapshot.

- **Current vs historical:** cite current statements, including an unchanged exception, at the version where they now hold; keep an explicitly historical statement at its original passage. Do not strip old evidence wholesale. A still-valid old anchor proves the heading exists, not that the claim is current. A version change is no open contradiction.
- **Content change vs twin:** a byte-identical portable twin from `repair` is neither a content change nor a second independent source, and a content update is never done by `repair`.

## Revise the right surface

- **Atomic claim:** `add --supersedes <note>`; the old note stays readable as `deprecated`. Compiling a note into a page is no reason to deprecate it.
- **Maintained page:** revise with `page` as SKILL.md describes. The CLI refuses a revision that drops evidence (unless `--drop-evidence`) or changes nothing; it keeps the status and owner metadata unless you change them, archives the prior bytes in `.history/`, logs the reason, resets verification and refuses slug-changing retitles.
- **Source capture:** never revised — only `retract` may rewrite one, to remove a secret; record review with `verify` instead.

## Status and verification

Uncertain or contested content stays `draft`; compiling is not verification, so promote to `--status stable` only as an explicit choice. Record `verify --by human:<id>` only after a real human review, otherwise `agent:<id>`. Date time-sensitive observations and recheck them before reuse.
