# 0006 · Second Brain als portable Wissensbasis für Einzelne und Teams

**R3 · 2026-12-12 · freigegeben (approved).** Owner-Freigabe von R3 am 2026-12-12 („es gibt eine R3 die freigegeben ist von mir“); freigegebener Text SHA-256 `87d888a97ee9ab575b1064e87639dc35ef266d1929a855835950b3106de5cd23` (vor dieser Statuszeile). Owner: „Alle drei Etappen“, „Kompatibel, keine Migration“; Entscheidungen zu R2 siehe unten. Keine Ausführungsfreigabe. [Plan](../plans/2026-12-12-0006-second-brain-portable-wissensbasis.md) · [Begriffe](../../CONTEXT.md) · [Quellenidentität](../adr/0001-second-brain-quellenidentitaet.md) · [spätere Paketgrenze](./2026-12-12-0007-second-brain-python-paket.md)

**Owner-Entscheidungen zu R2 (2026-12-12):** B3 im vollen Umfang (sieben Typen, vier Abfragen); Belegstelle als Überschrift-Anker; C2 als CLI-Funktion gestrichen und nur dokumentiert; keine JSON-Ausgabe in 0006, Logik und Ausgabe nur trennen; Komposita-Rückfall über optionales FTS5-`trigram`; C3 in A2 eingefaltet; Projektwurzel standardmäßig der Elternordner des Bundles; `lint --share` liest den Dateisatz über `git ls-files`.

**R3:** Präzisiert die Trennung der Capture-Ketten, die Ankerbildung, den Suchrückfall je Begriff, die Richtung der Auswirkungsanalyse und die Prüfung von `repo:`-Originalen im Git-Index. Die ADR bleibt unverändert.

## Ausgangslage und Entscheidung

Im lokalen Vergleich von vier Wikis auf denselben drei Dokumenten funktionierten die kompakte Synthese, das Abfrage-Playbook und die Suche bis in die Captures gut. Der Test zeigte aber vier konkrete Lücken: Ein Rechnerwechsel machte Originalverweise unbrauchbar (alle Captures enthalten `file:///Users/…`), „Stückliste“ traf und „bill of materials“ nicht, eine als vollständig beschriebene Seite kürzte Beispiele, und eine ganze Quellseite war als Beleg zu grob. Ein anderes Wiki lieferte präzise aussehende Zeilenangaben, die nur die Werte, nicht deren Bedeutung belegten. Das ist eine Stichprobe, kein Produktbenchmark. Keine privaten Quellen oder Berichte in diesen Katalog übernehmen.

Wir erweitern die [Adoption 0005](./2026-12-09-0005-second-brain-adoption.md), statt eine zweite Anwendung zu bauen. Anders als bei der [ersten Abwägung](../research/2026-12-09-second-brain-three-implementations.md) gibt es jetzt konkrete Nutzer für portable IDs und gerichtete Beziehungen: das Team mit mehreren Checkouts und die Person, die eine geänderte Vorschrift nachverfolgt. Die [Grenze zwischen Team und Unternehmen](../research/2026-09-29-second-brain-landscape-and-company-brain.md) bleibt bestehen.

**Gemeinsamer Vertrag:** Markdown bleibt maßgeblich; SQLite ist lokal und neu aufbaubar. Der Host liest, übersetzt und synthetisiert. Die CLI verwaltet, findet und prüft, ruft weder Modelle noch externe Quellen auf. Bestehende Ordner, Standard-Markdown, OKF-v0.2-Bestand (zusätzliche Frontmatter-Schlüssel sind dort ausdrücklich erlaubt), Python 3.9+ und Standardbibliothek bleiben. Neue Metadaten sind additive Erweiterungen. Keine automatische Migration, kein eingebauter Konverter, kein Server, kein zweiter Schreibweg. Ändert sich das Indexlayout, genügt wie bisher ein autorisiertes `index`; `search` und `lint` sagen das. Das ist ein Neuaufbau aus unverändertem Markdown, keine Migration.

**Vorbereitung auf 0007, ohne sie vorwegzunehmen:** Neue Logik liegt in Funktionen, die Daten zurückgeben oder einen `ValueError` mit verständlicher Meldung auslösen; nur die `cmd_*`-Funktionen geben aus und beenden. Die neuen Formate (Quellen-ID, Quellenadresse, Belegstelle, Beziehungsabschnitt, Passage) beschreibt eine Formatreferenz des Skills. Sie ist der Vertrag, den eine spätere API und andere Leser wie Ariadne verwenden können. Kein API-Modul, keine JSON-Ausgabe und keine Änderung an Ariadne in 0006.

