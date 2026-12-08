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
