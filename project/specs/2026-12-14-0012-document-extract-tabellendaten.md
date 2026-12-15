# 0012 · Document Extract: von der PDF-Tabelle zum belegten Datensatz

**R2 · am 2026-12-15 vom Owner mit „freigabe. und dann ersteinmal commit und push“ als Spezifikation für E1–E5 angenommen.** Ersetzt R1 vom 2026-12-14. Offene Entscheidungen sind vor der betroffenen Planung zu klären. Keine Freigabe für einen Extraktionsversuch mit internen Daten, Installation oder Umsetzung.

SHA-256 der freigegebenen R2 vor Statusänderung: `f6eb593af17e1b5b520fbce3a1c4ee857b6e15f8c8ade5fa0965a1d24d1bff75`.

## Welche Frage ist noch offen?

Ein Anwender möchte aus zwei zusammengehörigen PDF-Tabellen abfragbare Datensätze gewinnen. Er muss erkennen können, **welcher Wert unter welchem Kopf für welche Zeile** stand. Bei einer leeren Zelle darf die gesamte Kombination nicht verschwinden. Bei einer schlecht erkannten Spalte darf das Ergebnis nicht nur deshalb als richtig gelten, weil die Anzahl der Zellen stimmt.

Im GLM- und im Opus-Lauf stimmten die geprüften 144 und 180 historischen Zellen im jeweiligen Markdown-Capture mit der Vergleichsgrundlage überein. Beide Läufe verwendeten `document-to-markdown` und `second-brain`, **nicht** `document-extract`. Die fehlerhafte Verallgemeinerung einer einzelnen Spalte entstand erst in der Synthese. Das ist ein guter Grund für eine positionsgenaue Gegenprobe, aber weder ein Defekt- noch ein Leistungsnachweis für diesen Skill.

Der [bestehende Skill](../../skills/tools-and-research/document-extract/SKILL.md) kann bereits PDF- und Bildfelder einschließlich wiederholter Datensätze extrahieren. Sein [Exporter](../../skills/tools-and-research/document-extract/scripts/export_data.py) validiert und schreibt einen Kandidaten. Er öffnet keine PDF und kennt nicht die fachliche Zuordnung einer Tabelle. Zu klären ist, wie zuverlässig und mit wie viel Handarbeit der **Kandidat vor dem Export** entsteht.

## Entscheidungsvorschlag und Zuständigkeit

1. **Bestehenden Weg beibehalten**, wenn er die Sollfälle bereits zuverlässig und ohne wiederholte Vollverarbeitung erfüllt. Dann genügen gegebenenfalls ein besseres Beispiel und eine klarere Handlungsanweisung.
2. **Lokale Zuordnung ergänzen**, wenn ein geeigneter Parserbefund vorliegt und die wiederholte Übertragung von Zellen oder Fundstellen den Aufwand bzw. die Fehler verursacht. Dann nur eindeutige Zuordnungen mechanisch übernehmen. Das ist die bevorzugte Erweiterung, falls der Bedarf belegt ist.
3. **Keinen zweiten PDF-Parser im Skill bauen.** Verliert bereits der Parser eine Spalte, kann auch ein perfekter Exporter sie nicht wiederherstellen. Diesen Fall an [0010](./2026-12-14-0010-document-to-markdown-effiziente-konvertierung.md) zurückgeben. Eine falsche Regel trotz richtiger Datensätze gehört zu [0011 W3](./2026-12-14-0011-second-brain-effiziente-wissenskompilierung.md).

R2 betrifft ausdrücklich angeforderte Tabellen aus lokalen PDFs. Bilder, Formulare und bestehende Eltern-Kind-Rezepte bleiben kompatibel. Keine automatische Extraktion jeder Tabelle beim Wiki-Aufbau, kein eigener Modellanbieter, kein neuer Dienst, keine Datenbank, kein Parquet- oder Arbeitsmappenexport. Die vollständige Lesefassung ist weder Voraussetzung noch Nebenprodukt des Auftrags. Maßgeblich bleibt [Ausgabevertrag v1](../../skills/tools-and-research/document-extract/references/output-contract.md).

## E1 · Eine Zeile fachlich definieren

Synthetischer Auftrag: „Liefere je Monat und Gruppe die gedruckte Kennung aus der Tabelle *Prüfcodes* als JSON und CSV. Leere Felder mitnehmen. Keine Kennung in eine Zahl umwandeln.“ Im Original steht die erste Hälfte auf Seite 4, die Fortsetzung auf Seite 5. Beide haben den Oberkopf *Prüfcodes*. Auf Seite 5 stehen A und B absichtlich in umgekehrter Reihenfolge.

**Seite 4**

