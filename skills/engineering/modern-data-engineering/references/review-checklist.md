# Review checklist for a data-pipeline diff (answer each; fix or justify)

`scripts/check_antipatterns.py <files>` flags the common forms of row loops/UDFs, list-of-dict building, tempfile, pandas,
broad `except` and f-string SQL (use parameters: `read_parquet(?)`). 0 findings is not a pass; ask yourself:

1. Any loop or comprehension over rows, messages or points left (whatever the variable is called)?
2. Whole history read? Where is the filter/partition pushdown?
3. `collect()`/`to_table()`/`fetchall()` on unbounded data? -> `sink_*`, `COPY`, batches.
4. Rerun without new data writes 0 rows? Dedup key defined (null keys?), cast lossless?
5. Offset/checkpoint/marker written only after the write succeeded?
6. Timestamps normalised once (UTC)?
7. Result depends on file/batch order? -> explicit sort + tie-breaker.
8. Tiny fixture test (nulls, duplicate keys, empty input) with a timeout?
9. Long steps log progress (table/partition/rows/seconds)?
10. After writing a partition layout: listed and checked?
