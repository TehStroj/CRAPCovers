[Alle Anleitungen](README.md) · [English](../en/formats.md) · [Nederlands](../nl/formats.md)

C.R.A.P. Covers 2.2.0 · Probleme lösen und Details verstehen

# Wo genau landet das Bild?

Klicke auf einen Dateinamen und vergleiche die Überschriften in **Artwork inspector** mit der Tabelle. Ein „Store“ ist ein Speicherort für Bilder innerhalb der Datei. Ein Titel kann mehrere davon haben.

| Format | Bildspeicher | Wichtig für die Wiedergabe |
| --- | --- | --- |
| MP3 | ID3v2.2 PIC · ID3v2.3/2.4 APIC · APEv2 | ID3v1 speichert nur Text. Die APEv2-Unterstützung hängt vom Player ab. |
| Musepack SV7/SV8 (.mpc) | APEv2 · ID3v2 | APEv2 erlaubt ein Bild je benannter Rolle. |
| FLAC | PICTURE | Prüfe auch vorhandene Vorbis-Kommentare auf METADATA_BLOCK_PICTURE oder COVERART. |
| Ogg Vorbis | METADATA_BLOCK_PICTURE · COVERART | Vorbis-Kommentare. COVERART ist die ältere Form. Nutze einen einzelnen Stream. |
| Opus | METADATA_BLOCK_PICTURE · COVERART | Kommentare in Ogg Opus. Manche Player ignorieren eingebettete Bilder ganz. |
| M4A | MP4 covr | Keine festen Rollen. Covers zeigt das erste Bild als Front cover und weitere als Other. |

## 1. Voreinstellung verstehen

**Use existing artwork stores** wählt zuerst die Speicherorte, die schon Bilder enthalten. Gibt es keine, nutzt Covers vorhandene bildfähige Tags.

Bei einer MP3 ohne Tags oder nur mit ID3v1 legt es beim Einfügen ID3v2.3 an, bei einer ungetaggten MPC APEv2.

## 2. Ziele vergleichen

Vergleiche bei einer MP3- oder MPC-Kopie **ID3 only (MP3 / MPC)** und **APEv2 only (MP3 / MPC)**. **All compatible stores** kann beide Tag-Familien anlegen.

Wähle bei FLAC **Native container only** für PICTURE-Blöcke. Beim Entfernen sind passende Bilder in den ausgewählten Speicherorten betroffen. Separate Bilddateien bleiben erhalten.

[![Front cover und Leaflet in Pages mit Front cover als Ziel des Austauschs.](../images/10-leaflet.png)](../images/10-leaflet.png)

Die Test-MP3 zeigt Vorderseite und Booklet in einem Tag. Zwei Bilder bedeuten also nicht zwingend zwei Speicherorte. **Tag destination** legt das Ziel der Änderung fest. · [Bildschirmfoto in voller Größe öffnen](../images/10-leaflet.png)

## 3. Vor dem Schreiben prüfen

Vergleiche in **Review changes** die Ziele mit den Formaten, die der Player liest.

Schließe die Vorschau bei unerwarteten Zielen oder geschützten Formaten. Teste eine Kopie im vorgesehenen Player vor einer größeren Änderung.

> Taucht ein entferntes Bild wieder auf, prüfe weitere Tags, Bilder im Ordner und den Zwischenspeicher des Players.

## Links

- [Wikipedia (Englisch) · ID3](https://en.wikipedia.org/wiki/ID3)

## Passende Anleitungen

- [Warum sehe ich drei Cover?](stores.md)
- [Ein kleines Frontcover ersetzen und das Booklet behalten](booklet.md)
- [Das falsche Cover rückgängig machen](undo.md)

---

← [Zurück · Warum sehe ich drei Cover?](stores.md)

[Weiter · Ich klicke auf Open folder und nichts passiert](picker.md) →
