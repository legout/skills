# Delta Lake on S3 — Browser Workaround (Web Crypto SigV4 + `_delta_log` Pruning)

DuckDB's native `delta` extension has **no WebAssembly build**. To query Delta Lake tables from a browser-only app, resolve `_delta_log/` client-side using the Web Crypto API (`crypto.subtle`), prune inactive and out-of-range Parquet files via `partitionValues` and `stats`, and pass only matching Parquet files to DuckDB-WASM.

## 1. AWS Signature Version 4 in Vanilla JS (`crypto.subtle`)

Requires HTTPS or `http://localhost` (secure context).

```js
const EMPTY_SHA256 = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855";

const rfc3986 = s =>
  encodeURIComponent(s).replace(/[!'()*]/g, c => "%" + c.charCodeAt(0).toString(16).toUpperCase());

const encodeS3Key = key => key.split("/").map(rfc3986).join("/");

const toHex = bytes => [...bytes].map(b => b.toString(16).padStart(2, "0")).join("");

async function sha256Hex(str) {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(str));
  return toHex(new Uint8Array(digest));
}

async function hmacSha256(keyBytes, msg) {
  const key = await crypto.subtle.importKey("raw", keyBytes, { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return new Uint8Array(await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(msg)));
}

async function s3Get(cfg, key = "", query = {}) {
  const { bucket, region, endpoint, accessKey, secretKey, sessionToken } = cfg;
  const now = new Date();
  const amzDate = now.toISOString().replace(/[:-]|\.\d{3}/g, "");
  const dateStamp = amzDate.slice(0, 8);
  const cleanKey = key.replace(/^\/+/, "");

  let urlObj;
  if (endpoint) {
    urlObj = new URL(`${endpoint.replace(/\/+$/, "")}/${rfc3986(bucket)}/${cleanKey ? encodeS3Key(cleanKey) : ""}`);
  } else if (bucket.includes(".")) {
    urlObj = new URL(`https://s3.${region}.amazonaws.com/${rfc3986(bucket)}/${cleanKey ? encodeS3Key(cleanKey) : ""}`);
  } else {
    urlObj = new URL(`https://${bucket}.s3.${region}.amazonaws.com/${cleanKey ? encodeS3Key(cleanKey) : ""}`);
  }

  const canonicalUri = urlObj.pathname;
  const canonicalQuery = Object.entries(query)
    .filter(([, v]) => v !== undefined && v !== null)
    .map(([k, v]) => [rfc3986(k), rfc3986(String(v))])
    .sort((a, b) => (a[0] === b[0] ? a[1].localeCompare(b[1]) : a[0].localeCompare(b[0])))
    .map(([k, v]) => `${k}=${v}`)
    .join("&");

  const fullUrl = canonicalQuery ? `${urlObj.origin}${canonicalUri}?${canonicalQuery}` : `${urlObj.origin}${canonicalUri}`;
  const headers = { "x-amz-content-sha256": EMPTY_SHA256, "x-amz-date": amzDate };
  if (sessionToken) headers["x-amz-security-token"] = sessionToken;

  const signMap = { host: urlObj.host, ...headers };
  const sorted = Object.keys(signMap).sort();
  const canonicalHeaders = sorted.map(k => `${k}:${signMap[k].trim()}\n`).join("");
  const signedHeaders = sorted.join(";");

  const canonicalRequest = ["GET", canonicalUri, canonicalQuery, canonicalHeaders, signedHeaders, EMPTY_SHA256].join("\n");
  const scope = `${dateStamp}/${region}/s3/aws4_request`;
  const stringToSign = ["AWS4-HMAC-SHA256", amzDate, scope, await sha256Hex(canonicalRequest)].join("\n");

  const kDate = await hmacSha256(new TextEncoder().encode("AWS4" + secretKey), dateStamp);
  const kRegion = await hmacSha256(kDate, region);
  const kService = await hmacSha256(kRegion, "s3");
  const kSigning = await hmacSha256(kService, "aws4_request");
  const signature = toHex(await hmacSha256(kSigning, stringToSign));

  headers["Authorization"] = `AWS4-HMAC-SHA256 Credential=${accessKey}/${scope}, SignedHeaders=${signedHeaders}, Signature=${signature}`;

  const resp = await fetch(fullUrl, { method: "GET", headers });
  if (!resp.ok) throw new Error(`S3 HTTP ${resp.status} für ${cleanKey || bucket}`);
  return resp;
}
```

## 2. `_delta_log` Resolution + Client-Side File Pruning

1. List `_delta_log/` via `ListObjectsV2` (``query = { "list-type": "2", prefix: `${tablePrefix}_delta_log/` }``).
2. If `_last_checkpoint` exists, read its JSON `version` and parse the corresponding `<20-digit-version>.checkpoint*.parquet` file(s) with `hyparquet`.
3. Replay all `<20-digit-version>.json` commit files newer than the checkpoint version (`add` inserts into `activeMap`, `remove` deletes from `activeMap`).
4. **Client-side file pruning (before downloading Parquet data):**
   Every `add` action carries `partitionValues` and usually a JSON string `stats` containing `minValues` and `maxValues`:

```js
function matchesDeltaRangeFilter(addAction, filter) {
  if (!filter || !filter.col) return true;
  const { col, from, to } = filter;

  // 1. Check partitionValues first (exact or ISO date prefix)
  const pv = addAction.partitionValues?.[col];
  if (pv !== undefined && pv !== null && pv !== "") {
    if (from && String(pv) < String(from).slice(0, String(pv).length)) return false;
    if (to && String(pv) > String(to).slice(0, String(pv).length)) return false;
    return true;
  }

  // 2. Check file-level minValues / maxValues from stats
  let stats = addAction.stats;
  if (typeof stats === "string") {
    try { stats = JSON.parse(stats); } catch { return true; }
  }
  const minV = stats?.minValues?.[col];
  const maxV = stats?.maxValues?.[col];
  if (from && maxV !== undefined && String(maxV) < String(from)) return false;
  if (to && minV !== undefined && String(minV) > String(to)) return false;
  return true;
}
```

5. **Prefer S3-URI Range Reads in DuckDB-WASM:** Once the pruned list of active S3 keys (`s3://bucket/prefix/part-*.parquet`) is known, configure a DuckDB `TYPE s3` secret and create a lazy view:

```sql
CREATE OR REPLACE VIEW "v_raw_delta_tbl" AS
SELECT * FROM read_parquet(
  ['s3://bucket/table/part-0001.parquet', 's3://bucket/table/part-0002.parquet'],
  hive_partitioning = true,
  union_by_name = true
);
```

## 3. Protocol Feature Warnings (Mandatory)

Always inspect `protocol`, `metaData`, and `add` entries in `_delta_log` and warn the user if either feature is active:
- **Deletion Vectors:** `act.protocol?.readerFeatures?.includes("deletionVectors")` or `Boolean(act.add?.deletionVector)` → deleted rows may still appear because deletion bitmaps are not applied by plain `read_parquet`.
- **Column Mapping:** `act.metaData?.configuration?.["delta.columnMapping.mode"]` is `"name"` or `"id"` → physical Parquet column names may differ from logical Delta column names.