## Etappe 1 · Vom Dokument zur portablen Wissensseite

### A1 · Eine Wissenssprache, mehrere Suchsprachen

`sb init --language de --search-languages de,en` schreibt die Regeln in den Abschnitt „Owner conventions“ der `schema.md`, aber nur, wenn das Bundle neu angelegt wird. Ohne Angaben gilt die bisherige Sprachregel. Ein erneutes `init` überschreibt keine Regeln; bei abweichenden Wünschen verweist es auf die Datei. Die Suchsprachen sind ein Auftrag zur Alias-Pflege, keine automatische Übersetzung und kein Filter, der fremdsprachige Treffer ausblendet.

Der Agent übernimmt Originaltext, Zitate, Fachcodes und Spaltennamen unverändert. Er schreibt gepflegte Seiten in der Wissenssprache, antwortet in der Fragesprache und kennzeichnet abgeleitete Übersetzungen. `page` nimmt wiederholbare `--alias`-Angaben entgegen: Weglassen erhält bestehende Aliase, explizite Angaben ersetzen die Liste, `--alias ''` leert sie. Redaktionelle Regeln sind keine technische Spracherkennung.

**Abnahme:** Deutsches Bundle, englische Richtlinie, deutsche Ergänzung. Eine deutsche Seite „Stückliste“ mit Alias „bill of materials“ erscheint bei beiden Suchanfragen unter den ersten drei Treffern. Eine englische Antwort verweist auf dieselben Stellen. Eine spätere Revision ohne Alias-Option und ein Index-Neubau erhalten beide Zugänge. Kein zweiter zu synchronisierender Artikel.

### A2 · Portabel aufnehmen, ohne Historie zu verlieren

Eine Aufnahme ist portabel, wenn sie mit `capture --source-id <ID> --source <Adresse> [--source-version <V>] [--original <lokale Arbeitskopie>]` erfolgt. Die **Quellen-ID** wählt der Owner oder der Host bewusst (`[a-z0-9][a-z0-9._-]*`, höchstens 80 Zeichen). Sie wird nie aus Dateiname, Pfad oder Hash geraten, ist innerhalb eines Bundles eindeutig pro fachlicher Quelle und wird bei jeder neuen Fassung wiederverwendet. Ein Umzug zwischen Speichern gilt erst dann als dieselbe Quelle, wenn bewusst dieselbe ID angegeben wird.

**Zulässige Quellenadressen** im portablen Modus:

| Form | Bedeutung |
|---|---|
| `repo:<relativer/pfad>` | Datei relativ zur Projektwurzel. Standard ist der Elternordner des Bundles (passt zu `repo/knowledge/`), abweichend `--project-root <pfad>`, das nie gespeichert wird. Kein `..`, kein Ausbruch über Symlinks, die Datei muss existieren. |
| `s3://<bucket>/<key>` | Objekt in S3 oder kompatiblem Speicher; eine verfügbare `VersionId` gehört in `--source-version`. Ein ETag ist kein Inhaltsnachweis. |
| `msgraph:drives/<drive-id>/items/<item-id>` | OneDrive- oder SharePoint-Element; eine Versions-ID gehört in `--source-version`. Ein dauerhafter Weblink kann zusätzlich als `https`-Adresse in einer Seite stehen. |
| `https://…` | ohne Benutzerinfo, Query und Fragment. |

Alles andere wird vor dem ersten Schreiben abgelehnt, ebenso jede Adresse, die Zugangsdaten, eine Signatur oder temporäre Downloadparameter enthält; die Fehlermeldung nennt die Regel, nicht den Wert. `--original` ist nur Arbeitsmaterial zum Hashen und gegebenenfalls Archivieren. Im portablen Modus gelangen weder sein Pfad noch ein `file:///…` in Metadaten, Links oder Log. Originalbytes und gelieferter Text werden getrennt gehasht, sofern vorhanden. Ein Hash ersetzt keine Kopie. Nur ein `repo:`-Original darf als relativer Link aus dem Bundle in das Projekt zeigen. Das lockert nicht die übrigen Schreib- und Linkgrenzen des Bundles.

