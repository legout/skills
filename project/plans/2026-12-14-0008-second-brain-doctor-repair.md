# Plan 0008 · Altbestände prüfen und fassungsgenau migrieren

**R2 · 2026-12-14 · abgenommen.** Der Owner hat mit „abnahme und v0.8.0 vorbereiten“ die Umsetzung von D1–D4 einschließlich der ausgewählten Vereinfachungen S1, S2 und S4 angenommen. Die CLI-Proben in temporären Bundles und einem zweiten Git-Checkout bestanden. Die Wiederaufnahme wurde mit nachgestellten Zwischenständen geprüft, nicht durch Abbruch eines laufenden Prozesses. Keine reale Migration.

**Freigabeverlauf.** Owner: „Beide annehmen, nur doctor starten“. Zunächst nur Schritt 1; danach erweiterte der Owner die Ausführung mit „erst repair umsetzen inkl. review“ auf Schritte 2–4 einschließlich unabhängiger Prüfung. Anschließend nur Vereinfachungen vorschlagen. Freigegebener Text vor Statusänderung, SHA-256 `476004e897b3e52bff715dc6e2d971f71d7adf8011a6e63128bea961d4f6600c`. Ersetzt R1 vollständig. Quelle: [Spec 0008 R2, D1–D4 und Abnahme 1–4](../specs/2026-12-14-0008-second-brain-doctor-repair.md) und [ADR 0002 R2](../adr/0002-second-brain-ausdrueckliche-migration.md), am 2026-12-14 vom Owner mit „Alle drei freigeben“ für die Planung angenommen. [Altkette und Zwilling](../../CONTEXT.md) sind geklärt. Keine offene Architekturentscheidung für diesen Plan. Planning Contract v1, installierter Git-Blob `fd2eb08949a360afddfeb85c308e1b5f22d71a05`.

## Reihenfolge und Grenze

Ein Bearbeiter je Schritt, nacheinander (Schritte 2–4: frischer Pi-Builder über Orca), ausgehend von `v0.7.0` (`63657f3`), im [bestehenden Skill](../../skills/tools-and-research/second-brain/SKILL.md). `1 → 2 → (3 → 4)` vor [0009](./2026-12-14-0009-second-brain-wissenskompilierung.md). Diagnose und Probelauf sind einzeln prüfbar. Die Schritte 3 und 4 bilden **eine** Änderung: `--apply` erst anbieten, wenn alle Leser, Sicherung und Wiederaufnahme funktionieren. Kein veröffentlichbarer Zwischenstand mit halber Migration.

Python 3.9+, Standardbibliothek. Neue Logik liefert Daten oder `ValueError`; nur `cmd_*` und `main()` in der CLI geben aus oder beenden den Prozess. Gemeinsame Erkennung und Planbildung für Vorschau und Übernahme, keine zweite Import- oder Freigabelogik. Hilfe und passende References je Schritt mitführen. Kein Eingriff in Nutzerbestände, Git-Index, installierten Skill oder Paket.

Für die Nachweise zuerst passende Fälle in `scripts/sb_lib/selftest.py` suchen und schärfen, neue Risiken zuerst mit einem fehlschlagenden CLI-Fall zeigen. Nur temporäre Bundles mit synthetischen Originalen und von Hand bestimmten Sollwerten verwenden. Ein gemeinsames Beispiel nach Abnahme 1: drei lokale Ketten, vier Seiten mit lokalen Quellen, Log und eine zusätzliche Notiz. Varianten für Mischbestand, mehrere Fassungen und Freigabe getrennt halten.

## 1. Diagnose ohne Schreibzugriff (D1)

`doctor` in `scripts/sb.py` am Schreibpfad vorbei führen. In `sb_lib/maintenance.py` die Struktur- und Indexprüfungen für den lesenden Zugriff nutzen. Nicht blind `fts_drift` aufrufen: Es öffnet SQLite regulär und vergleicht auch persönliche Notizen. Für `doctor` nur den zulässigen Bestand prüfen. Die Integration pro Quelle aus gepflegten Seiten bestimmen; eine Vorgängerkette oder eine einzelne Notiz beweist sie nicht. Für die spätere Zuordnung zählt die belegte Reihenfolge, nicht das Änderungsdatum.

