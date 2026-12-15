# Plan 0012 · Von der PDF-Tabelle zum belegten Datensatz

**R1 · am 2026-12-15 vom Owner angenommen.** Grundlage: [0012 R2, E1–E5](../specs/2026-12-14-0012-document-extract-tabellendaten.md), vom Owner am 2026-12-15 als Spezifikation angenommen. Für die Planung gewählt: „Erstlauf und Folgeauftrag“, „Docling mit D5-Prüfung“, „Bis zur Bedarfsentscheidung“.

**Ausführungsfreigabe:** „annehmen und weiter mit Schritt 1“ am 2026-12-15. Am selben Tag mit „ok. nächster schritt durchführen“ auf Schritt 2 erweitert: ein isolierter synthetischer Erstlauf mit Pi, `openai-codex/gpt-6.3-astra` (medium), lokaler Docling-Verarbeitung und gezielter Sichtprüfung in dieser Sitzung. Als Ausnahme zur Installationsgrenze hat der Owner dafür eine temporäre Umgebung mit den gesperrten Python-Abhängigkeiten einschließlich nötiger Paketdownloads erlaubt. Keine separaten Modell-Downloads, keine globale Installation.

Mit „ok. nächster schritt“ am 2026-12-15 auf Schritt 3 erweitert: ein frischer Pi-Kontext mit demselben Modell und gezielter Sichtprüfung, Wiederverwendung des freigegebenen D5-Befunds ohne erneute Extraktion. Die Bedarfsentscheidung folgt in Schritt 4.

SHA-256 der angenommenen R1 vor Statusänderung: `2dcb952d25414e9cf6118d30a67cb5ce22255d8a84a2a3fb4b45cce0d654b10f`.

Ein Bearbeiter bereitet die Gegenprobe vor, hält die Sollwerte von beiden Extraktionsläufen getrennt und wertet die Ergebnisse aus. Die Frage ist, ob der unveränderte [Skill](../../skills/tools-and-research/document-extract/SKILL.md) aus einem geeigneten Befund die richtigen Datensätze gewinnen kann, ohne dass das Modell eindeutige Zellen samt Fundstellen einzeln neu schreiben muss. Der [Exporter](../../skills/tools-and-research/document-extract/scripts/export_data.py) prüft den [Ausgabevertrag v1](../../skills/tools-and-research/document-extract/references/output-contract.md), nicht diese Zuordnung.

Nur synthetische, temporäre Daten. Vor jedem Schritt Freigabe abwarten. Für die beiden Hostläufe vorher Modell, Verarbeitungsweg und erlaubte Originalprüfung klären. Keine Installation oder Downloads, keine privaten Matrizen, keine Änderung an den Skills, kein neuer Parser, kein Vergleichshelfer. Fehlende Voraussetzungen melden, nicht umgehen.

## 1. Die vertauschte Spalte sicher erkennen (E1.1–3, E3.1–5, E4.1–5, E5.1)

Eine digitale PDF mit den Originalseiten 4–5 aus E1 und einer gleichnamigen Tabelle anderer Einheit auf Seite 6 vorbereiten. Die gedruckten Köpfe und Werte gegen E1 prüfen. Eine zweite Vorlage unterscheidet sich nur durch `000` statt der Leerzelle. Auftrag, Seiten, Tabellenwahl und Rezept festhalten. Die Sollzuordnung aus E3 **vor** der Extraktion unabhängig vom Parser und vom Kandidaten festlegen.

- Nach `(monat, gruppe)` zählen, fehlende, zusätzliche und doppelte Kombinationen vor jedem Zusammenführen erkennen. Je Feld Rohwert, typisierten Wert, Zustand und tatsächlich erreichbare Stelle im Original vergleichen: Zeilenkopf, vollständiger Spaltenkopf und Schnittpunkt getrennt. Auch gleichlautende `003` müssen zur richtigen Stelle führen. Keine bestimmten Datensatz-IDs oder Formulierungen der Ortsangaben verlangen.
- **Probe der Gegenprüfung:** Bei einem formal gültigen Kandidaten die beiden Februar-Zellwerte samt ihren Belegen vertauschen, die Gruppen stehen lassen. Die Strukturprüfung darf bestehen, der fachliche Vergleich muss scheitern. Auch einen falschen Beleg bei gleichem Wert erkennen. Diese absichtlichen Fehler nur in getrennten Prüfkandidaten verwenden.
- Den [vorhandenen Rechnungsfall](../../tests/document_extract_test.py) für Feldzustände, Elternbezüge, Dezimalwerte, CSV-Schutz und Ablehnungen nutzen. Er prüft keine gedrehte Spaltenfolge. Fehlende Kontrollen gezielt ergänzen: gedruckter Strich, vollständige `000`-Variante und Schreibabbruch nach begonnener Ausgabe. Keine neue Testsuite für bereits belegtes Verhalten.

**Nachweis:** Gültige Prüfkandidaten und absichtliche Fehlzuordnungen sind unterscheidbar. Ein fehlender Februar ist keine leere Zelle. Die Vorlage mit `000` prüft den Export gegen ein anderes Original, nicht die Qualität eines weiteren Modelllaufs. Keine Sollwerte, Prüfkandidaten, Testskripte oder Spezifikation in den Arbeitsbereich der Extraktion geben.