Ein erneuter Import desselben Stands erzeugt keinen weiteren Capture. Derselbe Stand heißt: gleiche ID, Adresse und externe Version, gleiche Original- und Texthashes, gleicher Umfang und gleiche Herkunftsprojekte, und eine angeforderte Archivkopie besteht bereits. Eine neue Fassung oder eine geänderte Adresse erzeugt einen neuen Capture mit Vorgänger innerhalb derselben Kette.

Für die Wiederverwendung einer Aufnahme und die Wahl des Vorgängers gilt dieselbe Grenze:

- Mit `--source-id` zählen nur Captures mit genau dieser ID, auch bei geänderter Adresse.
- Ohne `--source-id` zählen nur Captures ohne Quellen-ID mit gleicher `source_uri`.

Gleiche Adressen oder Hashes verbinden weder verschiedene IDs noch alte und portable Ketten.

**Abnahme:** Dieselbe Projektstruktur in zwei verschiedenen Verzeichnissen erzeugt beim zweiten Import keinen neuen Capture. Zwei lokal bereitgestellte Kopien mit unterschiedlichen Downloadpfaden und gleicher externer Version und gleichem Inhalt erzeugen keinen zweiten Capture; eine neue externe Version ist als Nachfolger nachvollziehbar. Umzug bei konstanter ID und Änderung des Originals sind nachvollziehbar. Eine signierte oder mit Zugangsdaten versehene URL erscheint weder auf Platte noch in der Ausgabe. Bei identischer URI und identischem Inhalt entstehen mit und ohne ID in beiden Importreihenfolgen getrennte Erstaufnahmen. Wiederholungen und Folgefassungen bleiben in ihrer jeweiligen Kette. Alte Pfade werden gemeldet, nicht repariert. Eine unzulässige Quelle hinterlässt weder Capture noch Log-Eintrag. Fehlende Versionierbarkeit wird nicht mit garantierter Wiederherstellbarkeit verwechselt. Kein Cloud-Zugriff durch die CLI.

### A3 · Aufbewahren und kuratieren

Originale bleiben am fachlichen Speicherort oder werden bei autorisierten Anhängen wie bisher archiviert. `full` bezeichnet den vollständigen gelieferten Lesetext. Ein Auszug, eine gekürzte Tabelle oder eine Zusammenfassung ist `excerpt` mit benanntem Umfang. Fehlt bei der Textextraktion ein relevantes grafisches Merkmal, benennt der Host die Lücke. Ein nicht erreichbares Original ist kein Beweis gegen eine Aussage. Der Host gliedert Capture-Text mit eindeutigen Überschriften, damit Belegstellen (B1) möglich sind; der Wortlaut bleibt unverändert.

Der Host ordnet Erklärung, konkrete Entität, Nachschlagetabelle, Synthese und Vorgehen den bestehenden Seitentypen zu. Für eine Tabelle gibt es eine verantwortliche Referenz, keine unabhängigen Kopien. Die kuratierten Einstiege führen mit Kurzbeschreibung zu den wichtigsten Antworten. Datiert berichtete Beobachtungen bleiben mit Bezugszeitraum, Grundgesamtheit und Einschränkung erhalten; sie sind keine aktuelle Messung.

**Abnahme:** Aus einer zweisprachigen Anleitung mit Tabelle und einer späteren Stichprobe lassen sich Bedeutung, vollständige Werte und Vorgehen über verlinkte Seiten finden. Ein Gegenbeispiel zur pauschalen Regel wird sichtbar, ohne dass daraus eine neue allgemeine Regel abgeleitet wird. Keine Mindestzahl von Seiten. Der Nachweis erfolgt durch Lesen gegen die Quellen, nicht durch Wortzählung.

### A4 · Ein sauberer Git-Checkout genügt

Das versionierte Minimum umfasst `schema.md`, fachliche Markdown-Dateien, freigegebene Captures, kuratierte und generierte Indextexte sowie `log.md`. Im Team gehören nur ausdrücklich freigegebene Historie und Originale dazu, und keine Verweise auf Pflichtbelege, die nur privat vorhanden sind. Der Standard ist ein eigenes Bundle als Unterordner, nicht die Git-Wurzel. Lokale Datenbank, temporäre Datenbanken, Locks, private Notizen, Downloads, Zugangsdaten und ungeprüfte Archive werden nicht geteilt. Git steuert Branches, Review und Merge außerhalb der CLI.

