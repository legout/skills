# Persistence and compilation workflows

The CLI writes exactly the body you authored; it never synthesizes. A narrower user or command contract wins.

## Choose the operation

- **Remember a finding:** search first. Update the owning maintained page when reusable knowledge changes, especially when readers would otherwise have to piece several sources together. Add a dated note only for a distinct decision, event or original observation. Skip facts one obvious lookup would recover; keep decision rationale and hard-won diagnoses. Unchanged knowledge needs no new note or cosmetic revision.
- **Record a decision:** `add -t decision` with the decision, *Why*, *Trade-off* and *Revisit when* (the condition that would overturn it). A reversal is a new decision with `--supersedes`.
- **Save a session:** extract at most 3–5 durable outcomes, not a diary. Compile related outcomes into the affected pages; several notes may support one page. Leave genuine open questions as `idea` drafts.
- **Ingest a source:** read it, compare it against the wiki, then compile supported findings. Capture excerpts or summaries only where useful ([capture details](capture-and-revisions.md)). One source does not need a new topic or a page in every folder.
- **Compile existing captures:** read current and superseded versions as history, identify the current supported claims and update their owning pages. Cite original evidence; another agent's synthesis is not independent corroboration.
- **Explore connections:** propose evidence-grounded links, topics or gaps; ask for approval where the exploration contract requires it. A proposed connection is not confirmed knowledge.
- **Capture only / one research draft:** write only the requested capture and state the deferral. Open questions are not facts.

## Routing

- A reusable distinction → `concept`; a concrete tracked thing (person, product, device) → `entity`; a current factual lookup such as a field mapping, price or API rule → `reference`; a repeatable procedure → `playbook`; the cross-source picture of a theme → `topic`.
- A bounded investigation or unresolved question stays a dated note. No page per inventory row; no session copied into a topic.

## Commands

Examples target project knowledge; omit `--vault knowledge` for global. Pass the paths `search` prints, or paths relative to the bundle.

```bash
# a decision as a dated note (does not complete integration) / an open question as a draft
uv run <skill-dir>/scripts/sb.py --vault knowledge add "Accepted decision" -t decision \
  --body-file /path/to/decision.md --related sources/YYYY-MM-DD/evidence.md
uv run <skill-dir>/scripts/sb.py --vault knowledge idea "Which ownership mapping is still unknown?"

# create a maintained page, then revise it against the hash of the current file
uv run <skill-dir>/scripts/sb.py --vault knowledge page reference "Data schema" \
  --body-file /path/to/complete-schema.md --related notes/YYYY-MM-DD/decision.md
uv run <skill-dir>/scripts/sb.py --vault knowledge page reference "Data schema" \
  --body-file /path/to/complete-schema.md --related notes/YYYY-MM-DD/decision.md \
  --expect-sha256 "$(shasum -a 256 knowledge/references/data-schema.md | cut -d' ' -f1)" \
  --reason "Confirmed field mapping"
```

`--related` records graph edges; it does not replace citations beside material claims. New pages are `draft`; compiling is not verification, so promote to `--status stable` only as an explicit choice. Give claims that can change (prices, APIs, versions, ownership) `--stale-after <ISO date>`; `lint` lists expired paths.

## Project origin

`--origin-project <id>` records where knowledge arose, not where it applies, and never changes vault routing. Reuse known stable IDs; clarify an ambiguous identity instead of guessing from the working directory, and add a project only when its evidence contributes. A transferable finding from a project without a bundle goes global with its ID; project-only facts never fall back to global.

## Finish at a meaningful boundary

Compile after an accepted topic block or session, not after every tool call. Historical notes stay; only superseded claims become deprecated. Keep the human-curated part of the root `index.md` pointing at current maintained pages.

Legitimate deferrals: explicit capture-only scope, insufficient evidence, an unresolved contradiction. Simply not calling `page` is not integration.
