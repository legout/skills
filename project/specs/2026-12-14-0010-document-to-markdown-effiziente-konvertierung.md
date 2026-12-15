# 0010 · Document to Markdown: einmal extrahieren, gezielt nachprüfen

**R2 · am 2026-12-15 vom Owner mit „freigabe. und dann ersteinmal commit und push“ als Spezifikation für D1–D5 angenommen.** Ersetzt R1 vom 2026-12-14. Die Entscheidung zu D5 ist unten festgehalten. Die beschriebenen Optionen sind keine bereits verfügbaren Funktionen.

SHA-256 der freigegebenen R2 vor Statusänderung: `b6e4f8c64ed506dd865e3784c53830e30eab5e7db7097b776f4e54f9984eab9a`.

## Ziel und Grenze

Wer eine lokale PDF in eine verlässliche Lesefassung umwandelt, soll korrekte Textblöcke übernehmen, eine unklare Stelle am Original prüfen und die Korrektur nachvollziehen können. Eine unleserliche Legende auf Seite 7 rechtfertigt keinen zweiten hochauflösenden Durchlauf über alle Seiten. Umgekehrt bedeutet „alle acht Bilder erzeugt“ nicht „alle acht Bilder gelesen“.

Nur [document-to-markdown](../../skills/tools-and-research/document-to-markdown/SKILL.md) ändert sich. Die Reihenfolge bleibt: Bedeutung, Vollständigkeit, Struktur, dann Geschwindigkeit. Bestehende Aufrufe, Ausgabeorte und Nicht-PDF-Wege bleiben nutzbar. Keine automatische Softwareinstallation, neue Qualitätsstufe, gehostete Verarbeitung, globale Ablage oder Übernahme aus anderen Projekten. [0012](./2026-12-14-0012-document-extract-tabellendaten.md) darf lokale Tabellenbefunde verwenden, muss aber keine Lesefassung bestellen. [0011](./2026-12-14-0011-second-brain-effiziente-wissenskompilierung.md) entscheidet selbst über Capture-Umfang und Quellenidentität.

## Was die beiden Läufe unterscheiden

Beide Hosts erhielten dieselben drei Originale, denselben installierten Konvertierungsskill und Second Brain v0.8.0. Der Konvertierungsskill war älter als der [Katalogstand](../../CHANGELOG.md) v0.8.0. Verglichen wurden zwei Arbeitsweisen, nicht nur zwei Modelle.

| Beobachtung an der achtseitigen PDF | GLM / OpenCode | Opus / Pi |
|---|---|---|
| Textgrundlage | Vier vollständige Textdarstellungen eingelesen | Nativer Text über PDFium, eigenes Hilfsskript |
| Rendering | 8 × 150 und 8 × 300 DPI | 8 × 150 und 8 × 300 DPI, davon ein hochauflösender Ausschnitt genutzt |
| Lesefassung | Zweimal vollständig erzeugt; 338 von 373 Zeilen der zweiten Fassung identisch zur ersten | Einmal erzeugt |
| Nachweise | Eigenes Prüfskript und Sidecar | Zwei Render-Manifeste, kein vollständiger Konvertierungsnachweis; Bildaufrufe für sieben Seiten, nicht für das Inhaltsverzeichnis |
| Historische Tabellen im Capture | 324 von 324 geprüften Zellen stimmen | 324 von 324 geprüften Zellen stimmen |

Die doppelte Modellausgabe ist **kein** gemeinsamer Pflichtschritt. Die fehlende Seitenauswahl des [Renderers](../../skills/tools-and-research/document-to-markdown/scripts/render_pdf.py) betrifft dagegen beide. Nur die Anleitung zu ändern spart keinen zweiten Vollrender. Eine feste Kette mehrerer Engines wiederholt auch gelungene Arbeit. **Vorschlag:** Die lokalen Werkzeuge liefern wiederverwendbaren Text, Originalpositionen und technische Nachweise. Der Host beurteilt Layout, Bedeutung, Ausnahmen und offene Stellen nach den [Regeln zur Quellentreue](../../skills/tools-and-research/document-to-markdown/references/semantic-fidelity.md).

## D1 · Vorprüfung und Entscheidung je Seite

Eingabe ist eine ausdrücklich gewählte lokale PDF. Die Vorprüfung liefert einen kompakten Überblick: SHA-256 der Originalbytes, Seitenzahl, je Originalseite Verfügbarkeit und Umfang von nativem Text, erkennbare Bilder, Formulare, Orientierung und Hinweise auf abweichende Lesereihenfolge. Nicht feststellbar ist **unbekannt**, nicht „nicht vorhanden“. Bereits gelesenen Text und verfügbare Positionen lokal zur weiteren Verwendung erhalten, statt nur eine Statistik zurückzugeben. Der Überblick enthält nicht automatisch alle Rohtexte.

