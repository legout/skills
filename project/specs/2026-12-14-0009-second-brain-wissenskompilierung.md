# 0009 · Second Brain: Wissen ohne stille Verluste kompilieren

**R3 · am 2026-12-14 vom Owner mit „ok. umsetzen.“ für K1–K5 angenommen und zur Umsetzung nach Plan R2 freigegeben.** Zuvor beauftragte der Owner die Überarbeitung und Nachprüfung von Fassungswechsel, Abhängigkeiten und Indexpflege („1.-3. machen. vor 4. erst noch einmal anhalten“). Grundlage: R2 (K1–K5), mit „Alle drei freigeben“ für die Planung angenommen. [Plan R2](../plans/2026-12-14-0009-second-brain-wissenskompilierung.md). Baut auf [0006 A3/B1–B3](./2026-12-12-0006-second-brain-portable-wissensbasis.md) auf. Unabhängig von der mechanischen [Migration 0008](./2026-12-14-0008-second-brain-doctor-repair.md); vor der [Paketgrenze 0007](./2026-12-12-0007-second-brain-python-paket.md) erproben.

## Ziel und Grenze

Ein Leser soll eine Frage beantworten oder eine Aufgabe ausführen können, die entscheidende Ausnahme sehen und die Aussage bis zur richtigen Originalfassung zurückverfolgen. Der Vergleich zweier Wikis aus denselben Dokumenten zeigte: Mehr Seiten und gültige Links schützen weder vor verlorenen Sonderfällen noch vor unterschiedlichen Fassungen derselben Regel. Der Host prüft den fachlichen Gehalt. Die CLI bleibt für Dateien, Belege, Suche und strukturelle Prüfungen zuständig.

Die folgenden Regeln ergänzen die Anleitung für einen vollständigen Aufbau oder eine fachliche Aktualisierung. Bei Teilaufträgen gelten sie für den beauftragten Ausschnitt. Keine neue CLI, kein anderes Ranking, keine festgelegte Seitenzahl, kein neues Metadatenformat, keine Migration. Ein ausdrücklich reiner Capture-Auftrag bleibt ein solcher.

## K1 · Vollständigkeit beginnt bei der Quelle

- Vor dem Schreiben die relevanten Abschnitte, Tabellen, Bilder, Sprachen und Anwendungsfälle lesen. `full` nur bei vollständigem Lesetext; eine ausgelassene Sprachspalte, gekürzte Tabelle oder Auswahl ist `excerpt`, auch wenn der Host sie inhaltlich für gleichwertig hält. Umfang, fehlende Teile und nicht auflösbare Bildinformationen am Anfang nennen. Eine Zusammenfassung ist kein Ersatz für das Original.
- Jeden eigenständig nutzbaren Inhalt einem Ziel zuordnen oder mit Grund und vorgesehenem Ziel ausdrücklich zurückstellen. Dazu gehören Randfälle, Gegenbeispiele, Stichproben, Arbeitsabläufe und Grenzen der Daten. Ein Detail darf im Capture bleiben, wenn die zuständige Seite es als Nachschlageziel präzise erschließt. Ein pauschaler Quellenlink reicht für eine handlungsentscheidende Ausnahme nicht.
- Die Zuordnung ist eine Arbeitshilfe, keine weitere Datei im Wiki. Vor Abschluss offene Punkte mit der tatsächlichen Synthese abgleichen.

## K2 · Eine zuständige Seite pro Regel

Eine Referenz besitzt die vollständigen Werte oder die genaue Regel. Andere Seiten verlinken dorthin, statt unabhängig gepflegte Fassungen derselben Tabelle, Formel oder Join-Bedingung zu führen. Eine kurze Erklärung der Bedeutung am Einsatzort ist erwünscht. Eine Sammlung nach eigenständigen Leserfragen, Geltungsbereichen oder Änderungsgründen trennen, nicht nach Zeilenzahl. Zusammengehörige Varianten und ihre Ausnahmen bleiben vergleichbar. Kein Artefakt je Feld, Sprache oder bloßer Erwähnung.

Ein Konzept erklärt die Bedeutung, eine Entität den konkreten Gegenstand, ein Thema verbindet Quellen. Ein Playbook führt von einer realen Ausgangsfrage über Eingaben und Entscheidungen bis zum Ergebnis und seiner Prüfung. Mehrere kleine Fälle dürfen einen Ablauf teilen. Wer nur das Playbook liest, erkennt, welche Variante wann gilt und wo die genauen Regeln stehen.

## K3 · Beleg und Aussage müssen zusammenpassen

