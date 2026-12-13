# Fallbacks — markitdown (offline formats only)

markitdown covers the formats anydoc lacks. All converters below are local libraries — no network. Install only the extras shown here: `all` also pulls in the audio, YouTube and Azure converters forbidden below.

## Use for

`.html` `.htm` `.ipynb` `.msg` (Outlook) `.json` `.xml`

```bash
uvx --from 'markitdown[pdf,docx,pptx,xlsx,xls,outlook]' markitdown page.html -o page.md
```

## Archives

Do not pass a `.zip` to markitdown: one call turns every member into a single text, so no member gets its own route or provenance.

```bash
unzip -l archive.zip                          # entries and uncompressed size, before extracting
unzip -q archive.zip -d candidate-dir/archive # then convert each member with its own route
```

## Second opinion

If anydoc's output for a DOCX/PPTX/XLSX/PDF looks mangled (broken tables, lost headings), try markitdown on the same file and keep the better result — different parsers, different failure modes:

```bash
uvx --from 'markitdown[pdf,docx,pptx,xlsx,xls,outlook]' markitdown report.docx -o report.md
```

## Forbidden (network/API — hard rule)

- `--use-plugins` and the `markitdown-ocr` plugin (LLM vision API)
- `llm_client`/`llm_model` image descriptions
- Audio transcription, YouTube URLs, `az-doc-intel`/`az-content-understanding` extras (cloud services)

Local document formats only. For OCR, select by layout: [RapidOCR](ocr.md) for
simple single-column scans, structural parsing for tables/forms/columns, and
approved vision only for unresolved regions. Markitdown is not an OCR escalation.
