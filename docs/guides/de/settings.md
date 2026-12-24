[Alle Anleitungen](README.md) · [English](../en/settings.md) · [Nederlands](../nl/settings.md)

C.R.A.P. Covers 2.2.0 · Erste Schritte

# Wo sind meine Einstellungen?

Nach einem Update fehlen die Vorlagen. Prüfe zuerst, welches Benutzerprofil die laufende App geöffnet hat.

## 1. Pfade ablesen

Lies unter **Info → Settings and backups** die Einstellungsdatei und den Sicherungsordner getrennt ab. Bei neuen Profilen sind die folgenden Pfade üblich.

**Windows** · `%LOCALAPPDATA%\CRAPCovers`, meist `C:\Users\<USERNAME>\AppData\Local\CRAPCovers`.

**Linux** · `$XDG_DATA_HOME/crapcovers`, meist `~/.local/share/crapcovers`.

Nach einem Update kann ein früheres Profil aktiv bleiben. Eine Neuinstallation setzt es nicht zurück.

Im Unterordner backups liegen normalerweise vollständige Originale und die zugehörigen Wiederherstellungsdaten.

[![Info mit Version, unterstützten Formaten und aktiven Pfaden unter Settings and backups.](../images/08-info.png)](../images/08-info.png)

Die Pfade im Bild gehören zu einem Testprofil. Lies beide Speicherorte in Deiner eigenen Installation ab. · [Bildschirmfoto in voller Größe öffnen](../images/08-info.png)

## 2. Start vergleichen

In `preferences.json` stehen Dein Layout, die Vorlagen, die Skalierung, der letzte Ordner und die Sicherungsoptionen.

Ausgewählte Bilder und ungespeicherte Prüfergebnisse sind vorübergehend.

Prüfe, welches Benutzerkonto Covers gestartet hat. Gibst Du beim Start einen Datenordner an, hat `--data-dir` Vorrang vor `CRAPCOVERS_DATA_DIR`.

Öffne das ursprüngliche Profil, bevor Du Vorlagen neu anlegst.

## 3. Ältere Sicherungen finden

Wähle in **Backups & undo** über **Choose folder** den früheren Ordner oder gib seinen Pfad ein.

Bestätige mit **Use this folder**. Hat sich der Inhalt bei laufender App geändert, wähle **Refresh history**.

Beim Wechsel bleiben ältere Sicherungen am bisherigen Ort.

Du kannst einen Ordner je Sammlung, Künstler oder Sitzung führen. Wechsle zurück, um den zugehörigen Verlauf zu sehen.

[![Sicherungseinstellungen und das gespeicherte Original von Landing mit Schaltfläche zum Wiederherstellen.](../images/07-undo.png)](../images/07-undo.png)

Landing steht hier im Testverlauf. Vergleiche bei Deiner Änderung den ursprünglichen Pfad und die Uhrzeit. · [Bildschirmfoto in voller Größe öffnen](../images/07-undo.png)

> Sichere vor einem Umzug beide Speicherorte. Einstellungen allein stellen keine Musik wieder her. Ein eigener Sicherungsordner kann außerhalb des Profils liegen.

## Passende Anleitungen

- [Ein Layout für den Laptop und eins für den großen Bildschirm](layouts.md)
- [Das falsche Cover rückgängig machen](undo.md)
- [Download auswählen und Sitzung wiederfinden](start.md)

---

← [Zurück · Eine Datei durch die vier Bereiche verfolgen](panels.md)

[Weiter · Welches Bild zeigt ein Player?](files.md) →
