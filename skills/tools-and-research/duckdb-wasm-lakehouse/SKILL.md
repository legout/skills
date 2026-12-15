---
name: duckdb-wasm-lakehouse
description: Connect serverless browser DuckDB-WASM apps to S3 Lakehouse tables (Apache Iceberg on Amazon S3 Tables and SeaweedFS S3 Tables, Hive-partitioned S3 Parquet, Delta Lake via browser _delta_log workaround, and DuckLake). Enforces HTTP Range Requests, partition/metadata pruning, RAM-only credentials, and S3/REST-Catalog CORS rules. Builds on the duckdb-wasm skill.
license: Proprietary
---

Version 0.1.0 · Owner: featherbi-siemens

# DuckDB-WASM Lakehouse connectors

Extension skill on top of **`duckdb-wasm`** for querying remote S3 and Lakehouse tables directly from single-file HTML apps in the browser — without a backend server.

## Format decision tree

Choose the connector and load **only** the matching reference file below:

| Format | Native in DuckDB-WASM? | Pruning stages | Load reference |
|---|---|---|---|
| **Apache Iceberg** (Amazon S3 Tables, SeaweedFS S3 Tables, REST Catalogs) | **Yes** (`httpfs` + `iceberg`) | Manifest List → Manifest File (incl. Hidden Partitioning) → Parquet Row Groups | `references/iceberg-s3-tables.md` |
| **Delta Lake on S3** | **No** (no WASM build of `delta` extension) | Client-side `_delta_log` pruning (`partitionValues` + `stats.minValues`/`maxValues`) → Parquet Row Groups | `references/delta-s3-workaround.md` |
| **S3 Parquet** (Hive partitions / time buckets) | **Yes** (`httpfs` + `read_parquet`) | Hive path pruning (`year=.../month=...`) / URL list filtering → Parquet Row Groups | `references/parquet-and-ducklake.md` |
| **DuckLake** | **Yes** (with HTTP/S3 catalog file; **no** direct Postgres/MySQL TCP from browser) | Catalog file-level min/max & partition pruning → Parquet Row Groups | `references/parquet-and-ducklake.md` |
| **CORS & Security** (all S3 / Catalog setups) | Mandatory prerequisite | — | `references/cors-and-security.md` |

## Non-negotiable Lakehouse principles

1. **Never full-download remote datasets via JS `fetch()`.**
   - Let DuckDB-WASM (`httpfs` + S3 Secrets) read remote Parquet files via **HTTP Range Requests** (`Range: bytes=...`). DuckDB fetches only Parquet footers first, then downloads only required columns (projection pushdown) and matching row groups (predicate pushdown).
   - Exception: In the Delta Lake browser workaround, only small metadata files (`_last_checkpoint`, `*.json` commits) are fetched via JS to prune the file list before handing matched files to DuckDB.

2. **Lazy `VIEW`s + UI time filter + Default `LIMIT 10000`.**
   - Always bind connected Lakehouse tables through the two-stage view pattern (`v_raw_<name>` → `v_active_<name>`) from `duckdb-wasm`.
   - Never run `SELECT *` without a `LIMIT` or `WHERE` filter on connection. Show row counts only via metadata or on explicit user action for large tables.
   - Surface a UI time-range filter as soon as a `DATE`/`TIMESTAMP` column is detected so pruning engages automatically.

3. **RAM-only credentials.**
   - Users enter credentials directly in the app form (`autocomplete="off"`, `type="password"` for secrets/tokens).
   - **Never** persist credentials to `localStorage`, `sessionStorage`, cookies, or URL parameters.
   - Always provide a **"Credentials leeren"** button that clears inputs and drops/replaces DuckDB secrets.
   - Recommend **read-only, short-lived STS credentials** (with `Session Token`) in the UI helper text.

4. **CORS & Sandbox transparency.**
   - Browser access requires CORS on both the S3 endpoint and (for Iceberg) the REST Catalog.
   - Native extensions (`iceberg`, `httpfs`) require real DuckDB-WASM (not the AlaSQL fallback). If running inside a restricted Canvas preview iframe, instruct the user to download the HTML file and serve it locally (e.g. `python -m http.server`).

## Progressive disclosure — reference files

- **Amazon S3 Tables & SeaweedFS S3 Tables (Iceberg):** read `references/iceberg-s3-tables.md`
- **Delta Lake browser workaround (SigV4 + `_delta_log` pruning):** read `references/delta-s3-workaround.md`
- **Hive-partitioned S3 Parquet & DuckLake:** read `references/parquet-and-ducklake.md`
- **CORS templates (AWS S3 / SeaweedFS) & security checklist:** read `references/cors-and-security.md`

## Check before delivery

- Credentials are never persisted and can be cleared with one click.
- Connected Lakehouse tables use lazy `VIEW`s (`v_raw_*` → `v_active_*`) with no full-table download on connect.
- Error messages explicitly distinguish HTTP 403 (credentials/IAM), HTTP 404 (path/ARN), and CORS/network blocks.
- Delta Lake warns visibly if **Deletion Vectors** or **Column Mapping** are detected in `_delta_log`.