- Regel und Ausnahme gemeinsam darstellen. Bei operativen Anweisungen Eingangsdaten, Datentypen, Einheit, Richtung, Schlüssel, Granularität und relevante Sonderfälle erhalten. Keine verkürzte Bedingung als ausführbares Beispiel ausgeben. Eine technische oder zeitliche Variante nicht kommentarlos auf eine andere übertragen.
- Direkt neben wesentlichen Aussagen den **genauen** Capture-Anker und die Originalfundstelle nennen. Für die entscheidenden Regeln, Ausnahmen und Beispiele die verlinkte Passage allein lesen: Belegt sie tatsächlich die Aussage? Eine benachbarte Tabelle, ein ähnlich lautender Titel oder ein erfolgreicher `lint` reichen nicht. Bei fehlender eindeutiger Passage die Lücke nennen, keinen Beleg erfinden.
- Bei einer fachlichen Aktualisierung die bisher belegte Fassung mit der jetzt maßgeblichen vergleichen. Geänderte Regeln und fortgeltende Ausnahmen in der zuständigen Referenz und den abhängigen Anleitungen prüfen. Aktuelle Aussagen mit der dafür gültigen Fassung belegen, historische Aussagen bei ihrer damaligen Belegstelle belassen. Ein gültiger alter Anker beweist keine Aktualität. Ein inhaltsgleicher Zwilling nach 0008 ist weder eine fachliche Änderung noch eine zweite unabhängige Quelle.
- Quellenaussage, Beobachtung mit Zeitpunkt und Grundgesamtheit, Schlussfolgerung mit Prämissen sowie offene Frage unterscheiden. Bei quellenübergreifenden Schlüssen den stärksten Einwand und einen möglichen Klärungsweg nennen. Nicht dokumentiert ist kein Gegenbeweis. Tatsächliche offene Widersprüche beidseitig belegen und deklarieren. Fachliche Abhängigkeiten über `## Relations` nach 0006 B3 ausdrücken; Navigation allein ist keine Abhängigkeit.

**Gegenprobe vor der Übergabe:** Jeden als Quellenbeispiel bezeichneten Identifikator am angegebenen Ort vollständig abgleichen, einschließlich führender Nullen. Bei berechneten Beispielen nur den Eingangswert der Quelle zuschreiben und die Berechnung benennen. Synthetische Werte ausdrücklich als solche kennzeichnen oder weglassen. Eine plausible Dekodierung beweist keine Herkunft. Eine Zusammenfassung darf eine Vermutung nicht zur Tatsache machen. Auch Erwartungen im letzten Prüfschritt eines Playbooks (z. B. genau eine Messung pro Gerät) brauchen einen Beleg oder eine klare Kennzeichnung als zu prüfende Annahme.

## K4 · Mit Leserfragen prüfen

Beim Neuaufbau im Wurzelindex einen Einstieg nach Aufgaben und Begriffen anlegen, einschließlich der Bezeichnungen aus den Suchsprachen. Im bestehenden Bundle menschlich verfasste Indextexte erhalten. Änderungen daran benötigen ausdrückliche Zustimmung; fehlt sie, die Navigationslücke und den vorgeschlagenen Verweis melden. Den generierten Block nicht von Hand ändern. Ein vorgeschlagener Weg zählt nicht als vorhandener Leserweg.

Vor der Suche aus den Quellen Fragen mit erwarteter Antwort, entscheidender Einschränkung und Beleg auswählen: gezielter Fachbegriff, anderssprachiges Synonym, natürlicher Arbeitsauftrag, Ausnahme und eine unbeantwortbare Frage. Ohne Kenntnis der Dateinamen mit `search --passages -n 3` und vom Wurzelindex aus prüfen. Den Rang der ersten nützlichen Passage, nötige Verweise und Fehlgriffe unterscheiden. Ein Stichworttreffer ohne Antwort ist kein Beleg.

Wenn die konkrete Antwort nicht direkt erscheint, muss ein klar bezeichneter Weg von einem Einstieg über höchstens eine weitere gepflegte Seite zur Antwort führen. Für den Beleg darf der Leser danach den zugehörigen Capture öffnen. Nicht beantwortbare Fragen bleiben offen. Bei Lücken zuerst Gliederung, Überschriften, Aliase und Verweise prüfen, keine künstlichen Suchwortlisten.

Für ein Playbook, das von einer Referenz abhängt, beide Wege getrennt prüfen: `graph impact <capture>` muss von der maßgeblichen Quelle zur Referenz und zum Playbook führen, `graph impact <referenz>` von der Referenz zum Playbook. Ein direkter Beleglink im Playbook ersetzt den zweiten Nachweis nicht. Eine nur zur Navigation verlinkte Seite darf in keinem der beiden Ergebnisse erscheinen.

