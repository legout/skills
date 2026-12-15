# Persistence and compilation workflows

The CLI stores the Markdown you author without reflowing it and never synthesizes. A narrower user or command contract wins.

## Choose the operation

- **Remember a finding:** search first. Update the owning maintained page when reusable knowledge changes, especially when readers would otherwise have to piece several sources together. Add a dated note only for a distinct decision, event or original observation — including a synthesized answer that would be expensive to re-derive, which may deserve a `topic` page; trivial lookups are not filed. Skip facts one obvious lookup would recover; keep decision rationale and hard-won diagnoses. Unchanged knowledge needs no new note or cosmetic revision.
- **Record a decision:** `add -t decision` with the decision, *Why*, *Trade-off* and *Revisit when* (the condition that would overturn it). A reversal is a new decision with `--supersedes`.
- **Record a failure or lesson:** `add -t failure` with *Context*, *Symptom*, *Root cause*, *Fix* and the generalizable *Rule*. Merge duplicates, redact secrets, and never invent a lesson to fill a quota (two to seven per session is typical).
- **Save a session:** extract at most 3–5 durable outcomes, not a diary. Reuse existing captures and compile related outcomes into the affected pages; several notes may support one page. Leave genuine open questions as `idea` drafts.
- **Ingest a source:** read it, compare it against the wiki, then compile supported findings. Capture excerpts or summaries only where useful ([capture details](capture-and-revisions.md)). One source does not need a new topic or a page in every folder.
- **Compile existing captures:** read current and superseded versions as history, identify the current supported claims and update their owning pages ([without loss](#compile-without-loss)). Cite original evidence; another agent's synthesis is not independent corroboration.
- **Explore connections:** propose evidence-grounded links, topics or gaps; ask for approval where the exploration contract requires it. A proposed connection is not confirmed knowledge.
- **Capture only / one research draft:** write only the requested capture and state the deferral. Open questions are not facts.

## Routing

- A reusable distinction → `concept`; a concrete tracked thing (person, product, device) → `entity`; a current factual lookup such as a field mapping, price or API rule → `reference`; a repeatable procedure → `playbook`; the cross-source picture of a theme → `topic`.
- **One owner per rule:** one reference holds the complete values or exact rule (table, formula, join condition); other pages explain its meaning briefly where it is used and link there, never keeping an independently maintained copy. Give a concept its own page only when readers need its meaning, rules or exceptions beyond the lookup row. Split a collection by distinct reader question, scope or reason to change, not by line count; keep related variants and their exceptions comparable. No page per field, language or mere mention.
- A playbook leads from a real starting question through inputs and decisions to the result and how to check it; several small cases may share one. Reading only the playbook, a reader sees which variant applies when and where the exact rule lives.
- A reported, dated observation (sample, count, share) keeps its period, population and limits and is not a current measurement.
- A bounded investigation or unresolved question stays a dated note. No page per inventory row; no session copied into a topic.
- Create a page when a subject appears in two or more sources or is central to one; keep passing mentions as mentions.
- Do not create folders beside these, such as `syntheses/` or a `skills/` folder inside the wiki.

## Commands

Examples target project knowledge; omit `--vault knowledge` for global. Pass the paths `search` prints, or paths relative to the bundle.

```bash
# a decision as a dated note (does not complete integration) / an open question as a draft
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge add "Accepted decision" -t decision \
  --body-file /path/to/decision.md --related sources/YYYY-MM-DD/evidence.md
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge idea "Which ownership mapping is still unknown?"

# revise an existing page: complete new body, every evidence path to keep, current hash
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge page reference "Data schema" \
  --body-file /path/to/revised-schema.md --related notes/YYYY-MM-DD/decision.md \
  --expect-sha256 "$(shasum -a 256 knowledge/references/data-schema.md | cut -d' ' -f1)" \
  --reason "Confirmed field mapping"
```

`--related` records navigation; it does not replace citations beside material claims. Cite evidence anchors in the text and declare real dependencies in a `## Relations` section (`depends_on`, `derived_from`, `defined_by`, `contradicts`), so `graph impact` finds what to recheck ([formats](formats.md#relations)). New pages are `draft` ([promotion](capture-and-revisions.md#status-and-verification)). Give claims that can change (prices, APIs, versions, ownership) `--stale-after <ISO date>`; `lint` lists expired paths.

## Linked drafts

Before a large build show the intended captures, pages, exclusions and index work. Stay within write approval; do not pause again for already approved work.

1. Run `evidence <capture-path>` on each **chosen version**. Check source ID, version, scope, hashes and sections. Use the returned anchors, not inferred slugs. A null anchor cannot identify a unique passage. A twin is not independent evidence; equal bytes do not establish source identity.
2. Prepare a private JSON file outside the bundle: `{"pages":[{"kind":"reference","title":"Limits"},{"kind":"playbook","title":"Check"}]}`. Run `pages paths drafts.json` for final bundle-relative paths. No placeholders on disk.
3. Add each complete Markdown `body` with relative links and any real relations. Each `related` array needs at least one existing capture path relative to the bundle; other drafts may also be listed. Optional: `tags`, `aliases`, `stale_after`; draft only. Use `page` for individual revisions.
4. Run `pages preview drafts.json`. Resolve every numbered blocker. Only with write permission run `pages apply drafts.json --expect-preview DIGEST` using that preview's digest. Changed input, targets or evidence require a fresh preview, not a bypass.

Each file appears complete, but an interrupted set can have broken links or a stale index. Withhold sharing. Search and other writes are blocked. Run `doctor`; keep `.history/sb-pages/` private and intact. For a conflict the owner saves foreign work separately and restores the expected state manually. Only then, with approval, run `pages resume JOB_ID` for that same job, even if only indexing remains. Never roll back or unlock by hand. Recheck `doctor` and `lint`.

## Project origin

`--origin-project <id>` records where knowledge arose, not where it applies, and never changes vault routing. Reuse known stable IDs; clarify an ambiguous identity instead of guessing from the working directory, and add a project only when its evidence contributes. A transferable finding from a project without a bundle goes global with its ID; project-only facts never fall back to global. Do not build per-project folder trees or bulk-retag existing pages.

## Compile without loss

For a full build or content update (for partial work, the assigned slice), not for capture-only work:

1. Read the relevant sections, tables, images, languages and use cases before writing.
2. Assign each independently usable item, including edge cases, counterexamples, samples, workflows and data limits, to its owning page, or defer it with its reason and intended target. A detail may stay in the capture when the owning page points to it precisely; a bare source link does not carry an exception that changes what a reader does.
3. Keep this assignment as working material, never as a file in the bundle. Before finishing, compare open items with the pages you actually wrote, and check short texts too (index entries, overviews, playbook steps) for independent copies of complete mutable rules, values or limits: link to the owning reference instead, keeping enough to decide which variant or exception applies. A worked example may use a needed value with its own exact evidence; a copied lookup table is not an example.

## Rebuild in a new bundle

Rebuild only with the owner's approval and into a **new** bundle; never overwrite an old wiki or use it unchecked as a source. Compile from the originals first, then compare with the predecessors the owner admitted: for each core task they could answer, check that answer, exception and sound evidence are still reachable. The original decides any difference; do not keep earlier errors. Limit the comparison where sources are inaccessible or have changed. The handover names gains and losses separately; a critical false statement, a silently lost exception or an unwarranted `full` blocks acceptance even with a clean `lint`.

## Finish the topic block

Historical notes stay; only superseded claims become deprecated. In a new bundle, give the root `index.md` an entry by tasks and terms, including the terms of the search languages, pointing at current maintained pages, each with a one-line description of the questions it answers, not of volatile answers such as limits or values. In an existing bundle, keep owner-written index text unchanged unless the owner explicitly approves a change; otherwise report the navigation gap, any copied rule found there and the proposed link. Never edit the generated block by hand. A proposed link is not an existing reader path.

Legitimate deferrals: explicit capture-only scope, insufficient evidence, an unresolved contradiction. Simply not calling `page` is not integration.