**Abnahme:** In einem zweiten Checkout ohne lokale Datenbank liefert ein autorisierter Indexaufbau dieselben Seiten und Suchtreffer, ohne versionierte Dateien zu verändern. Menschlicher Indextext bleibt erhalten. Bei konkurrierenden Revisionen werden beide fachlichen Änderungen und Log-Einträge geprüft; generierte Indexblöcke werden danach neu gebaut. Kein automatisches „letzter Schreibender gewinnt“.

## Etappe 2 · Antworten bis zur Stelle zurückverfolgen

### B1 · Fest gebundene Belege

Eine **Belegstelle** ist ein normaler relativer Markdown-Link aus einer Notiz oder Seite auf einen Capture mit Fragment, z. B. `[102_IN_38, Tabelle 2](../sources/2026-12-11/102-in-38.md#tabelle-2-werkskennungen)`. Daneben steht als Freitext die Originalfundstelle („S. 4, Tabelle 2“). Für das Fragment gilt die Ankerkonvention von Second Brain: Überschriftentext ohne äußeren Leerraum kleinschreiben, nur Buchstaben (einschließlich Umlauten), Ziffern, Leerzeichen, `-` und `_` behalten, dann jedes Leerzeichen durch ein `-` ersetzen. Der Anker darf nicht leer sein und muss im Capture genau einmal vorkommen. Automatische Nummern eines Renderers lösen Mehrdeutigkeit nicht auf. Überschriften in Codeblöcken, im Capture-Kopf und in den generierten Abschnitten `## Original` und `## Previous capture` zählen nicht. Ein Link auf einen Capture ohne Fragment ist eine alte Seitenangabe. Für fachliche Abhängigkeiten gilt B3. Fassung (Capture-Datei) und Anker sind zusammen die Identität.

Der Agent unterscheidet Quellenbefund, datierte Beobachtung, Schluss und offenen Widerspruch. Schlüsse benennen ihre Prämissen, Widersprüche beide Stellen. `verify --by` bleibt eine Review-Bestätigung, keine automatische Wahrheitsprüfung. Eine neue Belegstelle, deren Anker fehlt oder mehrdeutig ist, lehnen `add` und `page` ab, und `lint` meldet sie als strukturellen Fehler. Alte Seitenlinks ohne Anker und zwischenzeitlich ersetzte Belege bleiben Hinweise. Belegstellen werden nicht automatisch auf neuere Fassungen umgebogen. Eine Revision, die eine bisherige Belegstelle (Capture und Anker) entfernt, braucht wie heute `--drop-evidence`.

**Abnahme:** Eine v1-Regel bleibt nach v2 unter ihrem ursprünglichen Wortlaut auffindbar. `Prüfung:  Maß_A-1!` ergibt `prüfung--maß_a-1`. Eine nicht existierende oder doppelte Stelle scheitert. Für Umlaute, Satzzeichen und aufeinanderfolgende Leerzeichen wird das Verhalten von GitHub und GitLab verglichen; Abweichungen werden dokumentiert. Eine existierende Werteliste statt der richtigen Definition kann strukturell bestehen, muss aber beim fachlichen Vergleich auffallen. Ein grüner Strukturcheck wird nicht als inhaltliche Bestätigung dargestellt.

### B2 · Passagen und mehrsprachiges Finden

`index` zerlegt jede Datei an ihren Überschriften (außerhalb von Code) in Passagen. `search --passages` liefert die passende Passage mit Bundle-Pfad und Anker, Herkunft (`capture`, `note` oder `page`) und dem Prüf- und Aktualitätsstand der Datei. Ist die Datei neuer als der Index, wird das angezeigt. Direkte Zitate werden nicht übersetzt oder mit einer Synthese verschmolzen. Fehlt ein eindeutiger Anker, bleibt die Passage auffindbar, aber nicht als Belegstelle zitierbar. Die bisherige Seitensuche, `--fts`, `--all` und `--personal` bleiben mit unveränderter Bedeutung.

