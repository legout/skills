# Plan 0010 · PDF einmal lesen, gezielt nachprüfen

**R1 · 2026-12-15 · angenommen.** Quelle: [Spec 0010 R2, D1–D5](../specs/2026-12-14-0010-document-to-markdown-effiziente-konvertierung.md), vom Owner angenommen in `f93b7f8`, ergänzt um die Auswahl „0010 mit Docling planen“ (Git-Blob der ergänzten Spec `8646c2c4e719d34c0a9319b68729ad9e8a7ceb7e`).

**Umsetzungsfreigabe:** „Plan annehmen, Schritte 1–2 starten“ am 2026-12-15. Erweitert am 2026-12-15 mit „weiter mit Schritt 3“ auf D3 und D4. Schritt 4 (D5) ebenfalls am 2026-12-15 freigegeben, einschließlich einer temporären, isolierten Probe mit den Paketen aus dem Lockfile. Im Katalog nur synthetische Testdaten nutzen, Dokumente offline verarbeiten, keine Modelle nachladen. SHA-256 des Plans R1 vor Statusänderung: `19500549adb55c85a6e8935f92f1093ecec670197c03d2dae480be1fc8f4e147`.

Ein Bearbeiter arbeitet nacheinander an **1 → 2 → 3 → 4** im [Katalog-Skill](../../skills/tools-and-research/document-to-markdown/SKILL.md). Die Schritte teilen sich Originalseiten, Nachweise und Testdaten. Die Anleitung und die zugehörigen Prüfungen ändern sich mit dem jeweiligen Verhalten. Bestehende Aufrufe, Ausgabeorte, Nicht-PDF-Wege und die Grenze zwischen Lesefassung und Datenextraktion erhalten. Keine Änderungen an installierten Kopien, `document-extract` oder `second-brain`.

**Vergleichsbasis:** Den unveränderten Skill aus `f93b7f8` (Teilbaum `211015013224ccb1a6371854c1fe1f2c67406ffe`) und den Kandidaten in getrennten Arbeitsordnern mit derselben synthetischen achtseitigen PDF prüfen. Vorab Text, Sprachen, Zellzuordnungen, Markierungen und die Detailstelle auf Seite 7 festlegen. Die bestehenden [PDF-Prüfungen](../../tests/document_to_markdown_test.py) erweitern, wo sie den Fall schon abdecken. Für die Vergleichsläufe keine privaten Originale oder früheren Wiki-Ergebnisse verwenden.

## 1. Digitalen Text sofort nutzbar machen (D1.1–D1.3)

Den lokalen PDFium-Weg für die Vorprüfung nutzen. Der Host bekommt einen kompakten Seitenüberblick und kann auf bereits gewonnenen Text samt verfügbaren Positionen zugreifen. In der Anleitung die Auswahl je Region an konkrete Layoutbefunde binden, nicht an eine Mindestzeichenzahl.

**Nachweis:** Den Überblick und die gespeicherten Textstellen gegen Fließtext, schwach beschriftetes Formular, Scan und verschränkte Spalten lesen. Der Fließtext ist ohne zweite Extraktion nutzbar. Fehlende Informationen bleiben unbekannt, der Scan bleibt prüfbedürftig und die gemischte Lesereihenfolge führt zur Layoutprüfung. Für die Vorprüfung weder OCR noch Modell aufrufen.

## 2. Nur die nötigen Seiten rendern (D2.1–D2.4)

[render_pdf.py](../../skills/tools-and-research/document-to-markdown/scripts/render_pdf.py) um `--pages` erweitern. Die vollständige Auswahl vor der ersten Ausgabe prüfen. Originalseiten und Auflösung bis zum bestehenden Bildzuschnitt erhalten. Bei Teil-PDFs die Abbildung auf das Original von der Nummerierung innerhalb der Teildatei trennen.

**Nachweis:** Den bisherigen Vollaufruf und die Beispiele aus D2 über die CLI ausführen. Für `7,2-3,3` die tatsächlich gerenderten Seiten an der PDFium-Grenze zählen und mit Dateinamen und Manifest vergleichen. Nach acht Übersichten nur Seite 7 hochauflösend rendern, den 2240 × 940 großen Ausschnitt am richtigen Bild prüfen. Ungültige Eingaben, vorhandene Ausgaben, Abbruch nach dem ersten Bild und eine fehlende Seitenabbildung dürfen keinen gültigen Befund vortäuschen. Original und vorhandene Ausgaben bleiben unverändert.

