# Apache Iceberg in DuckDB-WASM (Amazon S3 Tables & SeaweedFS S3 Tables)

DuckDB-WASM supports Apache Iceberg natively via the `httpfs` and `iceberg` extensions using the browser HTTP stack.

## 1. Extension setup

```sql
INSTALL httpfs;
LOAD httpfs;
INSTALL iceberg;
LOAD iceberg;
```

## 2. Amazon S3 Tables (ARN + SigV4)

Inputs required from user (RAM-only):
- **S3 Table Bucket ARN:** e.g. `arn:aws:s3tables:eu-central-1:123456789012:bucket/my-bucket`
- **Region:** e.g. `eu-central-1` (can be inferred from ARN segment 4)
- **Access Key ID**, **Secret Access Key**, optional **Session Token** (STS)
- **Catalog Alias:** e.g. `iceberg_cat`

```sql
DETACH IF EXISTS "iceberg_cat";

CREATE OR REPLACE SECRET ice_s3_secret (
  TYPE s3,
  KEY_ID '<access_key>',
  SECRET '<secret_key>',
  SESSION_TOKEN '<optional_sts_token>', -- omit clause if empty
  REGION 'eu-central-1'
);

ATTACH 'arn:aws:s3tables:eu-central-1:123456789012:bucket/my-bucket'
  AS "iceberg_cat" (
    TYPE iceberg,
    ENDPOINT_TYPE s3_tables
  );
```

## 3. SeaweedFS S3 Tables (Iceberg REST Catalog + S3 Gateway)

Inputs required from user (RAM-only):
- **Table Bucket / Warehouse:** e.g. `warehouse`
- **Iceberg REST Catalog URI:** e.g. `https://iceberg.internal:8181`
- **SeaweedFS S3 Gateway:** host:port (strip `http://` / `https://` for `ENDPOINT`, derive `USE_SSL` from scheme)
- **Auth mode:** `oauth2` | `bearer` | `none`

### Variant A: OAuth2 (Access Key / Secret Key against `/v1/oauth/tokens`)

```sql
CREATE OR REPLACE SECRET ice_cat_secret (
  TYPE iceberg,
  CLIENT_ID '<access_key>',
  CLIENT_SECRET '<secret_key>',
  OAUTH2_SERVER_URI '<catalog_uri>/v1/oauth/tokens'
);

CREATE OR REPLACE SECRET ice_s3_secret (
  TYPE s3,
  KEY_ID '<access_key>',
  SECRET '<secret_key>',
  ENDPOINT '<s3_host_port>',
  URL_STYLE 'path',
  USE_SSL true
);

ATTACH '<warehouse>' AS "iceberg_cat" (
  TYPE iceberg,
  URI '<catalog_uri>',
  SECRET ice_cat_secret
);
```

### Variant B: Bearer Token

```sql
CREATE OR REPLACE SECRET ice_cat_secret (
  TYPE iceberg,
  TOKEN '<bearer_token>'
);

SET s3_endpoint = '<s3_host_port>';
SET s3_url_style = 'path';
SET s3_use_ssl = true;

ATTACH '<warehouse>' AS "iceberg_cat" (
  TYPE iceberg,
  URI '<catalog_uri>',
  SECRET ice_cat_secret
);
```

### Variant C: No Auth (`allow-all`, dev/internal)

```sql
SET s3_endpoint = '<s3_host_port>';
SET s3_url_style = 'path';
SET s3_use_ssl = false;
SET s3_region = 'us-east-1';

ATTACH '<warehouse>' AS "iceberg_cat" (
  TYPE iceberg,
  URI '<catalog_uri>',
  AUTHORIZATION_TYPE 'none'
);
```

## 4. Discovering Tables & Lazy View Registration

```sql
-- List all tables across attached catalogs
SHOW ALL TABLES;

-- Bind selected Iceberg table lazily (0 bytes of data read on creation)
CREATE OR REPLACE VIEW "v_raw_orders" AS
SELECT * FROM "iceberg_cat"."sales"."orders";

-- Working view with UI time filter (triggers 3-stage Iceberg pruning)
CREATE OR REPLACE VIEW "v_active_orders" AS
SELECT * FROM "v_raw_orders"
WHERE event_ts >= TIMESTAMP '2026-11-01 00:00:00';
```

## 5. How Pruning Works Automatically

When querying `v_active_*` with a `WHERE` filter on a timestamp or partition column, DuckDB's `iceberg` extension performs three-stage pruning:
1. **Manifest List pruning:** skips entire partition ranges.
2. **Manifest File pruning:** evaluates per-file min/max column bounds — including **Hidden Partitioning** (`day(ts)`, `month(ts)`) without requiring users to know partition column names.
3. **Parquet Row-Group pruning + Projection pushdown:** reads only required column byte ranges via HTTP `Range` requests.