Bei einer normalen Passagenanfrage zählt jeder Suchbegriff einzeln. Findet die reguläre Suche für ihn nach den Bestands- und Statusfiltern keine Passage, sucht FTS5 mit `tokenize='trigram'` ergänzend nach dem Teilwort, auch wenn andere Begriffe Treffer liefern. Das gilt nur für Wörter aus mindestens vier Buchstaben; Codes und Kennungen bleiben exakt. Reguläre Treffer stehen vor ergänzten Treffern. Jede Passage erscheint nur einmal. Fehlt `trigram` in der lokalen SQLite-Version (vor 3.34), meldet `search` das einmal und sucht ohne Rückfall weiter. Keine allgemeine semantische Suche und keine Neugewichtung der Seitensuche.

**Abnahme:** „Haltemoment“ findet die Stelle mit „Bremsenhaltemoment“. Bei „Bremse Haltemoment“ steht die Passage mit „Bremse“ zuerst; die andere Passage mit „Bremsenhaltemoment“ erscheint ebenfalls, obwohl der erste Begriff bereits trifft. Ein ähnlicher, aber anderer Code wird kein unscharfer Treffer. Ein Alias führt zu der erklärenden Seite und ihrem Beleg, nicht zu einem als Original getarnten übersetzten Zitat. Ohne passenden Abschnitt gibt es keinen erfundenen Treffer. Seitentreffer, richtige Passage und korrekte Antwort werden getrennt bewertet.

### B3 · Beziehungen und Auswirkung

Bestehende Markdown-Links bleiben gültig. Ergänzend schreibt der Host in eine Seite oder Notiz einen Abschnitt `## Relations`. Jeder Eintrag darin ist eine Listenzeile `- <typ>: [Titel](relativer/pfad.md)`. Erlaubte Typen sind `defined_by`, `derived_from`, `depends_on`, `applies_to`, `contradicts` und `related_to`. `supersedes` wird nicht deklariert, sondern aus den vorhandenen Ketten (`Previous capture`, `Superseded by`) gelesen, damit keine zweite Versionskette entsteht. Ziele sind relativ, bleiben im Bundle, nie in `personal/`, und dürfen Belegstellen sein. `add` und `page` lehnen unbekannte Typen und ungültige Ziele ab; `lint` meldet sie.

`graph neighbors <pfad>`, `graph path <von> <nach>`, `graph impact <pfad>` und `graph contradictions [<pfad>]` lesen die Beziehungen direkt aus Markdown und unterscheiden Navigation, fachliche Abhängigkeit und Konflikt. Für `impact` gelten zwei Laufrichtungen:

- **Von der Grundlage zu ihren Nutzern:** `defined_by`, `derived_from`, `depends_on`, ausdrückliche Belegstellen im Fließtext und interne Belege in `## Sources` werden rückwärts verfolgt. Bloße Links, `## Related`, `related_to` und `applies_to` dienen nur der Navigation. `contradicts` gehört zur Konfliktprüfung. Ein Anker im Ziel einer Relation ändert deren Typ nicht.
- **Von der neuen zur alten Fassung:** `v2 supersedes v1` wird vorwärts verfolgt, damit auch Nutzer älterer Fassungen gefunden werden. Vorgänger sind Zwischenstationen, nicht allein deshalb Prüfziele. Die Gegenrichtung gilt nicht.

Jedes Prüfziel erscheint einmal mit begründendem Pfad. Indexdateien bleiben außen vor. `personal/` ist nie Teil des Graphen. Ein Graph ersetzt weder Fremdschlüssel noch eine SQL-Prüfung.

**Abnahme:** Quelle ← Referenz ← Playbook ergibt bei Änderung der Quelle genau diese zwei Prüfziele mit begründetem Pfad. Bei `impact v2` erscheint eine Seite, die nur v1 zitiert, über den Pfad `v2 → v1 ← Seite`. Bei `impact v1` erscheint eine nur auf v2 gestützte Seite nicht. Ein nur über `## Related` verknüpfter Artikel bleibt außen vor; ein Zyklus terminiert ohne Duplikate. Ein Konflikt bleibt mit beiden Belegen sichtbar. Das Ergebnis hängt nicht vom Zustand des Suchindex ab.

## Etappe 3 · Zusammenarbeit ohne gemeinsamen Privatbestand

### C1 · Freigabegrenze und Review

Ein privates GitHub- oder GitLab-Repository pro gleichberechtigtem Leserkreis. Vor dem ersten Push und vor jeder Erweiterung des Leserkreises gelten **alle** im Repository zugänglichen Fassungen als offengelegt. Ein persönlicher Klon wird nicht als Startpunkt hochgeladen. Bei unklarer Freigabe wird nichts aufgenommen, auch kein Textauszug, Titel oder Suchsnippet. Gemischte Berechtigungen bleiben getrennt. Die Eingrenzung erfolgt vor dem Lesen, nicht erst in der Antwort.

