# liteparse — PDF escalation leg (mixed text/scan, per-page control)

LlamaIndex's local PDF parser (Rust core, PDFium, bundled Tesseract OCR). PDF only — never use it for Office formats (it routes those through LibreOffice; anydoc owns them). Fully local.

## Decision rule

| Situation | Action |
| --- | --- |
| anydoc exit 0, candidate faithful after checking | accept; do not call liteparse unnecessarily |
| anydoc exit 3, `lit is-complex` flags **some** pages | `lit parse --format markdown` — text pages stay native, only flagged pages get OCR |
| anydoc exit 3, **all** pages flagged | inspect layout; plain text → [OCR](ocr.md), structure → [Docling/MinerU](structured-pdf.md) |
| need page ranges, per-page verdicts, screenshots, bounding boxes | call liteparse directly |
| anydoc PDF output mangled (e.g. reading order) | one retry with liteparse markdown |

## Commands

```bash
# Per-page needs-OCR verdict — text-layer only, cheap. Exits non-zero if any page is flagged.
uvx --from liteparse lit is-complex report.pdf

# Mixed-vs-fully-scanned split in one line:
uvx --from liteparse lit is-complex report.pdf --compact \
  | jq '{total: length, ocr: ([.[] | select(.needs_ocr)] | length)}'

# Parse with selective OCR to Markdown
uvx --from liteparse lit parse report.pdf --format markdown --ocr-language deu -o report.md

# Page range only
uvx --from liteparse lit parse report.pdf --format markdown --target-pages "1-5,10" -o report.md
```

## Images in Markdown

The default image mode emits placeholder references without extracting image bytes. Do not deliver those references as working image links. When images are required, check the installed `lit parse --help` supports extraction, then use:

```bash
uvx --from liteparse lit parse report.pdf --format markdown --image-mode embed \
  --extract-images --image-output-dir ./images -o report.md
```

Deliver the image directory with the Markdown and verify the generated links. For text-only output use `--image-mode off` only when omitting images is consistent with the requested fidelity.

Authority: [LiteParse CLI documentation](https://github.com/run-llama/liteparse). Installed help remains authoritative for available flags.

## Rules

- Local only: bundled Tesseract (the default). Never `--ocr-server-url` at a public endpoint.
- `needs_ocr` does not mean a page has no text layer: sparse digital pages such as forms are flagged too, with reason `sparse-text`. Read `reasons`; only `scanned` marks a page without usable text.
- `--ocr-language deu` for German. `.traineddata` downloads on first use (package/model installs are fine); air-gapped: `TESSDATA_PREFIX` → local tessdata dir.
- Markdown reconstruction is heuristic: dense/multi-level tables and heavy multi-column layouts can render imperfectly. Use structural parsing for these pages; unresolved semantic failures go to [vision](vision.md). Tables as data belong to camelot ([tables.md](tables.md)).
- Encrypted PDFs: `--password` exists, but the qpdf rule stands — decrypt once, then route normally.
