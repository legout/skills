# 0007 · Second Brain als eigenständiges Python-Paket

**R3 · vom Owner am 2026-12-14 mit „Alle drei freigeben“ für die Planung angenommen, keine Ausführungsfreigabe.** Der Owner hat am 2026-12-14 die Paketgrenze gewählt: eigenes Repository `second-brain`, Distribution `second-brain`, Import `second_brain`, CLI `sb`, Python 3.12+, bewusst installierte lokale CLI mit kompatiblem Versionsbereich. [ADR 0003](../adr/0003-second-brain-paketgrenze.md) · [Plan R2, angenommen](../plans/2026-12-12-0007-second-brain-python-paket.md) · [0006](./2026-12-12-0006-second-brain-portable-wissensbasis.md) · [0008 R2](./2026-12-14-0008-second-brain-doctor-repair.md) · [0009 R3](./2026-12-14-0009-second-brain-wissenskompilierung.md). Weder Repositoryanlage noch Installation, Veröffentlichung, Ariadne-Austausch oder Serverbetrieb sind beauftragt.

## Warum diese Grenze?

Lokale Nutzer brauchen eine CLI, ein Python-Verbraucher braucht Ergebnisse statt Terminaltext und ein Agent braucht Arbeitsregeln. Drei Implementierungen würden bei Quellenbindung und Freigabe auseinanderlaufen. Deshalb eine Implementierung im Paket, darüber zwei Zugänge: Python-API und CLI. Der Skill erklärt den Ablauf und benutzt die CLI. Eine reine CLI bliebe für andere Python-Programme nur per Prozess und Textparser verwendbar; ein vorab abgespaltener allgemeiner „Knowledge Core“ hätte keinen zusätzlichen bestätigten Verbraucher.

## Ausgangsstand und Reihenfolge

Der Owner hat am 2026-12-14 mit „Plan R2 auf c9a8ebb“ den abgenommenen [Skill](../../skills/tools-and-research/second-brain/SKILL.md) aus `c9a8ebb1d985f885edbec126649f26cadd321fcb` als Grundlage bestätigt: 0006 einschließlich der Diagnose und Migration aus 0008 sowie der Arbeitsregeln aus 0009. Für unverändertes Verhalten bleibt `v0.7.0` (`63657f3`, 0006) die Vergleichsbasis. Der bestätigte Stand ist kein veröffentlichter Tag. Die Aktualisierung der Planungsgrundlage ändert P1–P5 nicht.

Der Wechsel auf 3.12 betrifft nur das neue Paket. Die bestehende Skill-Version bleibt für Python 3.9–3.11 verfügbar. Ein älterer Bestand muss ohne Wechsel seines Markdown-Formats geöffnet werden können. Eine Paketinstallation ist keine Erlaubnis für `index`, `repair` oder einen Neuaufbau.

## Verhalten und Abnahme

| ID | Vertrag | Beispiel für die Abnahme |
|---|---|---|
| P1 | Ein installierbares Paket liefert Import und Konsolenbefehl ohne Agent, Server, Cloud- oder Ariadne-Abhängigkeit. Der Skill ist eigenständig auffindbar, enthält aber nach der Umstellung keine zweite Implementierung. | In frischer Umgebung außerhalb des Checkouts funktionieren Import und CLI mit dem lokal gebauten Paket. Ein Host ohne Skill kann dieselbe Seite lesen. |
| P2 | Die Python-API nimmt einen expliziten Bestand entgegen und gibt strukturierte Treffer, Belegstellen, Beziehungen und Prüfergebnisse zurück. Keine Abhängigkeit von Arbeitsverzeichnis, CLI-Argumenten, Terminalausgabe oder Prozessende. | Eine Suche in A lässt einen gleichnamigen Bestand B unangetastet. Ein fehlender Index und null Treffer sind für den Aufrufer unterscheidbar. Ein Fehler beendet nicht das aufrufende Programm. |
| P3 | CLI und API verwenden dieselben Regeln für Aufnahme, Revision, Verifikation und Indexaufbau. Kein öffentlicher Rohschreibzugriff unter Umgehung des Vertrags. | Per API aufgenommen, per CLI gefunden und revidiert. Die API weist danach eine Revision auf veraltetem Stand zurück. Ein alter Beleg zeigt weiter auf die richtige Fassung. |
| P4 | Der Wechsel erfordert keine Bearbeitung von Nutzerinhalten. CLI-Optionen, Exit-Verhalten und dokumentierte Aufrufe bleiben während des Übergangs nachvollziehbar. | Persönlichen Altbestand, ausdrücklich migrierten Bestand und portables Team-Bundle öffnen. Nach autorisiertem Indexaufbau stimmen Inhalte, Fundstellen und Graph mit dem abgenommenen Quellstand einschließlich 0008 überein; geschützte Dateien bleiben bytegleich. Für unverändertes Verhalten bleibt 0006 die Referenz. Nach Migration erscheint in der Standardsuche nur der Zwilling statt des Alt-Captures; `graph impact` erreicht lokal vom Zwilling aus auch den Alt-Capture. |
| P5 | Die Schnittstelle zwischen Skill und Paket ist versioniert und dokumentiert. Fehlt das Paket oder passt seine Version nicht, folgt eine konkrete Installations- bzw. Wechselanleitung ohne automatischen Download oder Schreibversuch. | Der getestete Skill nutzt das passende installierte Paket; ein inkompatibler Stand scheitert vor dem ersten Schreibzugriff. |