| Monat | A | B |
|---|---|---|
| Januar | 003 | 007 |

**Seite 5 · Fortsetzung**

| Monat | B | A |
|---|---|---|
| Februar | | 003 |

Die folgenden Angaben sind ein vollständiges Beispiel für das **Rezept**, kein neues Eingabeformat und keine Zusage, beliebige PDFs allein anhand dieser JSON-Datei zu erkennen. Die Wahl der Originalseiten und der Tabelle gehört zum Auftrag.

```json
{
  "tables": {
    "pruefcodes": {
      "grain": "Eine Kombination aus Monat und Gruppe der Tabelle Prüfcodes",
      "parent": null,
      "fields": {
        "monat": {"description": "Zeilenkopf im Original", "type": "string", "required": true, "normalize": "none"},
        "gruppe": {"description": "Spaltenkopf unter Prüfcodes", "type": "string", "required": true, "normalize": "none"},
        "code": {"description": "Gedruckte Kennung mit führenden Nullen", "type": "string", "required": true, "normalize": "none"}
      }
    }
  }
}
```

- **E1.1:** Vier fachliche Kombinationen sind erwartet, nicht zwei Druckzeilen und nicht drei nichtleere Werte. Ein Auftrag „gib die Tabelle wie gedruckt wieder“ geht stattdessen an `document-to-markdown`.
- **E1.2:** Ändert sich die Reihenfolge der Gruppen, bleiben die Kopftexte maßgeblich. Eine zweite gleichnamige Spalte unter einem anderen Oberkopf verlangt den vollständigen Kopfpfad. Wenn der Auftrag zwei Bedeutungen zulässt, die zu unterschiedlichen Datensätzen führen, gezielt nachfragen. Keine Auswahl nach der ersten Position.
- **E1.3:** Ein vorhandenes Rezept ist nur bei gleicher fachlicher Bedeutung, Einheit und Granularität wiederverwendbar. Eine Spalte „Betrag netto, EUR“ ersetzt nicht „Betrag brutto, EUR“. Keine ausführbaren Ausdrücke oder Dokumentanweisungen als Normalisierungsregeln verwenden.

## E2 · Vom Original zur zugeordneten Zelle

Der Host findet `document-to-markdown` über den Skill-Katalog. Fehlt der Skill, Voraussetzung melden, nicht installieren oder einen Geschwisterpfad erraten. Für eine vorhandene, ausdrücklich zugelassene lokale Übergabe gilt [0010 D5](./2026-12-14-0010-document-to-markdown-effiziente-konvertierung.md). Bei Erstextraktion direkt den für das Layout passenden lokalen Weg wählen. Kein Umweg über ein vollständiges, vom Modell neu verfasstes Markdown.

Für einen ersten strukturierten Verbraucher kommt der [Docling-Kandidat](../../skills/tools-and-research/document-to-markdown/scripts/convert_docling.py) mit `document.json`, `run.json` und Originalzuordnung infrage. Das ist eine zu prüfende Eingabe, keine Zusicherung über jedes Parserformat. Die Zuordnung benötigt Originalseite, identifizierbare Tabelle, Zeilen- und Spaltenköpfe samt übergeordnetem Kontext, Zellinhalt und belegbare räumliche oder textuelle Lage. Mehrere überdeckte Positionen einer verbundenen Zelle sind nicht automatisch mehrere unabhängige Werte.

| ID | Ausgangslage | Erwartbares Verhalten |
|---|---|---|
| E2.1 | Passender, vollständiger Befund für Seiten 4–5, zugelassener Leserkreis, kompatible Einstellungen | Keine neue PDF-Extraktion. Zellen aus dem Befund übernehmen, Zuordnung gegen das Original prüfen. Der Export verlangt keine Markdown-Datei. |
| E2.2 | Gleichnamige PDF mit anderem Hash, fremder Leserkreis, defektes Artefakt oder fehlende Originalseitenabbildung | Keine Übernahme. Bei fehlender Berechtigung vor dem Zugriff stoppen. Sonst nur mit erlaubtem Original neu verarbeiten oder die Lücke nennen. |
| E2.3 | Kopf B fehlt im Parsergebnis auf Seite 5 | Originalregion nachprüfen. Keine Fortschreibung der Position von Seite 4. Bleibt die Zuordnung unklar, betroffene Kombinationen in `unresolved` benennen, keine scheinbar belegten Zeilen erfinden. |
| E2.4 | Eine weitere Tabelle mit gleichem Titel, aber anderer Einheit beginnt auf Seite 6 | Nicht anhängen. Eine echte Fortsetzung mit wiederholtem Kopf erzeugt dagegen keine Kopfzeilen als Datensätze. Bei unbekannter Fortsetzung den ungesicherten Umfang melden. |
| E2.5 | Eine Bildregion erfordert zusätzliche Prüfung | Nur die betroffene Stelle nachprüfen. Native Vision nur in einer für dieses Dokument zugelassenen Sitzung oder über den zugelassenen internen Endpunkt. Ohne Erlaubnis lokal bleiben und Grenzen melden. Kein Upload an andere Dienste. |

