---
name: duckdb-wasm
description: Build serverless single-file HTML data apps with DuckDB-WASM in the browser (CSV, Excel, Parquet, CORS HTTPS URLs, SQL editor, chart aggregations). Uses Fetch-Blob workers with automatic AlaSQL/hyparquet/SheetJS fallback, lazy two-stage SQL views, predicate/projection pushdown, automatic timestamp filters, and a default LIMIT guardrail. Design-agnostic; combine with siemens-element-canvas for Siemens branding.
license: Proprietary
---

Version 0.1.0 · Owner: featherbi-siemens

# DuckDB-WASM browser data apps

Build single-file HTML data applications (no build step, no backend) that query local files (CSV, Excel, Parquet) and public CORS-enabled HTTPS datasets via SQL directly in the browser.

## Core architecture rules

1. **DuckDB-WASM first, automatic fallback always.**
   - Load `@duckdb/duckdb-wasm` via jsDelivr ESM and instantiate the Web Worker from a **fetched `Blob`** (avoid external `importScripts(...)` inside sandboxed iframes). Use a 25-second timeout.
   - If DuckDB-WASM fails (sandbox CSP, offline, timeout), fall back automatically to **AlaSQL** (`alasql@4.6.4`) + **`hyparquet`** (Parquet) + **SheetJS** (`.xlsx`/`.xls`), and finally to a minimal JS preview fallback.
   - Display the active SQL engine and, on fallback, the **concrete technical error reason** in the app's status bar.
   - Await an `engineReady` promise before any table registration or SQL query so early clicks never race initialization.

2. **Lazy two-stage `VIEW` pattern (never pre-load full datasets into JS RAM).**
   - Register every data source as a raw view (`v_raw_<name>`) or table without pulling all rows into JavaScript arrays.
   - Maintain a filtered working view (`v_active_<name>`) that applies active UI filters (especially time windows). All charts and default queries target `v_active_<name>`.
   - DuckDB pushes outer `SELECT` columns (projection pushdown) and `WHERE` predicates (predicate pushdown) through views down to Parquet row groups.

3. **Default `LIMIT` guardrail (`10000` rows).**
   - For table previews and user queries without an explicit `LIMIT` clause, automatically apply a configurable default limit (default: `10000`, selectable e.g. `1000` / `10000` / `Kein Limit`).
   - Do **not** wrap non-`SELECT` statements (`DESCRIBE`, `SHOW`, `PRAGMA`, `ATTACH`, `CREATE`, `SET`).
   - **Important pitfall:** `SELECT * FROM v_active LIMIT 10000` without `ORDER BY` stops scanning as soon as 10,000 rows are read. By contrast, `ORDER BY ts DESC LIMIT 10000` without a `WHERE` filter may scan many row groups/files. Always encourage or apply a time filter before global sorting.

4. **Aggregate charts in SQL, not in JS arrays.**
   - Execute chart queries directly in DuckDB (`SELECT x, SUM(y) AS val FROM v_active_<name> GROUP BY x ORDER BY val DESC LIMIT 30`) so only the aggregated result crosses the Arrow-to-JS boundary.
   - Keep a JS aggregation fallback only when running on the minimal offline engine.

5. **Automatic timestamp filter detection.**
   - Inspect newly registered tables/views with `DESCRIBE`.
   - If a `DATE` or `TIMESTAMP` column exists, automatically enable a UI time-filter bar with presets (*Letzte 7 Tage*, *Letzte 30 Tage*, *Benutzerdefiniert*, *Alle*) that updates `v_active_<name>`.

## File & URL ingestion

- **Multi-file upload:** Accept multiple `.csv`, `.tsv`, `.xlsx`, `.xls`, and `.parquet` files simultaneously so users can run SQL `JOIN`s across tables. Sanitize filenames into valid SQL identifiers (`[a-z_][a-z0-9_]*`).
- **Excel multi-sheet handling:** Load SheetJS (`xlsx@0.18.5`) lazily on first Excel upload. If a workbook has multiple sheets, show a sheet picker (*Blatt importieren* / *Alle Blätter importieren*).
- **Public HTTPS URLs:** Support direct CORS-enabled CSV/Parquet/Excel URLs with clear CORS error hints.
- **Schema & column statistics:** Show column names/types (`DESCRIBE`) plus a collapsible column-statistics table (null count & %, distinct count, min, max, mean) computed via SQL (`COUNT(*)`, `COUNT(col)`, `COUNT(DISTINCT col)`, `MIN`, `MAX`, `AVG`).
- **SQL UX:** Provide `Ctrl+Enter` execution, contextual SQL templates (preview, grouped aggregation, multi-table join), a query history dropdown (last 20 queries), and a searchable, sortable, paginated result table.

## Reference implementation

Load `references/loader-and-views.md` when authoring the JavaScript engine layer. It contains tested building blocks for:
- Fetch-Blob DuckDB-WASM initialization + AlaSQL fallback
- Arrow-to-JS normalization (`BigInt`, `DATE32/64`, `TIMESTAMP`)
- Two-stage view creation (`v_raw_*` → `v_active_*`)
- `applyDefaultLimit()` guardrail
- SQL-side chart aggregation query builder

## Check before delivery

- Engine status bar shows `DuckDB-WASM` or fallback with concrete reason.
- Early user actions await `engineReady`.
- Default `LIMIT` is active on unbounded `SELECT` queries and visible in the UI.
- Charts aggregate in SQL against `v_active_*` when DuckDB-WASM is active.
- Multi-sheet Excel, multi-file joins, and empty-result states work without uncaught errors.
