[Alle Anleitungen](README.md) · [English](../en/files.md) · [Nederlands](../nl/files.md)

C.R.A.P. Covers 2.2.0 · Grundlagen

# Welches Bild zeigt ein Player?

Ein Player kann das Cover aus dem Titel, dem Albumordner oder seiner eigenen Bibliothek holen. Prüfe die Quelle, bevor Du Deine Dateien änderst.

## 1. In die Datei schauen

Der Audioteil enthält den Ton. Tags sind Zusatzinformationen in der Datei, etwa Titel, Künstler, Album und Titelnummer. Manche Tags enthalten auch mehrere Bilder.

Klicke auf einen Dateinamen. **Artwork inspector** gruppiert die Bilder nach Speicherort.

Bei MP3 heißt ein solcher Speicher oft ID3v2. Andere Formate legen Bilder anders ab. Die Formattabelle erklärt die Namen.

## 2. Daneben nachsehen

Manche Player bevorzugen folder.jpg, AlbumArt.jpg oder cover.jpg, andere nehmen irgendein Bild aus dem Ordner.

Kopiere nur den Titel in einen leeren Ordner und prüfe ihn dort. Das Ordnerbild bleibt zurück.

Für Fotos ist JPEG oft kleiner. PNG ist verlustfrei und kann Transparenz erhalten. Manche Player zeigen nur das erste eingebettete Bild.

[![Tide mit zwei eingebetteten Bildern in zwei Tags, einem Ordnerbild und Export tag layout.](../images/11-stores.png)](../images/11-stores.png)

Im Testprojekt enthält Tide zwei Bilder. Ein drittes liegt im Ordner. Deine Zahlen hängen vom gewählten Titel und seinem Ordner ab. · [Bildschirmfoto in voller Größe öffnen](../images/11-stores.png)

## 3. Player prüfen

Manche Autos haben lokale Gracenote-Daten. Player können frühere Bilder zwischenspeichern oder über TheAudioDB, MusicBrainz und das Cover Art Archive nach einer Veröffentlichung suchen.

Covers liest lokale Dateien und fragt diese Dienste nicht ab. Aktualisiere vor einer weiteren Änderung die Player-Bibliothek.

> Ein RGB-JPEG im Baseline-Format ist ein guter Ausgangspunkt. Für C.R.A.P. Music ist eine Diashow mehrerer eingebetteter Bilder geplant. Der Player ist noch in Entwicklung.

## Passende Anleitungen

- [Mein Player zeigt ein Cover. Warum fehlt es in der Datei?](folder.md)
- [Wo genau landet das Bild?](formats.md)
- [Mein Autoradio zeigt das Bild nicht](car.md)

---

← [Zurück · Wo sind meine Einstellungen?](settings.md)

[Weiter · Warum ändert sich die Dateigröße?](changes.md) →
