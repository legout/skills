# OneDrive und SharePoint als second-brain-Quellen über Microsoft Graph

Status: Research-Evidenz, keine Implementierungs- oder Ausführungsfreigabe. Untersucht am 2026-12-13 als Diskussions-Session, ohne Code-Änderung und ohne Commit. Bezug: [Spezifikation 0006](../specs/2026-12-12-0006-second-brain-portable-wissensbasis.md) R3, A2 und C3, [ADR 0001 Quellenidentität](../adr/0001-second-brain-quellenidentitaet.md). Planning-contract version: 1. Wieder aufnehmen, sobald OneDrive/SharePoint konkret angebunden werden soll.

## Frage

Wie liefert ein Host Dateien aus OneDrive oder SharePoint an `sb capture`, ohne dass die CLI selbst auf die Cloud zugreift? Welche Adresse und welche Version werden gespeichert, und wie erkennt man „unverändert“?

## Ausgangslage im Code (Etappe 1, uncommitted)

- `sb_lib/common.py` akzeptiert `msgraph:drives/<drive-id>/items/<item-id>` (`MSGRAPH_RE`) und prüft die Adresse nur syntaktisch.
- `sb_lib/write.py` (`cmd_capture`) behandelt `source_version` als undurchsichtigen Text. Die Kette läuft über `source_id`, auch wenn sich die Adresse ändert. Ob eine Aufnahme bereits existiert, entscheiden `content_sha256`, `original_sha256`, Scope, Herkunftsprojekte sowie bei gesetzter ID zusätzlich `source_uri` und `source_version`.
- Folge: msgraph braucht keine neue CLI-Logik. Gleicher Inhalt mit neuer Versions-ID ergibt einen neuen, verketteten Capture. Das ist korrekt, kann aber Rauschen erzeugen.
- Gegen eine echte Graph-Instanz ist nichts geprüft (Owner-Entscheidung, siehe unten). S3 dagegen ist gegen eine lokale weed mini mit echten VersionIds getestet.

## Graph-Fakten (Microsoft Learn, abgerufen 2026-12-13)

