[Alle Anleitungen](README.md) · [English](../en/folder.md) · [Nederlands](../nl/folder.md)

C.R.A.P. Covers 2.2.0 · Erste Arbeitsabläufe

# Mein Player zeigt ein Cover. Warum fehlt es in der Datei?

Das Bild zeigt das erfundene Album *Glass Harbour*. Die fünf Test-MP3s enthalten kein Bild. Eine einzige folder.jpg daneben kann im Player für alle fünf ein Cover liefern. Bei Dir heißen Album und Dateien anders.

> Prüfe vor dem Anwenden die Dateinamen und lass die automatische Sicherung an. Verwende beim ersten Versuch Kopien Deiner Dateien. [Das falsche Cover rückgängig machen](undo.md)

## 1. Quelle feststellen

Klicke auf einen Titel in Deinem Album und vergleiche die beiden Zahlen. Bei **01 - Landing.mp3** fand der Inspektor kein eingebettetes Bild und ein Ordnerbild.

Die Überschrift **Nearby folder artwork** erklärt, warum das Bild beim Kopieren des Liedes zurückbleibt.

## 2. Einmal einbetten

Wähle unter dem Ordnerbild **Use for batch**. Leere eine frühere Auswahl mit **Clear** und hake nur den gewünschten Titel an.

Wähle **Replace artwork of this type**, **Front cover** und **Review changes**. Prüfe vor **Apply to 1 file** den Namen und die Sicherung.

[![Nur Landing ist markiert. WAVE erscheint bei den Ordnerbildern und in der neuen Vorschau.](../images/06-folder.png)](../images/06-folder.png)

Links siehst Du folder.jpg. Rechts ist das Bild für eine Datei vorbereitet. · [Bildschirmfoto in voller Größe öffnen](../images/06-folder.png)

## 3. Den Unterschied sehen

Kopiere nach **1 completed** nur den geänderten Titel in einen leeren Ordner. Fragt Covers beim Wechsel nach den Sicherungen, wähle **Keep & switch**.

Die einzelne Kopie zeigte im Test **1 embedded image across 1 store** und kein Ordnerbild. Die übrigen vier Titel waren weiterhin auf folder.jpg angewiesen.

> Aktualisiere die Player-Bibliothek, falls sie ein altes Cover zeigt. Stellst Du den Titel am ursprünglichen Pfad wieder her, bleibt die separate Kopie unverändert.

## Passende Anleitungen

- [Das falsche Cover rückgängig machen](undo.md)
- [Welches Bild zeigt ein Player?](files.md)
- [Ein eingebettetes Bild separat speichern](export.md)

---

← [Zurück · Eine funktionierende Konfiguration melden](feedback.md)

[Weiter · Das Cover des ersten Titels für vier weitere Titel übernehmen](reuse.md) →
