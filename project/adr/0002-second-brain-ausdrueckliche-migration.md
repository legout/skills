# Migration erhält die belegte Fassung, nicht nur den Fundort

**R2 · vom Owner am 2026-12-14 mit „Alle drei freigeben“ für die Planung angenommen** · ergänzt [ADR 0001](./0001-second-brain-quellenidentitaet.md) · [Spezifikation 0008](../specs/2026-12-14-0008-second-brain-doctor-repair.md)

Die [Praxisabnahme](../research/2026-12-14-second-brain-0006-praxisabnahme.md) zeigte: Neuerfassen allein hinterlässt lokale Pfade und doppelte Suchtreffer. Der Owner wählte am 2026-12-14 eine ausdrücklich bestätigte Migration statt automatischer Zusammenführung oder Umschreiben der Historie. Der normale Import bleibt unverändert.

Der Owner ordnet eine Altkette einer bewusst gewählten Quellen-ID zu. **Jeder migrierte Capture behält seine eigene Belegfassung** über einen identischen portablen Zwilling. Ein bereits vorhandener Zwilling wird wiederverwendet. Weder gleicher Originalhash noch gleiche Adresse beweisen gleichen Lesetext; eine neuere Fassung belegt keine alte Aussage. Im Zweifel bleibt die Zuordnung offen.

Die Verbindung bleibt beim privaten Altbestand, nicht im gemeinsam genutzten Capture. So bleiben auch vorhandene portable Captures unverändert, und der Team-Checkout benötigt weder private Dateien noch deren Pfade. Die private Zuordnung ist deshalb zusammen mit der lokalen Historie aufzubewahren.
