[Alle Anleitungen](README.md) · [English](../en/booklet.md) · [Nederlands](../nl/booklet.md)

C.R.A.P. Covers 2.2.0 · Bilder finden und vorbereiten

# Ein kleines Frontcover ersetzen und das Booklet behalten

Unser Testalbum enthält eine MP3 und eine M4A mit denselben zwei Bildern. Die MP3 kennt die Bildtypen. Bei der M4A zählt die Reihenfolge. Prüfe vor dem Ersetzen, was für Deine Datei gilt.

> Prüfe vor dem Anwenden die Dateinamen und lass die automatische Sicherung an. Verwende beim ersten Versuch Kopien Deiner Dateien. [Das falsche Cover rückgängig machen](undo.md)

## 1. Bestand aufnehmen

Bei **02 - Pages.mp3** ist FIRST als **Front cover** mit 120 × 120 Pixeln und BOOKLET als **Leaflet** mit 600 × 600 Pixeln gespeichert.

Vergleiche bei Dir die Bildtypen. Tragen beide Bilder den Typ **Front cover**, kann das Ersetzen beide entfernen. Exportiere unersetzliche Bilder zuerst.

[![Front cover und Leaflet in Pages mit Front cover als Ziel des Austauschs.](../images/10-leaflet.png)](../images/10-leaflet.png)

Prüfe vor dem Ersetzen den Bildtyp bei jedem eingebetteten Bild. · [Bildschirmfoto in voller Größe öffnen](../images/10-leaflet.png)

## 2. Einen Bildtyp ersetzen

Hake eine Datei an. Wähle **Replace artwork of this type** und **Front cover**.

Für das Beispiel haben wir SUNSET mit **JPEG (compatible RGB)** und **Max edge (px)** 900 umgewandelt.

Die Vorschau zeigt Ziel und Größenänderung. Prüfe vor dem Anwenden die Sicherung.

Öffne den Inspektor erneut, um die erhaltenen Bilder zu sehen. Unsere MP3 behielt das Booklet und bekam ein Cover mit 900 × 600 Pixeln.

[![Das kleine Cover FIRST und die Vorschau von SUNSET als JPEG mit 900 × 600 Pixeln.](../images/09-size.png)](../images/09-size.png)

Vergleiche das aktuelle Bild links mit der vorbereiteten Ausgabe rechts. · [Bildschirmfoto in voller Größe öffnen](../images/09-size.png)

## 3. Aktionen vergleichen

**Add artwork, keep existing** behält vorhandene Bilder, soweit unterstützt. **Remove artwork of this type** entfernt alle Treffer in den gewählten Speichern.

**Remove all embedded artwork** entfernt auch das Booklet. Schließe diese Vergleiche ohne Anwendung.

> APEv2 hat je unterstützter Bildrolle nur einen Platz. Hier stehen Front cover, Back cover und Other zur Verfügung. Prüfe eine neue Rolle vor dem Hinzufügen.

## 4. M4A prüfen

Bei der Testdatei **03 - Order.m4a** zeigt Covers das erste Bild in MP4 covr als Vorderseite. Weitere Bilder haben keinen festen Typ.

Beim Ersetzen blieb das zweite Bild erhalten. Entfernst Du das erste, erscheint beim nächsten Öffnen das folgende Bild als Vorderseite.

## Passende Anleitungen

- [Ein eingebettetes Bild separat speichern](export.md)
- [Wo genau landet das Bild?](formats.md)
- [Das falsche Cover rückgängig machen](undo.md)

---

← [Zurück · Ein Album bekommt sein erstes Bild](prepare.md)

[Weiter · Ein eingebettetes Bild separat speichern](export.md) →
