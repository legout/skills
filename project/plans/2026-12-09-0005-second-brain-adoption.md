# Second-brain: adopting three LLM-wiki implementations — implementation plan

**Status:** Approved plan; implementation authorized 2026-12-09 ("go ahead with the plan", which also confirmed specification revision 2) and completed the same day: Goals 1–4 implemented, gates green, changes uncommitted. Commit, installation and publication remain unauthorized. Revision 1 was approved on 2026-12-09; revision 2 restructured it to the catalog's 0.6.0 planning skills with goals, evidence and order unchanged. **Approval:** the owner replied "freigabe" on 2026-12-09 to specification 0005 revision 1 and plan revision 1; approved revision-1 draft SHA-256 `92927e2905e3190e6785c6a3fbd956bea1afd40522c9e8a585b3ffca4fb81039`. **Date:** 2026-12-09. **Planning contract:** v1 (catalog 0.6.0 at `081dcdf73040c3e73cfd67ae7055bc371098498f`; the installed planning skills are identical to the catalog). **Catalog inspected:** `081dcdf…`; `second-brain` is unchanged since `f51e033e38cf38197a9da02fa279c01f87fa93e6`, and the installed `second-brain` copy now matches the catalog. **Executor:** the owner's choice — this repository has no `.foreman/profile`, so no executor-imposed handoff fields apply. **Artifact location:** `project/plans/`, the default namespace (sequence 0005 shared with the specification); the legacy `docs/plans/` is untouched.

## Goal and source

Make three things the skill today only states in prose visible and sanctioned: captures that no note or page cites, maintained pages that cite superseded evidence, and the removal of a secret that slipped into a bundle. Adopt the workflow guidance from the three-implementation study that needs no new mechanism.

**Behavioral source:** [specification 0005](../specs/2026-12-09-0005-second-brain-adoption.md). Revision 1 is approved. Revision 2 adds four clarifying sentences to A3 — a trailing line ending of the input is not part of the value; each file is replaced atomically and an interrupted run resumes; a run without findings changes nothing and writes no log entry; the command holds the vault lock — plus editorial fixes; the owner confirmed it with the execution authorization. Goals 1, 3 and 4 depend on nothing in revision 2; Goal 2 implements A3 as revised. **Evidence:** [the research note](../research/2026-12-09-second-brain-three-implementations.md), "Prioritized recommendation" items 1–3. The owner's 2026-12-09 requests — "ok. plane diese Anpassungen", the spec question, "freigabe", and the re-check against the changed planning skills — authorize planning and this restructure only.

**Capture checkpoint (contract v1), outcome:** recorded with the specification — no glossary entry, no ADR, D1–D3 approved with revision 1.

## Delivery constraints

Only what changes how the work is sequenced or verified; the implementer chooses the steps.

- **One owner, sequential.** Goals 1–3 add lasting checks to the same `scripts/sb_lib/selftest.py`; Goals 1–2 touch the same `scripts/sb_lib/write.py`; Goal 3's sentences name `lint`'s new report and `retract`, so it follows Goals 1–2. Goal 4 closes the integrated result.
- **Existing seams to keep.** Writers hold the per-vault lock and read `--body-file` before taking it so a slow stdin never blocks other sessions; `retract` reads its value the same way. Lasting checks are `*_checks()` dictionaries that drive the real CLI in a disposable bundle (the `audit_checks()` pattern). `mutable_note()` stays unchanged so `page`, `add --supersedes` and `verify` keep refusing captures, `.history/`, `_raw/`, `raw/` and `personal/`. The sentences pinned by `tests/skills_test.sh` stay verbatim.
- **Mandatory gates on the integrated tree:** `bash tests/skills_test.sh` (includes `sb.py selftest`), `bash scripts/check-skill-sources.sh`, `git diff --check`.
- No upstream text or code is copied, so `sources.json`, `UPSTREAM_ADOPTION.md` and `THIRD_PARTY_NOTICES.md` stay unchanged. The installed skill copy is not edited. No commit, installation or publication without separate authorization.

## Goals

### Goal 1 — Uncited captures and superseded evidence are reported (spec A1, A2)

**End state.** `orphans`, `lint` and `capture` behave as A1–A2 describe; `references/maintenance-and-retrieval.md` explains both reports in a sentence each.