## Python-Vertrag

Die API ist eine lokale Bibliothek, kein HTTP-Dienst. Ein Aufrufer öffnet explizit ein Bundle; das Öffnen erzeugt weder Dateien noch einen Ersatzbestand. Nur Initialisierung legt ein Bundle an. Nach dem Öffnen sind Arbeitsverzeichnis, CLI-Defaults und Umgebungsvariablen keine impliziten Eingaben mehr. Ein abweichender Projektstamm für `repo:` ist explizit. Fachliche Ergebnisse sind Python-Daten, keine SQLite-Zeilen, formatierten Konsolenmeldungen oder `argparse`-Objekte. Datenfehler werden als Ausnahmen gemeldet, nicht per Prozessende; reguläre Prüfbefunde sind Ergebnisse.

| Fähigkeit | Beobachtbares Ergebnis |
|---|---|
| Suche und Auswertung | Seiten und Passagen in CLI-Reihenfolge mit relativem Pfad, optionalem Anker, Herkunft, Status, Verifikation, Aktualität und Teilwortkennzeichen. Passagentreffer liefern Überschrift (falls vorhanden) und Textauszug als eigene Felder. Bei zweimal `## Hinweis` mit „Eins“ bzw. „Zwei“ zeigt die Suche nach „Zwei“ den passenden Auszug, aber keinen zitierbaren Anker. Eine leere Trefferliste ist kein fehlender Index. Kein stiller Indexaufbau. Private Inhalte nur ausdrücklich wie in 0006. |
| Seite oder Capture lesen | Titel, Body ohne generierte Randabschnitte, Aliase, Metadaten, interne und externe Belege, Beziehungen und SHA-256 der gelesenen Datei. Capture zusätzlich mit Umfang, Quellenidentität soweit vorhanden, Fassung, Hashes und adressierbaren Überschriften. Ein Host kann eine Seite ohne Rekonstruktion aus Terminaltext revidieren. |
| Beleg auflösen | Angegebene Fassung und genau deren Abschnitt, nicht eine neuere Fassung oder die nächste Tabelle. Fehlende und mehrdeutige Anker melden; alte Verweise ohne Anker bleiben als Seitenbelege erkennbar. Ein auflösbarer Anker ist keine inhaltliche Bestätigung. |
| Graph | Nachbarn mit Richtung und Typ, Pfade, betroffene Dateien mit Begründung und deklarierte Konflikte. Markdown genügt. Freitext wird nicht als deklarierte Beziehung ausgegeben. |
| Prüfen | Struktur, Verwaisung, Dubletten und Freigabeprüfung mit getrennten Blockern und Hinweisen. Für die Freigabe zählt der Git-Index, nicht das Arbeitsverzeichnis; keine Rückgabe gesperrter Werte. |
| Kontrolliert schreiben | Initialisierung, Notizen, Captures, Seitenrevision, Verifikation und Index mit denselben Sperren, Nachweisen, Schutzbereichen, Sicherungen und Logregeln wie die CLI. Eine Revision braucht den erwarteten Dateihash und Grund. `retract` bleibt eine gesonderte lokale Verwaltungsaktion an der Konsole. |
| Diagnose und Migration nach 0008 | Lesende Befunde, Maßnahmen und Probelauf getrennt von der Übernahme. Auch per API nur mit ausdrücklicher Bestätigung und geprüftem Mapping. Nie bei Öffnen, Suche oder Installation ausführen. |

**Zusammenhängende Abnahme:** Eine Quelle mit zwei Fassungen und einem Beleg auf die ältere Fassung. Aus einer Passage zur passenden Seite und von dort zur alten Originalstelle navigieren. Per API lesen, über die CLI ein Alias ergänzen, den veralteten API-Schreibversuch ablehnen. Nach erneutem Lesen die Seite ohne Verlust ihrer Aliase, Beziehungen oder Belege revidieren. Prüfen, dass ein Arbeitsbaum mit einer noch nicht gestagten Korrektur den Freigabebefund nicht ändert. Eine private Altdatei darf kein Pflichtziel im Team-Checkout werden.

