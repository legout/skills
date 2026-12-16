# Formats

The stable shapes other readers (scripts, a later Python API, other tools) may rely on. Markdown stays authoritative; every field below is an additive OKF frontmatter key.

## Source ID

`[a-z0-9][a-z0-9._-]*`, at most 80 characters, unique per document within a bundle and reused for every version of it. Chosen by the owner or host, never derived from a file name, path or hash.

## Portable source address

| Form | Meaning |
|---|---|
| `repo:<path>` | File relative to the project root (default: the bundle's parent folder; `--project-root` otherwise, never stored). Written as on disk (spaces allowed), normalized, no `..`, `\` or leading `/`; must stay below the root after resolving symlinks. |
| `s3://<bucket>/<key>` | Object in S3 or compatible storage; the `VersionId` goes in `source_version`. An ETag is not a content proof. |
| `msgraph:drives/<drive-id>/items/<item-id>` | OneDrive or SharePoint item; its version ID goes in `source_version`. |
| `https://<host>/<path>` | No user info, query, fragment or `;` parameters (session IDs). |

No backticks, tabs, line breaks or control characters; spaces only in `repo:` paths. `--source-version` is an opaque provider ID (e.g. an S3 VersionId with `/` or `+`): printable, no spaces or backticks, at most 1024 characters. An explicitly given `--source-id`, even an empty one, means portable mode and is validated. Anything else is refused before writing; the error names the rule, not the value.

## Portable capture frontmatter

```yaml
type: "source"
generated: { by: second-brain/1.0, at: 2026-12-12T10:00:00Z }
capture_scope: "full"            # or "excerpt"
source_uri: "repo:docs/rules.pdf"
content_sha256: <sha256 of the supplied text>
original_sha256: <sha256 of the original bytes, or empty>
sources:
  - { resource: "repo:docs/rules.pdf" }
source_id: "assembly-rules"
source_address: "repo:docs/rules.pdf"
source_version: "3"             # only when supplied
```

A portable capture has no `original_uri` and no local path anywhere. Its `## Original` section links a `repo:` file relatively (`../../../docs/rules.pdf` from `knowledge/sources/<day>/`) and names other addresses as text. `## Previous capture` links the latest earlier capture with the same `source_id`. Captures without `source_id` keep the earlier format and chain by `source_uri`.

## Evidence anchor

A claim cites the passage it rests on with a relative Markdown link to a capture plus a heading anchor, and the original location as plain text beside it:

```markdown
YF stands for Bad Neustadt ([102_IN_38, Tabelle 2](../sources/2026-12-11/102-in-38.md#tabelle-2-werkskennungen), p. 4).
```

- **Anchor rule:** take the heading text, trim it, lowercase it, keep letters (umlauts and other non-ASCII letters too), digits, spaces, `-` and `_`, drop everything else, then turn every space into `-`. `Prüfung:  Maß_A-1!` becomes `prüfung--maß_a-1`; consecutive spaces stay consecutive hyphens.
- **Counted headings:** ATX headings (`#` to `######`) of the captured text. Headings in fenced code, the generated title, `## Original` and `## Previous capture` do not count.
- **Unique:** the anchor must occur exactly once in that capture. `add` and `page` refuse a missing or duplicate anchor; `lint` reports one as a structural defect. Renderer numbering (`-1`, `-2`) does not disambiguate.
- **Identity:** capture file plus anchor. A v1 anchor keeps pointing at v1 after a v2 capture; `lint` reports the newer version, nothing is rewritten. A revision that drops an anchor needs `--drop-evidence`.
- A capture link without a fragment is an older page-level citation and stays valid; links to other files are navigation.
- **Renderers:** for headings with letters, digits, umlauts, `:`, `!`, `(`, `)`, `&`, `+`, `/`, `.` and repeated spaces the rule matches GitLab's documented heading-anchor rule and GitHub's `github-slugger` (both keep non-ASCII letters and do not collapse hyphens). Both renderers number duplicate headings instead of refusing them; second-brain refuses them. Emoji and other symbols may be treated differently; avoid them in cited headings.

## Passages

`index` splits every indexed file at its ATX headings (outside fenced code) into passages; a capture's generated title, `## Original` and `## Previous capture` are not passages. `search --passages` prints `path#anchor`, the heading, the origin (`capture`, `note` or `page`), review state (`human-verified`, `machine-verified`, `draft`, `deprecated`, `STALE`, `newer than index`) and a snippet. A passage whose heading is empty or repeated in its file has no anchor: it is findable, but not citable. A file's aliases are searchable through its first passage.

A plain word of at least four letters that matches no passage under the active filters is also looked up as part of longer words (FTS5 `trigram`, SQLite 3.34+); such hits follow the regular ones and are marked `partial word`. Words with digits, `_` or punctuation (codes, identifiers) stay exact. Without `trigram` the index has no fallback table and `search --passages` says so once. An index without the passage table needs one authorized `index` run.

## Relations

A page or note may end its claims with a typed relations section; plain links stay valid:

```markdown
## Relations

- depends_on: [Plant codes](../references/plant-codes.md)
- applies_to: [Rules, Tabelle 2](../sources/2026-12-11/rules.md#tabelle-2-werkskennungen)
```

| Type | Meaning | Followed by `graph impact` |
|---|---|---|
| `defined_by`, `derived_from`, `depends_on` | this file rests on the target | yes, from target to this file |
| `contradicts` | an open conflict with the target | no; `graph contradictions` |
| `applies_to`, `related_to` | navigation | no |

`supersedes` is not declared: it comes from the existing chains (`## Previous capture`, `Superseded by`). Evidence anchors in the text and internal `## Sources` links count as `cites` and are followed like dependencies; other links and `## Related` are navigation. An anchor on a relation target never turns it into a `cites` edge. Targets are relative Markdown files in the bundle, never an index, the log or `personal/`; a target anchor must be valid. `add` and `page` refuse an unknown type or target, `lint` reports one.

`graph impact <file>` walks from the changed file to everything resting on it and from a newer version to the older ones it supersedes, so users of an older version are found too; the reverse direction never applies. Each file to recheck is printed once with its shortest reason, e.g. `v2 -supersedes-> v1 <-cites- page`. `graph neighbors`, `graph path` and `graph contradictions` read the same edges. All four read Markdown directly and need no index; `personal/` is never part of the graph.

## Aliases

`aliases: ["bill of materials", "BOM"]` on a maintained page. Indexed for search; set with `page --alias`, kept when omitted, replaced when given, cleared with `--alias ''`.

## Repair mapping

Private JSON Lines written by `repair --write-mapping`, one line per legacy chain, kept outside the bundle and Git:

```json
{"legacy_address": "file:///home/me/docs/rules.pdf",
 "versions": [{"path": "sources/2026-01-02/rules.md", "sha256": "<file hash>", "source_version": "", "target": ""}],
 "source_id": "", "address": "repo:docs/rules.pdf", "address_evidence": "latest-original-matches",
 "accept_address_mismatch": false, "confirmed": false,
 "citations": [{"file": "notes/2026-01-03/loose.md", "version": ""}]}
```

- `versions`: the chain oldest first with each capture's current file hash; a different list or hash makes the mapping stale. `source_version` is the external version per capture. `target` names an existing portable capture to reuse as the exact twin; leave it empty for a new twin.
- `source_id` and `address` follow the [source ID](#source-id) and [portable address](#portable-source-address) rules. `address` is only a suggestion for a unique `repo:` path match; `address_evidence` compares it with the latest original hash (`latest-original-matches`, `latest-original-differs`, `missing`, `not-checkable`). Anything but a match needs `accept_address_mismatch: true` after the owner clarified it.
- `citations`: files whose local source cannot be tied to one version of a multi-version chain; set `version` to the legacy capture path that file rests on. A citation link to a version keeps that version.
- Only `confirmed: true` lines count.

A reused twin must have the same source ID, address, external version, original and text hash, scope and origin projects, in the same version order. A new twin is written as `capture --source-id` would, with the legacy text byte for byte; its `## Previous capture` points only at the previous twin.

## Repair record

`.history/sb-repair/<job>/job.md`, private Markdown: `state` (`started`, `switched`, `complete`), time, day, mapping hash, a pairs table (legacy capture, twin, source ID, text hash, twin hash, `new` or `reused`) and a files table (path, hash before, hash after). `backup/` holds the prior bytes. Readers trust a pair only while the record is `switched` or `complete` and both captures still carry the recorded identity; a missing or damaged record is never guessed around. With it, replaced legacy captures carry the search status `replaced` (hidden like `deprecated`, shown with `--all`), leave generated navigation, and `graph impact` adds twin `-supersedes->` legacy capture.
