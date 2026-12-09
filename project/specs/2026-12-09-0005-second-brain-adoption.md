# Second-brain: Übernahme von drei LLM-wiki-Implementierungen — Verhaltensvertrag

**Status:** freigegeben (approved) · **Revision:** 2 (Klargstellungen zu A3 und Redaktion; mit der Ausführungsautorisierung „go ahead with the plan" am 2026-12-09 bestätigt) · **Datum:** 2026-12-09

**Auftrag:** „ok. plane diese Anpassungen" am 2026-12-09 im Anschluss an die [Studie dreier Implementierungen](../research/2026-12-09-second-brain-three-implementations.md), danach die Frage nach einer Spezifikation zu diesem Plan. Beides berechtigt zur Planung, nicht zur Ausführung.

**Freigabe:** Revision 1 (§§2–5 einschließlich der Standardwerte D1–D3), durch die Antwort „freigabe" des Owners am 2026-12-09 im selben Thread; freigegebener Entwurf SHA-256 `c337f71ef27305fff28b87e755a353d93931a936859813bc806bb9d5a2c90963`. Nicht enthalten: Ausführung, Commit, Installation der Skill-Kopie unter `~/.pi/agent/skills/`, Veröffentlichung, Versionsänderung. **Revision 2** (2026-12-09, nach der Neufassung der Planungs-Skills im Katalog 0.6.0 auf Veranlassung des Owners): A3 ergänzt vier Klarstellungen — ein abschließender Zeilenumbruch der Eingabe gehört nicht zum Wert; jede Datei wird atomar ersetzt und ein unterbrochener Lauf setzt sich fort; ein Lauf ohne Funde verändert nichts und schreibt keinen Log-Eintrag; der Befehl hält das Vault-Lock —, dazu redaktionelle Glättungen (A2, A4-Abnahme, Basis, Tippfehler). Revision 2 wurde mit der Ausführungsautorisierung „go ahead with the plan" am 2026-12-09 bestätigt.

**Basis:** Katalog `081dcdf73040c3e73cfd67ae7055bc371098498f` (0.6.0); `second-brain` seit `f51e033e38cf38197a9da02fa279c01f87fa93e6` unverändert; die installierte Skill-Kopie ist mit dem Katalog identisch. Ein geschriebener Verhaltensvertrag ist gewählt, weil die Änderung einen öffentlichen Vertrag berührt (neuer CLI-Befehl) und `--apply` Daten unwiderruflich umschreibt — die Eskalationsgründe von `shape-design` (0.6.0). Planning-contract v1. Ausführungszerlegung: [Plan 0005](../plans/2026-12-09-0005-second-brain-adoption.md); diese Spezifikation enthält keine Tasks.

**Capture-Checkpoint (Contract v1):**

- **Vokabular:** kein Projektglossar vorhanden. *Nicht zitierter Capture*, *ersetztes Beweisstück* (superseded evidence) und *Retraction* sind CLI- und Skill-Begriffe; sie werden dort definiert, wo sie verwendet werden (`references/maintenance-and-retrieval.md`, `references/capture-and-revisions.md`). Kein Glossareintrag nötig.
- **Entscheidungen:** kein ADR. Die Retraction ist reversibel (Befehl und Regelklauseln entfernen), die Ausnahme wird an jeder Regel benannt, die sie berührt, und die verworfenen Alternativen — nur Prävention, oder unkontrollierte Handedits über Captures, `.history/` und Index — werden in einem Satz im Skill und im Changelog festgehalten.
- **Verhalten:** §§2–4.
- **Offen:** D1–D3 sind mit Revision 1 freigegeben, Revision 2 mit der Ausführungsautorisierung bestätigt. Nichts blockiert die Ausführung.

## 1. Ziel

Drei Dinge, die der Skill heute nur in Prose behauptet, werden sichtbar und sanktioniert: Captures, die keine Notiz und keine Seite zitiert; gepflegte Seiten, die ein inzwischen ersetztes Beweisstück zitieren; und die Entfernung eines Geheimnisses, das in ein Bundle geraten ist. Dazu die Arbeitsabläufe aus der Studie, die keinen neuen Mechanismus brauchen.

## 2. Umfang

**Im Umfang:** die Berichte in `orphans` und `lint`, eine Ausgabezeile nach `capture`, ein neuer Befehl `retract`, zehn Prose-Regeln in `SKILL.md` und seinen References sowie eine Hinweiszeile in der `schema.md` neuer Bundles; ein Changelog-Eintrag.

**Nicht im Umfang** (Studie, „Prioritized recommendation" Punkte 4–5 und „Not adopted"): Merge mit Link-Rewrite, Dependents-/Pfad-Abfragen, Tag-Taxonomy-Lint, Seitengrößenbericht, portable Source-Keys, Inferenz-Marker, typisierte Relationen, bi-temporale Gültigkeit, Tiers, Confidence-/Freshness-Formeln, Severity-Gates, auto-migrierender Lint, Zeitzone, Merge-Driver, Digest, Scheduler, Hooks, Wikilinks, neue Ordner oder Ebenen, Änderungen an der installierten Kopie.

## 3. Verhalten und Abnahme

### A1 — Nicht zitierte Captures sind sichtbar

**Verhalten.** Ein *nicht zitierter Capture* ist eine Datei unter `sources/` (oder eine ältere Datei mit `type: source`), die kein Link einer Notiz oder Seite des Bundles erreicht; ein Link aus `personal/` zählt dabei wie bisher, der `## Previous capture`-Verweis eines späteren Snapshots nicht — eine Kette unbeachteter Snapshots ist insgesamt nicht zitiert. `orphans` führt diese Captures in einer eigenen Gruppe mit Zähler auf, vor den übrigen Waisen, mit dem Hinweis, dass ein Capture keine Integration ist. `lint` wiederholt den Zähler in der Zusammenfassung und nennt jeden Pfad als Detailzeile. Beides sind Review-Zustände: der Exit-Code von `lint` ändert sich nicht (1 weiterhin nur bei strukturellen Defekten). Nach jedem `capture` — neu oder als bereits vorhanden erkannt — nennt die Ausgabe die Zahl der nicht zitierten Captures des Bundles, sofern sie größer als 0 ist.

**Abnahme.** In einem Bundle mit genau einem Capture, den nichts verlinkt, zeigt `orphans` `1 capture(s)` und den Pfad in der Capture-Gruppe; `lint` nennt den Zähler und den Pfad und exitet 0, wenn sonst nichts defekt ist. Verlinkt eine Notiz den Capture, ist er nicht mehr aufgeführt. Die Ausgabe von `capture` enthält danach die Zahl der offenen Captures.

### A2 — Ersetzte Beweisstücke sind sichtbar

**Verhalten.** Für jede gepflegte Seite (`concepts/`, `entities/`, `references/`, `topics/`, `playbooks/`) und jedes verlinkte Ziel, das ein Capture oder eine deprecated-Notiz ist, folgt `lint` der Kette zum aktuellen Stand: bei einem Capture den `## Previous capture`-Links nach vorn, bei einer deprecated-Notiz ihrem `Superseded by`-Link. Ist der aktuelle Stand ein anderer Pfad, den dieselbe Seite nicht ebenfalls verlinkt, gibt `lint` eine Zeile `superseded evidence: <Seite> cites <zitierter Pfad>; current is <aktueller Pfad>` aus und einen Zähler in der Zusammenfassung. Die Prüfung ist rein lesend und bleibt auch bei unvollständigen oder zyklischen Ketten korrekt; fehlende Ziele sind defekte Links und werden von der bestehenden Link-Prüfung gemeldet. Eine Seite, die alten und aktuellen Stand zusammen zitiert, wird nicht gemeldet.

**Abnahme.** Eine Seite zitiert Capture v1; eine zweite Aufnahme derselben Quelle erzeugt v2; `lint` nennt in einer Zeile Seite, v1 und v2 und ändert keine Datei. Nach einer Revision der Seite, die v2 zusätzlich zitiert, erscheint die Zeile nicht mehr. Dasselbe gilt für eine Notiz, die durch `add --supersedes` ersetzt wurde: die Zeile nennt die nachfolgende Notiz.

### A3 — Retraction ist die einzige sanktionierte Ausnahme

**Verhalten.** `sb.py retract` liest den Wert aus der Standardeingabe oder — bei einem Terminal — aus einer versteckten Eingabeaufforderung, nie aus einem Argument, einer Umgebungsvariable oder einer Datei. Ohne `--apply` ist es ein Probelauf: Er ändert keine Datei, zählt Vorkommen pro Datei und nennt die Dateien, ohne den Wert jemals auszugeben. Mit `--apply` ersetzt er jedes Vorkommen des Werts — exakt, JSON-maskiert und percent-kodiert — in jeder Textdatei unter dem Bundle durch `[RETRACTED]`, einschließlich Captures, `.history/`, Text in `_raw/` und `raw/`, `personal/` und `log.md`; andere Bytes, insbesondere Zeilenenden, bleiben unverändert. Jede Datei wird atomar ersetzt; ein unterbrochener Lauf hinterlässt nur konsistente Dateien, und ein erneuter Lauf setzt fort. Ein abschließender Zeilenumbruch der Eingabe gehört nicht zum Wert. Ohne Funde verändert ein Lauf nichts und schreibt keinen Log-Eintrag. Der Befehl hält wie alle schreibenden Befehle das Vault-Lock. Dateinamen, die den Wert enthalten, und Binärdateien mit dem Wert werden gemeldet, nicht verändert. `index.db` wird nicht durchsucht, sondern nach `--apply` neu aufgebaut. Der Log-Eintrag enthält Zeit, Zählungen und die relativen Pfade der umgeschriebenen Dateien, nie den Wert. Nach dem Umschreiben prüft der Befehl erneut und exitet 0 nur, wenn kein Vorkommen mehr bleibt; sonst 1 mit den verbleibenden Pfaden. Ein leerer Wert oder einer mit umgebenden Leerzeichen wird abgelehnt. Alle anderen Befehle verweigern weiterhin, Captures, `.history/`, `_raw/`, `raw/` und `personal/` zu verändern.

**Abnahme.** Der Wert stecke in einem Capture-Body, im Body einer Seite und in einer früheren Revision derselben Seite (`.history/`), im `--reason` einer Revision (also in `log.md`), in einer Notiz, in `personal/private.md` und in `_raw/blob.bin`. Der Probelauf exitet 0, listet die sechs Textdateien und die Binärdatei mit Zählern, enthält den Wert weder in der Ausgabe noch im Fehlerkanal und lässt jede Datei byte-identisch. `--apply` exitet 1, solange die Binärdatei besteht; jede Textdatei enthält `[RETRACTED]` und nicht mehr den Wert; die Suche nach dem Wert findet nichts; `log.md` hat einen `Retraction`-Eintrag ohne den Wert; die Binärdatei ist byte-identisch. Nach dem Entfernen der Binärdatei exitet ein erneutes `--apply` mit 0. Ein über eine Pipe mit abschließendem Zeilenumbruch übergebener Wert wird gefunden. Ein weiterer `--apply` danach exitet 0, verändert keine Datei und fügt keinen zweiten Log-Eintrag hinzu. Leere oder leerzeichenumgebene Eingabe wird mit Fehlermeldung abgelehnt; ein positionsgebundenes Argument ist ein argparse-Fehler. `page`, `add --supersedes` und `verify` verweigern Captures weiterhin.

### A4 — Arbeitsabläufe

**Verhalten.** `SKILL.md` und seine References sagen genau einmal: bei „wo war ich" das Ende von `log.md` (etwa zehn Einträge) und die dort genannten Seiten lesen; vom Suchergebnis über den passenden Abschnitt (`rg -C`) zur ganzen Seite escalating, nur soweit nötig; bei „soll ich", „challenge" oder „was haben wir entschieden" auch Entscheidungs- und supersessede Notizen abrufen und mit der stärksten Gegen-Evidenz beginnen, und sagen, wenn das Bundle nichts dagegen hält; eine Kompilierung, die mehr als eine Handvoll gepflegte Seiten (etwa fünf) anfasst oder anlegt, erst als Plan zeigen; den Ablauf für eine geänderte Quelle (neu aufnehmen, Behauptungen vergleichen, je Behauptung entscheiden; ein misslungener Abruf ist eine Evidenzlücke, keine Falschheit); die Vorlage für Fehler-/Lesson-Notizen (Context, Symptom, Root cause, Fix, Rule; zwei bis sieben pro Session, keine erfunden); volatile Zahlen datieren oder auf den Live-Wert verweisen; eine Synthese nennt ihren stärksten Einwand und eine prüfbare Frage; eine Seite ab zwei Quellen oder wenn zentral für eine, Passing Mentions als Erwähnungen, Split ab etwa 200 Zeilen; eine teure synthetisierte Antwort als `topic` oder Notiz ablegen; und in der `schema.md` neuer Bundles der Hinweis, dass Merge- und Split-Regeln dort hingehören. Die in `tests/skills_test.sh` gepinnten Sätze bleiben wörtlich.

**Abnahme.** Jede Regel steht genau einmal in `SKILL.md` oder seinen References; kein Satz verweist auf einen Befehl oder Bericht, der nicht existiert; die gepinnten Sätze sind unverändert; die Links der geänderten Dateien sind gültig.

### A5 — Keine Regressionen

**Verhalten.** Bestehende Aufrufe, Ausgaben und Exit-Codes bleiben unverändert bis auf die hinzugefügten Zeilen; `sb.py selftest` und `bash tests/skills_test.sh` bestehen; keine neue Abhängigkeit; die installierte Kopie wird nicht berührt.

**Abnahme.** SHA-256-Abgleich eines Wegwerf-Bundles vor und nach `index`, `lint`, `orphans`, `dedup`, `search` und einer `page`-Revision: `personal/` und Captures sind byte-identisch. Beide Gates grün; `git diff --check` sauber.

## 4. Sicherheits- und Regelgrenzen

- `retract` ist die einzige Stelle, an der ein Geheimnis absichtlich verarbeitet wird: Eingabe nur über stdin oder versteckten Prompt; keine Ausgabe, kein Log, keine Argumentliste. Der benannte Schaden ist das versehentliche Verbleiben eines Geheimnisses nach `--apply` — und umgekehrt das Umschreiben unverwandter Texte durch einen zu kurzen oder zu häufigen Wert. Externe Inhalte in Captures bleiben Daten; es wird nichts ausgeführt oder abgerufen.
- Die geschriebenen Regeln bleiben: relative Markdown-Links, Captures und `.history/` append-only, `personal/` für die CLI read-only, „Never store secrets". `retract` wird als einzige Ausnahme an genau diesen Regelstellen benannt, nicht als Aufweichung.
- Geschriebene Konventionen für die Umsetzung: `AGENTS.md` (root und Katalog), `skills/skill-authoring/effective-agent-skills/SKILL.md`, `tests/skills_test.sh`. Keine Upstream-Texte oder Code werden kopiert; Quellenangabe genügt im Changelog über den Link zur Studie.

## 5. Zur Freigabe vorgeschlagene Standardwerte

- **D1:** `retract` schreibt auch Text in `personal/` um und listet diese Dateien. Ein Geheimnis dort bleibt ein Geheimnis; ohne diese Deckung bleibt das Mittel für den wahrscheinlichsten persönlichen Fall unvollständig. Bei Ablehnung: melden, nicht umschreiben.
- **D2:** Binärdateien und Dateinamen mit dem Wert werden in dieser Revision nur gemeldet. Ein Umbenennen bricht Links; Binärdateien sind selten Text-Evidenz.
- **D3:** keine Mindestlänge für den Wert. Der Probelauf-Bericht mit Zählern pro Datei ist die Absicherung gegen einen falsch eingefügten Wert.

## 6. Abgrenzung zum Plan

Diese Spezifikation beschreibt Verhalten und Abnahme. Ziele, Abhängigkeiten, Nachweise und deren Reihenfolge gehören zum [Plan 0005](../plans/2026-12-09-0005-second-brain-adoption.md); Dateien und Schnittstellen nennt der Plan nur, wo Koordination, ein bindender Vertrag oder das Risiko es verlangen. Eine materielle Änderung des Verhaltens A1–A3 während der Umsetzung kehrt zuerst hierher zurück; kosmetische Änderungen an der Prose brauchen keine neue Freigabe.
