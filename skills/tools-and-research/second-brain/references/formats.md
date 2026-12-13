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

## Aliases

`aliases: ["bill of materials", "BOM"]` on a maintained page. Indexed for search; set with `page --alias`, kept when omitted, replaced when given, cleared with `--alias ''`.
