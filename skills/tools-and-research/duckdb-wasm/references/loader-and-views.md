# DuckDB-WASM Loader, Views & Pushdown Building Blocks

Reusable vanilla-JS building blocks for single-file HTML apps without a build step.

## 1. Fetch-Blob Worker Loader with Automatic Fallback

```js
async function loadScript(src) {
  return new Promise((resolve, reject) => {
    if (document.querySelector(`script[src="${src}"]`)) { resolve(); return; }
    const s = document.createElement("script");
    s.src = src;
    s.async = true;
    s.onload = resolve;
    s.onerror = () => reject(new Error("Skript nicht ladbar: " + src));
    document.head.appendChild(s);
  });
}

async function initEngine(state, setEngineStatus) {
  setEngineStatus("DuckDB-WASM wird geladen...", "status-info");
  let duckReason = "";

  try {
    const initPromise = (async () => {
      const duckdb = await import("https://cdn.jsdelivr.net/npm/@duckdb/duckdb-wasm@1.29.0/+esm");
      const bundles = duckdb.getJsDelivrBundles();
      const bundle = await duckdb.selectBundle(bundles);

      // Fetch worker into a local Blob to avoid cross-origin importScripts blocks
      let workerCode = "";
      try {
        const wResp = await fetch(bundle.mainWorker);
        if (!wResp.ok) throw new Error(`HTTP ${wResp.status}`);
        workerCode = await wResp.text();
      } catch {
        workerCode = `importScripts("${bundle.mainWorker}");`;
      }

      const workerBlob = new Blob([workerCode], { type: "text/javascript" });
      const workerUrl = URL.createObjectURL(workerBlob);
      const worker = new Worker(workerUrl);
      const logger = new duckdb.ConsoleLogger(duckdb.LogLevel.WARNING);
      const db = new duckdb.AsyncDuckDB(logger, worker);
      await db.instantiate(bundle.mainModule, bundle.pthreadWorker);
      URL.revokeObjectURL(workerUrl);

      const conn = await db.connect();
      await conn.query("SELECT 1 AS ok");
      return { db, conn };
    })();

    const timeout = new Promise((_, reject) =>
      setTimeout(() => reject(new Error("Zeitüberschreitung (25 s)")), 25000)
    );
    const { db, conn } = await Promise.race([initPromise, timeout]);
    state.duckdb = db;
    state.conn = conn;
    state.engine = "duckdb";
    setEngineStatus("DuckDB-WASM", "status-ok");
    return;
  } catch (err) {
    const msg = String(err?.message || err || "Unbekannter Fehler");
    duckReason = msg.length > 90 ? msg.slice(0, 87) + "..." : msg;
    console.warn("DuckDB-WASM Fallback:", err);
  }

  try {
    await loadScript("https://cdn.jsdelivr.net/npm/alasql@4.6.4/dist/alasql.min.js");
    if (window.alasql) {
      state.engine = "alasql";
      setEngineStatus("AlaSQL (Fallback)", "status-warn", `DuckDB-WASM: ${duckReason}`);
      return;
    }
  } catch (err) {
    console.warn("AlaSQL nicht verfügbar:", err);
  }

  state.engine = "js";
  setEngineStatus("Basis-SQL (Offline-Fallback)", "status-warn", `DuckDB-WASM: ${duckReason}`);
}
```

## 2. Arrow-to-JS Cell Normalization

```js
function normalizeCell(v) {
  if (v === null || v === undefined) return null;
  if (typeof v === "bigint") return Number(v);
  if (v instanceof Date) {
    if (isNaN(v.getTime())) return null;
    const iso = v.toISOString();
    return iso.endsWith("T00:00:00.000Z") ? iso.slice(0, 10) : iso.slice(0, 19).replace("T", " ");
  }
  if (ArrayBuffer.isView(v)) {
    return v.length === 1 ? Number(v[0]) : Array.from(v).join(",");
  }
  if (typeof v === "object") {
    if (typeof v.valueOf === "function" && typeof v.valueOf() !== "object") return v.valueOf();
    try { return JSON.stringify(v); } catch { return String(v); }
  }
  return v;
}

function arrowToResult(arrowTable) {
  const fields = arrowTable.schema.fields;
  const columns = fields.map(f => {
    const t = String(f.type || "").toUpperCase();
    return {
      name: f.name,
      type: t,
      isNum: /INT|FLOAT|DOUBLE|DECIMAL|NUMERIC/.test(t),
      isTime: /DATE|TIMESTAMP/.test(t)
    };
  });
  const vecs = fields.map((_, i) => arrowTable.getChildAt(i));
  const rows = new Array(arrowTable.numRows);
  for (let r = 0; r < arrowTable.numRows; r++) {
    const obj = {};
    for (let c = 0; c < fields.length; c++) {
      let val = vecs[c] ? vecs[c].get(r) : null;
      const t = columns[c].type;
      if (val !== null && val !== undefined) {
        if (/DATE32|DATE64/.test(t) && typeof val === "number") {
          val = new Date(t.includes("DAY") ? val * 86400000 : val);
        } else if (/TIMESTAMP/.test(t) && (typeof val === "number" || typeof val === "bigint")) {
          const n = Number(val);
          val = new Date(Math.abs(n) > 1e14 ? n / 1000 : n);
        }
      }
      obj[fields[c].name] = normalizeCell(val);
    }
    rows[r] = obj;
  }
  return { columns, rows };
}
```