**Nachweis:** Ohne Index sowohl `index` als auch `repair` empfehlen. Bei defektem, veraltetem oder altem Index die technische Maßnahme erkennen. Ein portabler Bestand ohne Seiten und einer mit nur pauschalen Links erhalten unterschiedliche Host-Hinweise, keine Reparaturpflicht allein deswegen. Exit 0/1 nach D1, Ausgabe ohne Testgeheimnis und lokale Adresse. Vorher/nachher Dateimenge und Bytes vergleichen, auch Lock und SQLite-Nebendateien; `personal/` bleibt außen vor.

## 2. Zuordnungen prüfen, bevor jemand schreibt (D2, D3.3)

`repair` ohne Übernahme zeigt die Auswirkungen je Kette. In `references/formats.md` die private JSON-Lines-Vorlage mit Fassungen, Zielpfaden, Nachweisen, Bestätigung und Zuordnung mehrdeutiger Fundstellen beschreiben. Erzeugung nur explizit und exklusiv außerhalb des Bundles. Die vorhandenen Pfad- und Adressprüfungen aus `common.py` verwenden. Nur `repo:`-Kandidaten vorschlagen, niemals eine ID. Den Lesetext aus den gespeicherten Bytes gegen den Capture-Hash prüfen, ohne Zeilenenden oder den letzten Zeilenumbruch zu verändern.

Der Plan entscheidet vorab für alle bestätigten Einträge über neue oder vorhandene Zwillinge und jede betroffene Fundstelle. Beispiel: Ein Link auf v1 mit Anker bleibt bei v1; eine isolierte lokale Adresse derselben zweigliedrigen Kette braucht eine Owner-Zuordnung. Kein stiller Verweis auf v2. Auch die Logänderungen und verbleibende manuelle Arbeit in der Vorschau ausweisen.

**Nachweis:** Keine Änderungen durch beide Vorschauformen. Die Vorlage enthält drei passende Adressen, leere IDs und keine Bestätigung. Bestehende Datei, Symlink und Ziel im Bundle ablehnen. Bei gleichem Original und einem Byte Textunterschied Konflikt; bei exakt passender Folge mit jüngerem Nachfolger Wiederverwendung ohne neue Aufnahme. Teilfolge, kollidierende Ziele, geänderte Ausgangsdatei, ungeklärte Fundstelle, ungültige ID oder signierte URL blockieren den bestätigten Auftrag ohne Wertausgabe. Eine unbestätigte Kette bleibt offen.

## 3. Sichtbarkeit aus der privaten Zuordnung ableiten (D3.1, D4)

Zuerst den Lesern ein handgeschriebenes Beispiel mit alter und portabler Folge geben. Die private Markdown-Zuordnung unter `.history/` mit Prüfdaten und Zustand in der Formatreferenz festhalten. Nur geprüfte abgeschlossene Paare auswerten; beim Abschluss des eigenen Auftrags auch die gerade geprüften Paare berücksichtigen. Keine Heuristik bei fehlender oder beschädigter Zuordnung.

- In `index.py` Navigation und Suchsicht getrennt behandeln. Ersetzte Captures vor dem Aufbau der Ordnerhierarchie aus der Navigation nehmen, nicht aus dem lokalen Suchbestand. Beide Sucharten einschließlich Teilwort-Rückfall vor der Trefferbegrenzung filtern. `--all` ist keine Erlaubnis für `personal/`.
- In `graph.py` die lokale Richtung Zwilling → Alt-Capture ergänzen. Nicht den einzigen Nachfolger in `maintenance.py:successor_map` überschreiben: Alt-v1 kann sowohl Alt-v2 als auch einen Zwilling haben. `lint` muss Altbelege und neuere Fassungen weiterhin melden. `doctor` unterscheidet erledigte und unterbrochene Aufträge.