## 3. Korrekturen und Lücken sichtbar machen (D3.1–D3.3, D4.1–D4.4)

Brauchbare Abschnitte lokal zusammensetzen. Dem Host neben der [Strukturprüfung](../../skills/tools-and-research/document-to-markdown/scripts/check_markdown.py) einen seitenbezogenen Vergleich mit den Texten aus Schritt 1 geben. Die [Quellenprüfung](../../skills/tools-and-research/document-to-markdown/references/semantic-fidelity.md) bleibt für Bedeutung, Tabellenköpfe und Formularzustände maßgeblich.

**Nachweis:** Die Überschrift auf Seite 3 gezielt korrigieren, die Tabellenfortsetzung kontrollieren und unberührte Seiten byteweise vergleichen. Beide Sprachen, Fußnote und leere Zelle erhalten. Einen abgeschnittenen Rand am größeren Ausschnitt nachprüfen und verbleibende Unsicherheit ausweisen. Die Abweichungen aus D4.1 und eine fehlende Sprachspalte lokalisieren. Vertauschte Zellen bei gleicher Wertemenge am Original erkennen. Im Bericht acht Renderings, sieben Sichtprüfungen, den reinen Textvergleich auf Seite 2 und nicht vergleichbare Bereiche auseinanderhalten.

## 4. Die lokale Übergabe belegen (D5.1–D5.4)

Die vorhandenen [Laufnachweise](../../skills/tools-and-research/document-to-markdown/scripts/artifact_utils.py) mit den Ergebnissen aus 1–3 verbinden. Für die erste strukturierte Übergabe das unveränderte `document.json` des [Docling-Konverters](../../skills/tools-and-research/document-to-markdown/scripts/convert_docling.py) mit `run.json` und den D5-Angaben verwenden. Bei brauchbarem Digitaltext `--native-text` nutzen. Kein generisches Tabellenformat und kein globaler Cache.

**Nachweis:** An einer synthetischen Tabelle die von [0012 E2](../specs/2026-12-14-0012-document-extract-tabellendaten.md) benötigten Köpfe, Zellen und Originalstellen aus einem echten lokalen Ergebnis nachvollziehen. Einen zulässigen Folgeauftrag ohne erneuten Parserlauf und ohne Markdown als Voraussetzung prüfen. Ohne Zugriffsfreigabe vor dem Lesen stoppen. Pfade außerhalb des Arbeitsbereichs und externe Verweise nicht verfolgen. Bei verändertem Original, beschädigtem Artefakt, unpassender Auflösung, unbekannter Darstellung oder fehlendem bzw. fehlgeschlagenem Lauf den Ausschluss begründen. Eine Korrektur der Lesefassung entwertet deren alten Prüfnachweis, nicht die unveränderten Rohdaten. Fehlen lokale Modelle oder nötige Befunde, die konkrete Lücke melden, nicht installieren oder die Übergabe als bestanden werten.

## Abnahme und Übergabe

Erstlauf, gezielte Korrektur und erlaubte Wiederverwendung getrennt mit der Vergleichsbasis auswerten. Tatsächliche Renderings, erneut geparste Regionen, vom Modell neu ausgegebene Texte, Laufzeit und verfügbare Tokenzahlen samt Host, Modell und Version berichten. Fehlende Messwerte benennen. D2.2, D3.2 und D5.1 müssen Arbeit einsparen, ohne fachliche Verluste. Die technische Probe ersetzt weder eine Sichtprüfung noch die eigenständige Ausgangsprobe von 0012.

`uv run --script tests/document_to_markdown_test.py` für die betroffenen Verhaltensweisen nutzen. Abhängige Skripte mit aktuellem Lockfile halten. Geänderte Skill-Wege mit passenden [Routingfällen](../../skills/tools-and-research/document-to-markdown/evals/evals.json) prüfen, gültige Belege wiederverwenden. Änderung unter Unreleased dokumentieren; [Katalogprüfungen](../../README.md), Quellennachweise, `git diff --check` und vorgeschriebene CI beachten.

[Planning Contract v1](../../skills/workflow/planning-contract/SKILL.md), installierter Git-Blob `adcc6d9288d6c5ddefd5d01b8689d65af049f9e2`. Keine neuen Domänenbegriffe. Kein ADR nötig: Der erste Übergabeweg nutzt vorhandene Dateien, ist austauschbar und bindet andere Parser nicht. Keine offene Produktentscheidung für D1–D5. Neue Verarbeitung interner Dokumente, globale Installation und Veröffentlichung sind nicht freigegeben.
