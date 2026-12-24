[Alle Anleitungen](README.md) · [English](../en/verify.md) · [Nederlands](../nl/verify.md)

C.R.A.P. Covers 2.2.0 · Probleme lösen und Details verstehen

# Was bedeutet „verified“?

Die fünf grünen Zeilen dieser Testvorschau beschreiben geplante Änderungen. Noch wurde nichts gespeichert. Bei Dir können auch Fehler auftauchen. Lies jede Zeile vor dem Anwenden.

> Prüfe vor dem Anwenden die Dateinamen und lass die automatische Sicherung an. Verwende beim ersten Versuch Kopien Deiner Dateien. [Das falsche Cover rückgängig machen](undo.md)

## 1. Probedatei prüfen

**Review changes** schreibt neben dem Original eine temporäre Datei, liest sie wieder ein und prüft das Ergebnis.

Die Quelle bleibt erhalten. Schon dieser Schritt braucht daher Schreibrecht im Ordner.

[![Fünf geprüfte MP3s mit aktiver Sicherung und voraussichtlich 84,2 KiB Zuwachs je Datei.](../images/12-cost.png)](../images/12-cost.png)

Jede Zeile zeigt die Änderung für eine Datei. Du siehst noch die Vorschau. · [Bildschirmfoto in voller Größe öffnen](../images/12-cost.png)

## 2. Vergleich verstehen

Covers prüft die codierten Audiodaten ohne erneutes Codieren. Verglichen werden bei MP3 und MPC die Audionutzdaten, bei FLAC die Audioframes, bei Ogg die Audiopakete samt Zeitinformationen und bei MP4 die Mediendaten und Struktur.

Geschützte Metadaten werden ebenfalls geprüft. Bilddaten, Platzreserven und Positionen können sich ändern. Die Prüfsumme der gesamten Datei ändert sich dabei meist.

Die geschützten Audiodaten müssen Byte für Byte übereinstimmen. Schlägt die Prüfung fehl, lehnt Covers diese Änderung ab.

## 3. Wenn sich die Quelle ändert

Ändert ein anderes Programm nach der Vorschau den Titel, ändert sich die Prüfsumme der Datei.

Vor dem Schreiben vergleicht Covers die gesamte Datei mit dem bei der Prüfung ermittelten SHA-256-Wert.

Bei **File changed since preview** schließe den anderen Editor und sieh Dir den Titel erneut an. Prüfe vor dem Anwenden den aktuellen Stand.

## 4. Sicherung kontrollieren

Bei aktiver Sicherung prüft Covers eine neue Probedatei und speichert das vollständige Original vor dem Ersetzen.

Kontrolliere **Backups & undo** und spiele das Ergebnis ab. Auch ohne Sicherung wird geprüft, aber dieser Schreibvorgang lässt sich in Covers nicht rückgängig machen.

Vor dem atomaren Ersetzen prüft Covers die Sicherung und nochmals die Quelle. Bei einer Serie wird jede Datei einzeln ersetzt.

> Die Prüfung sagt nichts über die Anzeige in einem bestimmten Player aus. Für den Ausfall eines Laufwerks brauchst Du eine unabhängige Kopie.

## Passende Anleitungen

- [Warum ändert sich die Dateigröße?](changes.md)
- [Wenn nur ein Teil gelingt](partial.md)
- [Das falsche Cover rückgängig machen](undo.md)

---

← [Zurück · Ich klicke auf Open folder und nichts passiert](picker.md)

[Weiter · Ein Problem vertraulich melden](private.md) →
