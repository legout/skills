# Setup, maintenance and retrieval evaluation

## Initialize only the intended bundle

```bash
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge init
```

`init` creates the bundle structure, a `schema.md` for the owner's rules and the indexes; for a bundle inside the current project it prints a short `AGENTS.md` hook to add by hand. It never rewrites an existing schema or migrates documents. `--language de --search-languages de,en` writes the wiki language and the search languages into a new schema; for an existing bundle, state them under *Owner conventions* in `schema.md`.

## Share a bundle through Git

The team default is the bundle as its own folder in the project repository (`repo/knowledge/`), with portable captures ([capture](capture-and-revisions.md#portable-captures-for-shared-bundles)). Version the shared minimum: `schema.md`, `log.md`, the root and folder `index.md` files (curated and generated parts), the maintained pages and notes, and the captures approved for this readership. Add files deliberately instead of `git add .`, and ignore what stays local:

```gitignore
knowledge/index.db
knowledge/index.db-*
knowledge/.index.db.*.tmp
knowledge/.sb.lock
knowledge/personal/
knowledge/_raw/
knowledge/.history/
downloads/
.env
*.key
```

`_raw/` and `.history/` hold unreviewed archives and prior page bytes; version a file from them only after an explicit decision (`git add -f`), and keep every original a shared page relies on available to the team, for example as a `repo:` file. Adapt the download and secret patterns to the project. A fresh checkout needs one authorized `index` run; it rebuilds `index.db` and leaves the versioned files unchanged.

### Before the first push and before widening the readership

Before any handoff check both the author's local `doctor` and the staged candidate with `lint --share`. An unfinished page job blocks sharing even with a clean Git index; staged blockers still count after local completion. If Git or either check is unavailable, withhold sharing. Neither check grants permission.

One private GitHub or GitLab repository per group with equal read rights; keep mixed permissions in separate bundles. Everything the repository holds, history included, counts as disclosed to every reader. Never push a personal clone as the starting point, and when release is unclear, capture nothing from that source, not even a title or snippet: narrow scope before reading, not in the answer.

```bash
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge doctor
git add <the files to share>          # stage deliberately
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge lint --share   # exits 1 on blockers
```

`lint --share` reads only the Git index (staged paths and contents, not the working copy) and needs no search index. It blocks tracked databases, locks and temporary index files, any tracked `personal/` file (names withheld), symlinks, `file://` or user-bound local paths, and links that leave the bundle or point at files missing from the candidate. The one link allowed out of the bundle is a portable capture's generated original link to its tracked `repo:` file (pass `--project-root` as at capture time for another layout). Private `.history/sb-pages/` files always block. Other tracked `_raw/`/`.history/` files and expired pages are hints for an explicit decision. It never prints the value it found. It does not check Git history, secrets in text or source rights: a clean result is not a release, and a human domain owner reviews the change before merge; an agent never records `verify --by human:`.

**Review recipe (GitHub/GitLab):** use only branches and runners admitted for the same readership. In a clean temporary checkout run `lint --share`, then `index`, check that `git status` shows no changed versioned file, then `lint`. The owner reads the diff, evidence anchors, open contradictions and expired pages; a merge is not a `human:` verification. Do not change the skill catalog's CI for a user repository.

**Revoked access:** when a reader loses rights or a source's release is withdrawn, stop further publication until the derived pages and copies that rest on it are found (`graph impact`) and reviewed. `retract` cleans the working tree only, never Git history or existing clones.

### Several bundles

To answer from several bundles, search each explicitly admitted bundle on its own (`--vault A`, then `--vault B`) and report results per bundle; FTS ranks are not comparable across bundles. A missing or outdated index there is a partial outage, never "no knowledge". Never scan neighbouring repositories on your own, and keep personal notes out of shared answers.

Git owns branches, review and merge. The lock protects one checkout, not separate clones. After a merge conflict, merge the domain content, the log entries and the human-written index text by hand, keeping both sides' changes and evidence; never take one side by timestamp. Then run `index`, which rewrites only the generated index blocks, and `lint`. An existing vault needs one authorized `index` run after a CLI upgrade that changes the index layout; `search` and `lint` say so.

## Structural checks are not compilation

Start with `--vault knowledge doctor` to decide what an existing checkout needs. It reads Markdown and the local index without locking, writing or following original addresses. Exit 1 means technical work or owner clarification is needed; hints alone exit 0. For a page job use [linked draft recovery](workflows.md#linked-drafts), not repair or a separate rebuild. Request authorization for `index` on drift. A legacy chain or an interrupted repair calls for `repair` ([below](#migrate-legacy-chains-with-repair)). Matching hashes suggest candidates, not identity. Ask the owner about unmatched paths or ambiguous versions. Page-level evidence and missing integration need host review, not a mechanical migration. Propose a separate rebuild only for systematic gaps. This check excludes `personal/` and does not replace `lint --share`.

```bash
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge lint      # exits 1 on structural defects
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge orphans   # missing inbound links, not a demand for new ones
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge dedup     # similarity candidates, not permission to delete
```

`orphans` and `lint` count captures that no note or page cites, and `capture` repeats that number: a capture is not integration, so compile what it supports or defer explicitly. `lint` also lists each page that cites a capture or note a newer snapshot or superseding note has replaced without citing the current one. Both are review states, not defects, and never edit links.

None of these judge readability, source support or integration. A read-only request does not authorize `index`, `lint --fix`, metadata repair or synthesis; `lint --fix` only rebuilds generated indexes and never touches links or claims.

Content maintenance: look for unsupported claims, unintegrated sources, disagreements and outdated syntheses; recheck `lint`'s expired paths and changeable facts against evidence, and check whether a decision's *Revisit when* condition has occurred. Missing evidence does not prove a claim false. Propose before writing when the exploration contract requires approval.

## Migrate legacy chains with repair

Captures without a source ID that share a local address (a legacy chain) stay byte-identical; `repair` gives each version an identical portable twin and switches citations version by version. Only with the owner's authorization:

```bash
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge repair                                   # dry run per chain
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge repair --write-mapping ~/private/map.jsonl
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge repair --mapping ~/private/map.jsonl     # confirmed plan
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge repair --mapping ~/private/map.jsonl --apply
```

1. **Dry run.** Both preview forms change nothing. They list each chain's versions, new or reused twins, the files and log entries that would switch, open questions and blockers, without local paths.
2. **Mapping.** `--write-mapping` creates a new file outside the bundle (never over an existing file or symlink); it holds local addresses, so keep it out of Git. The owner fills `source_id`, checks the suggested `repo:` address and its evidence, assigns the version for every listed citation and sets `confirmed: true` ([format](formats.md#repair-mapping)). Never derive an ID from a name, path or hash. Unconfirmed chains stay open.
3. **Apply.** Under the bundle lock the whole plan is checked again. Any blocker — a one-byte text difference to an existing twin, a partial or reordered chain, a stale mapping, an invalid ID or address, an unassigned citation — stops before the first write without printing values. Otherwise it backs up the affected files and generated indexes under `.history/sb-repair/<job>/`, writes all twins, switches exactly the planned links, sources and log entries, adds one `Repair` log entry, rebuilds the index and checks the result. Switched pages lose their verification as with `page`. A second run with nothing pending writes nothing.
4. **Interruption.** `doctor` reports an interrupted job. Rerun the same command with the same mapping: finished steps are recognized from the backups and expected hashes, never duplicated. A file someone changed in between stops the job; resolve it with the owner.
5. **Keep and share.** `.history/sb-repair/` is the private record that hides replaced legacy captures from default search and navigation and lets `graph impact` walk from a twin to its legacy capture; keep it with the local history. Stage only team files: pages, notes, log, indexes, twins and their released originals — never legacy captures, purely private day folders, the mapping, `.history/`, `_raw/` or the database. Then `lint --share`; a clean second checkout needs only `index`. The CLI never stages, commits or repairs a share candidate for you.

## Find the passage and trace a change

```bash
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge search "Haltemoment" --passages   # path#anchor of the section
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge graph impact sources/YYYY-MM-DD/rules-2.md
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge graph contradictions
```

Open the passage instead of the whole capture; quote it untranslated. A `partial word` hit is a lead, not a match: read it before citing. After a source changes, `graph impact` on the new capture lists the pages and playbooks resting on it or on an older version, each with its reason; recheck them against the new text, then revise or defer. It is not a SQL or foreign-key check, and navigation links are never impacts ([formats](formats.md#relations)).

## Check reader paths

For a build or update, before drafting, fix the questions, expected answers, decisive restrictions and evidence in working memory. Ask as a reader who knows neither the filenames nor the field names: a natural task, its short keyword form, a symptom of doing it wrong, a term in another search language, an exception and an unknown. Test exact code lookup separately from how to preserve its formatting. Include a navigation-only term where applicable.

1. Run each question unchanged with `search --passages -n 3`. Open the matching sections, not just snippets. Count a direct answer only if one section contains the answer and its restriction, including any needed worked value or explanation. For an unknown, require an explicit limit. A link, a second click or a better result for a rephrased query does not count.
2. Distinguish missing content from a buried answer. Within scope, improve the owning passage or heading and retry the same question; never pad keywords. Separately follow the root index through at most one intermediate maintained page to the answer, then to the capture. A working route does not erase a search miss.
3. For a playbook resting on a reference, check both paths separately: `graph impact <capture>` must reach the reference and the playbook from the authoritative source, and `graph impact <reference>` the playbook. A direct evidence link in the playbook does not replace the second check. A page linked only for navigation must appear in neither result.
4. Compare the root route with `orphans` and search separately. A page may be reachable from the index but lack inbound page links, while search returns only a signpost. Report all three; never invent dependencies to clear an orphan.
5. Match declared conflicts with `graph contradictions`: each contradiction the text calls open needs a `contradicts` relation from its owning page to the opposing position; read both passages. An empty result despite declared conflicts fails the check; never fill a target count. `eval` below ranks pages; it does not replace this check.

## Evaluate real retrieval questions

Only with owner approval: keep JSONL cases outside the vault, one real question and at least one acceptable bundle-relative path per line, phrased as an agent would type it into `search`.

```jsonl
{"q":"how are research agents evaluated?","gold":["concepts/research-agents.md"]}
```

```bash
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge eval /path/to/cases.jsonl
```

`eval` is read-only and ranks pages like `search`; it does not score passages, so check passage and quotation with `search --passages`. A miss may lie in the query, gold choice, sources or index. Scores measure retrieval, not claim correctness. Never invent cases, reindex a real vault or claim improvement without approval and measurement.

## Retract a secret

The one command allowed to rewrite captures, `.history/`, `_raw/` text and `personal/`. It reads the value from standard input, or from a hidden prompt in a terminal — never from an argument — so it stays out of shell history and process lists:

```bash
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge retract < /path/to/value.txt   # dry run: report only
python3 -I "<skill-dir>/scripts/native.py" --vault knowledge retract --apply < /path/to/value.txt
```

Without `--apply` it lists every text file with its occurrence count and changes nothing. With `--apply` it replaces the exact value, its JSON-escaped and its percent-encoded form in every text file under the bundle with `[RETRACTED]`, other bytes untouched, appends a log entry without the value, rebuilds the index and rechecks: exit 0 only when nothing remains. Binaries, path names containing the value and symlinks leaving the bundle are reported, never modified; rename such files by hand. Rewritten `.history/` archives keep the digest prefix of the unretracted original, and captures keep the `content_sha256` of the text originally captured. A run without findings changes nothing and logs nothing.
