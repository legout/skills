# Local mail and interactive PDF fields

Use the [Xberg CLI](https://github.com/xberg-io/xberg/releases/tag/v1.5.5)
(tested: 1.5.5; the Python wheel has no CLI). Check `xberg --version` and
`xberg extract --help`. If unavailable, keep the existing PDF route or use
MarkItDown for MSG body text. For EML request an approved reader or installation;
raw MIME is not a conversion.

**Before opening mail:** Xberg may recursively read attachments and append their
contents to the message. Use it only when that access is authorized. Otherwise
use a body-only reader that excludes attachments or stop and ask.

Run on a local file in a private, network-isolated workspace with a fresh output
path. Disable config discovery and OCR; no URLs, hosted services or model downloads.
Keep the JSON local, not in the agent context or wiki.

```sh
HF_HUB_OFFLINE=1 xberg extract "$input" --no-config-discovery --no-cache true \
  --disable-ocr true --format json --content-format markdown > candidate.json
```

On failure use partial output for diagnosis only. Check `result.processing_warnings`
and inspect sizes and child counts before reading text.

- **Mail:** compare subject, sender, recipients, date and body against the source,
  including HTML-only tables and links. Check `result.children` against the attachment
  list. Never assume `result.content` is body-only. Separate each requested attachment
  with its original name and parent message, route it by format, and avoid duplicating
  its text. If boundaries are unclear, obtain the body separately and report gaps.
- **PDF:** use `result.form_fields` only as additional evidence. Compare current
  values (not defaults), names and boxes to the rendered widgets. Page numbers may
  be absent; radio widgets may repeat the group value. Do not infer unchecked from
  absence or a valid signature from a signature field. Keep the normal page coverage
  check: image-only pages can disappear. Printed marks still need visual inspection.
