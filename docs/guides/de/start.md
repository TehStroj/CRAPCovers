[Alle Anleitungen](README.md) · [English](../en/start.md) · [Nederlands](../nl/start.md)

C.R.A.P. Covers 2.2.0 · Erste Schritte

# Download auswählen und Sitzung wiederfinden

Wähle die Datei für den Rechner, auf dem Du Covers nutzen willst. Du kannst sie per USB übertragen. Die fertigen Pakete enthalten Python und funktionieren auch offline in Deinem Browser.

## 1. Die passende Datei für Dich

- **Windows x64** · Dieselbe EXE ist für Windows 7 SP1, 10 und 11 gedacht. Öffne sie per Doppelklick.

- **Linux x86-64** · Wähle das amd64-DEB für Debian ab 12, Ubuntu ab 22.04 oder Mint ab 21, das RPM für Fedora oder das pacman-Paket für Arch. Öffne es mit der Paketverwaltung und starte Covers über das Anwendungsmenü.

- **Raspberry Pi OS** · Nutze ab Bookworm auf dem 64-Bit-Desktop das arm64-DEB. Wähle nach einem Rechtsklick **Paket installieren**. Öffne Covers unter **Sound & Video**.

> Linux benötigt glibc ab 2.35. Ein Pi mit 32-Bit-System kann arm64 nicht nutzen. Rückmeldungen zu Windows 11 auf echter Hardware sind willkommen.

- [Pakete und Offline-Installer](../../../downloads/README.md)

## 2. Wenn die Installation stockt

Unter Ubuntu 22.04 und Fedora 45 halfen die Offline-Skripte, als die grafische Installation scheiterte.

Nutze eine vertrauenswürdige Quelle. Die benötigten Systembibliotheken müssen schon installiert sein.

Speichere das passende vollständige Skript in Deinem persönlichen Ordner. Erlaube unter **Eigenschaften → Zugriffsrechte** die Ausführung.

Wähle **Ausführen** oder **Im Terminal ausführen** und bestätige die Installation.

Hast Du das Paket schon? Speichere das kleinere `Install-Covers.sh` neben genau dieser Datei und starte es auf dieselbe Weise.

- [Kurzanleitung](../../USER-INSTRUCTIONS.de.md)

## 3. Ohne Installation starten

- **Portables Linux-Paket** · Entpacke auf x86-64 das komplette tar.gz-Archiv. Starte crapcovers und lass den Ordner `_internal` daneben liegen.

- **DEB oder RPM** · Öffne das Paket mit der Archivverwaltung. Entpacke beim DEB zusätzlich das enthaltene data.tar-Archiv. Starte im entpackten Ordner `opt/crapcovers/crapcovers`. Es entsteht kein Menüeintrag.

- **Python-Quellcode** · Folge der Kurzanleitung oben. Installiere die Abhängigkeiten in einer virtuellen Umgebung. Aktiviere sie und starte im Projektordner `python -m crapcovers`. Lass das Terminal offen.

## 4. Browser-Tab zurückholen

Covers startet einen lokalen HTTP-Server im Hintergrund.

Dein Browser verbindet sich mit 127.0.0.1 und einem für diese Sitzung gewählten Port. Wenn Du nur den Tab schließt, kann Covers weiterlaufen.

Die Startadresse enthält hinter dem Zeichen # einen geheimen Schlüssel. Covers merkt ihn sich für diesen Tab und entfernt ihn aus der sichtbaren Adresse.

Probiere Strg+Umschalt+T oder die zuletzt geschlossenen Tabs.

Hat der Browser die Sitzung verloren und hast Du Covers im Terminal gestartet, öffne die vollständige Adresse unter „Open this session URL“.

Klappt die Verbindung nicht mehr, warte das Ende aller Schreibvorgänge ab.

Suche in der Prozessverwaltung unter Windows nach CRAPCovers-Windows-x64.exe oder unter Linux nach crapcovers. Beende die richtige Instanz und starte Covers erneut.

> Der Port allein genügt nicht. Beim Desktopstart gibt es keine Anzeige zum erneuten Abruf. Teile die Adresse nie. Ist der Tab verloren, warte das Ende aller Schreibvorgänge ab, beende den eindeutig erkannten Covers-Prozess im Taskmanager und starte neu.

## 5. Beenden

Klicke in Covers auf **×** und warte auf die Bestätigung. Beim nächsten Start beginnt eine neue Sitzung mit Deinen Einstellungen und Deinem Sicherungsverlauf.

## 6. Aktualisieren

Beende zuerst Covers. Ersetze die EXE, aktualisiere das Linux-Paket oder entpacke das neue portable Archiv in einen frischen Ordner. Starte Covers neu.

## 7. Entfernen

Notiere vor dem Beenden die Pfade unter **Info → Settings and backups**.

Entferne das installierte Paket über die Paketverwaltung oder lösche die einzelne EXE, den portablen Ordner oder die eigens angelegte Python-Umgebung.

Bei der Deinstallation bleiben Deine Einstellungen und Sicherungen normalerweise erhalten. Covers löscht alte Sicherungen nie automatisch.

Willst Du auch persönliche Daten entfernen, sichere zuerst alles, was Du noch brauchst. Bewahre Originale und Wiederherstellungsdaten gemeinsam auf.

Entferne nur das Covers-Profil und einen eigens dafür genutzten Sicherungsordner. Lass andere Dateien in gemeinsam genutzten Ordnern stehen.

## Passende Anleitungen

- [Wo sind meine Einstellungen?](settings.md)
- [Ich klicke auf Open folder und nichts passiert](picker.md)

---

[Weiter · Wo bin ich in Covers?](tour.md) →