## 3. Two-Stage Lazy `VIEW` Pattern (`v_raw_*` → `v_active_*`)

```js
function sqlStr(v) {
  return `'${String(v ?? "").replace(/'/g, "''")}'`;
}

// Stage 1: Raw view (0 bytes of payload read on creation)
async function createRawView(conn, name, sourceExpr) {
  await conn.query(`CREATE OR REPLACE VIEW "v_raw_${name}" AS SELECT * FROM ${sourceExpr}`);
  await conn.query(`CREATE OR REPLACE VIEW "v_active_${name}" AS SELECT * FROM "v_raw_${name}"`);
  const desc = arrowToResult(await conn.query(`DESCRIBE "v_raw_${name}"`));
  return desc.rows.map(r => {
    const t = String(r.column_type || "").toUpperCase();
    return {
      name: r.column_name,
      type: t,
      isNum: /INT|FLOAT|DOUBLE|DECIMAL|NUMERIC|HUGEINT|BIGINT/.test(t),
      isTime: /DATE|TIMESTAMP/.test(t)
    };
  });
}

// Stage 2: Update active working view with UI time filter (preserves pushdown!)
async function updateActiveView(conn, name, { timeCol, fromIso, toIso } = {}) {
  const preds = [];
  if (timeCol && fromIso) preds.push(`"${timeCol}" >= CAST(${sqlStr(fromIso)} AS TIMESTAMP)`);
  if (timeCol && toIso) preds.push(`"${timeCol}" <= CAST(${sqlStr(toIso)} AS TIMESTAMP)`);
  const where = preds.length ? ` WHERE ${preds.join(" AND ")}` : "";
  await conn.query(`CREATE OR REPLACE VIEW "v_active_${name}" AS SELECT * FROM "v_raw_${name}"${where}`);
}
```

## 4. Default `LIMIT` Guardrail

```js
function applyDefaultLimit(sql, defaultLimit = 10000) {
  const trimmed = sql.trim().replace(/;+\s*$/, "");
  if (!defaultLimit || defaultLimit <= 0) return { sql: trimmed, limitApplied: false };
  // Only guard SELECT / WITH queries; skip DESCRIBE, SHOW, CREATE, ATTACH, SET, PRAGMA
  if (!/^(SELECT|WITH)\b/i.test(trimmed)) return { sql: trimmed, limitApplied: false };
  // Respect user-supplied LIMIT
  if (/\bLIMIT\s+(\d+|ALL)\b/i.test(trimmed)) return { sql: trimmed, limitApplied: false };
  return {
    sql: `SELECT * FROM (${trimmed}) AS _q LIMIT ${Number(defaultLimit)}`,
    limitApplied: true
  };
}
```

## 5. SQL-Side Chart Aggregation (Projection + Predicate Pushdown)

```js
function buildChartQuery(viewName, { xCol, yCol, agg = "SUM", groupCol = "", maxCategories = 30 }) {
  const allowedAgg = new Set(["SUM", "AVG", "COUNT", "MIN", "MAX"]);
  const fn = allowedAgg.has(agg) ? agg : "SUM";
  const yExpr = yCol === "__count__" ? "COUNT(*)" : `${fn}("${yCol}")`;
  if (groupCol) {
    return `
      SELECT "${xCol}" AS x, "${groupCol}" AS g, ${yExpr} AS y
      FROM "v_active_${viewName}"
      GROUP BY 1, 2
      ORDER BY 1
      LIMIT ${maxCategories * 8}
    `;
  }
  return `
    SELECT "${xCol}" AS x, ${yExpr} AS y
    FROM "v_active_${viewName}"
    GROUP BY 1
    ORDER BY y DESC
    LIMIT ${maxCategories}
  `;
}
```
