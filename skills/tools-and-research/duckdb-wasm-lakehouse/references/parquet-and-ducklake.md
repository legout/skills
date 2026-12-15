# Hive-Partitioned S3 Parquet & DuckLake in DuckDB-WASM

## 1. S3 Parquet with Hive Partitioning & Time Buckets

Configure an S3 secret in DuckDB-WASM (`httpfs`) and bind a lazy view instead of downloading files in JS:

```sql
INSTALL httpfs;
LOAD httpfs;

CREATE OR REPLACE SECRET s3_parquet_secret (
  TYPE s3,
  KEY_ID '<access_key>',
  SECRET '<secret_key>',
  REGION 'eu-central-1'
  -- For MinIO / SeaweedFS add:
  -- ENDPOINT '<host:port>', URL_STYLE 'path', USE_SSL true
);

CREATE OR REPLACE VIEW "v_raw_telemetry" AS
SELECT * FROM read_parquet(
  's3://my-bucket/telemetry/**/*.parquet',
  hive_partitioning = true,
  union_by_name = true
);
```

### Pruning tips for time-bucketed Parquet datasets
- **Hive directories** (`year=2026/month=04/day=15/part-0.parquet`): Filtering `WHERE year = 2026 AND month = 4` skips all other folders before opening any Parquet footer.
- **Deterministic file names** (`2026-04-15.parquet`): When the UI knows the selected date range, generate the exact list of matching S3/HTTPS URLs and pass `read_parquet(['https://.../2026-04-14.parquet', 'https://.../2026-04-15.parquet'])` directly to avoid wildcard listing overhead.
- **Data layout guidance:** Partition or sort/cluster Parquet files by the primary filter column (usually timestamp). Avoid thousands of tiny (< 1 MB) files — browser latency is dominated by HTTP request count.

## 2. DuckLake in DuckDB-WASM

DuckLake separates the **metadata catalog** (a SQL database) from **Parquet data files** (on S3/HTTPS).

### Supported directly in the browser
When the DuckLake catalog is a **file-based DuckDB or SQLite database** reachable over HTTPS or S3 (read-only), DuckDB-WASM can attach it directly and perform catalog-level min/max and partition pruning before issuing HTTP Range Requests to Parquet files:

```sql
INSTALL httpfs;
LOAD httpfs;
INSTALL ducklake;
LOAD ducklake;

ATTACH 'ducklake:https://example.internal/lake/catalog.ducklake'
  AS "my_ducklake" (READ_ONLY);

SHOW ALL TABLES;
```

### Browser limitation: PostgreSQL / MySQL / SQL Server catalogs
- Browsers **cannot open raw TCP sockets**, so DuckDB-WASM **cannot** connect directly to a DuckLake catalog hosted in PostgreSQL, MySQL, or SQL Server.
- **Workaround:** Either publish a read-only DuckDB/SQLite catalog snapshot to S3/HTTPS for browser analytics, or place an HTTP query proxy / local native DuckDB sidecar in front of the relational catalog.