Die Vorprüfung `lint --share` liest ohne Suchindex den **Git-Index**: Maßgeblich sind die dort erfassten Pfade und Inhalte, nicht abweichende Dateien der Arbeitskopie. Ohne Repository oder bei ungelösten Indexkonflikten bricht sie ab.

Der Veröffentlichungskandidat umfasst die im Index erfassten Bundle-Dateien und die darin ausdrücklich referenzierten `repo:`-Originale. Interne Dateilinks müssen im Bundle bleiben. Nur der erzeugte Originallink eines portablen Captures darf hinausführen: Sein Ziel muss exakt der `repo:`-Adresse nach A2 entsprechen und als reguläre Datei im selben Git-Index liegen. Bei abweichender Projektwurzel wird `--project-root` wie beim Import angegeben. Die Ausnahme gilt nicht für andere Links auf dieselbe Datei.

Blocker sind:

- getrackte Datenbanken, Locks und temporäre Indexdateien;
- Dateien unter `personal/`;
- Verweise auf `file://`, absolute oder benutzerbezogene lokale Pfade;
- fehlende oder unzulässige Dateiziele, einschließlich nur lokal vorhandener `repo:`-Originale.

Getrackte Dateien unter `_raw/` und `.history/` sowie abgelaufene Seiten meldet sie als Hinweise zur ausdrücklichen Freigabe bzw. Wiedervorlage. Die Ausgabe nennt Datei und Art des Problems, nie den gefundenen Wert. Gewöhnliches `lint` behält seine bisherige Bedeutung. Das ist kein Ersatz für die Kontrolle von Git-Historie, Secrets oder Quellrechten. Ein fachlicher Owner prüft die Änderung vor dem Merge; kein Agent bestätigt einen menschlichen Review.

Für die Suche über mehrere Bestände ruft der Agent `search` einzeln für jedes ausdrücklich zugelassene Bundle auf und hält die Treffer nach Bestand getrennt. FTS-Ränge sind nicht über Bestände vergleichbar. Ein fehlender oder veralteter Index ist ein Teilausfall, kein „kein Wissen“. Benachbarte Repositories werden nicht automatisch durchsucht, und persönliche Seiten bleiben außen vor. Das ist Skill-Anleitung, keine CLI-Funktion.

**Abnahme:** Ein in Git bereits erfasster Index oder eine alte lokale Original-URI verhindert die Teamfreigabe trotz Ignore-Regel. `repo:docs/rules.pdf` neben `knowledge/` besteht als erfasstes Original, nicht als bloß lokale Datei, Ziel außerhalb des Repositorys oder gewöhnlicher Seitenlink. Eine nur lokal korrigierte Seite mit vorgemerktem `file://`-Verweis bleibt gesperrt; im umgekehrten Fall besteht der saubere Indexstand. Ein abgelaufener Fachartikel wird zur Wiedervorlage gemeldet, nicht automatisch umgeschrieben. Die Anleitung beschreibt, dass ein Berechtigungsentzug weitere Veröffentlichung stoppt, bis betroffene Ableitungen und Kopien geprüft sind.

### C3 · OneDrive, SharePoint und S3 als Quellen

Die Mechanik steht in A2. Die Skill-Anleitung beschreibt, wie ein vorhandenes, autorisiertes Werkzeug Bytes und Lesetext liefert. Der Host übergibt eine lokale Arbeitskopie als `--original`, dazu die dauerhafte Adresse und die verfügbare Versionskennung. Ein synchronisierter lokaler Pfad ist nur Arbeitsmaterial. Bei unklarer Zugriffslage liest der Host nicht. Keine Provider-SDKs.

## Nicht Gegenstand

Keine Git-Automatik, echten Cloud-Verbindungen, Synchronisationsjobs, Übersetzungsduplikate, Vektordatenbank, Rechteserver, Mehrfachsuche in der CLI, JSON-Ausgabe, Python-API, Migration von Nutzerbeständen oder Änderungen an Ariadne. Lokale Filter sind keine Berechtigungsprüfung. Ein späterer Dienst hat eine eigene Vertrauensgrenze.
