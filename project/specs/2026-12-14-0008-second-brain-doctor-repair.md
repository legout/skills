# 0008 · Second Brain: Altbestände erkennen und ausdrücklich migrieren

**R2 · vom Owner am 2026-12-14 mit „Alle drei freigeben“ für die Planung angenommen, keine Ausführungsfreigabe.** Owner-Richtung vom 2026-12-14: vor 0007, lesendes `doctor`, `repair` als Probelauf, Übernahme nur mit bestätigter Zuordnung und `--apply`, unveränderte Alt-Captures. R2 konkretisiert Mischbestände und Teamfreigabe. [ADR 0002 R2](../adr/0002-second-brain-ausdrueckliche-migration.md) · [Begriffe](../../CONTEXT.md) · [Praxisabnahme](../research/2026-12-14-second-brain-0006-praxisabnahme.md) · [0006](./2026-12-12-0006-second-brain-portable-wissensbasis.md) · [Plan R2](../plans/2026-12-14-0008-second-brain-doctor-repair.md)

Markdown bleibt maßgeblich; Python 3.9+, Standardbibliothek, kein Cloud-Zugriff. Nur `repair` darf eine Altkette mit einer portablen Kette verbinden. `capture` behält die getrennte Identität nach 0006 A2. Kein Befehl migriert automatisch, ändert Git oder synthetisiert Wissen. `personal/` bleibt außerhalb von Diagnose und Migration.

## D1 · Diagnose und passende Empfehlung

`doctor` liest ohne Lock, Dateien anzulegen oder zu ändern. Es nennt nur bundle-relative Fundstellen, Anzahlen und Abhilfe, keine lokalen Originalpfade oder vertraulichen Werte. Entscheidend sind Befunde, nicht das Alter des Ordners.

| Befund | Empfehlung |
|---|---|
| Index fehlt, ist veraltet, defekt oder hat ein altes Layout | Autorisiertes `index`: aus Markdown neu aufbauen, ohne Belege zu ändern |
| Offene Altkette, zuordenbare lokale Quellen in Seiten, Notizen oder Log, unterbrochene Migration | `repair` zunächst als Probelauf; mögliche portable Gegenstücke nur als Kandidaten nennen |
| Nicht zuordenbare Pfade, unklare Fassung oder widersprüchliche Zuordnung | Owner-Klärung bzw. manuelle Revision, kein Raten |
| Nur pauschale Capture-Verweise ohne Belegstellen | Hinweis auf fachliche Revision durch den Host |
| Captures vorhanden, aber keine gepflegten Seiten oder für ganze Quellen keinerlei Verweise aus diesen Seiten | Fehlende Integration prüfen; bei systematischen Lücken separaten Neuaufbau durch den Host vorschlagen, nie ausführen |

Hinweise allein ergeben Exit 0; notwendige technische Maßnahmen oder ungeklärte Migrationskonflikte Exit 1. Kein Anspruch auf semantische Vollständigkeitsprüfung. Ein Alt-Capture mit gültiger abgeschlossener Zuordnung ist kein neuer Befund. Ein bereits portables Bundle ohne technische Mängel braucht kein `repair`.

## D2 · Plan und bestätigte Zuordnung

`repair` und `repair --mapping DATEI` zeigen nur den Plan: pro Kette Fassungen, neue bzw. wiederverwendete Zwillinge, betroffene Dateien, offene Fragen und Blocker. Dieselben Ausgaberegeln wie D1. Nur `--write-mapping DATEI` erzeugt eine private JSON-Lines-Vorlage außerhalb des Bundles (neue Datei, kein Überschreiben, auch nicht über Symlinks; nicht mit `--apply` kombinierbar). Sie enthält lokale Adressen und gehört nicht ins Repository.

