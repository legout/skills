# CORS Templates & Browser Security Checklist

## 1. AWS S3 Bucket CORS Configuration (JSON)

Apply this CORS policy to the S3 bucket (and S3 Table Bucket where supported) so browser `fetch()` and DuckDB-WASM `httpfs` Range Requests succeed. Restrict `AllowedOrigins` in production to your actual app origin.

```json
[
  {
    "AllowedOrigins": [
      "https://your-app-origin.example.com",
      "http://localhost:8000"
    ],
    "AllowedMethods": ["GET", "HEAD"],
    "AllowedHeaders": [
      "Authorization",
      "Range",
      "x-amz-date",
      "x-amz-content-sha256",
      "x-amz-security-token",
      "Content-Type"
    ],
    "ExposeHeaders": [
      "ETag",
      "Content-Length",
      "Content-Range",
      "Accept-Ranges"
    ],
    "MaxAgeSeconds": 3600
  }
]
```

> **Why `ExposeHeaders` matters:** DuckDB-WASM's `httpfs` needs `Content-Length`, `Content-Range`, and `Accept-Ranges` to read Parquet footers via HTTP Range Requests.

## 2. SeaweedFS S3 Gateway & Iceberg REST Catalog CORS

For SeaweedFS S3 Tables, **both** endpoints must return CORS headers:
1. **SeaweedFS S3 Gateway** (e.g. `:8333`): allow `GET`, `HEAD`, `OPTIONS`, headers `Authorization`, `Range`, `x-amz-*`, expose `ETag`, `Content-Length`, `Content-Range`, `Accept-Ranges`.
2. **SeaweedFS Iceberg REST Catalog** (e.g. `:8181`): allow `GET`, `POST`, `HEAD`, `OPTIONS` (OAuth2 `/v1/oauth/tokens` uses `POST`), headers `Authorization`, `Content-Type`, `X-Iceberg-Access-Delegation`.
3. If SeaweedFS runs behind a reverse proxy (Nginx / Traefik / Envoy), configure CORS centrally on the proxy and ensure `OPTIONS` preflight requests return `204 No Content` without requiring authentication.

## 3. Credential Security Rules for Browser Apps

- **RAM-only storage:** Keep `Access Key`, `Secret Key`, `Session Token`, and `Bearer Token` strictly in JS variables or DOM inputs with `autocomplete="off"` and `type="password"`. Never write to `localStorage`, `sessionStorage`, IndexedDB, or URL query strings.
- **Explicit cleanup:** Provide a **"Credentials leeren"** button that clears all input fields and drops/overwrites DuckDB secrets (`DROP SECRET IF EXISTS ...`).
- **Least privilege:** Use dedicated **read-only** IAM policies (`s3:GetObject`, `s3:ListBucket` scoped to the specific prefix; for AWS S3 Tables read-only table permissions).
- **Short-lived STS tokens:** Prefer temporary AWS STS credentials (`ASIA...` + `Session Token`) over static long-lived IAM keys (`AKIA...`).
- **Hosting note:** Inside restricted chat/Canvas iframes, DuckDB-WASM or external S3 requests may be blocked by sandbox CSP. Users should download the single-file `.html` and serve it via HTTPS or `python -m http.server` (`http://localhost:8000`) so `crypto.subtle` and Web Workers work reliably.
