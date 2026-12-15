# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "pillow>=12.3.0",
#     "pypdfium2>=5.14.0",
#     "pyyaml>=6.0.3",
#     "reportlab>=4.4",
# ]
# ///
"""Focused artifact checks, routing verdicts and synthetic PDF/image preparation; no private fixtures."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/tools-and-research/document-to-markdown/scripts"


def run_script(name, *args):
    return subprocess.run(
        ["uv", "run", "--script", str(SCRIPTS / name), *map(str, args)],
        capture_output=True,
        text=True,
        check=False,
    )


def handoff(workspace, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "handoff.py"), *map(str, args)],
        cwd=workspace, capture_output=True, text=True, check=False,
    )


def make_fixture(destination):
    """Synthetic two-page scan: blank table cells, selections and two receipt regions."""
    from PIL import Image
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen import canvas

    destination = Path(destination)
    if destination.exists():
        raise SystemExit("Fixture already exists; choose a fresh path")
    destination.parent.mkdir(parents=True, exist_ok=True)
    digital = destination.with_name("synthetic-native.pdf")
    writer = canvas.Canvas(str(digital), pagesize=(595, 842))
    writer.setFont("Helvetica-Bold", 20)
    writer.drawString(50, 790, "Synthetic expense form")
    writer.setFont("Helvetica", 12)
    writer.drawString(50, 755, "Date: 05.10.2026")
    rows = [
        ("Name", "Company", "Department"),
        ("Ada Example", "Example Ltd", "Research"),
        ("Bert Sample", "", "Sample University"),
    ]
    for index, row in enumerate(rows):
        y = 695 - index * 35
        for x, value in zip((55, 230, 400), row, strict=True):
            writer.drawString(x, y, value)
    for y in (720, 685, 650, 615):
        writer.line(50, y, 550, y)
    for x in (50, 220, 390, 550):
        writer.line(x, 615, x, 720)
    for x, label, selected in (
        (50, "Lunch", True),
        (220, "Dinner", False),
        (390, "External", True),
    ):
        writer.rect(x, 540, 15, 15)
        writer.drawString(x + 23, 542, label)
        if selected:
            writer.line(x, 540, x + 15, 555)
            writer.line(x, 555, x + 15, 540)
    writer.drawString(50, 495, "Printed total: 12,00 EUR")
    writer.drawString(50, 455, "Purpose: [blank field]")
    writer.showPage()
    for x, heading in ((50, "Left receipt"), (325, "Right receipt")):
        writer.setFont("Helvetica-Bold", 16)
        writer.drawString(x, 780, heading)
        writer.setFont("Helvetica", 12)
        writer.drawString(x, 735, "Date: 05.10.2026")
    for index, (left, right) in enumerate(
        [
            ("Expense type: External", "Meal                  9,00"),
            ("Purpose: Example workshop", "Water                 3,01"),
            ("Location: ABC", "Net total            12,01"),
            ("Guests: 2", "Gross total          13,21"),
        ]
    ):
        y = 690 - index * 35
        writer.drawString(50, y, left)
        writer.drawString(325, y, right)
    writer.line(295, 300, 295, 800)
    writer.drawString(325, 495, "VAT %   Net    Gross    VAT")
    writer.drawString(325, 465, "10.00   12,01  13,21    1,20")
    writer.setFont("Helvetica-Oblique", 14)
    writer.drawString(50, 455, "Nora Demo")
    writer.save()
    rendered = run_script(
        "render_pdf.py",
        digital,
        "--output-dir",
        destination.parent / "fixture-pages",
        "--dpi",
        150,
    )
    if rendered.returncode:
        raise RuntimeError(rendered.stderr)
    scanned = canvas.Canvas(str(destination), pagesize=(595, 842))
    for number in (1, 2):
        with Image.open(
            destination.parent / "fixture-pages" / f"page-{number:03d}.png"
        ) as image:
            scanned.drawImage(ImageReader(image), 0, 0, width=595, height=842)
        scanned.showPage()
    scanned.save()
    print(destination)


def mixed_pdf(path):
    """Eight physical pages with known native, visual and layout checks."""
    from PIL import Image, ImageDraw
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen import canvas

    writer = canvas.Canvas(str(path), pagesize=(595, 842))
    writer.drawString(40, 750, "Auftrag / Order 00371")
    writer.showPage()
    writer.drawString(40, 750, "OK")
    writer.acroForm.checkbox(name="approved", x=70, y=745, checked=True)
    writer.showPage()
    scan = Image.new("RGB", (300, 150), "white")
    ImageDraw.Draw(scan).multiline_text(
        (20, 10), "Kosten / Costs\n\nCode      EUR\nA*           3,00\nB\n\n* netto / net", fill="black"
    )
    writer.drawImage(ImageReader(scan), 20, 400)
    writer.showPage()
    for i in range(5):
        writer.drawString(40, 750 - 20 * i, f"Left: first paragraph, line {i}")
        writer.drawString(320, 750 - 20 * i, f"Right: second paragraph, line {i}")
    writer.drawString(40, 540, "Kosten / Costs (2)")
    writer.drawString(40, 500, "Code      EUR")
    writer.drawString(40, 470, "C             4,00")
    writer.showPage()
    for page in range(5, 9):
        writer.setPageRotation(90 if page == 6 else 0)
        writer.drawString(50, 200, f"Page {page}")
        if page == 5:
            writer.drawString(50, 170, "Auftrag 00371")
            writer.drawString(50, 140, "Anzahlung -12,00")
            writer.drawString(50, 110, "Deposit -12,00")
        if page == 7:
            writer.drawString(50, 170, "Legende / Key: A = 003, B = 007")
        writer.showPage()
    writer.save()


class ArtifactChecks(unittest.TestCase):
    def test_skill_frontmatter_is_valid_yaml(self):
        import yaml

        text = (SCRIPTS.parent / "SKILL.md").read_text(encoding="utf-8")
        metadata = yaml.safe_load(text.split("---", 2)[1])
        self.assertEqual(metadata["name"], "document-to-markdown")
        self.assertIsInstance(metadata["description"], str)
        self.assertTrue(metadata["description"].strip())

    def test_missing_image_is_not_a_successful_artifact(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "candidate.md"
            md.write_text("<!-- source page 1 -->\n![Signature](missing.png)\n")
            result = run_script("check_markdown.py", md, "--expected-pages", 1)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("missing local image", result.stdout)

    def test_swapped_source_cells_are_not_certified_by_structural_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "candidate.md"
            # Deliberately plausible but semantically wrong. This script cannot see the PDF.
            md.write_text(
                "<!-- source page 1 -->\n| Name | Company |\n| --- | --- |\n"
                "| Example Ltd | Ada Example |\n- [x] Lunch\n- [ ] Dinner\n"
            )
            result = run_script("check_markdown.py", md, "--expected-pages", 1)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["semantic_verification"], "requires_source_review")
            self.assertEqual(report["checkboxes"], {"selected": 1, "unselected": 1})

    def test_incomplete_page_coverage_and_ragged_tables_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "candidate.md"
            md.write_text(
                "<!-- source page 1 -->\n| Item | EUR |\n| --- | --- |\n| Meal |\n"
            )
            result = run_script("check_markdown.py", md, "--expected-pages", 2)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("page coverage", result.stdout)
            self.assertIn("table column count", result.stdout)

    def test_angle_bracket_image_paths_with_spaces(self):
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            Image.new("RGB", (10, 10), "white").save(base / "source crop.png")
            md = base / "candidate.md"
            md.write_text("<!-- source page 1 -->\n![Source](<source crop.png>)\n")
            result = run_script("check_markdown.py", md, "--expected-pages", 1)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["local_images"], 1)

    def test_compact_blank_table_cells_are_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "candidate.md"
            md.write_text("|Name|Company|\n|---|---|\n|Ada Example||\n")
            result = run_script("check_markdown.py", md)
            self.assertEqual(result.returncode, 0, result.stdout)

    def test_paged_draft_and_native_gaps(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            pdf, native = base / "mixed.pdf", base / "native"
            mixed_pdf(pdf)
            inspected = run_script("render_pdf.py", pdf, "--inspect", "--output-dir", native)
            self.assertEqual(inspected.returncode, 0, inspected.stderr)
            parts = sorted(native.glob("page-*.json"))
            draft, revision = base / "draft.md", base / "revision.md"
            other = shutil.copytree(native, base / "other")
            info = json.loads((other / "source.json").read_text())
            info["source_sha256"] = "a" * 64
            (other / "source.json").write_text(json.dumps(info))
            mixed = run_script("assemble_markdown.py", draft, parts[0], other / parts[1].name)
            self.assertNotEqual(mixed.returncode, 0)
            self.assertFalse(draft.exists())
            # The scanned page must not be silently assembled as a blank page.
            self.assertNotEqual(run_script("assemble_markdown.py", draft, *parts).returncode, 0)
            self.assertFalse(draft.exists())
            scan = parts[2] = base / "page-003.md"
            scan.write_bytes(
                b"<!-- source page 3 -->\r\n## Kosten / Cost\r\n\r\n"
                b"|Code|EUR|\r\n|---|---|\r\n|A*|3,00|\r\n|B||\r\n\r\n* netto / net"
            )
            built = run_script("assemble_markdown.py", draft, *parts)
            self.assertEqual(built.returncode, 0, built.stderr)
            before = draft.read_bytes()
            self.assertIn(scan.read_bytes(), before)
            scan.write_bytes(scan.read_bytes().replace(b"Cost", b"Costs"))
            self.assertNotEqual(run_script("assemble_markdown.py", draft, *parts).returncode, 0)
            self.assertEqual(draft.read_bytes(), before)
            revised = run_script("assemble_markdown.py", revision, *parts)
            self.assertEqual(revised.returncode, 0, revised.stderr)
            self.assertEqual(revision.read_bytes(), before.replace(b"Cost\r", b"Costs\r"))

            source = ("--authorized", pdf.name)
            raw = (*source, "native/page-001.json", "--pages", 1)
            raw_hash = handoff(base, *raw, "--record", "raw.json")
            self.assertEqual(raw_hash.returncode, 0, raw_hash.stderr)
            (base / "review.json").write_text(json.dumps([{
                "page": 2, "region": "OK", "method": "text", "unresolved": ["selection"],
            }]))
            view = (*source, revision.name, "--from-run", "native/source.json", "--pages", *range(1, 9))
            saved = handoff(base, *view, "--record", "view.json", "--review", "review.json")
            self.assertEqual(saved.returncode, 0, saved.stderr)
            verify = (*view, "--check", "view.json", saved.stdout.strip())
            reviewed = handoff(base, *verify)
            self.assertEqual(reviewed.returncode, 0, reviewed.stderr)
            self.assertEqual(json.loads(reviewed.stdout)["review"][0]["unresolved"], ["selection"])

            damaged = revision.read_text().replace("Auftrag 00371", "Auftrag 0371")
            damaged = damaged.replace("Anzahlung -12,00", "Anzahlung +12,00")
            damaged = damaged.replace("Deposit -12,00", "").replace("Page 8", "Page 8 -12,00 -12,00")
            revision.write_text(damaged)
            self.assertNotEqual(handoff(base, *verify).returncode, 0)
            reuse = handoff(base, *raw, "--check", "raw.json", raw_hash.stdout.strip())
            self.assertEqual(reuse.returncode, 0, reuse.stderr)
            overview = base / "overview"
            rendered = run_script("render_pdf.py", pdf, "--output-dir", overview, "--dpi", 36)
            self.assertEqual(rendered.returncode, 0, rendered.stderr)
            viewed = [1, 3, 4, 5, 6, 7, 8]
            result = run_script(
                "check_markdown.py", revision, "--native", native,
                "--rendered", overview, "--viewed", *viewed,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["semantic_verification"], "requires_source_review")
            coverage = report["coverage"]
            self.assertEqual(coverage["rendered"], list(range(1, 9)))
            self.assertEqual(coverage["visually_checked_reported"], viewed)
            self.assertIn({"page": 2, "reasons": ["visual_content"]}, coverage["review_hints"])
            self.assertEqual(coverage["text_compared"], [1, 2, 4, 5, 6, 7, 8])
            self.assertEqual(coverage["uncompared"], [{"page": 3, "reason": "no_native_text"}])
            changes = coverage["differences"]
            self.assertEqual({d["page"] for d in changes}, {5, 8})
            missing = " ".join(d["source"] for d in changes if d["page"] == 5)
            self.assertIn("00371", missing)
            self.assertIn("Deposit", missing)
            self.assertEqual(missing.count("-12,00"), 2)
            added = " ".join(d["markdown"] for d in changes if d["page"] == 5)
            self.assertIn("0371", added)
            self.assertIn("+12,00", added)
            self.assertEqual(changes[-1]["markdown"], "-12,00 -12,00")
            self.assertEqual(revision.read_text(), damaged)

    def test_native_preflight_keeps_text_and_flags_visual_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdf = Path(tmp) / "mixed.pdf"
            mixed_pdf(pdf)
            output = Path(tmp) / "inspection"
            result = run_script("render_pdf.py", pdf, "--inspect", "--output-dir", output)
            self.assertEqual(result.returncode, 0, result.stderr)
            summary = (output / "source.json").read_text()
            self.assertNotIn("00371", summary)
            self.assertFalse(list(output.glob("*.png")))
            pages = json.loads(summary)["pages"]
            self.assertEqual([p["page"] for p in pages], list(range(1, 9)))
            native = json.loads((output / "page-001.json").read_text())
            self.assertEqual(native["text"], "Auftrag / Order 00371")
            self.assertTrue(native["text_rects"])
            self.assertEqual(pages[1]["widgets"], 1)
            self.assertEqual(json.loads((output / "page-002.json").read_text())["text"], "OK")
            self.assertEqual((pages[2]["native_chars"], pages[2]["images"]), (0, 1))
            self.assertIn("no_native_text", pages[2]["review"])
            self.assertIn("reading_order", pages[3]["review"])
            self.assertEqual(pages[5]["rotation"], 90)

    def test_render_and_crop_preserve_source_and_refuse_overwrites(self):
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            pdf = base / "synthetic.pdf"
            mixed_pdf(pdf)
            original = pdf.read_bytes()
            pages = base / "pages"
            rendered = run_script(
                "render_pdf.py", pdf, "--output-dir", pages, "--dpi", 72
            )
            self.assertEqual(rendered.returncode, 0, rendered.stderr)
            metadata = json.loads((pages / "source.json").read_text())
            self.assertEqual(metadata["page_count"], 8)
            self.assertEqual(metadata["selection"], list(range(1, 9)))
            self.assertEqual(
                metadata["source_sha256"], hashlib.sha256(original).hexdigest()
            )
            # The checked widget starts at (70, 745) in PDF units; inspect its interior.
            with Image.open(pages / "page-002.png") as form:
                mark = form.crop((74, 81, 86, 93)).convert("L")
                self.assertLess(min(mark.tobytes()), 128)
            crop = base / "crop.png"
            result = run_script(
                "crop_image.py", pages / "page-001.png", crop, "--box", 0, 0, 40, 30, "--record"
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            with Image.open(crop) as image:
                self.assertEqual(image.size, (40, 30))
            self.assertEqual(pdf.read_bytes(), original)
            detail = ("--authorized", pdf.name, crop.name, "--parent", "pages/page-001.png", "--pages", 1)
            saved = handoff(base, *detail, "--dpi", 72, "--record", "detail.json")
            self.assertEqual(saved.returncode, 0, saved.stderr)
            check = ("--check", "detail.json", saved.stdout.strip())
            verified = handoff(base, *detail, "--dpi", 72, *check)
            self.assertEqual(verified.returncode, 0, verified.stderr)
            self.assertEqual(json.loads(verified.stdout)["box"], [0, 0, 40, 30])
            self.assertIn("DPI", handoff(base, *detail, "--dpi", 300, *check).stderr)
            again = run_script("render_pdf.py", pdf, "--output-dir", pages)
            self.assertNotEqual(again.returncode, 0)
            again = run_script(
                "crop_image.py", pages / "page-001.png", crop, "--box", 0, 0, 40, 30
            )
            self.assertNotEqual(again.returncode, 0)
            pdf.write_bytes(original + b"\n")
            self.assertIn("original", handoff(base, *detail, "--dpi", 72, *check).stderr)

    def test_render_selection_and_subset_use_original_page_numbers(self):
        import pypdfium2 as pdfium

        with tempfile.TemporaryDirectory() as tmp:
            pdf = Path(tmp) / "mixed.pdf"
            mixed_pdf(pdf)
            output = Path(tmp) / "detail"
            args = ("render_pdf.py", pdf, "--output-dir", output, "--pages")
            for invalid in ("0", "7,9", "5-3", "2,,3", "", "3-"):
                with self.subTest(pages=invalid):
                    self.assertNotEqual(run_script(*args, invalid).returncode, 0)
                    self.assertFalse(output.exists())
            result = run_script(*args, "7,2-3,3")
            self.assertEqual(result.returncode, 0, result.stderr)
            record = json.loads((output / "source.json").read_text())
            self.assertEqual(
                (record["page_count"], record["selection"], record["dpi"]),
                (8, [2, 3, 7], 150),
            )
            self.assertEqual(
                sorted(p.name for p in output.glob("*.png")),
                ["page-002.png", "page-003.png", "page-007.png"],
            )

            subset = Path(tmp) / "excerpt.pdf"
            with pdfium.PdfDocument(pdf) as original, pdfium.PdfDocument.new() as part:
                part.import_pages(original, pages=[6, 7])
                part.save(subset)
            detail = Path(tmp) / "mapped"
            args = ("render_pdf.py", subset, "--output-dir", detail, "--subset-of", pdf)
            for mapping in ("", "7", "7,9", "7,7"):
                self.assertNotEqual(run_script(*args, mapping).returncode, 0)
                self.assertFalse(detail.exists())
            result = run_script(*args, "7,8", "--pages", "7")
            self.assertEqual(result.returncode, 0, result.stderr)
            record = json.loads((detail / "source.json").read_text())
            self.assertEqual(record["source_sha256"], hashlib.sha256(pdf.read_bytes()).hexdigest())
            self.assertEqual(record["subset"]["original_pages"], [7, 8])
            self.assertEqual(record["selection"], [7])
            self.assertEqual(
                (detail / "page-007.png").read_bytes(),
                (output / "page-007.png").read_bytes(),
            )

    def test_docling_table_handoff_requires_authorized_matching_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            pdf = base / "mixed.pdf"
            mixed_pdf(pdf)
            # Minimal synthetic Docling-shaped input, not a parser quality test.
            raw = base / "document.json"
            doc = {
                "schema_name": "DoclingDocument", "version": "1.10.0",
                "pages": {str(n): {"page_no": n} for n in range(1, 9)},
                "tables": [{
                    "self_ref": "#/tables/0", "prov": [{"page_no": 4}],
                    "data": {"grid": [[{"text": "Code"}], [{"text": "C"}]]},
                }],
                "pictures": [{"image": {"uri": "https://invalid.example/never-fetch"}}],
            }
            raw.write_text(json.dumps(doc))
            run = base / "run.json"
            metadata = {
                "engine": "docling", "status": "candidate", "page_count": 8,
                "source_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
                "versions": {"docling": "2.134.0", "docling-core": "2.100.0"},
                "remote_inference": False,
                "settings": {
                    "do_table_structure": True, "enable_remote_services": False,
                    "table_structure_options": {"do_cell_matching": True, "mode": "accurate"},
                    "ocr_options": {"mode": "default", "lang": ["iso:de-Latn"]},
                },
                "files": {"document.json": hashlib.sha256(raw.read_bytes()).hexdigest()},
            }
            args = ("mixed.pdf", "document.json", "--native-text", "--pages", 4)
            record = ("--authorized", "--record", "table.json")
            denied = handoff(base, "missing.pdf", *args[1:], "--record", "table.json")
            self.assertIn("--authorized", denied.stderr)
            self.assertFalse((base / "table.json").exists())
            self.assertNotEqual(handoff(base, *args, *record).returncode, 0)
            run.write_text(json.dumps(metadata))
            made = handoff(base, *args, *record)
            self.assertEqual(made.returncode, 0, made.stderr)
            check = ("--authorized", "--check", "table.json", made.stdout.strip())
            result = handoff(base, *args, *check)
            self.assertEqual(result.returncode, 0, result.stderr)
            info = json.loads(result.stdout)
            self.assertEqual(info["selection"], [4])
            self.assertEqual(info["review"], [])
            self.assertEqual(info["semantic_verification"], "requires_source_review")
            self.assertNotEqual(handoff(base, *args, *record).returncode, 0)
            for wrong in [(*args[:-1], 5), (args[0], args[1], "--pages", 4),
                          ("../mixed.pdf", *args[1:]), ("https://invalid.example", *args[1:])]:
                self.assertNotEqual(handoff(base, *wrong, *check).returncode, 0)
            run.write_text(json.dumps({**metadata, "status": "failed"}))
            self.assertIn("candidate", handoff(base, *args, *check).stderr)
            run.write_text(json.dumps(metadata))
            raw.write_text(json.dumps({**doc, "version": "99.0.0"}))
            self.assertIn("hash", handoff(base, *args, *check).stderr)
            metadata["files"]["document.json"] = hashlib.sha256(raw.read_bytes()).hexdigest()
            run.write_text(json.dumps(metadata))
            self.assertIn("format", handoff(base, *args, *record[:-1], "unknown.json").stderr)
            # Even a hash-matched export must not point the consumer at another table.
            doc["tables"][0]["self_ref"] = "#/tables/1"
            raw.write_text(json.dumps(doc))
            metadata["files"]["document.json"] = hashlib.sha256(raw.read_bytes()).hexdigest()
            run.write_text(json.dumps(metadata))
            mismatch = handoff(base, *args, *record[:-1], "wrong.json")
            self.assertNotEqual(mismatch.returncode, 0)
            self.assertIn("table reference", mismatch.stderr)

    def test_failed_structural_run_is_not_left_looking_like_a_candidate(self):
        from reportlab.pdfgen import canvas

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            pdf = base / "synthetic.pdf"
            writer = canvas.Canvas(str(pdf))
            writer.drawString(50, 750, "Synthetic page one")
            writer.save()
            # The first heavy dependency refuses to load. No parser or model is
            # installed; the failure reaches the script through its real CLI.
            stubs = base / "stubs"
            stubs.mkdir()
            (stubs / "truststore.py").write_text(
                "def inject_into_ssl():\n"
                "    raise RuntimeError('stubbed dependency failure')\n",
                encoding="utf-8",
            )
            env = dict(os.environ, PYTHONPATH=str(stubs))
            for script in ("convert_docling.py", "convert_mineru.py"):
                with self.subTest(script=script):
                    candidate = base / script.removesuffix(".py")
                    result = subprocess.run(
                        [sys.executable, str(SCRIPTS / script), str(pdf), str(candidate)],
                        capture_output=True,
                        text=True,
                        check=False,
                        env=env,
                    )
                    self.assertNotEqual(result.returncode, 0)
                    record = json.loads((candidate / "run.json").read_text())
                    self.assertEqual(record["status"], "failed")
                    self.assertEqual(record["error_type"], "RuntimeError")
                    self.assertEqual(
                        record["source_sha256"],
                        hashlib.sha256(pdf.read_bytes()).hexdigest(),
                    )
                    self.assertIn("stubbed dependency failure", result.stderr)
                    self.assertIn("rerun into a fresh directory", result.stderr)
                    self.assertFalse((candidate / "document.md").exists())

    def test_helpers_with_dependencies_have_a_current_lock(self):
        import tomllib

        for script in sorted(SCRIPTS.glob("*.py")):
            lines = script.read_text(encoding="utf-8").splitlines()
            dependencies = []
            if "# /// script" in lines:
                start = lines.index("# /// script")
                header = [line[2:] for line in lines[start + 1 : lines.index("# ///", start)]]
                dependencies = tomllib.loads("\n".join(header)).get("dependencies", [])
            if not dependencies:
                continue
            with self.subTest(script=script.name):
                lock = script.with_name(script.name + ".lock")
                self.assertTrue(lock.is_file(), f"{lock.name} is missing")
                result = subprocess.run(
                    ["uv", "lock", "--check", "--script", str(script)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 0, result.stderr)

    @unittest.skipUnless(
        shutil.which("npx") and shutil.which("uvx"), "routing verdicts need npx and uvx"
    )
    def test_routing_verdicts_match_the_documented_contract(self):
        """anydoc.md and liteparse.md route on these exit codes and per-page verdicts."""
        from PIL import Image, ImageDraw
        from reportlab.lib.utils import ImageReader
        from reportlab.pdfgen import canvas

        tools = {
            "anydoc": ["npx", "-y", "@firecrawl/anydoc"],
            "liteparse": ["uvx", "--from", "liteparse", "lit"],
        }
        for name, command in tools.items():
            probe = subprocess.run(
                command + ["--version"],
                capture_output=True,
                text=True,
                timeout=300,
                check=False,
            )
            if probe.returncode:
                self.skipTest(f"{name} is not retrievable: {probe.stderr.strip()[:200]}")

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)

            def digital_page(writer):
                for number in range(10):
                    writer.drawString(
                        50,
                        750 - 18 * number,
                        f"Synthetic digital line {number + 1}: the net total is 12,00 EUR.",
                    )

            scan_image = base / "scan.png"
            with Image.new("RGB", (1240, 1754), "white") as page:
                ImageDraw.Draw(page).text((100, 200), "SCANNED PAGE", fill="black")
                page.save(scan_image)
            writer = canvas.Canvas(str(base / "digital.pdf"), pagesize=(595, 842))
            digital_page(writer)
            writer.save()
            writer = canvas.Canvas(str(base / "scan.pdf"), pagesize=(595, 842))
            writer.drawImage(ImageReader(str(scan_image)), 0, 0, width=595, height=842)
            writer.save()
            writer = canvas.Canvas(str(base / "mixed.pdf"), pagesize=(595, 842))
            digital_page(writer)
            writer.showPage()
            writer.drawImage(ImageReader(str(scan_image)), 0, 0, width=595, height=842)
            writer.save()
            # Pages that need OCR, page by page, from how the files were built.
            documents = {
                "digital": (base / "digital.pdf", [False]),
                "scan": (base / "scan.pdf", [True]),
                "mixed": (base / "mixed.pdf", [False, True]),
            }

            for name, (path, expected) in documents.items():
                with self.subTest(tool="anydoc", document=name):
                    result = subprocess.run(
                        tools["anydoc"] + [str(path)],
                        capture_output=True,
                        text=True,
                        timeout=300,
                        check=False,
                    )
                    # anydoc converts the whole file or refuses it with exit 3.
                    self.assertEqual(result.returncode, 3 if any(expected) else 0, result.stderr)
                    if any(expected):
                        self.assertRegex(result.stderr, r"need(s)? OCR")
                        self.assertEqual(result.stdout, "")
                    else:
                        self.assertIn("Synthetic digital line 1", result.stdout)
                with self.subTest(tool="liteparse", document=name):
                    result = subprocess.run(
                        tools["liteparse"]
                        + ["is-complex", str(path), "--compact"],
                        capture_output=True,
                        text=True,
                        timeout=600,
                        check=False,
                    )
                    # One verdict per page; a non-zero exit when any page is flagged.
                    if any(expected):
                        self.assertNotEqual(result.returncode, 0)
                    else:
                        self.assertEqual(result.returncode, 0, result.stderr)
                    verdicts = json.loads(result.stdout)
                    self.assertEqual([verdict["needs_ocr"] for verdict in verdicts], expected)
                    for verdict, flagged in zip(verdicts, expected, strict=True):
                        self.assertEqual("scanned" in verdict["reasons"], flagged)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--make-fixture":
        make_fixture(sys.argv[2])
    else:
        unittest.main()