- Je Altkette: alte Adresse, geordnete Liste der Alt-Captures mit bundle-relativem Pfad und Dateihash, `source_id` zunächst leer, portable Adresse, ggf. externe Version je Fassung, explizite Zielpfade bei Wiederverwendung und `confirmed: false`. Erst vom Owner ausgefüllte, bestätigte Einträge zählen. Keine ID aus Name, Pfad oder Hash, auch nicht als Vorschlag.
- `repo:`-Kandidat nur bei eindeutigem passenden Pfadende unter der Projektwurzel (Standard: Bundle-Elternordner; sonst `--project-root`); Abgleich mit jüngstem Originalhash ausweisen. Kein automatischer Identitätsbeweis. Fehlender oder abweichender Nachweis bleibt sichtbar und verlangt gesonderte Owner-Klärung vor Übernahme. Historische Hashes werden nie aus der aktuellen Datei neu gesetzt.
- Unbestätigte Ketten bleiben offen. Ungültige bestätigte Einträge, doppelte oder kollidierende Ziele, geänderte Ausgangsfassungen, fehlende Nachweise der Textidentität oder uneindeutige Reihenfolge blockieren den gesamten bestätigten Auftrag vor der ersten inhaltlichen Änderung. Adressen, Versionen und IDs wie A2 prüfen, Fehler ohne Wert melden. Keine Zusammenführung verschiedener Altketten auf dieselbe ID.
- **Bestehende ID-Kette:** Wiederverwendung nur bei ausdrücklicher Zuordnung auf vorhandene Captures mit gleicher ID, Adresse, externer Version, Original- und geprüftem Texthash, Umfang und Herkunftsprojekten. Die Zuordnung muss eindeutig, eins zu eins und in derselben Vorgängerfolge sein. Ein bereits vorhandener jüngerer Nachfolger bleibt der jüngste Stand. Keine historischen Zwillinge hinten an eine fremde oder nur teilweise passende Kette anhängen: Konflikt melden, nicht umschreiben. Ausnahme: ein dokumentierter, exakt passender Zwischenstand desselben unterbrochenen Auftrags darf fortgesetzt werden.

## D3 · `repair --mapping DATEI --apply`

Unter dem Bundle-Lock den gesamten bestätigten Plan gegen den aktuellen Stand erneut prüfen. `--apply` allein ist unzulässig. Ohne ausstehende Änderungen nichts neu schreiben, auch keinen Logeintrag, Index oder Sicherungsstand. Fehlende oder beschädigte Indizes separat nach D1 behandeln.

1. **Sichern.** Vor jeder Änderung die bisherigen Bytes der betroffenen Seiten, Notizen, Indextexte und des Logs privat unter `.history/` sichern. Dort die dauerhafte Zuordnung in Markdown festhalten: pro alter Fassung alter und portabler Bundle-Pfad, geprüfte Identität und Abschlusszustand. Sie ist kein Cache. Unterbrochene Aufträge bleiben erkennbar, ihre ursprünglichen Sicherungen erhalten. Eine fehlende oder inkonsistente Zuordnung darf keine Vermutung auslösen.
2. **Zwillinge bereitstellen.** Neue Ketten in Vorgängerfolge im portablen Format von 0006 schreiben. Lesetext einschließlich Zeilenenden, `content_sha256`, `original_sha256`, `capture_scope` und `origin_projects` erhalten; `## Previous capture` zeigt ausschließlich auf den vorigen portablen Capture. Alte und bereits vorhandene Captures bleiben bytegleich. Keine privaten Rückverweise im Team-Bestand. Erst nach erfolgreicher Prüfung aller Ziele Links umstellen.
3. **Fassungsgenau umstellen.** In Seiten und Notizen interne Links einschließlich Relations, Related und Sources auf den jeweiligen Zwilling umstellen; Fragmente unverändert übernehmen und validieren. Lokale Quellen in Frontmatter, `## Sources` und direkten Links konsistent durch interne Belege ersetzen. Bei mehreren Fassungen nur die durch die Fundstelle eindeutig belegte Fassung wählen, sonst ausdrückliche Zuordnung des Owners pro Fundstelle im Mapping verlangen oder blockieren. **Nie pauschal die jüngste Fassung ergänzen.** Nur nachgewiesen gleichwertige Ersetzungen gelten nicht als Belegverlust; kein pauschales `--drop-evidence`. Status und Owner-Metadaten erhalten, Verifikation revidierter Dateien wie bei `page` zurücksetzen. Keine Änderungen an Zitaten, Codebeispielen oder fachlichem Text.
4. **Log und Abschluss.** Nur exakt zugeordnete alte Adressen in den entsprechenden Logeinträgen durch die portable Adresse mit Migrationshinweis ersetzen, keine freie Textersetzung. Pro tatsächlichem Auftrag einmal Ketten, neue und wiederverwendete Zwillinge sowie geänderte Dateien protokollieren. Index neu aufbauen, `lint` und Diagnose prüfen, verbleibende Befunde ausweisen. Erst nach erfolgreicher struktureller Prüfung abschließen. Nach Abbruch muss derselbe Auftrag ohne Doppelanlage fortsetzbar sein; bei zwischenzeitlichen Fremdänderungen an betroffenen Dateien stoppen. Kein umgestellter Link darf je auf ein fehlendes Ziel zeigen.

