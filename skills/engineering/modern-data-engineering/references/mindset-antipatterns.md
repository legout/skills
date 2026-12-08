# More anti-patterns (the ten most common are in SKILL.md)

| Anti-pattern | Instead |
|---|---|
| Read whole history to find "what is new" | push filters into the read (`scan_*`, `dataset.to_table(filter=...)`); read only key columns and only partitions/files overlapping the new range |
| `df.apply(axis=1)`, `map_elements`, `iter_rows`, `.row()` in a loop | `pl.when/then/otherwise`, join against a lookup table, `list.eval`, `struct.field` |
| `except Exception as e: raise RuntimeError("Fehler beim X") from e` | let the original exception propagate; log once at the entry point |
| Sentinel strings for nulls (`fillna("#####")`) | null-aware ops (`eq_missing`, `ne_missing`, `shift`) |
| Same helper (env, timestamps, commit offsets, consumer) in several scripts | one shared module |
| Two passes over the same input for two outputs (dashboard + trace) | build the detailed table once; derive the reduced one from it |

Loop test: does the iteration count grow with data volume inside one batch? Then it is a table operation.