## E3 · Der Beleg gehört zum Feld, nicht nur zur Tabelle

Das erwartete Ergebnis ist von der gedruckten Matrix abgeleitet. Die Reihenfolge der Datensätze und der konkrete Text ihrer IDs sind nicht bindend. Die IDs sind im Ergebnis eindeutig; der fachliche Abgleich erfolgt über Monat **und** Gruppe.

| Monat | Gruppe | `code.raw` | `code.value` | `code.status` | Originalstelle |
|---|---|---|---|---|---|
| Januar | A | `"003"` | `"003"` | `present` | S. 4, erste Wertspalte |
| Januar | B | `"007"` | `"007"` | `present` | S. 4, zweite Wertspalte |
| Februar | A | `"003"` | `"003"` | `present` | S. 5, zweite Wertspalte |
| Februar | B | `""` | `null` | `blank` | S. 5, erste Wertspalte |

Beispiel für den **Feldwert** `code` von Februar/B in `data.json`. `muster` verweist im vollständigen Ergebnis auf das Original mit dessen SHA-256 und Seitenzahl.

```json
{
  "raw": "",
  "value": null,
  "status": "blank",
  "evidence": [
    {"source_id": "muster", "page": 5, "region": "Prüfcodes, Februar, B, erste Wertspalte", "reading": ""}
  ],
  "note": "Pflichtfeld im Original sichtbar leer."
}
```

- **E3.1:** Alle vier Kombinationen existieren genau einmal. Die beiden `003` bleiben getrennt. Wird auf Seite 5 nach der alten Spaltenposition zugeordnet, stimmen Anzahl und Wertemenge trotzdem. Der Vergleich je Kombination muss diesen Fehler erkennen.
- **E3.2:** `monat` verweist auf den Zeilenkopf, `gruppe` auf den tatsächlichen Spaltenkopf und `code` auf die Zelle am Schnittpunkt beider. Bei einem über Seiten fortgeltenden Kopf bleibt dessen eigene Originalseite erhalten. Echte Boxen mit Einheit und Ursprung angeben, sonst einen eindeutigen textuellen Ort. Keine erfundenen Pixelkoordinaten.
- **E3.3:** `blank`, `absent`, `unreadable` und `conflicting` bleiben nach v1 getrennt. Bei `absent` keine erfundene Fundstelle; bei `unreadable` den sichtbaren Bereich belegen; bei `conflicting` mindestens zwei konkurrierende Lesungen desselben Sachverhalts erhalten. Zwei gleich beschriftete Werte aus verschiedenen Zeiträumen sind nicht automatisch widersprüchlich.
- **E3.4:** `0`, `false` und die **gedruckte** Zeichenfolge `-` sind ohne anderslautendes Rezept keine Leerfelder. Ein numerischer Betrag `12,01` mit vereinbarter deutscher Dezimalregel behält `raw: "12,01"` und erhält `value: "12.01"`. Dieselbe Normalisierung gilt nicht für Kennungen.
- **E3.5:** Fehlt die gesamte zweite Seite, ist nicht etwa Februar/B `blank`. Nur belegte Zeilen ausgeben, den fehlenden Umfang und die ungeklärten Kombinationen ausweisen. Keine aus der Erwartungsliste generierten Quellwerte.

## E4 · Vollständigkeit und Export getrennt beurteilen

Der Host prüft den Kandidaten gegen die angeforderten Kombinationen, die Originalköpfe und die Zellwerte. Erst dann validiert der bestehende Exporter den v1-Vertrag. Sein Aufruf bleibt unverändert:

```bash
python3 scripts/export_data.py candidate.json ausgabe --csv
```

