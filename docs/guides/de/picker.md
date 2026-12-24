[Alle Anleitungen](README.md) · [English](../en/picker.md) · [Nederlands](../nl/picker.md)

C.R.A.P. Covers 2.2.0 · Probleme lösen und Details verstehen

# Ich klicke auf Open folder und nichts passiert

Ein Systemdialog kann hinter dem Browser warten. Probiere zuerst einen eigenen lokalen Ordner.

## 1. Dialog suchen

Prüfe die Taskleiste und wechsle mit Alt+Tab. Bestätige oder schließe den Auswahldialog selbst.

**Close** am Hinweis blendet nur die Meldung aus. Alternativ gib in **Folders** den vollständigen Ordnerpfad ein und drücke **Go**.

## 2. Oberflächen vergleichen

Unter Mint 22.3 Cinnamon mit X11 blieb der Dialog manchmal hinter dem Browser. Unter Fedora 45 Plasma Wayland erschien KDialog im VM-Test im Vordergrund.

Auf dem Pi 400 mit labwc erschien die Auswahl ebenfalls vorne, mit anderem Symbol. Den Fokus regelt die Oberfläche. Was unter X11 klappt, kann unter Wayland anders laufen.

Dasselbe Paket unterstützt beide. Auf KDE versucht Covers zuerst KDialog, sonst Zenity, danach einen anderen verfügbaren Helfer. Tk braucht X11 oder XWayland.

## 3. Fenster unterscheiden

In **Backups & undo** wählt **Choose folder** ein Ziel. **Open backup folder** zeigt das aktuelle Verzeichnis im Dateimanager.

Bei einem Wechsel bleiben ältere Sicherungen am bisherigen Ort.

[![Sicherungseinstellungen und das gespeicherte Original von Landing mit Schaltfläche zum Wiederherstellen.](../images/07-undo.png)](../images/07-undo.png)

Das Testprofil hat eine Sicherung. **Open backup folder** öffnet den Ordner unabhängig von der Schaltfläche zum Wiederherstellen einer einzelnen Datei. · [Bildschirmfoto in voller Größe öffnen](../images/07-undo.png)

## 4. Zugriff prüfen

Entsperre berechtigte Datenträger zuerst im Betriebssystem und binde sie ein. Teste eine normale Kopie mit Schreibrecht für Datei und Ordner.

Symbolische Dateilinks können übersprungen werden, Dateien mit mehreren Hardlinks sind geschützt. Starte Covers nie als root, um Änderungen zu erzwingen.

> Funktioniert **Go**, aber der Dialog versagt, melde Oberfläche, Sitzungsart und genaue Fehlermeldung.

## Passende Anleitungen

- [Download auswählen und Sitzung wiederfinden](start.md)
- [Wo sind meine Einstellungen?](settings.md)
- [Ein unerwartetes Ergebnis melden](report.md)

---

← [Zurück · Wo genau landet das Bild?](formats.md)

[Weiter · Was bedeutet „verified“?](verify.md) →