**Evidence.** One lasting selftest check, red without the implementation, for the named regression risks *a capture silently missing from the uncited list* and *a page reported although it cites the current snapshot*. Worked example, fixed here as the independent expectation: with one capture that nothing links, `orphans` prints `1 capture(s)` and a `capture:` line with its path, and `lint` prints `1 uncited capture` and exits 0; a note linking the capture makes `orphans` print `0 capture(s)`; a page citing that note and the capture shows no `superseded evidence` line; a second `capture` of the same source with changed text yields `superseded evidence: concepts/p.md cites <v1>; current is <v2>`; a revision that also cites v2 removes the line; the same sequence with `add` and `add --supersedes` names the superseding note; a page citing old and current together is never reported. `capture` then prints the number of uncited captures.

**Completion.** The check is green; `lint` still exits 1 only for structural defects.

### Goal 2 — `retract` removes a secret under the A3 contract (spec A3, §4, D1–D3)

**End state.** `sb.py retract` as specified, including revision 2's clarifications; every other command keeps its refusals; the rule sites in `SKILL.md` and `references/capture-and-revisions.md` name `retract` as the only exception and the remedy; `references/maintenance-and-retrieval.md` documents the command, including that rewritten `.history/` archives keep the digest prefix of the unretracted original and captures keep the `content_sha256` of the originally captured text.

**Evidence.** High risk — check the concrete failures at the real boundary first, before later work can obscure them. One lasting selftest check drives the CLI with piped stdin and a value planted in six text places (a capture body, a page body, a prior page revision in `.history/`, a revision reason in `log.md`, a note, `personal/private.md`) and one binary (`_raw/blob.bin`). Named failures: a secret remaining in any text file, the index or the log after `--apply`; the value in stdout, stderr or the log; a dry run that modifies bytes; unrelated bytes or line endings changed; an echo-piped value with its trailing line ending not found; a no-op re-run writing a log entry. Fixed expectations: the dry run exits 0, lists the seven files with counts and changes no byte; `--apply` exits 1 while the binary remains, rewrites the six text files to `[RETRACTED]`, leaves the search empty, logs one `Retraction` entry without the value and leaves the binary byte-identical; after the binary is removed by hand, `--apply` exits 0, and a further `--apply` changes nothing and adds no log entry; empty or whitespace-padded input is refused; a positional argument is an argparse error. One manual check: in a terminal, the hidden prompt reads the value and echoes nothing.

**Completion.** The check is green; `retract --help` documents stdin, the dry-run default and `--apply`.

### Goal 3 — Workflow guidance (spec A4)

**End state.** Each A4 rule is stated exactly once in `SKILL.md` or its references, in the catalog's voice; the `schema.md` of new bundles carries the merge/split hint; no sentence names a command or report that does not exist; the pinned sentences are verbatim.

**Evidence.** Low risk — the existing check `bash tests/skills_test.sh` (pinned sentences, frontmatter, links) plus one read of the edited documents against A4.

**Completion.** The gate is green and the read finds every A4 item exactly once.

### Goal 4 — Integrated result (spec A5)

**End state.** All changes together with no regression, and the changelog entry under the unreleased `second-brain` item linking the research note as the comparison basis.

**Evidence.** Only the claims that first become observable on the integrated result: the mandatory gates on the integrated tree, and a SHA-256 map of a disposable bundle before and after `index`, `lint`, `orphans`, `dedup`, `search` and one `page` revision, with `personal/` and capture bytes identical. The Goal 1–2 journeys are not repeated; their lasting checks already drive the real CLI.

**Completion.** Evidence and residual limitations reported; the repository-required `deslop` pass offered before any substantive handoff; no commit, installation or publication.

## Requirement map

A1, A2 → Goal 1 (lasting check with the worked example). A3, §4, D1–D3 → Goal 2 (boundary check, manual prompt check). A4 → Goal 3 (existing gate, document read). A5 → Goal 4 (integrated gates, byte-identity map) and each goal's own check.

## Gates and readiness

Approval covers specification 0005 (revisions 1 and 2) and plan 0005 (revisions 1 and 2); execution was authorized on 2026-12-09. Ready: approved goals matched to their evidence (above), capture checkpoint recorded, no unresolved decisions, dependencies only as stated under Delivery constraints, execution authority given. A material change to A1–A3 returns to the specification first and blocks the affected goal.

## Residual risks and manual checks

- The superseded-evidence report can name a page that deliberately cites an old snapshot as historical evidence without citing the newest one; it is informational and is never auto-fixed.
- `retract` with a short or common value touches many files; the dry-run report is the guard, and `--apply` without reading it is the remaining risk. Base64- or hex-encoded secrets are outside the three matched forms — a stated boundary, not a follow-up.
- Rewriting `personal/` (D1) is a deliberate second exception to the CLI's read-only rule for that folder.
- Manual check: the hidden prompt in a terminal (Goal 2).
