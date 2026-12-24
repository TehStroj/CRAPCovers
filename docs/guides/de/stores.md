[Alle Anleitungen](README.md) · [English](../en/stores.md) · [Nederlands](../nl/stores.md)

C.R.A.P. Covers 2.2.0 · Probleme lösen und Details verstehen

# Warum sehe ich drei Cover?

Im Bild siehst Du die Test-MP3 Tide. Zwei Kopien des Bildes sind eingebettet. Ein weiteres Bild liegt im Ordner. Zeigen Explorer und ein Player wie Winamp unterschiedliche Cover, prüfe zuerst die möglichen Quellen.

> Prüfe vor dem Anwenden die Dateinamen und lass die automatische Sicherung an. Verwende beim ersten Versuch Kopien Deiner Dateien. [Das falsche Cover rückgängig machen](undo.md)

## 1. Quellen zählen

In **Artwork inspector** findest Du zwei eingebettete Bilder in zwei Tags. ID3v2 und APEv2 enthalten jeweils WAVE.

Die Datei cover.jpg daneben zeigt BOOKLET. In der MP3 reisen nur zwei Bilder mit.

[![Tide mit zwei eingebetteten Bildern in zwei Tags, einem Ordnerbild und Export tag layout.](../images/11-stores.png)](../images/11-stores.png)

Beachte die Zahlen im Inspektor. Export tag layout speichert Angaben zur Struktur. · [Bildschirmfoto in voller Größe öffnen](../images/11-stores.png)

## 2. Denselben Pfad vergleichen

Öffne unter Windows dieselbe Kopie im Datei-Explorer und in Winamp. Prüfe in den Dateieigenschaften des Players den vollständigen Pfad. Notiere, welches Bild wo erscheint.

Kopiere nur die MP3 in einen leeren Ordner, aktualisiere die Vorschaubilder und lasse den Player neu einlesen. Ein zwischengespeichertes Bild kann auch danach erscheinen.

## 3. Eine Quelle ausschließen

Wähle für eine entbehrliche Kopie **Remove artwork of this type**, **Front cover** und **APEv2 only (MP3 / MPC)**. Prüfe das Ziel.

Wende die Änderung mit Sicherung nur auf diese Kopie an. Kontrolliere, ob das ID3-Bild erhalten ist. Aktualisiere beide Programme und vergleiche erneut.

> Stelle vor dem Gegenversuch das Original wieder her. Ein Unterschied kann die Vorliebe genau dieser Programmversion verraten.

## Passende Anleitungen

- [Wo genau landet das Bild?](formats.md)
- [Mein Player zeigt ein Cover. Warum fehlt es in der Datei?](folder.md)
- [Das falsche Cover rückgängig machen](undo.md)

---

← [Zurück · Was scrollt hier gerade?](scroll.md)

[Weiter · Wo genau landet das Bild?](formats.md) →
