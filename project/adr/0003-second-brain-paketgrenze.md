# Ein Python-Paket besitzt die Regeln, der Agent-Skill die Arbeitsweise

**Vom Owner am 2026-12-14 mit „Alle drei freigeben“ für die Planung angenommen** · [Spezifikation 0007 R3](../specs/2026-12-12-0007-second-brain-python-paket.md)

Python-Anwendungen und die CLI müssen dieselben Belege, Versionen und Schreibschutzregeln verwenden. Der Owner wählte ein eigenständiges Repository und eine bewusst installierte lokale CLI statt einer zweiten eingebetteten Implementierung im Katalog. Der Agent-Skill bleibt dort auffindbar und führt den Host durch die fachliche Kompilierung.

Ein dokumentierter kompatibler Versionsbereich erlaubt Paketkorrekturen ohne synchrones Skill-Release. Dafür muss ein Host vor dem Zugriff die passende CLI nachweisen; bei fehlender Kompatibilität darf er nicht selbst Software nachladen. Python 3.12+ vereinfacht den neuen Laufzeitvertrag, schließt aber ältere Interpreter aus. Der Übergang bewahrt deshalb die bisherige Skill-Version als Rückweg und verändert keine Nutzerbestände.
