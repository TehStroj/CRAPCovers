[Alle Anleitungen](README.md) · [English](../en/undo.md) · [Nederlands](../nl/undo.md)

C.R.A.P. Covers 2.2.0 · Erste Arbeitsabläufe

# Das falsche Cover rückgängig machen

Im Beispiel heißt der Testtitel Landing. Bei Deiner Änderung erkennst Du die richtige Sicherung an Pfad und Zeit. Zwei Dateien können denselben Namen haben.

## 1. Sicherung prüfen

Hast Du ein Cover schon geändert, öffne direkt **Backups & undo**. Automatische Sicherungen sind standardmäßig aktiv.

War **Automatically back up changed files** beim Schreiben aus, lässt sich das Original durch nachträgliches Einschalten nicht erzeugen.

Achte bei künftigen Änderungen vor dem Anwenden auf **backup on** in der Vorschau.

> Beim Wiederherstellen wird die gesamte Datei mit allen Tags ersetzt. Sichere spätere Änderungen zuerst getrennt.

## 2. Original zuordnen

Öffne **Backups & undo**. Vergleiche Dateinamen, vollständigen Pfad und Uhrzeit. Prüfe bei leerer Liste den Sicherungsordner.

Original und zugehöriger Eintrag überstehen einen Neustart. **Refresh history** liest den aktiven Ordner neu ein.

[![Sicherungseinstellungen und das gespeicherte Original von Landing mit Schaltfläche zum Wiederherstellen.](../images/07-undo.png)](../images/07-undo.png)

Vergleiche vor dem Wiederherstellen den Pfad im Verlauf mit dem der bearbeiteten Datei. · [Bildschirmfoto in voller Größe öffnen](../images/07-undo.png)

## 3. Wiederherstellen und prüfen

**Restore original** ersetzt die gesamte bearbeitete Datei. Prüfe vorher noch einmal den Pfad. Covers kontrolliert aktuelle Datei und Sicherung.

Prüfe nach **1 restored** die Datei erneut. Im Test stimmte jedes Byte mit dem Original überein.

> Mache bei mehreren Änderungen die jüngste zuerst rückgängig. Schon ein nachträglich geänderter Titel kann die Wiederherstellung blockieren. Bewahre die neuere Datei auf und prüfe die Ursache. **Delete backup** und **Clean up backups** löschen Sicherungen, ohne Änderungen zurückzunehmen.

## Passende Anleitungen

- [Wo sind meine Einstellungen?](settings.md)
- [Was bedeutet „verified“?](verify.md)

---

← [Zurück · Das Cover des ersten Titels für vier weitere Titel übernehmen](reuse.md)

[Weiter · Nur ein Album bearbeiten](album.md) →
