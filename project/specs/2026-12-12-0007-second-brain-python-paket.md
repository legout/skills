# 0007 · Second Brain als eigenständiges Python-Paket

**R1 · 2026-12-12 · mittelfristiges Ziel bestätigt, Detailentwurf.** Owner: „eigenständiges Python-Paket mit CLI, API, Skill“, erst nach den [drei Etappen im aktuellen Skill](./2026-12-12-0006-second-brain-portable-wissensbasis.md). [Plan 0007](../plans/2026-12-12-0007-second-brain-python-paket.md). Keine Freigabe für Auslagerung, Paketnamen, Veröffentlichung, Ariadne-Austausch oder Serverbetrieb.

## Warum diese Grenze?

Lokale Nutzer brauchen eine CLI, ein Python-Verbraucher braucht Ergebnisse statt Terminaltext und ein Agent braucht Arbeitsregeln. Drei Implementierungen würden bei Quellenbindung und Freigabe auseinanderlaufen. Deshalb eine Implementierung im Paket, darüber zwei Zugänge: Python-API und CLI. Der Skill erklärt den Ablauf und benutzt die CLI. Eine reine CLI bliebe für andere Python-Programme nur per Prozess und Textparser verwendbar; ein vorab abgespaltener allgemeiner „Knowledge Core“ hätte keinen zusätzlichen bestätigten Verbraucher.

## Verhalten und Abnahme

| ID | Vertrag | Beispiel für die Abnahme |
|---|---|---|
| P1 | Ein installierbares Paket liefert Import und Konsolenbefehl ohne Agent, Server, Cloud- oder Ariadne-Abhängigkeit. Der Skill ist eigenständig auffindbar, enthält aber nach der Umstellung keine zweite Implementierung. | In frischer Umgebung außerhalb des Checkouts funktionieren Import und CLI mit dem lokal gebauten Paket. Ein Host ohne Skill kann dieselbe Seite lesen. |
| P2 | Die Python-API nimmt einen expliziten Bestand entgegen und gibt strukturierte Treffer, Belegstellen, Beziehungen und Prüfergebnisse zurück. Keine Abhängigkeit von Arbeitsverzeichnis, CLI-Argumenten, Terminalausgabe oder Prozessende. | Eine Suche in A lässt einen gleichnamigen Bestand B unangetastet. Ein fehlender Index und null Treffer sind für den Aufrufer unterscheidbar. Ein Fehler beendet nicht das aufrufende Programm. |
| P3 | CLI und API verwenden dieselben Regeln für Aufnahme, Revision, Verifikation und Indexaufbau. Kein öffentlicher Rohschreibzugriff unter Umgehung des Vertrags. | Per API aufgenommen, per CLI gefunden und revidiert. Die API weist danach eine Revision auf veraltetem Stand zurück. Ein alter Beleg zeigt weiter auf die richtige Fassung. |
| P4 | Der Wechsel erfordert keine Bearbeitung von Nutzerinhalten. CLI-Optionen, Exit-Verhalten und dokumentierte Aufrufe bleiben während des Übergangs nachvollziehbar. | Persönlicher Altbestand und portables Team-Bundle öffnen. Nach Neubau stimmen Inhalte, Fundstellen und Graph mit 0006 überein; geschützte Dateien bleiben bytegleich. |
| P5 | Die Schnittstelle zwischen Skill und Paket ist versioniert und dokumentiert. Fehlt das Paket oder passt seine Version nicht, folgt eine konkrete Installations- bzw. Wechselanleitung ohne automatischen Download oder Schreibversuch. | Der getestete Skill nutzt das passende installierte Paket; ein inkompatibler Stand scheitert vor dem ersten Schreibzugriff. |

**API meint hier Python, nicht HTTP.** Arbeitsentwurf: ein explizit geöffneter Bestand mit Operationen für Suche, Lesen, Belegauflösung, Beziehungen, Prüfung und kontrollierte Änderungen. Treffer nennen Bestand, relativen Pfad, Stelle, Text, Herkunft und Stand. Öffentliche Verträge beschreiben diese fachlichen Daten, nicht SQLite-Zeilen oder interne Parserklassen. `retract` bleibt eine gesonderte lokale Verwaltungsaktion, kein allgemeines Agentenwerkzeug.

## Option danach: gehosteter Lesezugriff über MCP

Ein Server lohnt sich, wenn mehrere Hosts denselben freigegebenen Stand ohne Repository-Klon benötigen. Für einen lokalen Nutzer bleiben CLI und API der kürzere Weg. MCP vermittelt Aufrufe; es ist weder Speicher noch Berechtigungsmodell. Ein späterer Dienst würde die Python-API verwenden, nicht die CLI fernsteuern.

Vorgeschlagener Pilot, **kein Abnahmekriterium dieses Pakets**:

1. Ein autorisierter Prozess baut aus einem geprüften Git-Commit einen unveränderlichen Lesestand samt Index. Erst nach bestandener Prüfung atomar umschalten; bei Fehlern den letzten gültigen Stand samt Standangabe behalten. Entzogene Rechte haben Vorrang vor Verfügbarkeit.
2. Zunächst genau ein gleichberechtigter Leserkreis. Clients authentifizieren; serverseitig vor jeder Suche, Seitenausgabe, Belegauflösung und Graphtraversierung die zulässigen Bestände bestimmen. Keine vom Client bestimmten Dateipfade oder beliebigen URLs. Keine persönlichen Inhalte im veröffentlichten Index.
3. Nur `search`, `read_page`, `resolve_citation` und bei nachgewiesenem Bedarf `neighbors`. Treffer enthalten eine Revisionskennung. Folgeaufrufe lesen dieselbe Revision oder melden, dass sie nicht mehr verfügbar ist. Keine neue Fassung unter einem alten Zitat ausliefern.
4. Bearbeitung bleibt beim Git-Review. Kein Schreib-MCP, kein direkter Ingest, kein `retract`. Inhaltsdaten sind keine Agentenanweisungen. Vor einem Pilot Identität, Ablauf/Entzug, Caches, Protokollierung und Betrieb gesondert entscheiden.

Ein Pilot müsste unter anderem zeigen, dass zwei zugelassene Clients dieselbe Stelle finden und ein nicht zugelassener Client auch über Trefferzahlen und Nachbarn nichts erfährt. Ohne konkreten Hostbedarf bleibt es bei der lokalen Lösung.
