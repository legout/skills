# Storage: target format and reader constraints

Choose the target from the consumer, not from the writer.

| Situation | Target | Note |
|---|---|---|
| Consumer is a BI tool or platform that reads only files | plain Parquet, Hive-partitioned; `latest` = one overwritten `data.parquet` | such consumers often read no Delta/Iceberg; folder names are the consumer's API |
| One writer, append-only, no updates | plain Parquet + anti-join append | compact only when a partition holds more than one file (target ~64 MB) |
| Python-only, history/updates/time travel needed | Delta via delta-rs (`deltalake` owns every write) | give file-only consumers a Parquet mirror of the active snapshot |
| Several engines or vendors write | Iceberg + REST catalog | web evidence only, untested here; plan compaction first |
| DuckDB-centred, Postgres available, many small commits | DuckLake (Postgres catalog) | pilot with a pinned version only; the catalog is a production DB |

Layout and maintenance:
- Partition by date plus at most one low-cardinality key; list the layout after writing.
- No file per message. Delta maintenance order: compact -> vacuum -> checkpoint -> `cleanup_metadata`; never edit `_delta_log`, never copy a table without it.
- Parquet compression: zstd (Polars default).

Object stores: use one configured fsspec/s3fs filesystem for all engines instead of each engine's own credential path. Some gateways reject `=` in Hive paths for delta-rs readers: read via `DeltaTable(...).to_pyarrow_dataset()` -> `pl.scan_pyarrow_dataset`. When a result is suspiciously empty, compare with a second engine.
