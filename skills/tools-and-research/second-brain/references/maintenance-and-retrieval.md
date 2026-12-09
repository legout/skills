# Setup, maintenance and retrieval evaluation

## Initialize only the intended bundle

```bash
uv run <skill-dir>/scripts/sb.py --vault knowledge init
```

`init` creates the bundle structure, a `schema.md` for the owner's rules and the indexes; for a bundle inside the current project it prints a short `AGENTS.md` hook to add by hand. It never rewrites an existing schema or migrates documents. An existing vault needs one authorized `index` run after a CLI upgrade that changes the index layout; `search` and `lint` say so.

## Structural checks are not compilation

```bash
uv run <skill-dir>/scripts/sb.py --vault knowledge lint      # exits 1 on structural defects
uv run <skill-dir>/scripts/sb.py --vault knowledge orphans   # missing inbound links, not a demand for new ones
uv run <skill-dir>/scripts/sb.py --vault knowledge dedup     # similarity candidates, not permission to delete
```

`orphans` and `lint` count captures that no note or page cites, and `capture` repeats that number: a capture is not integration, so compile what it supports or defer explicitly. `lint` also lists each page that cites a capture or note a newer snapshot or superseding note has replaced without citing the current one. Both are review states, not defects, and never edit links.

None of these judge readability, source support or integration. A read-only request does not authorize `index`, `lint --fix`, metadata repair or synthesis; `lint --fix` only rebuilds generated indexes and never touches links or claims.

Content maintenance: look for unsupported claims, unintegrated sources, disagreements and outdated syntheses; recheck `lint`'s expired paths and changeable facts against evidence, and check whether a decision's *Revisit when* condition has occurred. Missing evidence does not prove a claim false. Propose before writing when the exploration contract requires approval.

## Evaluate real retrieval questions

Only with owner approval: keep JSONL cases outside the vault, one real question and at least one acceptable bundle-relative path per line, phrased as an agent would type it into `search`.

```jsonl
{"q":"how are research agents evaluated?","gold":["concepts/research-agents.md"]}
```

```bash
uv run <skill-dir>/scripts/sb.py --vault knowledge eval /path/to/cases.jsonl
```

`eval` is read-only and ranks like `search`. A miss may lie in the query, gold choice, sources or index. Scores measure retrieval, not claim correctness. Never invent cases, reindex a real vault or claim improvement without approval and measurement.

## Retract a secret

The one command allowed to rewrite captures, `.history/`, `_raw/` text and `personal/`. It reads the value from standard input, or from a hidden prompt in a terminal — never from an argument — so it stays out of shell history and process lists:

```bash
uv run <skill-dir>/scripts/sb.py --vault knowledge retract < /path/to/value.txt   # dry run: report only
uv run <skill-dir>/scripts/sb.py --vault knowledge retract --apply < /path/to/value.txt
```

Without `--apply` it lists every text file with its occurrence count and changes nothing. With `--apply` it replaces the exact value, its JSON-escaped and its percent-encoded form in every text file under the bundle with `[RETRACTED]`, other bytes untouched, appends a log entry without the value, rebuilds the index and rechecks: exit 0 only when nothing remains. Binaries, path names containing the value and symlinks leaving the bundle are reported, never modified; rename such files by hand. Rewritten `.history/` archives keep the digest prefix of the unretracted original, and captures keep the `content_sha256` of the text originally captured. A run without findings changes nothing and logs nothing.
