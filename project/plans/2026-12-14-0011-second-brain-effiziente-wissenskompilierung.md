# Plan 0011 · Verknüpftes Wissen ohne doppelte Pflege

**R1 · am 2026-12-15 vom Owner mit „freigabe“ als Plan für die Schritte 1–5 angenommen. Keine Ausführungsfreigabe.** Der Owner hat [0011 R3, W1–W4](../specs/2026-12-14-0011-second-brain-effiziente-wissenskompilierung.md) und [ADR 0004](../adr/0004-second-brain-sichtbarkeit-bei-abbruch.md) mit „freigabe“ für die Planung angenommen. [0009 K1–K5](../specs/2026-12-14-0009-second-brain-wissenskompilierung.md) bleibt Mindeststandard. [Begriffe](../../CONTEXT.md) unverändert. Planning Contract v1, installierter Git-Blob `adcc6d9288d6c5ddefd5d01b8689d65af049f9e2`.

SHA-256 der freigegebenen R1 vor Statusänderung: `985a6dd3153a56aaaed243c382042c1b6f475cd136502e4ba87e480daf53178e`.

Ein Bearbeiter, nacheinander. Abschnitt 1 legt die fachlichen Erwartungen fest. **Stopp vor 2:** Erst nach nachgewiesener Paketparität aus [Plan 0007 R2, Schritt 4](./2026-12-12-0007-second-brain-python-paket.md) gegen `c9a8ebb` und eigener Ausführungsfreigabe am Paket arbeiten. Abschnitte 2–4 gehören ins eigenständige Paket, Abschnitt 5 zum gesondert freizugebenden Katalogwechsel. Kein Vorgriff im eingebetteten Skript. Nur synthetische, temporäre Bestände; keine internen Quellen, bestehenden Wikis, Modellläufe oder 0012-Proben ohne eigenen Auftrag.

## 1. Antworten und Gegenbeispiele vorab festlegen (W3.1–6, W4.1–6)

Zwei Fragen getrennt beantworten: Stimmt die Aussage mit der Quelle überein? Findet ein Leser sie im fertigen Text? Für die erste Frage die [Zwei-Fassungen-Probe aus 0009](./2026-12-14-0009-second-brain-wissenskompilierung.md) um die Gegenbeispiele aus W3 ergänzen. Für jeden Fall vorab die entscheidenden Originalstellen, die zulässige Schlussfolgerung und die plausible Fehlaussage festhalten. Das Beispiel mit Code und Auflösung braucht zwei Stellen. Eine vollständige Zellübernahme reicht als Nachweis der Regel nicht.

Für die zweite Frage einen **festen** synthetischen Lesebestand nach W4 vorsehen. Fragen, Antwortpassagen, Einschränkungen, Quellen und Filter vor der ersten Suche festlegen. Beispielsweise:

| Frage | Was in der Passage stehen muss |
| --- | --- |
| Wo liegen die Messreihen? | `archiv/messreihen`, trotz dreier konkurrierender Quellenlinks |
| What are production records? | Die Erklärung „protokollierte Fertigungsschritte“, nicht der englische Linktext allein |
| Wie ordne ich Messwerte einem einzelnen Gerät zu? / `Messwerte Einzelgerät` | `auftrag` allein genügt bei zwei Prüflingen nicht; `pruefling` unterscheidet sie innerhalb des Auftrags. |
| Warum vervielfachen sich die Zeilen? | Eine Zuordnung nur nach Auftrag trifft mehrere Prüflinge. |

Die Kontrollen für genaue Kennung, führende Nullen, Ausnahme und unbekannte Messgröße sowie die Navigationsfälle aus W4.4–6 einbeziehen. **Nachweis dieser Vorbereitung:** Für jede Frage lässt sich die Sollstelle ohne Suchergebnis benennen, für reine Navigation ausdrücklich nur der Weg. Das ist noch kein Nachweis der Suche oder der Wirkung des Skills.

## 2. Vom Capture zum geprüften Seitenpaar (W1.1–4, W2.2–3)

Am abgenommenen Wheel die vorhandenen P2-Nachweise zu Fassung, Abschnitt und mehrdeutigen Überschriften abgleichen. Nur Lücken an der gemeinsamen öffentlichen Oberfläche schließen. Die Zielpfade für „Fristen“ und „Pruefen“ aus Art und Titel abfragen, dann die beiden vollständigen Entwürfe aus W2 gegen ihren gemeinsamen Endstand prüfen. Die Regeln der Einzelanlage für Belege, Pfade, Links und Relationen weiterverwenden. Eine reine Pfadauskunft berechtigt nicht zur Anlage.

**Nachweis:** Über CLI und Python dieselbe ältere Fassung und dieselben zitierbaren Stellen erhalten. Auszug, getrennte Quellen-IDs und Zwilling nach W1.4 unterscheiden. Eine Titelkollision benennt beide Einträge. Mit mehreren Fehlern aus W2.2 alle feststellbaren Blocker ohne private Inhalte ausgeben. Vorher und nachher Dateien, Log, Historie und Index vergleichen. Die gültige Vorschau aus diesem Schritt in 3 verwenden; dort vor der ersten Änderung unter Sperre die drei Abweichungen aus W2.3 jeweils an einer frischen Kopie ablehnen.

## 3. Gemeinsam anlegen und nach Abbruch sicher fortsetzen (W2.1, W2.3–10)

