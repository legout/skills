# Praxisabnahme Second Brain 0006 an einem Altbestand

**Research-Evidenz, 2026-12-14.** Keine Freigabe für Umsetzung. Bezug: [Spezifikation 0006](../specs/2026-12-12-0006-second-brain-portable-wissensbasis.md) R3, Katalog `v0.7.0` (`63657f3`), installierter Skill identisch. Grundlage für die Überarbeitung von [0007](../specs/2026-12-12-0007-second-brain-python-paket.md).

## Aufbau

Eine Kopie des Vergleichsbestands aus dem Wiki-Vergleich (drei Dokumente: eine zweisprachige PDF-Arbeitsanweisung, eine Markdown-Datenbeschreibung, eine Textdatei mit Dataset-Beschreibungen; ein mit `second-brain` 0.6 erstelltes Bundle mit drei `file://`-Captures und vier gepflegten Seiten) unter `/tmp`. Original unberührt, keine Inhalte in diesen Katalog übernommen. Ablauf wie ein Host-Agent, nur über die installierte CLI:

1. `index` auf dem Altbestand, danach `lint`.
2. Die drei Dokumente portabel neu erfassen (`--source-id`, `repo:docs/…`), Lesetext aus den alten Captures.
3. Die FID-Referenzseite mit Belegstellen (Anker) auf die neuen Captures, Aliasen und ohne `file://`-Quelle revidieren; dem Abfrage-Playbook `## Relations` mit `depends_on` geben.
4. `search --passages` für die Fragen der damaligen Lücken.
5. Eine geänderte Fassung der Arbeitsanweisung erfassen, dann `graph impact` und `lint`.
6. Temporäres Git-Repository, Bundle und Dokumente stagen, `lint --share`.

## Ergebnis gegen die vier ursprünglichen Lücken

| Lücke | Ergebnis |
|---|---|
| Rechnerwechsel macht Originalverweise unbrauchbar | Neue portable Captures enthalten keinen lokalen Pfad, verlinken `repo:`-Dateien relativ. Alte Captures behalten `file:///Users/…` (gewollt, keine Migration). |
| „bill of materials“ trifft nicht | Ohne Pflege nur ein Teilworttreffer im Capture; mit Aliasen auf der Seite finden „serial number“ und „manufacturing identification“ die FID-Seite direkt. Wirkt nur, wenn der Host Aliase setzt. |
| Ganze Quellseite als Beleg zu grob | Vier Belegstellen mit Anker lösen auf genau einen Abschnitt auf; `graph neighbors` zeigt sie einzeln. Fachlich stichprobenhaft gegen das PDF gelesen: §6.5 Tabelle 3 (`7` = 2030–2049) belegt den 2030-Schluss, das Deckblatt (S. 1) den Geltungsbereich, die `products`-Beschreibung die `IR`-Zuordnung. |
| Als vollständig beschriebene Seite kürzt Beispiele | Nicht erneut gemessen. Tabellen 4 und 5 stehen weiter nur im Capture und sind von der Referenz verlinkt; der A3-Lesetest an einer vollständigen Seite steht aus. |

Weitere Beobachtungen, die funktionierten:

- `index` auf dem 0.6-Bestand: `lint` danach strukturell sauber, `FTS current`; Passagen der alten Captures haben eindeutige Anker und sind zitierbar.
- Geänderte Fassung (gleiche `--source-id`): neuer Capture mit Vorgänger; `graph impact` nennt genau Referenz und Playbook mit Pfad `neu -supersedes-> alt <-cites- Referenz <-depends_on- Playbook`; `lint` meldet die Referenz als Seite mit ersetztem Beleg.
- „Haltemoment“ kommt in den drei Dokumenten nicht vor; das Beispiel der Spec stammt aus dem Ariadne-Bestand mit zusätzlichen Datenquellen und ist an diesem Korpus nicht prüfbar.

## Reibungspunkte

1. **Altbestand nicht teamfähig ohne Handarbeit.** `lint --share` blockiert sechs Dateien: drei alte Captures, zwei Seiten mit `file://`-Quellen und `log.md`, dessen alte Capture-Einträge `file://`-Pfade enthalten. Seiten lassen sich revidieren, alte Captures weglassen (dann blockieren die Links darauf), aber `log.md` ist Historie und der Skill kennt dafür keinen Weg außer `retract`, der für Secrets gedacht ist. Ein dokumentierter, vom Owner freigegebener Umstieg „persönlicher Altbestand → Team-Bundle“ fehlt.
2. **Revision einer Seite mit alter `file://`-Quelle scheitert** auf einem anderen Rechner („local file must exist inside the bundle“). Weiter ging es nur mit `--drop-evidence` und Ersatz durch portable Belege. Verhalten vor 0006, wird aber mit Teams häufiger.
3. **Doppelte Treffer nach dem Neuerfassen.** Alte und neue Captures desselben Dokuments erscheinen beide in der Passagensuche; alte Captures lassen sich nicht als ersetzt markieren, und die Ketten mit und ohne ID verbinden sich bewusst nicht.
4. **Revisionen sind für einen Host aufwendig.** Für eine Seitenrevision muss der Host den kompletten Body und alle bisherigen `--related`/`--source`-Angaben selbst rekonstruieren; hier nur per Skript praktikabel. Lange Anker (`#64-herstelldatum--monats-jahreskennung-datenstellen-34-s-56`) muss er aus `search --passages` übernehmen.

## Folgerungen für 0007 (Vorschlag, nicht entschieden)

- Die Python-API braucht neben Suche und Belegauflösung lesende Zugriffe auf eine Seite (Body, Belege, Relationen, Aliase) und die Anker eines Captures; das senkt Reibungspunkt 4 ohne neue CLI-Befehle in 0006.
- Den Umstieg Altbestand → Team (Reibung 1–3) gesondert entscheiden: Anleitung, ein ausdrücklicher Owner-Befehl oder bewusst nicht unterstützt. Er berührt „keine automatische Migration“ und die Log-Historie.
- Offen bleiben der vollständige A3-Lesetest, Anker gegen echtes GitHub/GitLab-Rendering und Windows-Pfade.
