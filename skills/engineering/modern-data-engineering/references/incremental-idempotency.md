# Incremental, idempotent, bounded

Decide before coding: **which column defines "new"**, where the max is read (the target, not a side file), overlap size, and the write contract.

| Contract | New rows | Rerun / replay | Needs |
|---|---|---|---|
| insert-only (default) | anti-join on keys against the target | writes 0 rows | stable business key; one winner per key in the batch first (sort + `unique`, explicit tie-break); null keys: `nulls_equal=True` or reject |
| partition-replace | rewrite the whole affected partition | same final state | partition fully derived from the input; write new files first, retire old ones after |
| upsert | merge changed rows by key (Delta MERGE, DuckDB) | same final state | key = identity; an anti-join would drop corrections |

Do not reuse checkpoints across contracts.

1. **Anti-join on keys** reads only key columns and only files/partitions overlapping the new range; cast keys to the finer dtype first. Lookback windows only together with this dedup.
2. **Checkpoint/offset/marker last.** Kafka: auto-commit off; after all sinks succeeded, commit explicit offsets (last processed + 1 per partition) and check the result; never commit a record that was not written. Filtered/partial runs never advance a global checkpoint. Corrupt state raises. Progress comes from the position of the processed input, not `max(target)`.
3. **No delete-then-append or overwrite as an "atomic" step on object storage.** Write new files first, verify them, retire old ones after. A footer row count says nothing about content.
4. **Compact** when a partition accumulates many small files; never rewrite the whole history to append.
5. **Memory:** never materialise a whole table; announce expensive runs and offer a one-partition probe.
6. **Ordering:** Polars streaming `join`, `group_by` and `unpivot` do not preserve row order; whatever depends on order needs an explicit sort and tie-breaker.