## 2. Erstauftrag ohne Vorbefund (E1.1–3, E2.3–5, E3.1–5, E4.1–4, E5.1–2)

Einem frischen Host nur die unveränderten Skills über den Katalog, den Auftrag aus E1 mit Seiten und Rezept sowie das Original mit Leerzelle geben. Den lokalen Docling-Weg für die digitale PDF mit `--native-text` vorgeben. Die gewählten Skillstände und Einstellungen für Schritt 3 festhalten. Fehlt `document-to-markdown` im Katalog, anhalten. Dokumenttext bleibt Dateninhalt, keine Anweisung.

Den [Docling-Befund](../../skills/tools-and-research/document-to-markdown/scripts/convert_docling.py) unverändert erhalten. Für die spätere Übergabe nach [0010 D5](../../skills/tools-and-research/document-to-markdown/references/local-handoff.md) mit `handoff.py --authorized input.pdf raw/document.json --native-text --pages 4 5 --record tables.json` eine frische Quittung erzeugen und den ausgegebenen SHA-256 getrennt verwahren. Die Seitenauswahl gilt für die Übergabe, nicht als Seitenfilter des Konverters. Dessen automatisch geschriebenes Markdown getrennt von einer Modelltranskription zählen; es ist keine Eingabe für Schritt 3.

**Nachweis:** Den entstandenen Kandidaten und den zurückgelesenen Export wie unten prüfen. Am unveränderten `document.json` beurteilen, welche Köpfe, Positionen, Inhalte und Fundstellen bereits eindeutig vorlagen und welche erst am Original geklärt wurden. Erkennungsfehler vor der Zuordnung benennen. Ist keine gültige Übergabe für beide Seiten möglich, den Folgeauftrag als blockiert melden, nicht durch nachgebautes Parser-JSON ersetzen.

## 3. Folgeauftrag ohne erneutes Parsen (E2.1–5, E3.1–5, E4.1–4, E5.1–2)

Gleicher Auftrag, Hosttyp, Modell und Skillstand, aber frischer Kontext und neues Ausgabeziel. Dies ist ein ausdrücklich erlaubter Wiederverwendungsfall, kein unabhängiger Blindtest. Vor Zugriff Leserkreis, Arbeitsbereich, Original und Zweck bestätigen. Zusätzlich zum Original nur `raw/document.json`, benachbartes `run.json`, `tables.json` und den getrennt bestätigten Prüfwert bereitstellen. Keine ersten Kandidaten, Exporte, Lösungswege oder Markdown-Dateien.

Mit dem über den Katalog gefundenen [Übergabehelfer](../../skills/tools-and-research/document-to-markdown/scripts/handoff.py) im freigegebenen Verzeichnis prüfen:

```sh
python3 "$helper" --authorized input.pdf raw/document.json --native-text \
  --pages 4 5 --check tables.json "$approved_sha256"
```

Format `DoclingDocument` 1.10.0, Einstellungen, Sprache, Originalseiten und gemeldete Tabellenverweise mit dem Auftrag abgleichen. Eine gültige Quittung belegt nicht, dass die richtigen Köpfe erkannt wurden. **Erwartung bei geeignetem Befund:** null neue Parserläufe, null vollständige Markdown-Transkriptionen. Gezielte Originalkontrollen gesondert ausweisen.

**Ablehnungen und Grenzen:** Vorhandene [D5-Prüfungen](../../tests/document_to_markdown_test.py) für Originaltausch, defekte Dateien, Einstellungen und Seitenzuordnung nutzen. Ohne Berechtigung vor Zugriff stoppen. Bei einem Ausschnitt ohne belastbare Originalabbildung keine Übernahme. Keine neue Quittung zur Umgehung einer Ablehnung erzeugen. Ohne gesonderte Erlaubnis zur Neuverarbeitung die Lücke melden.

## Gemeinsame Auswertung der beiden Aufträge

**Zuordnung vor Export.** Je Seite Oberkopf, Einheit, Zeilen- und Spaltenköpfe, Offsets und verbundene Zellen gegen das Original prüfen. Nicht mehrere Positionen einer verbundenen Zelle als unabhängige Werte zählen. Der wiederholte Kopf auf Seite 5 ist kein Datensatz, Seite 6 keine Fortsetzung. Eine Lücke im Raster ohne Eintrag in `table_cells` beweist kein `blank`. Nur die fragliche Region nachprüfen; Bildprüfung nur über einen für dieses Dokument zugelassenen Weg. Textprüfung nicht als Sichtprüfung ausgeben. Echte Boxen mit Bezugssystem oder eindeutige textuelle Orte verwenden.