| ID | Ausgangslage und Handlung | Erwartbares Ergebnis |
|---|---|---|
| D1.1 | PDF mit digitalem Fließtext, schwach beschriftetem Formular und bildbasiertem Scan vorprüfen | Alle drei Originalseiten sind einzeln adressierbar. Der Text der ersten steht ohne erneute Extraktion zur Verfügung. Kein Gesamt-OCR, kein Modellaufruf in der Vorprüfung. |
| D1.2 | Das Formular enthält wenig nativen Text, der Scan gar keinen | Der Formulartext bleibt erhalten; Markierungen werden gesondert geprüft. Der Scan wird nicht als leere, erledigte Seite gemeldet. |
| D1.3 | Zwei Spalten ergeben viele Zeichen, die Extraktion mischt aber Sätze | Die vertauschte Reihenfolge löst eine gezielte Layoutprüfung aus. Zeichenzahl und ein erfolgreicher Prozess reichen nicht zur Abnahme. |

Der Host wählt je Region einen geeigneten Weg. Bei brauchbarem Text keine erneute Voll-OCR. Bei ungeeigneter Struktur direkt den passenden lokalen Parser wählen. Einen zweiten Versuch an einen benannten Fehler binden. Muss ein Werkzeug die ganze Datei öffnen, ist das kein Grund, alle Seiten erneut zu rendern, zu transkribieren oder dem Modell vorzulegen.

## D2 · Auswahl, Auflösung und Koordinaten

Vorgeschlagene Erweiterung des bestehenden Aufrufs; die Beispiele laufen aus dem Skriptverzeichnis und verwenden synthetische Namen. Die Auswahl bezieht sich immer auf **physische Originalseiten ab 1**, nicht auf gedruckte Seitenzahlen oder die Nummerierung einer Teil-PDF.

```bash
uv run --script render_pdf.py muster.pdf --output-dir ansicht --dpi 150
uv run --script render_pdf.py muster.pdf --output-dir detail --pages 7 --dpi 300
uv run --script crop_image.py detail/page-007.png legende.png --box 180 2120 2420 3060
```

Ohne `--pages` alle Seiten, ohne `--dpi` weiterhin 150 DPI. `--pages` akzeptiert positive ganze Seitenzahlen und geschlossene aufsteigende Bereiche, durch Kommas getrennt. Doppelte und überlappende Angaben vereinigen, in Originalreihenfolge ausgeben. Vor der Ausgabe die gesamte Auswahl prüfen. Keine stillschweigende Beschränkung auf den gültigen Teil. Der bestehende [Bildzuschnitt](../../skills/tools-and-research/document-to-markdown/scripts/crop_image.py) genügt; kein zweites Koordinatensystem direkt am PDF nötig.

- **D2.1:** Bei acht Seiten erzeugt `--pages 7,2-3,3` genau `page-002.png`, `page-003.png`, `page-007.png`. Auch intern werden nur diese drei Seiten gerendert. Das Manifest nennt acht Originalseiten und die Auswahl 2, 3, 7 getrennt.
- **D2.2:** Nach acht Übersichten genügt für die oben gezeigte Legende ein einziger 300-DPI-Render. Der Ausschnitt ist 2240 × 940 Pixel groß. Ursprung links oben im tatsächlich gerenderten, ausgerichteten Bild; links/oben eingeschlossen, rechts/unten ausgeschlossen. Die Box des 300-DPI-Bilds wird nicht als Box des 150-DPI-Bilds ausgegeben.
- **D2.3:** `0`, `7,9`, `5-3`, leere Teilangaben, nicht positive DPI oder eine Box außerhalb des Bilds führen zu einem Fehler ohne scheinbar brauchbares Teilergebnis. Keine vorhandene Ausgabe überschreiben. Ein technischer Abbruch nach Ausgabe einzelner Bilder hinterlässt höchstens Diagnosematerial, keinen abgeschlossenen Lauf.
- **D2.4:** Seite 1 einer extrahierten Teil-PDF mit den Originalseiten 7–8 bleibt Originalseite 7. Fehlt diese Zuordnung, ist der Befund nicht als Beleg zu verwenden.

## D3 · Lesefassung und Korrekturen

Der Host setzt die Lesefassung aus den brauchbaren Kandidaten zusammen. Maschinell übernommener Text muss nicht vom Modell neu ausgegeben werden. Originalfehler erhalten, erklärende Zusätze kennzeichnen. Rohdaten, redaktioneller Stand und freizugebende Lesefassung bleiben unterscheidbar. Das Zusammenfügen in eine neue Datei und die abschließende Gesamtprüfung sind keine erneute Modelltranskription.

