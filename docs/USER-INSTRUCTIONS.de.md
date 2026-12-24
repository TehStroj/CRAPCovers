# Benutzeranleitung (Deutsch)

## Was diese App macht

C.R.A.P. Covers ist ein Offline-Manager für Covergrafiken in Musikdateien. Die App läuft lokal auf Deinem Computer und öffnet sich im Browser.

## Grundablauf

1. Ordner öffnen oder Dateien auswählen.
2. Vorhandene Cover prüfen.
3. Die zu ändernden Dateien anhaken und ein neues Bild auswählen.
4. Änderungen prüfen.
5. Änderungen anwenden.

Backups sind standardmäßig aktiviert.

[Schritt-für-Schritt-Anleitungen für C.R.A.P. Covers](guides/de/README.md)

## Schnellstart für Windows (x64)

Lade die [Windows-Datei](../downloads/CRAPCovers-Windows-x64.exe?raw=1) herunter und öffne sie per Doppelklick. Auf allen Systemen wird ein moderner Browser benötigt.

## Schnellstart für Linux

Du brauchst einen 64-Bit-Desktop, glibc ab 2.35 und einen aktuellen Browser. Schließe Covers vor einem Update.

1. Wähle für x86-64 das [DEB für Debian, Ubuntu und Mint](../downloads/crapcovers_2.2.0_amd64.deb?raw=1), das [Fedora-RPM](../downloads/crapcovers-2.2.0-1.x86_64.rpm?raw=1) oder das [Arch-Paket](../downloads/crapcovers-2.2.0-1-x86_64.pkg.tar.zst?raw=1). Für Raspberry Pi OS mit 64 Bit gibt es das [arm64-DEB](../downloads/crapcovers_2.2.0_arm64.deb?raw=1).
2. Öffne das Paket mit der Paketverwaltung und bestätige die Installation. Auf dem Pi wählst Du per Rechtsklick **Paket installieren**.
3. Starte **C.R.A.P. Covers** über das Anwendungsmenü.

**Offline** · Verlangt die Paketverwaltung Internetzugriff oder schließt sie sich, speichere das passende [Installationsskript](../downloads/README.md#offline-installers) im persönlichen Ordner. Erlaube unter **Eigenschaften → Zugriffsrechte** das Ausführen als Programm. Wähle **Ausführen** oder **Im Terminal ausführen**, bestätige und gib bei Bedarf Dein Passwort ein. Das hat unter Ubuntu 22.04 und Fedora 45 funktioniert. Die benötigten Systembibliotheken müssen bereits installiert sein.

**Ohne Installation** · Entpacke auf x86-64 das [portable Archiv](../downloads/crapcovers-2.2.0-linux-x86_64.tar.gz?raw=1) und starte darin `crapcovers`. Lass den Ordner vollständig. Bei einem DEB oder RPM kannst Du auch den Paketinhalt entpacken und darin `opt/crapcovers/crapcovers` starten. Ein Menüeintrag entsteht dabei nicht.

## Schnellstart (Python)

1. Installiere Python 3.11 (oder Python 3.8.10 für ältere Windows-7-Kompatibilität).
2. Im Projektordner:
   - `python3 -m venv .venv` (Linux/macOS)
   - `python -m venv .venv` (Windows)
   - `.venv/bin/python -m pip install -r requirements.txt` (Linux/macOS)
   - `.venv\Scripts\python -m pip install -r requirements.txt` (Windows)
3. Starten:
   - `.venv/bin/python -m crapcovers` (Linux/macOS)
   - `.venv\Scripts\python -m crapcovers` (Windows)

## Einstellungen und Sicherungen

Unter **Info → Settings and backups** siehst Du die tatsächlich verwendeten Pfade. Neue Installationen verwenden unter Windows `%LOCALAPPDATA%\CRAPCovers` und unter Linux `$XDG_DATA_HOME/crapcovers` (normalerweise `~/.local/share/crapcovers`). Nach einem Update bleibt das bisherige Profil erhalten. In `preferences.json` stehen Layouts, Skalierung, letzter Ordner und Sicherungseinstellungen. Im Unterordner `backups` liegen standardmäßig die Originaldateien und Informationen zur Wiederherstellung.

**Apply** ändert die ausgewählten Musikdateien direkt. Unter **Backups & undo** kannst Du den Sicherungsordner wechseln. Ältere Sicherungen bleiben im bisherigen Ordner. Hochgeladene Bilder und ungespeicherte Prüfergebnisse sind temporär.

## Rückmeldungen und Zusammenarbeit

Für Fehler und Wünsche kannst Du [ein GitHub-Issue anlegen](https://github.com/TehStroj/CRAPCovers/issues/new). Nenne Version, Betriebssystem, Browser, Dateiformat und die Schritte zum Nachstellen. Entferne persönliche Daten. Für Codebeiträge erstelle einen Fork, speichere die Änderungen in einem eigenen Branch und öffne einen Pull Request mit Testhinweisen.

Positive und negative Erfahrungen kannst Du in **Discussions** teilen, sofern aktiviert, oder privat an [office@trappl.net](mailto:office@trappl.net) schicken. Auch Anfragen zu Kooperationen, gegenseitigen Links zu verwandter Software, Sponsoring und Werbung in der App oder auf der Website sind per E-Mail willkommen.