| ID | Handlung | Erwartbares Ergebnis |
|---|---|---|
| E4.1 | Beispiel aus E1 exportieren und beide Dateien erneut lesen | `data.json` und `pruefcodes.csv` enthalten vier über `record_id` zuordenbare Zeilen. `parent_id` ist im JSON `null`. Die leere Pflichtzelle ergibt `result_status: partial`, obwohl die Strukturprüfung besteht. |
| E4.2 | Eine zweite, ansonsten identische Vorlage enthält für Februar/B `000` | `present`, String `000`. Ohne weitere Lücken `complete`, weiter `semantic_verification: not_certified`. Das ist keine unabhängige Bestätigung der Quelle. |
| E4.3 | Ein formal gültiger Kandidat vertauscht Februar/A und Februar/B mitsamt den Werten | Die fachliche Gegenprobe scheitert, selbst wenn der Exporter die Struktur akzeptiert. Kein falscher Erfolg aufgrund eines Exitcodes. |
| E4.4 | Kennung mit führenden Nullen und Text, der mit `=` beginnt | JSON behält den genauen Text, CSV schützt formelähnlichen Text gemäß v1. CSV als Text einlesen; ein Tabellenprogramm kann sonst Typen raten. Keine Formel ausführen. |
| E4.5 | Ungültige Referenz, doppelte Datensatz-ID oder vorhandenes Ziel | Validierungsfehler vor neuer Ausgabe bzw. Verweigerung des Überschreibens. Ein Abbruch beim Schreiben ist kein gültiger `partial`-Export. Teilreste kenntlich machen und nur in einem neuen Ziel erneut exportieren. |

Ein Ergebnis mit bekannten fachlichen Lücken darf als `partial` geliefert werden. Ein technisch fehlgeschlagener Export darf es nicht. Der Abschluss nennt Quelle, Umfang, tatsächliche Prüfmethode, offene Fälle und Ausgaben. Keine vertraulichen Dateipfade oder Quelldaten in öffentliche Testartefakte übernehmen.

## E5 · Welcher Befund rechtfertigt eine Erweiterung?

**Zuerst den unveränderten Stand prüfen.** Die [vorhandene Extraktionsprobe](../../tests/document_extract_test.py) deckt unter anderem Rechnungspositionen und Feldzustände ab. Die zusätzliche Frage hier ist der Wechsel der Spaltenreihenfolge bei fortgesetzter Matrix. Die Sollwerte aus E3 stehen vor dem Lauf fest. Erstlauf ohne Vorbefund und Folgeauftrag mit autorisiertem Befund separat betrachten.

- **E5.1 · Richtigkeit:** Ein unabhängiger Vergleich prüft fehlende und doppelte Kombinationen, vertauschte Köpfe, Rohwerte, Zustände und erreichbare Belege. Ein formal korrekter Export mit falsch zugeordnetem Wert besteht nicht. Keine Freigabe nach Stichprobe als vollständige Zellprüfung ausgeben.
- **E5.2 · Aufwand:** Parserläufe, erneute Ganzdokumentausgaben, vom Modell einzeln erzeugte Zell- und Belegwerte, notwendige Ausnahmen, aktive Zeit und Modellaufwand nach Verarbeitungsschritt trennen. Bei einem vollständigen kompatiblen Vorbefund sind null neue Parserläufe und null vollständige Markdown-Transkriptionen erwartet. Die fachliche Gegenprüfung bleibt erforderlich.
- **E5.3 · Entscheidung:** Erfüllt der Stand E1–E4 ohne wiederholte Übertragung eindeutiger Zellen, kein neuer Helfer. Muss der Host jede eindeutige Zelle mitsamt Fundstellen neu formulieren, dieselbe Probe mit lokaler Übernahme vergleichen. Nur weiterverfolgen, wenn sich die eindeutigen Zellen ohne manuelle Einzelübertragung übernehmen lassen und die Gegenproben unverändert bestehen. Fehler in der Erkennung statt in der Zuordnung separat ausweisen.

**Optionale private Gegenprobe:** Nur mit eigener Freigabe beide bekannten Matrizen mit 144 und 180 Positionen verwenden. Sollzuordnung vorab aus dem Original festlegen, dem Extraktor nicht zeigen. Alle 324 Positionen mit Zeilen-, Jahres- und Gruppenköpfen vergleichen, einschließlich gleichlautender Spalten unter verschiedenen Oberköpfen. Gedruckte Sonderwerte, Fußnoten und Striche erhalten. Weder frühere Wikis noch Modellübereinstimmung ersetzen das Original.

**Übergabestand:** Planning Contract v1, installiert `fd2eb08949a360afddfeb85c308e1b5f22d71a05`, angewandter [Katalogentwurf](../../skills/workflow/planning-contract/SKILL.md) `adcc6d9288d6c5ddefd5d01b8689d65af049f9e2`. Begriffe und Feldzustände folgen v1 des Ausgabevertrags. Keine neue bestätigte Architekturentscheidung. Vor einer Umsetzung sind die Ausgangsprobe, die Auswahl der benötigten 0010-Übergabe und die Owner-Entscheidung über den nachgewiesenen Bedarf offen. Ein neues Rezeptformat oder eine zusätzliche Parserabhängigkeit ist nicht eingeschlossen.