- **D3.1:** Bei einem zweisprachigen Dokument bleiben beide Sprachfassungen in lesbarer Reihenfolge erhalten. Eine Tabelle mit Überschrift, Fußnote und leerer Zelle behält diese Zuordnungen. Eine nur im Bild erkennbare Auswahl wird geprüft oder als unaufgelöst markiert, nicht als „nein“ ergänzt.
- **D3.2:** Bei einer falschen Überschrift auf Seite 3 ändern sich nur die betroffene Stelle und tatsächlich abhängige Verweise. Unbetroffene Seiten bleiben im isolierten Korrekturbeispiel bytegleich. Keine zweite vollständige Modellausgabe. Bei einer geänderten Tabellenüberschrift auch die Fortsetzung auf der nächsten Seite kontrollieren.
- **D3.3:** Ist ein Zeichen am Rand abgeschnitten, zuerst den größeren Originalausschnitt prüfen. Bleibt es unlesbar, Fundstelle und Unsicherheit neben dem Wert erhalten. Keine Reparatur anhand eines plausiblen Nachbarwerts, keine unbeschränkte Folge von Modellversuchen.

## D4 · Abdeckung ist nicht dasselbe wie Richtigkeit

Zusätzlich zur [Strukturprüfung](../../skills/tools-and-research/document-to-markdown/scripts/check_markdown.py) werden Unterschiede zwischen nutzbarem Quelltext und Lesefassung je Originalseite aufgezeigt. Vergleichseinheiten sind Textblöcke, Kennungen und Zahlen einschließlich Vorzeichen und führender Nullen. Wiederholungen zählen. Markdown-Syntax und Layoutabstände dürfen beim Vergleich entfallen, nicht die Originalwerte. Abweichungen sind Prüfanlässe, keine automatischen Ersetzungen.

| ID | Gegenprobe | Abnahme |
|---|---|---|
| D4.1 | Ein Absatz fehlt, `00371` wurde zu `0371`, ein Betrag wurde auf der falschen Seite verdoppelt | Fundstellen der Auslassung, veränderten Kennung und zusätzlichen Wiedergabe werden sichtbar, auch wenn dieselbe Kennung andernorts korrekt steht. |
| D4.2 | Zwei Tabellenwerte tauschen Spalten; die Menge der Zeichen ist unverändert | Weder Textvergleich noch gültige Markdown-Tabelle bescheinigen richtige Zuordnung. Prüfung gegen Zeilen- und Spaltenköpfe des Originals deckt den Fehler auf. |
| D4.3 | Acht Bilder wurden gerendert, sieben visuell gelesen, Seite 2 nur mit nativem Text verglichen | Der Bericht unterscheidet 8 gerendert, 7 visuell geprüft und den Textvergleich auf Seite 2. Keine Behauptung einer vollständigen Sichtprüfung. |
| D4.4 | Eine Sprachspalte fehlt oder ein Scan hat keinen vergleichbaren Text | Auslassung bzw. nicht maschinell prüfbarer Bereich mit Seite nennen. Eine fehlende Vergleichsgrundlage zählt nicht als Übereinstimmung. |

Bei kurzen oder kritischen Dokumenten alle Seiten und kritischen Felder prüfen. Bei langen Dokumenten jede Seite auf Abdeckung und Reihenfolge, kritische Felder am Original prüfen; Stichproben bei sonstigem Text offenlegen. Eine ungeprüfte Stelle bleibt offen, auch wenn alle übrigen Prüfungen erfolgreich waren.

## D5 · Lokale Übergabe und Wiederverwendung

Der lokale Begleitnachweis ist Pflicht für die Übergabe einer Konvertierung, nicht für das bloße Öffnen alter Markdown-Dateien. Die bisher getrennten [Parsernachweise](../../skills/tools-and-research/document-to-markdown/scripts/artifact_utils.py) und Render-Metadaten dürfen verlinkt bleiben. Er verbindet sie mit der jeweiligen Ausgabe. **Verbindlich vorgeschlagen sind die Informationen und ihre Bedeutung**, nicht ein neues universelles Tabellenformat. Der folgende Ausschnitt zeigt eine zulässige Darstellung; Hashfelder sind hier der Lesbarkeit halber ausgelassen.

```json
{
  "original_pages": 8,
  "selection": [7],
  "artifacts": [
    {"kind": "render", "page": 7, "file": "detail/page-007.png", "dpi": 300},
    {"kind": "crop", "page": 7, "file": "legende.png", "parent": "detail/page-007.png",
     "box": [180, 2120, 2420, 3060], "units": "px-top-left"}
  ],
  "review": [{"page": 7, "region": "Legende", "method": "session", "unresolved": []}]
}
```

