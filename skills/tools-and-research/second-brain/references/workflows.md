# Persistence and compilation workflows

The CLI stores the Markdown you author without reflowing it and never synthesizes. A narrower user or command contract wins.

## Choose the operation

- **Remember a finding:** search first. Update the owning maintained page when reusable knowledge changes, especially when readers would otherwise have to piece several sources together. Add a dated note only for a distinct decision, event or original observation — including a synthesized answer that would be expensive to re-derive, which may deserve a `topic` page; trivial lookups are not filed. Skip facts one obvious lookup would recover; keep decision rationale and hard-won diagnoses. Unchanged knowledge needs no new note or cosmetic revision.
- **Record a decision:** `add -t decision` with the decision, *Why*, *Trade-off* and *Revisit when* (the condition that would overturn it). A reversal is a new decision with `--supersedes`.
- **Record a failure or lesson:** `add -t failure` with *Context*, *Symptom*, *Root cause*, *Fix* and the generalizable *Rule*. Merge duplicates, redact secrets, and never invent a lesson to fill a quota (two to seven per session is typical).
- **Save a session:** extract at most 3–5 durable outcomes, not a diary. Reuse existing captures and compile related outcomes into the affected pages; several notes may support one page. Leave genuine open questions as `idea` drafts.
- **Ingest a source:** read it, compare it against the wiki, then compile supported findings. Capture excerpts or summaries only where useful ([capture details](capture-and-revisions.md)). One source does not need a new topic or a page in every folder.
- **Compile existing captures:** read current and superseded versions as history, identify the current supported claims and update their owning pages. Cite original evidence; another agent's synthesis is not independent corroboration.
- **Explore connections:** propose evidence-grounded links, topics or gaps; ask for approval where the exploration contract requires it. A proposed connection is not confirmed knowledge.
- **Capture only / one research draft:** write only the requested capture and state the deferral. Open questions are not facts.

## Routing

- A reusable distinction → `concept`; a concrete tracked thing (person, product, device) → `entity`; a current factual lookup such as a field mapping, price or API rule → `reference`; a repeatable procedure → `playbook`; the cross-source picture of a theme → `topic`.
- A collection reference (a table, a field list) owns its values; give a concept its own page only when readers need its meaning, rules or exceptions beyond the lookup row, and link it to the reference instead of copying values. A reported, dated observation (sample, count, share) keeps its period, population and limits and is not a current measurement.
- A bounded investigation or unresolved question stays a dated note. No page per inventory row; no session copied into a topic.
- Create a page when a subject appears in two or more sources or is central to one; keep passing mentions as mentions, and consider splitting a page that grows past roughly 200 lines.
- Do not create folders beside these, such as `syntheses/` or a `skills/` folder inside the wiki.

## Commands

Examples target project knowledge; omit `--vault knowledge` for global. Pass the paths `search` prints, or paths relative to the bundle.

```bash
# a decision as a dated note (does not complete integration) / an open question as a draft
uv run <skill-dir>/scripts/sb.py --vault knowledge add "Accepted decision" -t decision \
  --body-file /path/to/decision.md --related sources/YYYY-MM-DD/evidence.md
uv run <skill-dir>/scripts/sb.py --vault knowledge idea "Which ownership mapping is still unknown?"

# revise an existing page: complete new body, every evidence path to keep, current hash
uv run <skill-dir>/scripts/sb.py --vault knowledge page reference "Data schema" \
  --body-file /path/to/revised-schema.md --related notes/YYYY-MM-DD/decision.md \
  --expect-sha256 "$(shasum -a 256 knowledge/references/data-schema.md | cut -d' ' -f1)" \
  --reason "Confirmed field mapping"
```

`--related` records navigation; it does not replace citations beside material claims. Cite evidence anchors in the text and declare real dependencies in a `## Relations` section (`depends_on`, `derived_from`, `defined_by`, `contradicts`), so `graph impact` finds what to recheck ([formats](formats.md#relations)). New pages are `draft` ([promotion](capture-and-revisions.md#status-and-verification)). Give claims that can change (prices, APIs, versions, ownership) `--stale-after <ISO date>`; `lint` lists expired paths.

## Project origin

`--origin-project <id>` records where knowledge arose, not where it applies, and never changes vault routing. Reuse known stable IDs; clarify an ambiguous identity instead of guessing from the working directory, and add a project only when its evidence contributes. A transferable finding from a project without a bundle goes global with its ID; project-only facts never fall back to global. Do not build per-project folder trees or bulk-retag existing pages.

## Finish the topic block

Historical notes stay; only superseded claims become deprecated. Keep the human-curated part of the root `index.md` pointing at current maintained pages, each with a one-line description of the questions it answers.

Legitimate deferrals: explicit capture-only scope, insufficient evidence, an unresolved contradiction. Simply not calling `page` is not integration.