## Installation und Kompatibilität

- Das Paket stellt den Konsolenbefehl und die importierbare Bibliothek bereit. Der Katalog behält den auffindbaren Agent-Skill mit den fachlichen Regeln aus 0009. Keine zweite Implementierung und kein automatisches Nachladen. Der Laufzeitkern bleibt bei der Standardbibliothek; SQLite-Funktionen und Git-Voraussetzungen wie in 0006. Build-Werkzeuge sind keine Laufzeitabhängigkeiten.
- CLI-Nutzer installieren bewusst, etwa mit `uv tool install` aus einem geprüften lokalen Wheel. Python-Verbraucher installieren das Paket in ihre eigene Umgebung; eine isolierte Tool-Installation macht den Import dort nicht verfügbar. Für die Abnahme genügt das lokale Wheel. Vor öffentlicher Verteilung Namen und Rechte erneut prüfen.
- Der Skill nennt ein konkretes Mindest- und ein exklusives Höchst-Release und prüft vor der ersten Nutzung die Identität und Version der tatsächlich aufgerufenen lokalen CLI über `sb --version` ohne Bundlezugriff. Vorschlag: freigegebene Patches derselben Minor-Reihe ab der getesteten Mindestversion, keine Vorabversionen. Kein Gleichsetzen von Katalog- und Paketversion. Fehlende, fremde, nicht lesbare oder unpassende CLI: abbrechen, Ist/Soll und manuelle Abhilfe nennen, kein automatisches Update oder Fallback.
- Untergrenze, kompatiblen Patch, zu alte und erste ausgeschlossene Version sowie fehlenden Befehl prüfen. Negativfälle lassen das Bundle unangetastet. Bisherige CLI-Optionen und Exit-Codes bleiben beim Wechsel von `python …/sb.py` zu `sb` erhalten. Aufrufwechsel, Voraussetzungen und Rückweg zur alten Skill-Version dokumentieren. Eine eventuelle Übergangsdatei delegiert nur und bleibt nur für nachgewiesene Verbraucher.

**Übergabe:** Planning Contract v1 (installierter Git-Blob `fd2eb08949a360afddfeb85c308e1b5f22d71a05`). [Begriffe](../../CONTEXT.md) bleiben bestehen. Die Freigabe umfasst P1–P5, nicht den MCP-Piloten. Vor Planung des konkreten Schnitts den abgenommenen Quellstand bestätigen; vor Auslieferung das erste Paketrelease und den tatsächlich geprüften Bereich festlegen. Veröffentlichung und Installation sind gesonderte Entscheidungen.

## Option danach: gehosteter Lesezugriff über MCP

Ein Server lohnt sich, wenn mehrere Hosts denselben freigegebenen Stand ohne Repository-Klon benötigen. Für einen lokalen Nutzer bleiben CLI und API der kürzere Weg. MCP vermittelt Aufrufe; es ist weder Speicher noch Berechtigungsmodell. Ein späterer Dienst würde die Python-API verwenden, nicht die CLI fernsteuern.

Vorgeschlagener Pilot, **kein Abnahmekriterium dieses Pakets**:

1. Ein autorisierter Prozess baut aus einem geprüften Git-Commit einen unveränderlichen Lesestand samt Index. Erst nach bestandener Prüfung atomar umschalten; bei Fehlern den letzten gültigen Stand samt Standangabe behalten. Entzogene Rechte haben Vorrang vor Verfügbarkeit.
2. Zunächst genau ein gleichberechtigter Leserkreis. Clients authentifizieren; serverseitig vor jeder Suche, Seitenausgabe, Belegauflösung und Graphtraversierung die zulässigen Bestände bestimmen. Keine vom Client bestimmten Dateipfade oder beliebigen URLs. Keine persönlichen Inhalte im veröffentlichten Index.
3. Nur `search`, `read_page`, `resolve_citation` und bei nachgewiesenem Bedarf `neighbors`. Treffer enthalten eine Revisionskennung. Folgeaufrufe lesen dieselbe Revision oder melden, dass sie nicht mehr verfügbar ist. Keine neue Fassung unter einem alten Zitat ausliefern.
4. Bearbeitung bleibt beim Git-Review. Kein Schreib-MCP, kein direkter Ingest, kein `retract`. Inhaltsdaten sind keine Agentenanweisungen. Vor einem Pilot Identität, Ablauf/Entzug, Caches, Protokollierung und Betrieb gesondert entscheiden.

Ein Pilot müsste unter anderem zeigen, dass zwei zugelassene Clients dieselbe Stelle finden und ein nicht zugelassener Client auch über Trefferzahlen und Nachbarn nichts erfährt. Ohne konkreten Hostbedarf bleibt es bei der lokalen Lösung.