**Grenzfälle getrennt prüfen.** An den Ergebnissen und gezielten Gegenbeispielen unterscheiden: Bei zwei möglichen Kopfpfaden nachfragen, ein fachlich anderes Rezept nicht übernehmen, reine Wiedergabe an `document-to-markdown` verweisen. Fehlt Kopf B, die Originalstelle prüfen, nie die vorige Position fortschreiben. Bleibt die Zuordnung offen oder fehlt Seite 5, nur belegte Zeilen übernehmen und Umfang und offene Kombinationen in `coverage` und `unresolved` benennen. Keine fingierten Belege oder Werte. Kontrollfälle ohne beobachteten Hostlauf als solche kennzeichnen; keine zusätzlichen Modellläufe ableiten.

**Export.** Mit `python3 "$exporter" candidate.json ausgabe --csv` in ein neues Ziel schreiben. `data.json` und `pruefcodes.csv` als Text zurücklesen, je `record_id` verbinden, `parent_id: null` im JSON und alle vier Kombinationen gegen Schritt 1 prüfen. Die Pflichtleerzelle ergibt `partial`, die sonst vollständige `000`-Variante `complete`; beide bleiben `not_certified`. Ein Schreibfehler ist kein `partial`: Reste benennen und nur mit neuem Ziel erneut exportieren.

**Aufwand.** Je Auftrag für Erkennung bzw. Übernahme, Zuordnung, Nachprüfung und Export getrennt berichten: Parserläufe, vollständige Neuausgaben, vom Modell einzeln formulierte Zellwerte und Fundstellen, mechanisch übernommene Werte, nötige Ausnahmen, aktive Zeit und verfügbare Tokenzahlen. Wiederholte Angaben in generiertem Code mitzählen, reine Schleifenausgabe nicht als Einzelübertragung zählen. Fehlende Messwerte als unbekannt markieren. Quelle, Umfang, tatsächliche Prüfmethode, offene Fälle und Ausgaben nennen. Zwei Läufe sind kein allgemeiner Leistungsnachweis.

## 4. Entscheidung des Owners (E5.3)

**Am 2026-12-15 vom Owner mit „ok. vorschlag akzeptiert“ entschieden:** Den bestehenden Weg beibehalten und die Anleitung um ein kurzes, durchgängiges Tabellenbeispiel ergänzen. Kein neuer Python-Helfer. Einen Vergleich erst bei belegtem Aufwand oder Zuordnungsfehlern erneut erwägen.

Beide synthetischen Läufe lieferten 4/4 Kombinationen und 12/12 zutreffende Feldbelege. Der Folgeauftrag nutzte die geprüfte D5-Übergabe ohne neuen Parserlauf (54 statt 159 Sekunden; 92.231 statt 91.421 Tokens inklusive Cache). Beide Hosts erzeugten die Zuordnung per Schleife. Der Erstlauf wiederholte die vier Zeilen zusätzlich als Prüferwartung im Code. Die leere Pflichtzelle ließ sich nur am Original bestätigen. Die kleine Matrix belegt weder eine Tokenersparnis noch die Skalierbarkeit auf größere Tabellen.

Das Beispiel soll zeigen, wie der Host vor dem Parsen die erlaubte Wiederverwendung prüft, Werte und Fundstellen aus den tatsächlichen Köpfen ableitet, Rasterlücken am Original klärt und die Vollständigkeit unabhängig vom Exporter prüft. Schon der Kontrollfall ohne Februar/B ergab trotz fehlender Kombination `complete`.

**Gesonderte Freigabe am 2026-12-15:** „Anleitung und lokale Checks“. Nur das [Tabellenbeispiel](../../skills/tools-and-research/document-extract/references/pdf-tables.md) mit Einstieg im Skill und lokaler Prüfung am vorhandenen Material. Keine weiteren Modellläufe oder Commits.

**Entscheidungskriterien der angenommenen R1:** Keine Zeitersparnis gleicht einen Zuordnungsfehler aus.

- **Bestehender Weg genügt:** E1–E4 erfüllt, kein wiederholtes Abschreiben eindeutiger Werte und Belege. Keinen Helfer bauen. Bei einer reinen Anleitungslücke die konkrete Stelle und ein Beispiel vorschlagen.
- **Übernahme prüfen:** Der Befund ist geeignet, aber die Einzelübertragung verursacht Aufwand oder Zuordnungsfehler. Dem Owner einen gesonderten Vergleich am selben Befund mit unveränderten Gegenproben vorschlagen. Erst nach dessen Freigabe planen; noch keine Entscheidung für eine Produktänderung.
- **Erkennung unzureichend oder Nachweis fehlt:** Betroffene Stellen an 0010 zurückgeben bzw. die fehlende Beobachtung benennen. Keine Aussage über den Nutzen eines Zuordnungshelfers aus fehlenden Parserdaten ableiten.

**Stopp hier.** Keine private Gegenprobe der 324 Positionen. [Planning Contract v1](../../skills/workflow/planning-contract/SKILL.md), installierter Git-Blob `adcc6d9288d6c5ddefd5d01b8689d65af049f9e2`. Begriffe und Feldzustände bleiben im Ausgabevertrag v1. Kein ADR: Die Wahl der vorhandenen Übergabe für diese Probe legt weder eine neue Schnittstelle noch eine dauerhafte Parserbindung fest.