Die erste nützliche Passage im Zusammenhang lesen und als direkte Antwort, Wegweiser oder Fehlgriff bewerten. Bei einer offenen Frage zählt eine ausdrückliche Wissensgrenze, nicht ein bloßer Treffer für den Suchbegriff. Deklarierte Konflikte mit `graph contradictions` abgleichen: Für jeden im Text als offen ausgewiesenen Widerspruch muss die zuständige Seite eine passende `contradicts`-Beziehung zur Gegenposition liefern. Belege beider Seiten lesen. Zwei verschiedene Bezugsgrößen oder eine unbelegte Vermutung statt einer zweiten Aussage sind kein Widerspruch. Bei leerem Graph trotz ausgewiesener Konflikte ist die Prüfung nicht bestanden; keine Sollzahl künstlich erfüllen.

## K5 · Neuaufbau und Abnahme

Nur mit Zustimmung in einem **neuen** Bundle aufbauen. Alte Wikis weder überschreiben noch ungeprüft als Quelle verwenden. Zuerst aus den Originalen kompilieren, danach gegen die autorisierten Vorgänger vergleichen. Für jede bislang lösbare Kernaufgabe prüfen, ob Antwort, Ausnahme und belastbarer Beleg weiterhin erreichbar sind. Frühere Fehler nicht konservieren; über Abweichungen entscheidet das Original. Bei unzugänglichen oder geänderten Quellen den Vergleich entsprechend begrenzen.

**Abnahmebeispiele für den Praxisversuch** (keine domänenspezifischen Vorgaben für die spätere Skill-Anleitung):

1. Eine zweisprachige Vorschrift ist ehrlich erfasst. Eine aktuelle Kennung lässt sich bis zum Beispielergebnis dekodieren, historische Tabellen und auffällige Originalwerte bleiben auffindbar. Die Gleichsetzung mit einem Feld eines anderen Systems ist als Ableitung belegt.
2. Von einem Auftrag oder einer Seriennummer gelangt man zum richtigen Datenbestand, zum eindeutigen Vergleich beider Join-Seiten und zur Prüfung der Zeilenvervielfachung. Kundenauftrag, Gerät und Schemavarianten werden nicht verwechselt. Die Ausnahme bei fehlenden Daten einer Quelltabelle bleibt erhalten.
3. Ein dokumentierter Workshop-Fall ist als Vorgehen nutzbar. Datiertes Beispiel, unbekannte Messgröße und unbestätigte Feldzuordnung bleiben als solche erkennbar. Ein fehlender Begriff wird nicht als Synonym erfunden.
4. Feste Suchproben, Beleg-Lesetest und Vergleich mit beiden Vorgängern zeigen Gewinne und Verluste getrennt. Kritische falsche Aussagen, still verlorene Ausnahmen oder unzutreffendes `full` verhindern die fachliche Abnahme, auch bei strukturell sauberem `lint`.

**Aktualisierungsprobe:** Nach dem Neuaufbau ändert eine zweite Fassung derselben Quelle eine Regel, lässt aber eine Ausnahme bestehen. Der Leser erhält für den Normalfall das neue Ergebnis, für den Ausnahmefall weiterhin das bisherige. Beide Antworten sind an der zweiten Fassung prüfbar; die ausdrücklich historische Antwort bleibt an der ersten belegt. Ein bloßer Fassungswechsel ist kein offener Widerspruch. Eine veraltete aktuelle Anleitung oder verlorene Ausnahme verhindert die Abnahme.

**Nachprüfung R2:** Den Erstversuch erhalten. Auf einer separaten Kopie die Herkunft der im Playbook verwendeten Beispiele, die Aussagekraft der Übersichtsseite, die Messwertauswahl und die tatsächlich offenen Widersprüche korrigieren. An den betroffenen Originalstellen und mit denselben betroffenen Fragen prüfen, außerdem die erwarteten Konfliktziele und den Weg von der Übersicht zur genauen Regel. Ein erfolgreicher manueller Korrekturlauf belegt nicht, dass die Anleitung allein einen neuen Aufbau zuverlässig steuert.

Der Abschluss nennt Captures, gepflegte Seiten, begründete Zurückstellungen und verbleibende Such- oder Beleglücken. Kein Prüfprotokoll im Bundle, keine privaten Quellen oder Einzelberichte im öffentlichen Katalog.

**Übergabe:** Planning Contract v1 (installierter Git-Blob `fd2eb08949a360afddfeb85c308e1b5f22d71a05`); [bestehende Begriffe](../../CONTEXT.md). Keine neue dauerhafte Architekturentscheidung. Die Probe mit 0.7.0 und die manuelle Nachprüfung an einer eigenen Kopie sind keine Abnahme der geänderten Skill-Anleitung.