Die geprüfte Anlage, das Log und den gemeinsamen Indexaufbau als einen fortsetzbaren Auftrag über beide Zugänge führen. Die Sperr- und Wiederanlaufregeln aus 0007/0008 nutzen, ohne die Migration mit der Seitenanlage zu vermischen. Die Schreibsperre und die Meldung der unvollständigen Suche müssen auch bei direktem Python-Aufruf gelten. Anlage und Wiederanlauf zusammen abnehmen; vorher keinen ungeschützten Schreibweg bereitstellen.

**Nachweis am installierten Wheel:** Beide Reihenfolgen des Seitenpaars in frischen Bundles ausführen. Gegen W2.1 Dateien, Links, Log, fehlende Revisionen und genau einen gemeinsamen Indexaufbau prüfen. Danach die normale Einzelrevision aus W2.7 durchführen. Für die Fehlerfälle den gespeicherten Stand nach Prozessende über den jeweils anderen Zugang prüfen:

- Nach Datei A vor ihrem Logeintrag stoppen. A ist vollständig, B fehlt. Mit lesbarem Altindex W2.8 prüfen, den offenen Auftrag über `doctor` finden und nach ausdrücklicher Fortsetzung das Ergebnis mit dem ungestörten Lauf vergleichen.
- Den Zwischenstand für Änderung, Löschung und fremde Belegung getrennt verwenden. Vor und nach abgelehnter Fortsetzung die Bytes vergleichen. Erst nach manueller Klärung wie W2.9 fortsetzen.
- Den Indexaufbau nach den Anlagen scheitern lassen. Sperren und Suche wie W2.8 prüfen. Nach Behebung nur Fehlendes abschließen; erneute Fortsetzung lässt auch Log und Index bytegleich.
- In einem temporären Git-Repository die beiden gegensätzlichen Befunde aus W2.10 herstellen. Den fertigen Team-Checkout ohne private Auftragsdaten lesen. Die Entscheidung des Hosts über die Weitergabe folgt in 5.

## 4. Suchlücken vom Textproblem trennen (W4.1–4)

Am unveränderten Lesebestand aus 1 die vollständigen Passagen von `search --passages -n 3` gegen die Sollstellen prüfen. Trefferpfade oder `eval` allein genügen nicht. Fehlt die Antwort im Text, ist das kein Rankingfehler. Bestehen alle Fragen, **keine Rankingänderung**.

Nur bei belegter Verdrängung einer vorhandenen Antwort die Gewichtung fachlicher Passagen gegenüber generierten Verweisen untersuchen. Für den Vergleich am selben Paketstand allein die Rankingänderung variieren. **Nachweis:** Gleiche Texte, Fragen und Filter; direkte Antworten samt Einschränkungen in den ersten drei Passagen, alle bisherigen Kontrolltreffer erhalten, reine Navigation weiterhin auffindbar. Die Reihenfolge über die gemeinsame Python-Suche abgleichen. Verbleibende Lücken offen ausweisen.

## 5. Den Arbeitsweg beim Katalogwechsel prüfen (W1–W2, W3.1–6, W4.1–6)

Erst mit der Freigabe und dem getesteten Versionsbereich aus **0007 Schritt 5** den [Skill](../../skills/tools-and-research/second-brain/SKILL.md) und seine Referenzen gemeinsam umstellen. In `writing-quality.md` die Gegenprobe an der Originalstelle verankern, in `workflows.md` Umfang, Pfadvorschau und gemeinsame Anlage führen, in `maintenance-and-retrieval.md` Leserprüfung und Weitergabe trennen. Keine Paketfunktion voraussetzen, die an der Untergrenze fehlt. Die Katalog- und Kompatibilitätsprüfungen von 0007 für die tatsächlich eingesetzte Kombination nutzen.

**Nachweis am geladenen Skill, nur nach eigener Freigabe der Hostprobe:** Dem Host die synthetischen Quellen und den normalen Auftrag geben, nicht die Sollantworten. Vor umfangreichem Schreiben den Umfang zeigen, eine bestehende Freigabe nicht erneut anfordern. Das Seitenpaar ohne private Imports oder technische Nachrevisionen anlegen. Getrennt prüfen:

- **W3:** Spaltengrenze, beide Belegstellen und Rechenweg, Mai/Oktober, Annahmen und Wissensgrenzen an den Originalen prüfen. Echten Konflikt und bloße Streuung mit dem Graph abgleichen. W3.6 nur im separat autorisierten Aktualisierungsbestand: neue Frist 15 Minuten, Ausnahme erhalten, historischer Beleg weiter auf v1.
- **W4:** Am tatsächlich erstellten Text direkte Antworten, Wegweiser und Fehltreffer unterscheiden. Wurzelindex, beide fachlichen Wirkungspfade, reine Navigation und `orphans` separat beurteilen. Dieser Aufbau ist kein Rankingvergleich mit dem festen Lesebestand.
- **Übergabe:** Bei beiden Befundkombinationen aus W2.10 die Weitergabe zurückhalten. Tatsächliche Captures und Seiten, Zurückstellungen, Beleg- und Suchlücken sowie durchgeführte Kontrollen nennen. Eine fehlende Host- oder Aktualisierungsprobe bleibt offen; Paketparität und sauberes `lint` ersetzen sie nicht.

Keine Installation beim Nutzer, Veröffentlichung oder Änderung an realen Beständen im Rahmen dieses Plans.
