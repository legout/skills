# Second Brain im Skill-Katalog

Die Begriffe beschreiben den Weg vom Dokument zum gemeinsam nutzbaren Wissen. Sie gelten für Second Brain, nicht für alle Skills im Katalog.

## Language

**Quelle**: Ein fachlich identifizierbares Dokument über Speicherorte und Fassungen hinweg.
_Avoid_: Dateipfad, Download.

**Quellen-ID**: Die bewusst vergebene, ortsunabhängige Kennung einer Quelle innerhalb eines Bundles; wird für jede Fassung wiederverwendet.
_Avoid_: Dateiname, Hash, URL als Identität.

**Quellenadresse**: Der portable Fundort einer Quelle (`repo:`, `s3://`, `msgraph:`, `https://`), ohne lokale Pfade, Zugangsdaten oder Signaturen.
_Avoid_: Downloadpfad, signierte URL.

**Originalfassung**: Der konkrete Inhalt einer Quelle zu einem bestimmten Stand. Ein gleichbleibender Titel garantiert keine gleichbleibende Fassung.
_Avoid_: aktuelle Datei.

**Capture**: Eine datierte Aufnahme dessen, was eine Quelle in einer bestimmten Fassung aussagt. Sie kann eine vollständige Lesefassung oder ein ausgewiesener Auszug sein.
_Avoid_: Original, Wissensseite.

**Altkette**: Über dieselbe lokale Adresse verbundene Captures ohne Quellen-ID.
_Avoid_: jedes ältere Wiki.

**Zwilling**: Das portable Gegenstück eines bestimmten Alt-Captures mit derselben Originalfassung, demselben Lesetext, Umfang und Projektbezug.
_Avoid_: jüngste Fassung, bloß ähnlicher Capture.

**Belegstelle**: Der in einem bestimmten Capture wiederauffindbare Teil, auf den sich eine Aussage stützt; technisch ein Link auf den Capture mit eindeutigem Überschrift-Anker.
_Avoid_: bloßer Verweis auf die Quelle.

**Wissensseite**: Die gepflegte fachliche Darstellung eines Gegenstands, gegebenenfalls aus mehreren Quellen. Sie darf sich ändern, ohne frühere Belege umzudeuten.
_Avoid_: Capture, Übersetzungskopie.

**Wissenssprache**: Die gemeinsame Sprache der gepflegten Seiten eines Bestands. Sie kann von der Sprache der Quelle und der Frage abweichen.

**Bundle**: Ein mit `init` angelegter OKF-Ordner mit Markdown, Log und lokalem Index; in Texten auch **Bestand**. „Vault“ ist nur der Name der CLI-Option `--vault`.
_Avoid_: Repository (ein Repository kann ein Bundle enthalten).

**Team-Bestand**: Gemeinsames Wissen, dessen Mitglieder sämtliche enthaltenen Inhalte einschließlich der Historie lesen dürfen.
_Avoid_: persönlicher Bestand mit ausgeblendeten Seiten.
