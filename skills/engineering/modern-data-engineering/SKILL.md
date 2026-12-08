---
name: modern-data-engineering
description: Decide how to build data pipelines and transforms in Python with Polars, DuckDB, PyArrow and deltalake instead of loops, dicts, temp files or pandas. Use when writing, rewriting or reviewing code that reads/writes Parquet, CSV, Excel, JSON, Delta, S3 data lakes, Kafka/MQTT or Postgres; when code loops over rows or messages, builds lists/dicts, writes temp files, rereads a whole history, dedups with sets or hits OOM; or when asked to simplify or speed up a long data script. Not for API syntax (polars / duckdb skills) or orchestration (flowerpower, kestra).
---

# Modern data engineering

Every loop over records is an unwritten table operation. Describe the result (filter, join, anti-join,
group_by, explode, window), let the engine run it, stream what does not fit in RAM.

## Before you write code
1. **What is the table?** Rows, keys, types. A `list[dict]` means you skipped this step.
2. **Which operation?** filter / join / anti-join / group_by / explode+unnest / window / concat. Name it.
3. **How big?** Unknown: assume big.
4. **What is new?** Define key + watermark first. A rerun without new data writes 0 rows.

## Routing (layers, not a ranking)

| Layer | Use | Not |
|---|---|---|
| Transform in a script | **Polars lazy** (`scan_*` -> expressions -> one `collect`/`sink_*`) | `iter_rows`, `apply`, `map_elements` |
| SQL-shaped logic, joins/QUALIFY, > RAM, JSON flatten, Postgres/S3 scans | **DuckDB** (`read_parquet(..., union_by_name=true)`, `COPY ... TO`) | loading everything into Python |
| Partitioned dataset I/O, schema unify, batched reads, interchange | **PyArrow `dataset`** | hand-written file loops |
| Delta tables | **deltalake** owns every write; read via `DeltaTable` | writing Parquet into a Delta folder |
| pandas | only at an ecosystem boundary (sklearn, statsmodels), smallest frame | new pipeline code |

Engines switch cheaply via Arrow (`rel.pl()`, `duckdb.sql("FROM df")`); `.pl()` materialises, so stream big results to a sink.

## Never / instead

| Never | Instead |
|---|---|
| `for msg in messages: for x in msg[..]: rows.append({...})` | one table (`pl.DataFrame(msgs, infer_schema_length=None)` / `read_json(sample_size=-1)`: default inference rounds a later 1.5 to 1), then `explode`/`unnest`/`select`; dicts only at an API boundary |
| `seen = set()` / key tuples for dedup | `unique(subset, keep)` after a deterministic sort; incremental: anti-join on keys |
| read all files, `concat`, rewrite | `read_parquet([...], union_by_name=true)` + `COPY`, or Polars `scan_parquet([...])` (equal dtypes) + `sink_parquet`; append only new |
| hand-written schema promotion | `pl.concat(how="diagonal_relaxed")`, `union_by_name`, `pa.unify_schemas(promote_options="permissive")`; promotion can be lossy (`routing.md`) |
| temp file + hash + re-download to "verify" | write the new output to a fresh key, check footer row count (and the store's checksum if integrity matters), delete sources only after |
| one dict (or 30 columns) per curve point | one row per record with list columns; `explode` once; constants broadcast |
| hand-written algorithm (ISO parsing, retry, ...) | Polars/DuckDB/PyArrow built-in first, then a maintained library (`fromisoformat`, `tenacity`). Own code only if short (~15 lines), simple, efficient; a new dependency must replace real code |
| `except Exception:` around state/file reads | check existence, catch the one error type, fail loudly |
| `to_pandas()` "to be safe" (the costly hop) | stay in Polars/Arrow |
| commit offset/checkpoint before the write | write first, then commit what you wrote (explicit offsets) |

A `for` is fine over **bounded units** (files, partitions, batches, topics), not over rows or messages.
Do not over-correct: a clear 10-line loop over 3 files stays; add no abstractions or options nobody asked for.

## Incremental and idempotent
Pick the write contract first: insert-only (default), partition-replace, or upsert
(`references/incremental-idempotency.md`). Insert-only = anti-join on keys against the target. Writers differ in
append/replace behaviour: check `references/routing.md` before using `write_dataset` or `partition_by`.

## Before you finish
Run `uv run <skill-dir>/scripts/check_antipatterns.py <your files>` (exit 2 = nothing checked; 0 findings is not a pass)
and answer `references/review-checklist.md`. For a rewrite, run `uv run <skill-dir>/scripts/compare_outputs.py old new --keys ...`
on fixture-sized outputs with unique keys (values by key, not counts) and run the pipeline twice (the second run writes 0 rows).

## Where to look
- Engine choice, writer behaviour, Excel/CSV, time zones, as-of joins, interop traps -> `references/routing.md`
- Row UDFs, whole-history reads, sentinels, duplicated helpers -> `references/mindset-antipatterns.md`
- Contracts, checkpoint order, compaction, ordering -> `references/incremental-idempotency.md`
- Target format, object-store reader constraints -> `references/storage.md`
- Flatten nested JSON messages -> `templates/json_flatten.py`
- Related skills: `polars`, `duckdb`, `s3-datalake`, `modern-python`, `test-diet`
