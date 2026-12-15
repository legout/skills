# Semantic fidelity, not merely attractive Markdown

A faithful transcription preserves source content and its relationships. It is
not a summary, a corrected invoice, or a normalized dataset. Added navigation or
explanations belong in clearly marked editorial notes, separate from source text.

## PDF preflight and targeted inspection

Run from the skill directory, with a fresh output directory per call:

```sh
uv run --script scripts/render_pdf.py input.pdf --output-dir native --inspect
uv run --script scripts/render_pdf.py input.pdf --output-dir overview
uv run --script scripts/render_pdf.py input.pdf --output-dir detail --pages 7 --dpi 300
```

Read `native/source.json` first. It names the source hash, physical page count,
selection, native character counts, image and vector objects, interactive widgets,
rotation in degrees and page size. Counts describe detectable objects only;
`null` means unknown. A printed form may have no widgets. Review the marks
separately, even when the only native text is a label. No text is not proof of
a blank page. `reading_order` flags separated text runs or a jump up the page:
check the columns against the layout before joining sentences. Hints do not
certify any page.

Reuse `text` from the relevant `page-NNN.json` files. Their `text_rects` are PDF
canvas rectangles, not line indices or crop pixels. For a small detail use
`crop_image.py` on the selected PNG. Measure the box in that image after
rotation, from its top left, excluding right and bottom edges. A rendered page
has not necessarily been read.

`--pages 7,2-3,3` selects physical originals 2, 3 and 7 once, not printed labels.
Prefer the original. For a known excerpt, pass e.g. `--subset-of input.pdf 7,8`
with the excerpt as the positional PDF. Supply one distinct original number per
excerpt page in file order. The helper records both hashes and checks the map's
shape, **not** correspondence. Verify the map against the original. Without it
the numbers refer only to the supplied file: never cite an unmapped excerpt as
original evidence. If interrupted, retry in a fresh directory.

## Assemble and correct a working draft

Keep raw candidates intact. For a useful `document-paged.md`, copy it into a
working directory with its assets. Otherwise, join selected pages in original
order. Use inspected JSON only where the native text reads correctly. For
anything else supply a checked UTF-8 Markdown page starting with its own
`<!-- source page N -->` line. Use original numbers, including for excerpts.
Do not infer a blank page from missing text.

```sh
uv run --script scripts/assemble_markdown.py draft.md native/page-001.json work/page-002.md work/page-003.md
uv run --script scripts/check_markdown.py draft.md --expected-pages 3 --native native --rendered overview --viewed 1 3
```

This example assumes a three-page PDF. The draft must be new. Markdown parts
are copied byte for byte; keep their relative assets reachable from the draft.
Review literal Markdown characters in native text before publishing. Retain
both languages in reading order. Edit just the affected passage and dependent
references, not a second model transcription. After a table heading changes,
check continuations, empty cells, units and footnotes against the original.
Reassemble into a new file if working from parts. Compare untouched pages
byte for byte and check the whole result again.

`--native` compares each inspected page to its marked section, reporting
differences with native and draft line numbers. Check omissions, extras and
changed values in context. Reflow and Markdown can cause noise. A scan without
native text remains uncompared; even a matching label leaves any visual mark
to check. Resolve gaps against the original, never by automatic replacement.

`--rendered` lists generated pages from a render directory. Pass `--viewed`
**only** for pages actually checked visually (1 and 3 here). Page 2 had only
a text check. Report partial region checks and uncertainty separately; a crop
is not a whole-page review. Neither the file count nor the self-report proves
that all content was read.

## Inspect before and after conversion

Determine page identities and materially different layouts before choosing tools.
For each page, account for meaningful text, tables, selections and image regions.
Blank form entries and static placeholders must not become invented user answers.
If a crop cuts off a character, widen it on the original first. Check at
readable resolution and against the full page before claiming an omission.
If still unreadable, mark uncertainty beside the value and retain the page
and region. Never extrapolate from a neighboring value.

Check table *associations*, not just presence. Verify headers, row counts, empty
cells, multiline cells and totals. An organization printed under Department stays
under Department, even if Company seems more plausible. Preserve source wording
and original numbering; Markdown can introduce clearly editorial region headings.

Checked, unchecked and unreadable selections are different states. A label without
a mark provides no selection evidence. If the source has two empty expense boxes
and a filled amount, reproduce that arrangement; do not tick a box to explain it.

## Escalation examples

- High-confidence OCR interleaves two receipts: named ordering failure; use a
  structural parser or independent-region crops, not another whole-page text dump.
- A candidate has a valid table but values shift columns: recheck source cells;
  a structurally valid export is not semantically accepted.
- A printed attendee table is good but checkbox marks are missing: preserve the
  good table, use vision on the selection region, then check the marks yourself.
- A vision candidate adds a plausible fiscal line: compare the source crop;
  remove unsupported generated content and retain raw candidate/provenance.
- Two source pages show different totals: preserve both. Arithmetic can expose a
  reason to inspect, not establish which source value should be rewritten.

## Vision does not eliminate review

Give the model the original image, not only OCR text. If correcting a candidate,
explicitly treat it as untrusted extraction evidence and require every correction
to be grounded in the image. An independent second reading can reduce anchoring;
model agreement still cannot certify a factual value.

Retain image evidence for uncertain names, signatures, tiny identifiers and long
technical strings. `[illegible]` or `[uncertain: …]` is preferable to an inferred
name copied from another page. Do not translate, expand abbreviations, change
decimal separators or fix source typos unless the user separately requests a
normalized derivative. Keep that derivative distinct from faithful transcription.

## Final artifact

Keep candidate Markdown/JSON and a source/settings manifest. The reviewed final
Markdown needs stable page/region references and working image links. Bare paths
inside code spans are not embeds. Use actual Markdown image syntax:

```markdown
![Signature](<images/signature crop.png>)
```

Cryptographic signatures and QR codes may remain as images; do not imply exact
character recovery or decoding from an ordinary visual reading.

The checker's success exit covers structure only: local image links, expected
page markers and GFM row widths. Text differences are review prompts. Neither
check verifies column assignments, checkbox states or factual correctness.
Keep `requires_source_review` until the relevant regions have been checked.
Never present self-review as independent human verification.
