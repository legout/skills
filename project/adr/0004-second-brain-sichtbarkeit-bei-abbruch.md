# Bei verknüpften Entwürfen ist die einzelne Markdown-Datei sichtbar, nicht zwingend der ganze Satz

**Am 2026-12-15 vom Owner mit „freigabe“ zusammen mit 0011 R3 für die Planung angenommen** · [0011 R3, W2](../specs/2026-12-14-0011-second-brain-effiziente-wissenskompilierung.md)

Zwei neue Seiten können aufeinander verweisen. Selbst wenn alle Links vorab geprüft sind, kann ein Abbruch zwischen den beiden Dateien einen offenen Link hinterlassen. Um auch direkten Markdown-Lesern immer einen vollständigen Stand zu zeigen, müssten wir getrennte Arbeits- und Lesestände einführen und den Zugriff auf diese Stände steuern.

Wir behalten stattdessen den direkt lesbaren Ordner. Solange der Auftrag offen ist, liefern wir keine möglicherweise veralteten Suchtreffer und sperren andere Schreibvorgänge im Bundle. Das kann unabhängige Arbeit bis zur manuellen Klärung aufhalten, verhindert aber, dass ein neuer Index oder eine weitere Änderung den Teilstand als abgeschlossen erscheinen lässt.

Der lokale Auftrag bleibt privat. Deshalb prüft der Host seinen Abschluss getrennt vom Git-Index. So braucht ein fertiger Team-Checkout weder die Auftragsdaten des Autors noch eine neue Art der Veröffentlichung.
