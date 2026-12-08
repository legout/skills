# Routing: which engine for which layer

| Task | Default | When to deviate |
|---|---|---|
| Script transform, data fits in RAM | Polars lazy | SQL-shaped (QUALIFY, window-heavy, many joins) -> DuckDB |
| Join/aggregate > RAM or size unknown | DuckDB (spills; set `memory_limit`, `temp_directory`, `max_temp_directory_size` once per database instance: cursors share them, a new `connect()` does not) | Polars 2.x streaming also handles many large joins/aggregations: probe one partition before switching engine. Streaming `join`/`group_by` do not preserve row order |
| Read a partitioned Parquet dataset with pruning | PyArrow `dataset` (`filter=`, `to_batches`) or Polars `scan_parquet` with hive partitions | S3 gateway problems: `storage.md` |
| Write Parquet dataset (append) | `ds.write_dataset(..., existing_data_behavior="overwrite_or_ignore")` with a unique `basename_template` per run (the default raises `ArrowInvalid` when files exist) | Polars `write_parquet(partition_by=)` neither appends nor replaces the folder: same-named files are overwritten, other files stay. Replace a partition explicitly and as a whole |
| Delta | `deltalake` only (SKILL.md) | do not set retention properties from scripts |
| JSON/NDJSON -> table | DuckDB `read_json(..., sample_size=-1)` + `unnest`, or Polars `pl.DataFrame(msgs, infer_schema_length=None)` + `unnest`/`explode` | Inference samples only part of the rows and rounds a later 1.5 to 1; a hand-declared Int64 does too (declare measurements Float64, `strict=False`). `unnest(recursive:=true)` leaves lists as one cell; exploding two parallel lists one after the other gives their cross product, `explode` both in one call. Template: `templates/json_flatten.py` |
| Postgres bulk read | DuckDB `ATTACH ... (TYPE postgres)` or Polars `read_database_uri` (needs connectorx or ADBC) | large tables: chunk by indexed cursor/watermark |
| Excel / CSV from departments | Excel: DuckDB `excel` extension or Polars `read_excel` (needs fastexcel). CSV: set `separator`, decimal comma (`decimal_comma` / DuckDB `decimal_separator`) and `encoding`; read all columns as String (`infer_schema=False` / `all_varchar=true`), then cast strictly | - |
| Local timestamps | convert once to UTC: `dt.replace_time_zone(tz, ambiguous=..., non_existent=...)` (the default raises on a non-existent DST hour); ISO strings: `str.to_datetime(time_zone="UTC")` | - |
| Align series with different timestamps | Polars `join_asof` / DuckDB `ASOF JOIN` | - |
| Library code with minimal deps (fsspeckit, pydala2) | PyArrow | - |

## Interop (verified with polars 2.2.0, duckdb 2.0.1, pyarrow 26.0.1)
- `rel.pl()` and `pl.DataFrame(rel)` return a materialised DataFrame; **`pl.from_arrow(rel)` returns a Series**.
- DuckDB 2: `con.execute(..).arrow` does not exist; use `rel.to_arrow_table()` / `.pl()`. After an unfinished `execute()`, a `con.sql()` can raise `ResourceInUseException` and a second `execute()` silently replaces the first result: consume it first or use `con.cursor()`.
- `COPY ... (partition_by (col))` does **not** write the partition column into the files (only into the path).
- Mixed dtypes: Polars `diagonal_relaxed` widens (Int64 + Float32 -> Float64); DuckDB `union_by_name` may pick the narrower type (Int64 + Float32 -> FLOAT, `16777217` becomes `16777216.0`). Normalise ids and measurements to an agreed schema before unioning. `pl.scan_parquet([...])` needs equal dtypes.
- Arrow batches cross engines without Python objects; the expensive hop is `to_pandas()`.
