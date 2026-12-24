[Alle Anleitungen](README.md) · [English](../en/changes.md) · [Nederlands](../nl/changes.md)

C.R.A.P. Covers 2.2.0 · Grundlagen

# Warum ändert sich die Dateigröße?

Ein Cover kann die Dateigröße ändern, während die Aufnahme gleich bleibt. Das Bild zeigt fünf Test-MP3s. Dein Ergebnis hängt von den Bildern und den Platzreserven jedes Titels ab.

## 1. Ausgangspunkt prüfen

Notiere Größe und goldenes Symbol. Tags können freie Bytes für spätere Änderungen reservieren.

Ein Bild kann hineinpassen, ohne die Datei zu vergrößern. Dieser Füllbereich ist vom Bildcache des Players unabhängig.

## 2. Vorschauen vergleichen

Wähle ein JPEG und öffne **Review changes**. Notiere die Differenz, schließe das Fenster und wiederhole den Vorgang mit **Reclaim unused tag space**.

Ein großes Bild kann den freien Platz ganz belegen. Dann sind beide Ergebnisse womöglich gleich. Schließe die Vorschau ohne zu speichern.

[![Fünf geprüfte MP3s mit aktiver Sicherung und voraussichtlich 84,2 KiB Zuwachs je Datei.](../images/12-cost.png)](../images/12-cost.png)

Hier würde jede Datei um 84,2 KiB wachsen. Die Sicherungseinstellung steht daneben. Die Prüfung hat die Originale unverändert gelassen. · [Bildschirmfoto in voller Größe öffnen](../images/12-cost.png)

## 3. Was auf der Platte passiert

Die Vorschau erstellt und prüft eine temporäre Datei neben dem Original.

Beim Anwenden prüft Covers den Ausgangsstand erneut und erstellt vor dem Ersetzen eine weitere geprüfte Kopie.

Covers prüft, dass der codierte Ton gleich bleibt. Die Größe der Tags, Positionen innerhalb der Datei und die Prüfsumme der gesamten Datei können sich ändern.

> Plane Platz für eine temporäre Datei und pro Änderung ein vollständiges Original ein. Behalte eine unabhängige Kopie. Teste das Ergebnis im Player und prüfe alte Sicherungen vor dem Löschen.

## Passende Anleitungen

- [Was bedeutet „verified“?](verify.md)
- [Wie viel Platz brauchen 1.000 Cover?](cost.md)
- [Das falsche Cover rückgängig machen](undo.md)

---

← [Zurück · Welches Bild zeigt ein Player?](files.md)

[Weiter · Ein unerwartetes Ergebnis melden](report.md) →
