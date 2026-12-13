# Setup, maintenance and retrieval evaluation

## Initialize only the intended bundle

```bash
uv run <skill-dir>/scripts/sb.py --vault knowledge init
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

One private GitHub or GitLab repository per group with equal read rights; keep mixed permissions in separate bundles. Everything the repository holds, history included, counts as disclosed to every reader. Never push a personal clone as the starting point, and when release is unclear, capture nothing from that source, not even a title or snippet: narrow scope before reading, not in the answer.

```bash
git add <the files to share>          # stage deliberately
uv run <skill-dir>/scripts/sb.py --vault knowledge lint --share   # exits 1 on blockers
```

`lint --share` reads only the Git index (staged paths and contents, not the working copy) and needs no search index. It blocks tracked databases, locks and temporary index files, any tracked `personal/` file (names withheld), symlinks, `file://` or user-bound local paths, and links that leave the bundle or point at files missing from the candidate. The one link allowed out of the bundle is a portable capture's generated original link to its tracked `repo:` file (pass `--project-root` as at capture time for another layout). Tracked `_raw/`/`.history/` files and expired pages are hints for an explicit decision. It never prints the value it found. It does not check Git history, secrets in text or source rights: a clean result is not a release, and a human domain owner reviews the change before merge; an agent never records `verify --by human:`.

**Review recipe (GitHub/GitLab):** use only branches and runners admitted for the same readership. In a clean temporary checkout run `lint --share`, then `index`, check that `git status` shows no changed versioned file, then `lint`. The owner reads the diff, evidence anchors, open contradictions and expired pages; a merge is not a `human:` verification. Do not change the skill catalog's CI for a user repository.

**Revoked access:** when a reader loses rights or a source's release is withdrawn, stop further publication until the derived pages and copies that rest on it are found (`graph impact`) and reviewed. `retract` cleans the working tree only, never Git history or existing clones.

### Several bundles

To answer from several bundles, search each explicitly admitted bundle on its own (`--vault A`, then `--vault B`) and report results per bundle; FTS ranks are not comparable across bundles. A missing or outdated index there is a partial outage, never "no knowledge". Never scan neighbouring repositories on your own, and keep personal notes out of shared answers.

Git owns branches, review and merge. The lock protects one checkout, not separate clones. After a merge conflict, merge the domain content, the log entries and the human-written index text by hand, keeping both sides' changes and evidence; never take one side by timestamp. Then run `index`, which rewrites only the generated index blocks, and `lint`. An existing vault needs one authorized `index` run after a CLI upgrade that changes the index layout; `search` and `lint` say so.

## Structural checks are not compilation

```bash
uv run <skill-dir>/scripts/sb.py --vault knowledge lint      # exits 1 on structural defects
uv run <skill-dir>/scripts/sb.py --vault knowledge orphans   # missing inbound links, not a demand for new ones
uv run <skill-dir>/scripts/sb.py --vault knowledge dedup     # similarity candidates, not permission to delete
```

`orphans` and `lint` count captures that no note or page cites, and `capture` repeats that number: a capture is not integration, so compile what it supports or defer explicitly. `lint` also lists each page that cites a capture or note a newer snapshot or superseding note has replaced without citing the current one. Both are review states, not defects, and never edit links.

None of these judge readability, source support or integration. A read-only request does not authorize `index`, `lint --fix`, metadata repair or synthesis; `lint --fix` only rebuilds generated indexes and never touches links or claims.

Content maintenance: look for unsupported claims, unintegrated sources, disagreements and outdated syntheses; recheck `lint`'s expired paths and changeable facts against evidence, and check whether a decision's *Revisit when* condition has occurred. Missing evidence does not prove a claim false. Propose before writing when the exploration contract requires approval.

## Find the passage and trace a change

```bash
uv run <skill-dir>/scripts/sb.py --vault knowledge search "Haltemoment" --passages   # path#anchor of the section
uv run <skill-dir>/scripts/sb.py --vault knowledge graph impact sources/YYYY-MM-DD/rules-2.md
uv run <skill-dir>/scripts/sb.py --vault knowledge graph contradictions
```

Open the passage instead of the whole capture; quote it untranslated. A `partial word` hit is a lead, not a match: read it before citing. After a source changes, `graph impact` on the new capture lists the pages and playbooks resting on it or on an older version, each with its reason; recheck them against the new text, then revise or defer. It is not a SQL or foreign-key check, and navigation links are never impacts ([formats](formats.md#relations)).

## Evaluate real retrieval questions

Only with owner approval: keep JSONL cases outside the vault, one real question and at least one acceptable bundle-relative path per line, phrased as an agent would type it into `search`.

```jsonl
{"q":"how are research agents evaluated?","gold":["concepts/research-agents.md"]}
```

```bash
uv run <skill-dir>/scripts/sb.py --vault knowledge eval /path/to/cases.jsonl
```

`eval` is read-only and ranks pages like `search`; it does not score passages, so check passage and quotation with `search --passages`. A miss may lie in the query, gold choice, sources or index. Scores measure retrieval, not claim correctness. Never invent cases, reindex a real vault or claim improvement without approval and measurement.

## Retract a secret

The one command allowed to rewrite captures, `.history/`, `_raw/` text and `personal/`. It reads the value from standard input, or from a hidden prompt in a terminal — never from an argument — so it stays out of shell history and process lists:

```bash
uv run <skill-dir>/scripts/sb.py --vault knowledge retract < /path/to/value.txt   # dry run: report only
uv run <skill-dir>/scripts/sb.py --vault knowledge retract --apply < /path/to/value.txt
```

Without `--apply` it lists every text file with its occurrence count and changes nothing. With `--apply` it replaces the exact value, its JSON-escaped and its percent-encoded form in every text file under the bundle with `[RETRACTED]`, other bytes untouched, appends a log entry without the value, rebuilds the index and rechecks: exit 0 only when nothing remains. Binaries, path names containing the value and symlinks leaving the bundle are reported, never modified; rename such files by hand. Rewritten `.history/` archives keep the digest prefix of the unretracted original, and captures keep the `content_sha256` of the text originally captured. A run without findings changes nothing and logs nothing.