## D4 · Sichtbarkeit und Teamfreigabe

- Aus der privaten Zuordnung folgt lokal die Ersetzung vom Zwilling zum Alt-Capture für `graph impact`, nicht umgekehrt. Die echten Vorgängerfolgen beider Ketten bleiben erhalten. `lint` meldet verbliebene Altbelege und weiterhin jüngere Fassungen. Die Prüfung beim Abschluss berücksichtigt die fertig umgestellten Paare bereits.
- Standard- und Passagensuche unterdrücken ersetzte Alt-Captures, `--all` zeigt sie lokal. Unterschiedliche portable Fassungen bleiben nach den üblichen Suchregeln sichtbar. Eine Seite mit mehreren Passagen ist kein Duplikat.
- Generierte Navigation verlinkt weder ersetzte Alt-Captures noch dadurch entfallende Tagesordner. Auch ein verbleibender Tagesindex enthält keine solchen Links. Menschliche Indextexte unverändert lassen; private Verweise darin zur manuellen Revision melden. Unzugeordnete Ketten bleiben sichtbar und können eine Freigabe weiterhin blockieren.
- Alt-Captures, rein private Tagesordner, Mapping, `.history/`, `_raw/`, lokale Datenbank und Locks nicht teilen. Team-Checkout mit freigegebenen Originalen und Zwillingen funktioniert ohne private Zuordnung. `lint --share` prüft unverändert nur den Git-Index. Keine Bereinigung der Git-Historie, keine Freigabe durch die CLI.

## Abnahme vor Auslieferung

1. **Unveränderter Altbestand ohne Suchindex:** drei Altketten, vier Seiten mit lokalen Quellen und lokale Logeinträge; D1 empfiehlt `index` und `repair`. Probelauf bytegleich, Vorlage mit drei passenden `repo:`-Adressen und leeren IDs. Nach Bestätigung drei Zwillinge, alle Alt-Captures bytegleich, alle ersetzten Belege einschließlich einer zusätzlichen Testnotiz vollständig umgestellt. Zweiter Lauf unverändert; `doctor` fordert keine erneute Migration. Ein nur aus Captures bestehendes Bundle erhält den Host-Hinweis.
2. **Mischbestand separat:** zwei noch lokale Seiten nach Teilrevision sind kein unveränderter Altbestand. Gleiche Originalbytes, aber ein Byte Unterschied im Lesetext: Konflikt ohne Schreibzugriff. Bei exakt passenden bestätigten Gegenstücken keine neuen Captures. Signierte URL, ungültige ID oder veraltetes Mapping: keine Teilübernahme, keine Werte ausgeben.
3. **Zwei Fassungen:** Ein auf v1 gestützter Beleg bleibt auf Zwilling v1 verankert; v2 bleibt als neuerer Stand erkennbar. Unbestimmte lokale Quelle allein blockiert bis zur Klärung. Unterbrechung zwischen Zwillingen und Umstellung, danach Wiederaufnahme: keine verwaisten Links, doppelte Einträge oder verlorenen Sicherungen.
4. **Freigabe:** Gemeinsames und rein privates Tagesverzeichnis prüfen. Ohne private Dateien keine fehlenden Indexziele; `lint --share` besteht bei sonst sauberem Kandidaten. Zweiter Checkout nach `index`: gleiche fachliche Navigation und reguläre Suchtreffer, kein Diff der versionierten Dateien.

**Übergabe:** Planning Contract v1 (installierter Git-Blob `fd2eb08949a360afddfeb85c308e1b5f22d71a05`). Begriffe in `CONTEXT.md`, Abwägung in ADR 0002 R2. Die Freigabe umfasst D1–D4 einschließlich privater Zuordnung und Konfliktgrenze. Keine Migration realer Bestände.