- `GET /drives/{drive-id}/items/{item-id}/content` lädt die aktuelle Fassung. `GET …/versions/{version-id}/content` lädt nur ältere Fassungen.
- `GET …/versions` ([List versions](https://learn.microsoft.com/en-us/graph/api/driveitem-list-versions?view=graph-rest-1.0)): Ob und wie lange Versionen existieren, hängt von Dienst und Admin-Retention ab („each edit, each save, manually, or never“). Minimalrechte: delegiert `Files.Read`, app-only `Files.Read.All`.
- [hashes](https://learn.microsoft.com/en-us/graph/api/resources/hashes?view=graph-rest-1.0): Nur `quickXorHash` ist garantiert verfügbar (proprietär, base64). `sha1Hash` gibt es nicht immer. Für `sha256Hash` gilt laut Doku „isn't supported. Don't use.“
- `@microsoft.graph.downloadUrl` gilt etwa 1 h, funktioniert ohne Auth und darf nie gespeichert werden.
- Sharing-Link zur Adresse: `GET /shares/u!{base64url(link)}/driveItem` liefert `parentReference.driveId` und `id`.
- Testumgebung: Eine Sandbox aus dem M365 Developer Program gibt es derzeit praktisch nur mit einem Visual-Studio-Pro- oder -Enterprise-Abo ([FAQ](https://learn.microsoft.com/en-us/office/developer-program/microsoft-365-developer-program-faq)). Mit einem privaten Microsoft-Konto gehen Graph Explorer und OneDrive Personal.
- rclone-Backend `onedrive`: delegiertes OAuth mit eigener Client-ID, Token in `rclone.conf`, Standard-Hash QuickXorHash. `lsjson` liefert die Item-ID. Versionsliste und Auflösung von Sharing-Links bietet rclone nicht.

## Bestand auf der Entwicklungsmaschine (2026-12-13)

rclone 1.65 ist installiert, hat aber nur S3- und SFTP-Remotes und kein `onedrive`. m365 CLI, az, mgc und msal fehlen. In der Pi-MCP-Konfiguration steht kein Microsoft-Connector. Hermes hat nur eine `msgraph_webhook`-Plattform, keinen Dateizugriff. Der Owner nutzt auf dieser Maschine kein OneDrive/SharePoint, second-brain soll aber dafür taugen.

## Owner-Entscheidungen (2026-12-13)

1. **Werkzeug:** Bevorzugt wird ein MCP-Connector, rclone `onedrive` ist die Alternative. Für beide richten Nutzer bzw. IT den Zugriff ein, oft einschließlich App-Freigabe oder -Registrierung.
2. **Auth:** Eigenes Konto und Firmentenant werden beide unterstützt.
3. **Version:** `--source-version` ist die neueste `driveItemVersion.id` aus `/versions`, falls vorhanden, sonst leer.
4. **Test:** Nicht prüfen. msgraph bleibt „nur syntaktisch geprüft“.

## Ergebnisse und Empfehlungen (noch nicht beschlossen)

- **Kein Installieren, kein Einrichten durch second-brain.** C3 („keine Provider-SDKs“, Lesen nur mit autorisiertem Werkzeug) schließt aus, dass second-brain rclone installiert oder OAuth durchführt. Stattdessen kommt eine Prüfliste für den Host vor jeder Cloud-Aufnahme in die Skill-Anleitung:
  1. Ist ein Microsoft-Graph-MCP-Tool verfügbar, oder gibt es ein `onedrive`-Remote (`rclone listremotes --long`)?
  2. Lässt sich genau dieses Element lesen?
  3. Liefert das Werkzeug `driveId` und `id`?

  Schlägt ein Punkt fehl, liest der Host nicht und verweist auf die Einrichtung durch Nutzer bzw. IT.
- **Auth-Modelle:** Beim eigenen Konto braucht man nicht zwingend eine eigene App, weil etwa rclone eine Client-ID mitbringt. Firmentenants sperren aber oft die Zustimmung durch Nutzer. Dann gibt die IT die Fremd-App frei oder registriert eine eigene: delegiert mit `Files.Read(.All)`, app-only mit `Sites.Selected` und Freigabe pro Site. Tokens bleiben im Speicher des Werkzeugs, nie im Bundle.
- **„Unverändert“:** Das entscheidet allein sb über sha256 der geladenen Bytes und des Lesetexts. `quickXorHash` darf der Host nur als Vorprüfung vor dem Download nutzen. eTag, cTag und quickXorHash werden nie als Version gespeichert. Die Versions-ID ist nur innerhalb des Elements eindeutig (SharePoint z. B. `"3.0"`) und kein Inhaltsnachweis.
- **Link zur Adresse:** Den Sharing-Link löst `/shares/…/driveItem` auf, daraus wird `msgraph:drives/<driveId>/items/<id>`. Die `downloadUrl` wird nie übergeben.
- **Umzug zwischen Drives:** Die item-id ist neu, die Adresse ändert sich, der Host gibt bewusst dieselbe `--source-id` an. Der Code verkettet das schon heute richtig (A2).
- **Fallstrick:** SharePoint-`webUrl`s enthalten oft eine Query (`_layouts/15/Doc.aspx?sourcedoc=…`). sb lehnt `https` mit Query ab, solche Links taugen also nicht als zusätzliche https-Adresse. Das gehört in die Anleitung.

## Offene Punkte für später

- Welcher Microsoft-Graph-MCP-Server liefert heute tatsächlich Dateiinhalte, `driveId`/`id` und `/versions`? Ungeprüft.
- Der Absatz mit der Prüfliste in `skills/tools-and-research/second-brain/references/capture-and-revisions.md` braucht eine eigene Freigabe.
- Optional: ein einmaliger manueller Durchlauf mit einem privaten Konto. Er ist derzeit abgewählt.
