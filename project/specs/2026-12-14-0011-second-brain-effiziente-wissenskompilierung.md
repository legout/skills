# 0011 · Second Brain: verknüpftes Wissen ohne doppelte Pflege

**R3 · am 2026-12-15 vom Owner mit „freigabe“ zusammen mit [ADR 0004](../adr/0004-second-brain-sichtbarkeit-bei-abbruch.md) für die Planung von W1–W4 angenommen.** Ersetzt die [angenommene R2 bei `f93b7f8`](https://github.com/legout/skills/blob/f93b7f88918ad071b2c75e09888f08c7b8df7630/project/specs/2026-12-14-0011-second-brain-effiziente-wissenskompilierung.md). R3 präzisiert W2 und die Abgrenzung zu 0007. Keine Ausführungsfreigabe für 0011 oder 0007, Änderungen an Beständen oder Modellläufe.

SHA-256 der freigegebenen R3 vor Statusänderung: `55798fb1c55c5d41277343734a2b37abc0e033a9fa74fb31b73f70d2b86f9bd8`.

## Ziel und Grenze

Ein Host soll aus zugelassenen Captures einen Satz verknüpfter Wissensseiten erstellen können, ohne aus dem Quellcode Dateinamen abzuleiten, Links vorübergehend zu entfernen oder technisch bedingte Revisionen als fachliche Arbeit auszugeben. Leser sollen die tragende Passage finden und sehen, wo eine Regel **nicht** gilt.

Nur [second-brain](../../skills/tools-and-research/second-brain/SKILL.md) ist Gegenstand. [0009 K1–K5](./2026-12-14-0009-second-brain-wissenskompilierung.md) bleibt die fachliche Untergrenze. [0010](./2026-12-14-0010-document-to-markdown-effiziente-konvertierung.md) kann Lesetext liefern, [0012](./2026-12-14-0012-document-extract-tabellendaten.md) geprüfte Zellzuordnungen. Keine der beiden Erweiterungen ist Voraussetzung. Keine neue Dokumentenverarbeitung, kein Wechsel des Markdown-Formats, keine automatische Migration, kein Dienst und keine Sammeländerung vorhandener Wissensseiten.

## Was nach zwei unabhängigen Aufbauten feststeht

Beide Hosts arbeiteten mit denselben drei Originalen und dem installierten Second Brain v0.8.0. Beide verfassten eigene Skripte und mussten Verweise nachtragen. Unterschiede in Laufzeit und Textmenge hängen auch von Host, Modell, Einstellungen, Freigabeablauf und gewähltem Inhalt ab.

| Beobachtung | GLM / OpenCode | Opus / Pi |
|---|---:|---:|
| Aktive Zeit | 86 min 12 s | 36 min 38 s |
| Gepflegte Seiten / Playbooks | 25 / 5 | 21 / 5 |
| Erfolgreiche Revisionen mit Querverweis als Grund | 34 | 10 |
| Verschiedene Beleganker / Verwendungen | 93 / 381 | 88 / 236 |
| Seiten direkt aus dem kuratierten Wurzelindex erreichbar | 25 / 25 | 21 / 21 |

Opus importierte die interne Funktion für Dateinamen. Die CLI lehnte 21 Anlagen ohne expliziten Belegpfad, 19 Anlagen mit noch fehlenden Linkzielen und 11 wirkungslose Revisionen ab. Die **51 Ablehnungen** sind geschützte Einzeloperationen innerhalb von Skripten, nicht 51 Modellaufrufe und kein Grund, die Prüfungen abzuschalten. GLM verwendete einen pauschalen Revisionsgrund auch bei inhaltlichen Korrekturen. Die Zahl der Revisionen allein misst deshalb keine vermeidbare Arbeit.

Beide Captures enthielten die 324 geprüften historischen Zellen korrekt. Ein Aufbau verallgemeinerte dennoch die erste Spalte zu einer falschen Monatsregel. Der andere behandelte eine Codeliste als vollständig, ohne ein später datiertes Beispiel aus demselben Dokument zu erklären. Beide verfehlten dieselbe Ortsfrage und lieferten für einen englischen Fachausdruck nur Navigation. Das sind drei unterschiedliche Probleme: **Schreiben, Schlussfolgern und Finden**.

## W1 · Pfade und Belege über die öffentliche Oberfläche

Die fachliche Arbeit bleibt beim Host. CLI und Python-Zugang liefern dieselben Pfade, Anker und Prüfentscheidungen. Die [bestehenden Formate](../../skills/tools-and-research/second-brain/references/formats.md) bleiben verbindlich. Keine zweite Implementierung für Dateinamen oder Belege im Skill. Keine implizite Suche in benachbarten Bundles.

| ID | Ausgangslage und Handlung | Erwartbares Ergebnis |
|---|---|---|
| W1.1 | Zwei Captures derselben Quellen-ID enthalten `## Grenzwert`. Der Host öffnet die frühere Fassung. | Relativer Capture-Pfad, Quellen-ID, verfügbare Versionsangabe, Originalhash, Umfang, Überschrift, Text und Anker gehören zur gewählten Fassung. Kein stiller Wechsel zum Nachfolger. |
| W1.2 | Ein Capture enthält zweimal `## Hinweis`, mit verschiedenen Texten. | Beide Passagen sind unterscheidbar, keine besitzt einen zitierbaren Anker. Keine erfundene Nummerierung. Ein anderer eindeutiger Abschnitt bleibt zitierbar. |
| W1.3 | Zwei neue Titel ergeben denselben Dateipfad. | Die Vorschau nennt den Konflikt beider Einträge vor der Anlage. Keine automatische Umbenennung. Für eindeutige Titel erhält der Host die endgültigen relativen Pfade ohne private Python-Imports. |
| W1.4 | Eine geprüfte Lesefassung wird erneut verwendet. | Die [Capture-Regeln](../../skills/tools-and-research/second-brain/references/capture-and-revisions.md) gelten unverändert. Identische Bytes vereinigen keine Quellen-IDs, ein Auszug bleibt `excerpt`. Ein [Zwilling](../adr/0002-second-brain-ausdrueckliche-migration.md) zählt nicht als unabhängige Bestätigung. |

Ein echter Anker zur Nachbartabelle besteht W1, aber nicht die inhaltliche Prüfung W3. Die Lesefunktionen aus [0007 P2](./2026-12-12-0007-second-brain-python-paket.md) wiederverwenden, soweit sie W1 bereits abdecken. W1 verlangt keinen zweiten Suchbefehl und keinen stillen Indexaufbau.

## W2 · Neue Seiten gemeinsam prüfen und anlegen

### Wahl und Eingabe

Einzelne `page`-Aufrufe in anderer Reihenfolge lösen einen Kreis A → B → A nicht. Rohdateien mit nachträglichem `index` umgehen Schutzregeln. Die öffentliche Schreiboberfläche prüft alle neuen Seiten gegen ihren gemeinsamen Endstand. Zunächst nur ein lokales Bundle, bereits vorhandene Captures und neu anzulegende `draft`-Seiten. Ein Satz enthält weder Captures noch Notizen, bestehende Seiten, Änderungen am kuratierten Index oder Freigaben.

Die Namen der folgenden Aufrufe illustrieren die Bedienung **nach** der Paketumstellung. Maßgeblich sind die Trennung von Vorschau und Ausführung, die Eingabeinformationen und die beobachtbaren Ergebnisse, nicht die genaue Schreibweise der Optionen.

```bash
sb --vault knowledge pages preview paket.json
sb --vault knowledge pages apply paket.json --expect-preview DIGEST
sb --vault knowledge pages resume AUFTRAG
```

Synthetisches Beispiel: Der Capture `sources/2026-01-10/regeln.md` enthält `## Grenzwert` mit „ab 12 Minuten prüfen“. Beide Seiten sind neu. Der Verweis von der Referenz zum Ablauf dient nur der Navigation.

```json
{
  "pages": [
    {
      "kind": "reference", "title": "Fristen",
      "related": ["sources/2026-01-10/regeln.md"],
      "body": "Ab 12 Minuten prüfen ([Regel](../sources/2026-01-10/regeln.md#grenzwert), S. 2). Siehe [Ablauf](../playbooks/pruefen.md)."
    },
    {
      "kind": "playbook", "title": "Pruefen",
      "related": ["sources/2026-01-10/regeln.md"],
      "body": "Zeit ablesen und mit der [Frist](../references/fristen.md) vergleichen.\n\n## Relations\n\n- depends_on: [Fristen](../references/fristen.md)"
    }
  ]
}
```

Pro Eintrag gelten Art, Titel, vollständiger Markdown-Text und die expliziten Belegpfade wie bei `page`. Optionale Tags, Aliase und Wiedervorlage behalten deren Bedeutung. Kein `stable`, `verify`, `--drop-evidence` oder Revisionsmodus. Die Oberfläche kann die Zielpfade schon aus Art und Titel ermitteln; ein unvollständiger Entwurf ist dabei **nicht** ausführbar. Ein bloßer Link im Text ersetzt keinen nötigen Belegpfad. Fehler nennen betroffenen Eintrag, Feld und Grund, ohne private Inhalte auszugeben.

### Sichtbarkeit und Wiederanlauf

Vor der ersten Anlage prüft das Werkzeug den gesamten Satz. Bei einem Fehler in der Eingabe entsteht keine Seite. Beim Schreiben gilt die Garantie für **einzelne vollständige Dateien**, nicht für die gleichzeitige Sichtbarkeit des Satzes: Wer Markdown direkt öffnet, kann A schon lesen, obwohl der Link zu B noch ins Leere führt. Der Host darf diesen Stand nicht weitergeben. Zur Abwägung siehe [ADR 0004](../adr/0004-second-brain-sichtbarkeit-bei-abbruch.md).

| Zustand | Sichtbar für Leser und Betreiber | Erlaubte Fortsetzung |
|---|---|---|
| Vorschau | Pfade, Voraussetzungen, Konflikte; nur bei gültigem Satz eine Bindung an Eingabe und relevanten Ausgangsstand. Keine fachlichen Dateien, Log-, Index- oder Historienänderungen. | Geänderte Eingabe erneut vorlegen. Vorschau ohne Schreibfreigabe berechtigt nicht zur Anlage. |
| Abgelehnt | Kein Teil des Satzes angelegt. | Fehler beheben und neue Vorschau erstellen. |
| Ausgabe unterbrochen | Null oder mehr vollständige neue Dateien, möglicherweise noch fehlende Linkziele. Auftragskennung und ausstehende Arbeit nach Prozessneustart ermittelbar. Die normale Suche liefert keine Treffer. | Nur ausdrücklich fortsetzen. Kein automatischer Rollback über fremde Änderungen. |
| Index ausstehend | Alle Inhalte und deren Logeinträge liegen vor, der Index ist nicht bestätigt. Kein Erfolg. | Nur ausstehende Arbeit nachprüfen und abschließen. Keine erneute Seitenanlage. |
| Abgeschlossen | Alle Ziele im geprüften Stand vorhanden, Anlagen nachvollziehbar, Navigation und Index aktuell. | Fortsetzung desselben fertigen Auftrags ändert nichts. Ein neuer Auftrag darf dessen Ziele nicht überschreiben. |

Die Vorschau bindet Eingaben, Zielbelegung und verwendete Beleg- und Verweisziele. Unter der Bundlesperre vor der ersten Änderung erneut prüfen. Nur eigene, nachweislich unveränderte Ergebnisse eines unterbrochenen Auftrags dürfen als erledigt gelten. Auftragsdaten bleiben privat und sind keine Voraussetzung für das Lesen eines fertigen Team-Checkouts. Wie das Werkzeug die Arbeit sichert, ist nicht Teil dieses Vertrags.

**Solange die Ausgabe oder der Index aussteht:**

- `doctor` meldet Auftragskennung, etwaige Konflikte und die nächste erlaubte Aktion. Die normale Seiten- und Passagensuche meldet in CLI und Python ausdrücklich „Bestand unvollständig“ statt Treffern oder einer erfolgreichen leeren Suche. Beide Zugänge unterscheiden das von einem fehlenden Index. Diagnose und Suche ändern nichts.
- CLI und Python verweigern alle anderen Schreibvorgänge im selben Bundle. Nach Abbruch darf nur die ausdrückliche Fortsetzung dieses Auftrags schreiben. Bei einem Konflikt sichert der Owner fremde Arbeit separat und stellt den erwarteten Zwischenstand manuell wieder her. Erst nach erneuter Prüfung unter der Sperre darf `resume` Fehlendes ergänzen. Andernfalls bleibt der Auftrag offen. Kein erzwungenes Entsperren, kein automatisches Zurücksetzen.

**Vor der Weitergabe** prüft der Host getrennt: Meldet `doctor` lokal einen offenen Auftrag? Meldet `lint --share` Blocker im Git-Index? Nur ohne offenen Auftrag und ohne Freigabeblocker kommt eine Weitergabe infrage. Keine der Prüfungen erteilt eine Freigabe. Wie in [0008](./2026-12-14-0008-second-brain-doctor-repair.md) beurteilt `lint --share` nur den Git-Index. Direkte Git-Befehle und externe Dateiänderungen kontrolliert das Werkzeug nicht.

| ID | Probe | Abnahmekriterium |
|---|---|---|
| W2.1 | Beide Reihenfolgen des Beispiels, jeweils in einem frischen Testbestand | Gleiche endgültige Links, zwei neue Entwürfe, zwei nachvollziehbare Anlagen, keine Platzhalter, Revisionen oder Archivkopien. Ein gemeinsamer Indexaufbau. Kein externes Skript zur Pfad- oder Ankerbildung. |
| W2.2 | Fehlender Belegpfad, unbekanntes Ziel, doppelter Pfad, ungültige Relation oder Pfad aus dem Bundle heraus | Alle feststellbaren Blocker eintragsbezogen in der Vorschau. Kein ausführbarer Satz und kein Schreibzugriff auf Inhalte. Keine Zielauflösung über private oder unzulässige Pfade. |
| W2.3 | Zwischen Vorschau und Anlage wird eine Seite fremd angelegt, die Eingabe geändert oder ein verwendeter Beleg ersetzt | Ausführung abgelehnt, auch bei weiterhin gleichem Überschrift-Anker. Fremde Bytes und alle übrigen Ziele bleiben unangetastet. |
| W2.4 | Abbruch nach der ersten Datei, noch vor ihrem Logeintrag | Nach Neustart ist die Unvollständigkeit erkennbar. Fortsetzung ergänzt nur Fehlendes. Endergebnis wie W2.1, insbesondere genau ein Eintrag pro Anlage. |
| W2.5 | Dieselbe Unterbrechung, danach wird die erste Datei geändert oder gelöscht oder das zweite Ziel fremd belegt | Fortsetzung stoppt vor weiterer Änderung. Kein Ersetzen, Wiederherstellen oder Löschen fremder Arbeit; Entscheidung beim Owner. |
| W2.6 | Indexaufbau scheitert nach der letzten Anlage | Kein erfolgreicher Abschluss. Nach Behebung und Fortsetzung liefern Suche und Navigation beide Seiten; erneutes Fortsetzen lässt Dateien, Log und Index bytegleich. |
| W2.7 | Nach Abschluss wird die Regel fachlich geändert | Normale Einzelrevision mit aktuellem Hash, zutreffendem Grund, Belegschutz, Historie und Rücksetzung der Verifikation. Kein technischer Sammelgrund für geänderte Fakten. |
| W2.8 | Abbruch wie W2.4 mit bisher funktionierender Suche oder Indexfehler wie W2.6 | Auch bei lesbarem Altindex melden CLI und Python für Seiten und Passagen ausschließlich den unvollständigen Stand, keine Treffer. Einzelanlage, zweiter Satz, Reparatur mit Übernahme und separater Indexaufbau bleiben ohne Änderung gesperrt. Nach Abschluss ist die Sperre aufgehoben. |
| W2.9 | Nach W2.5 sichert der Owner die Fremdänderung und stellt den erwarteten Zwischenstand wieder her | Bis dahin nennt `doctor` den Konflikt und die nötige Klärung. Danach kann der Owner denselben Auftrag ausdrücklich fortsetzen. Ergebnis wie W2.1, kein doppelter Logeintrag. |
| W2.10 | Bei W2.4 ist nur der vorherige, teilbare Stand gestagt. Umgekehrt liegt nach Abschluss ein gesperrter lokaler Verweis im Git-Index. | Im ersten Fall blockiert der offene Auftrag die Weitergabe trotz sauberem Git-Befund. Im zweiten blockiert der Git-Befund trotz abgeschlossenem Auftrag. |

## W3 · Belege und Geltungsbereich der Aussagen

Bevor der Host eine Regel übernimmt, muss er benennen können, für welche Fassung, Grundgesamtheit und Zeit sie gilt. Der Host prüft die entscheidende Passage isoliert und gleicht die Schlussfolgerung mit dem stärksten Gegenbeispiel ab. Die CLI zertifiziert keine fachliche Richtigkeit.

- **W3.1 · Tabellenregel:** Eine Sonderfolge gilt nur für die erste Jahresgruppe. Die Referenz beschränkt sie auf diese Spalte, bewahrt abweichende Originalwerte und erklärt Mehrdeutigkeiten. Ein identischer Zellenbestand bei falscher Verallgemeinerung fällt durch. Eine Regel über alle Spalten braucht den Abgleich aller betroffenen Zellen.
- **W3.2 · Beispiel und Beleg:** Ein Code steht in einer Abbildung, die Auflösung in einer anderen Tabelle. Beide entscheidenden Stellen sind vom Beispiel aus erreichbar; die Passage vor der Tabelle genügt nicht. Quelleingabe, Rechenweg und Ergebnis sind getrennt. Das Playbook kopiert keine Regeltabelle.
- **W3.3 · Gegenbeispiel im selben Dokument:** Eine Auswertung endet im Mai, ein als Ausgabe bezeichnetes Beispiel ergibt in der vorgeschlagenen Dekodierung Oktober desselben Jahres. Die Synthese benennt beides. Sie behauptet weder vollständige Übereinstimmung noch eine falsche Dekodierung, solange Zugehörigkeit zur Stichprobe und Bedeutung der Zeitpunkte ungeklärt sind.
- **W3.4 · Keine Aufwertung:** Die Gleichsetzung eines Datenfelds mit einer normierten Kennung ist eine begründete Annahme. Auch Kurzfassung, Referenz und Prüfschritt müssen diese Einschränkung erhalten. Eine unbekannte physikalische Messgröße bleibt unbekannt.
- **W3.5 · Konflikt oder Streuung:** „Typischerweise A“ und ein Beispiel B aus einer anderen Stichprobe rechtfertigen allein kein `contradicts`. Zwei unvereinbare verbindliche Angaben für denselben Fall und Stand müssen dagegen beidseitig belegt und im Graph sichtbar sein. Keine Sollzahl für Konflikte.
- **W3.6 · Aktualisierung:** Ändert Fassung zwei die Frist auf 15 Minuten, bleibt eine ausdrücklich fortgeltende Ausnahme erhalten. Die aktuelle Antwort verweist auf Fassung zwei, das historische Beispiel auf Fassung eins. Nur die autorisierte Aktualisierungsprobe in einem separaten Bestand verwenden.

## W4 · Passagen, Navigation und ehrliche Übergabe

Für die Abnahme Suchfragen, erwartete Aussage, maßgebliche Einschränkung und Quellstelle **vor** dem Vergleich festlegen. Eine direkte Antwort enthält die gesuchte Information in der getroffenen Passage. Ein Link zur passenden Seite ist ein Wegweiser. Drei plausible Dateinamen sind keine drei Antworten.

| ID | Probe mit `search --passages -n 3` bzw. Leserweg | Bestehensbedingung |
|---|---|---|
| W4.1 | Eine Ortsfrage in Alltagssprache konkurriert mit mehrfach verlinkten Quellentiteln. | Die ersten drei Passagen enthalten den Speicherort selbst, nicht nur `Related`. |
| W4.2 | Englische Fachbezeichnung in einem deutschsprachigen Bundle | Mindestens eine direkte Erklärung unter den ersten drei Treffern. Eine ausschließlich in der Navigation vorkommende Bezeichnung darf weiterhin als Wegweiser auffindbar sein. |
| W4.3 | Natürliche Frage zur Verbindung zweier Datenbestände und knappe Stichwortvariante | Beide erreichen unter den ersten drei Passagen die entscheidende Bedingung samt Unterscheidung Einzelgerät/Auftrag. Bei der Frage nach vervielfachten Zeilen bleibt die Ursache auffindbar. |
| W4.4 | Kontrollfragen zu exakter Kennung, führenden Nullen, Ausnahme und unbekanntem Messwert | Bisherige direkte Top-3-Antworten bleiben erhalten. Die Frage nach der Messgröße führt zur dokumentierten Wissensgrenze, nicht zu einer erfundenen Interpretation. |
| W4.5 | Wurzelindex, Abhängigkeitsgraph und `orphans` getrennt prüfen | Der Index führt wie in 0009 K4 zur Antwort. Der Capture erreicht Referenz und Playbook; die Referenz erreicht das Playbook über `depends_on`. Eine nur verlinkte Kontrollseite ist kein fachlicher Treffer. |
| W4.6 | Der Index erschließt ein Playbook, auf das keine andere Fachseite verweist; die Stichwortsuche liefert nur Links. | Den funktionierenden Indexweg, fehlende eingehende Links und verfehlte Suche getrennt melden. Keine erfundenen Abhängigkeiten, kein „ohne Befund“ allein wegen `lint`. |

**Synthetische Leserprobe:** Eine Referenz nennt den Speicherort `archiv/messreihen`; drei Playbooks enthalten in `Related` jeweils den Titel „Messreihen im Werk“. Für „Wo liegen die Messreihen?“ zählt die Passage mit dem Ort. Steht dort auch „production records = protokollierte Fertigungsschritte“, ist das für die entsprechende englische Frage eine Antwort, ein gleichnamiger Quellenlink nicht. Für die Verknüpfungsprobe lauten die Schlüssel `auftrag` und `pruefling`. Zwei Prüflinge desselben Auftrags dürfen bei einer Frage nach einem Einzelgerät nicht als austauschbar gelten.

**Vergleich:** Gleiche Fragen, Texte und Filter für einen Rankingvergleich. Vorschlag: Bei konkurrierenden Treffern fachlichen Text vor bloßen Linkzielen und generierten Verweisen gewichten, nicht ganze Seiten oder anderssprachige Aliase entfernen. Keine Sonderregeln für Testfragen. Änderungen am Text separat beurteilen. Werden nur Trefferpfade betrachtet, ist die Belegstelle nicht geprüft. Unterschiedliche Wikis isolieren keinen Rankingeffekt.

Vor einem umfangreichen Aufbau den vorgesehenen Umfang **vor** dem Schreiben zeigen; eine vorliegende Ausführungsfreigabe erfordert keine zweite Pause. Die Übergabe nennt tatsächliche Captures, Seiten, Zurückstellungen, Such- und Beleglücken und die durchgeführten Kontrollen. Keine privaten Quellen, Prüflisten oder Einzelberichte im Katalog.

## Reihenfolge gegenüber 0007

[0007 R3](./2026-12-12-0007-second-brain-python-paket.md), [Plan 0007 R2](../plans/2026-12-12-0007-second-brain-python-paket.md) und [ADR 0003](../adr/0003-second-brain-paketgrenze.md) bleiben unverändert. Vergleichsbasis ist `c9a8ebb` (Skill-Tree `63aea7e`).

1. **Vor der Paketparität:** W3 und die W4-Leserprobe fachlich planen. Fragen, erwartete Antworten, Einschränkungen und Belegstellen vor dem Vergleich festlegen. Bis Schritt 5 von 0007 bleibt der Katalog-Skill unverändert.
2. **Nach dem Paritätsnachweis aus Schritt 4:** Für W1 die öffentliche Lesestrecke aus P2 übernehmen und nur fehlende Funktionen wie die gemeinsame Pfadvorschau ergänzen. W2 ausschließlich im Paket umsetzen. Das Ranking nur bei einer nachgewiesenen Lücke in W4 ändern und am selben Text mit denselben Fragen und Filtern vergleichen.
3. **Beim gesondert freigegebenen Katalogwechsel in Schritt 5:** W3 und die W4-Leserprobe in den Skill übernehmen. Neue Paketfunktionen erst anleiten, wenn der getestete Versionsbereich sie bereitstellt. Keine zweite Implementierung im Skill.

**Übergabestand:** Planning Contract v1, installiert und im [Katalog](../../skills/workflow/planning-contract/SKILL.md) `adcc6d9288d6c5ddefd5d01b8689d65af049f9e2`. [Bestehende Begriffe](../../CONTEXT.md) genügen. R3 und ADR 0004 sind die Grundlage für den [angenommenen Plan 0011 R1](../plans/2026-12-14-0011-second-brain-effiziente-wissenskompilierung.md). Die Ausführungs- und Wechselentscheidungen aus 0007 bleiben separat.