**Nachweis:** Zwei Fassungen, gemischter Tag und rein privater Tag. Standard- und Passagensuche, `--all`, Ordnerlinks, kuratierter Text, verbliebene Belege und beide Richtungen mit `graph impact` prüfen. Das Ziel ist die abhängige Seite mit nachvollziehbarem Pfad, nicht die Ausgabe jeder Zwischenstation. Ohne private Zuordnung funktionieren die portablen Ketten allein.

## 4. Bestätigte Übernahme und Wiederaufnahme (D2–D4)

Nur `repair --mapping DATEI --apply` unter dem bestehenden Bundle-Lock ausführen. Den gesamten Plan erneut prüfen, auch bei Wiederaufnahme. Vor der ersten Inhaltsänderung Originalbytes und Auftragsstand privat sichern. Bereits erledigte Schritte anhand des gesicherten Vorzustands und des erwarteten Ergebnisses erkennen; fremde Änderungen nie überschreiben. Die portable Ausgabe mit `write.py` teilen, aber nicht `cmd_capture` je Fassung aufrufen: Das würde bereits protokollieren und neu indizieren.

Erst alle Zwillinge bereitstellen und prüfen, dann exakt die geplanten Fundstellen in Seiten, Notizen und Log umstellen. Belegschutz, Metadaten und Verifikationsregeln aus `page` wahren. Kein pauschales `--drop-evidence`. Genau einen Auftragsvermerk schreiben, Index aufbauen, strukturell prüfen und den Abschluss festhalten. In `references/maintenance-and-retrieval.md` den Weg von Diagnose über Probelauf und Wiederaufnahme bis zur privaten Aufbewahrung und bewussten Git-Auswahl zeigen. Kein automatisches Staging.

**Nachweis am CLI-Ergebnis:**

1. Abnahme 1–3 mit den Fällen aus Schritt 2: Blocker auch beim Übernehmen vor Inhaltsänderung abweisen. Im Erfolgsfall Hashes und Textbytes einschließlich Zeilenenden, Umfang, Herkunft, Vorgänger, Anker, Sicherungen und Log zurücklesen. Altdateien und vorhandene Zwillinge bytegleich; keine privaten Rückverweise. Bei erneutem Aufruf weder neue Sicherung noch Log- oder Indexschreibzugriff. `doctor` fordert nicht erneut zur Migration auf.
2. Nach Bereitstellung der Zwillinge und einmal nach teilweiser Umstellung gezielt unterbrechen. Derselbe Auftrag endet ohne Doppelanlage oder fehlende Linkziele, mit erhaltenen Erstsicherungen. Eine zwischenzeitlich fremd geänderte Seite erzwingt dagegen Stopp.
3. Abnahme 4 in einem lokalen Wegwerf-Repository: Der Test wählt nur Teamdateien und freigegebene Originale aus. `lint --share` prüft diesen Git-Index unverändert. Zweiter Checkout ohne private Dateien → `index` → `lint`, reguläre Treffer und Navigation vergleichen, kein Diff versionierter Dateien. Die CLI darf einen fehlerhaften Kandidaten nicht selbst reparieren.

## Übergabe

Für die integrierte Änderung `bash tests/skills_test.sh` einschließlich `sb.py selftest`, `bash scripts/check-skill-sources.sh`, `git diff --check` und vorgeschriebene CI beachten. Gültige Nachweise wiederverwenden. Änderung unter Unreleased dokumentieren. Frischer, nur lesender Review der Migration und ihrer Nachweise; höchstens eine Korrekturrunde und eine gezielte Nachprüfung, dann zum Owner. Bei nötigem Umschreiben alter Captures, nicht belegbarer Identität oder geänderter Freigabegrenze stoppen. Keine Installation, reale Migration, Veröffentlichung oder Git-Integration.