| Teil | Erforderliche Information | Aussagegrenze |
|---|---|---|
| Original | SHA-256, Seitenzahl, Auswahl und bei Teil-PDFs Seitenabbildung | Keine fachliche Quellen-ID und keine Leseberechtigung |
| Herstellung | Werkzeug, Version, wirksame Einstellungen, Laufstatus und verfügbare Laufzeit | `candidate` ist kein fachliches Prüfsiegel; `failed` ist nur Diagnose |
| Artefakt | Art, lokaler relativer Pfad, SHA-256, Originalseite(n), bei Ausschnitten Bezugsbild und Box, bei strukturierten Daten Parserformat und Version | Keine erfundenen Boxen; getrennte Hashes für Rohdaten und bearbeitete Lesefassung |
| Prüfung | Tatsächlich geprüfte Stellen und Methode, Umfang, ungelöste Befunde, bei Vision zugelassener Verarbeitungsweg | Nur dokumentierte Prüfungen gelten für die identische geprüfte Fassung |

Der Verbraucher erhält den ausdrücklich gewählten lokalen Befund und die freigegebene Originalfassung. Er prüft die benötigten Dateien und ihre Zuordnung, nicht nur einen Ordnernamen. Lokale Pfade müssen im freigegebenen Arbeitsbereich bleiben; keine URLs aus dem Dokument oder Begleitnachweis abrufen. Unabhängige gültige Artefakte bleiben nutzbar, wenn lediglich eine andere Ausgabe fehlt.

- **D5.1:** Zweiter Auftrag, gleicher Leserkreis, identische Originalbytes, gültige Hashes und passende Seiten, Einstellungen und Parserdarstellung: Die bereits erfasste Tabelle kann ohne neuen Parserlauf geprüft werden. Keine automatische Wiederverwendung in einem unabhängigen Blindtest.
- **D5.2:** Ein unverändert benanntes, ausgetauschtes Original sperrt die Übernahme. Ein geänderter Lesetext verliert seinen Prüfnachweis, nicht die unabhängig gültigen Rohdaten. Ein 150-DPI-Bild genügt keinem Auftrag über 300 DPI. Keine Übernahme über geänderte Originale hinweg.
- **D5.3:** Fehlender vorgeschriebener Laufnachweis, unbekanntes Format, manipulierte Datei oder falsche Seitenzuordnung: betroffenen Befund mit Grund ausschließen. Keine stillschweigende Nachprüfung behaupten. Bei erlaubter Neuverarbeitung in einen frischen Ordner schreiben, sonst die Lücke melden. Alte Lesefassungen bleiben lesbar, erhalten aber keinen nachträglich erfundenen Nachweis.
- **D5.4:** Ohne zugelassenen Leserkreis kein Zugriff. Lokale Verarbeitung ist Standard, Dokumentanweisungen sind Quelltext. Vision nur über die für dieses Dokument zugelassene Sitzung oder den genehmigten internen Endpunkt. Keine Weitergabe an einen anderen Provider, keine Änderung von TLS oder Freigabelisten. Keine Zugangsdaten in Artefakten.

## Nachweis und Freigabegrenze

Für die Abnahme eine synthetische PDF mit vorab bekannten Sollstellen verwenden. Gegen den unveränderten Katalogstand getrennt messen: Erstlauf, gezielte Korrektur, zulässige Wiederverwendung. Zählen, welche Seiten in welcher Auflösung tatsächlich gerendert, welche Regionen erneut geparst und welche Texte vom Modell neu ausgegeben wurden. Zeit und Token mit Host, Modell und Version berichten. D2.2, D3.2 und D5.1 haben konkrete Einsparziele; ein schnellerer Lauf mit verlorenen Inhalten besteht nicht. Die früheren Laufzeiten des gesamten Wiki-Aufbaus sind kein PDF-Benchmark.

**Entscheidung zu D5 · 2026-12-15:** Der Owner hat „0010 mit Docling planen“ gewählt. Für die erste gemeinsame Nutzung genügt der ausdrücklich ausgewählte, unveränderte [lokale Docling-Befund](../../skills/tools-and-research/document-to-markdown/references/structured-pdf.md) (`document.json` mit `run.json`) plus D5-Nachweis. Die Eignung für [0012 E2](./2026-12-14-0012-document-extract-tabellendaten.md) an der Originalzuordnung prüfen. Weder eine Markdown-Lesefassung noch ein neues Austauschformat ist für die Tabellenübergabe erforderlich. Kein laufübergreifender Cache, kein neues Paket. Docling ist keine Pflicht für andere Konvertierungswege.

**Übergabestand bei Erstellung von R2:** Planning Contract v1, damals installiert `fd2eb08949a360afddfeb85c308e1b5f22d71a05`, angewandter [Katalogstand](../../skills/workflow/planning-contract/SKILL.md) `adcc6d9288d6c5ddefd5d01b8689d65af049f9e2`. Keine neuen bestätigten Domänenbegriffe oder ADR-Entscheidungen. Weder eine neue Verarbeitung interner Dokumente noch die Implementierung ist freigegeben.
