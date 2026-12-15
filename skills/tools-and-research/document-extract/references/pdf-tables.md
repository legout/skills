# PDF tables: one record per intersection

## Before parsing

For an existing Docling result, confirm permission for this original, audience,
workspace and reuse **before access**. Follow `references/local-handoff.md` in
the discovered `document-to-markdown` skill. Check the receipt with the separately
trusted digest, original pages, mapping and settings. If it matches, use the
unchanged `document.json` and `run.json` directly. No new parse or Markdown needed.
If it fails, report the gap; reprocess only with permission. The receipt does
not certify the table's meaning.

## Example: badge codes by bench and shift

The request is for one record per (bench, shift), including empty cells.
The code is a required string. Under the **Badge codes** heading the PDF shows:

| Page | Bench | First value column | Second value column |
| --- | --- | --- | --- |
| 8 | West | Day: `014` | Night: `028` |
| 9 | East | Night: visibly empty | Day: `014` |

Establish the expected keys from the request and original headers before
mapping. Here each bench needs both shifts. Check the title, units and full
header path on each continuation. A new unit can mean a different table.
Ask if two header paths could satisfy the request.

Use a local loop over the selected tables to populate fields and evidence
together. Resolve table IDs from the checked handoff or the current run's
`prov`, not page arithmetic. For each data row, pair its label with the header
at each column on **that page**. Use offsets and spans: a shared heading gives
context, not extra values. Skip repeated headers. Copy unambiguous readings
directly rather than retyping each cell or locator.

For East/Day, cite the East row header for `bench`, the Day header for `shift`
and their intersection on page 9, second value column, for `code`. Keep
`raw` and `value` as `"014"`. The identical code on page 8 is not its evidence.
If a header carries over, cite the page where it actually appears.

An empty slot in `data.grid` without a `data.table_cells` entry might be a
recognition gap. Check the original region. Only a visibly empty East/Night
cell supports `blank` with `raw: ""`, `value: null` and that cell's location.
If a header or page is missing and the mapping remains unclear, report the
scope in `coverage` and the affected keys in `unresolved`. Do not manufacture
records from the expected keys.

## Before export

Count each expected key exactly once and flag extras **before** indexing rows
by key. Compare each reading, status and locator with the original. Swapping
the East cells preserves the count and the set of values but assigns the code
to the wrong shift. Keeping the required blank yields `partial`; omitting its
record can yield `complete` despite the missing combination.
