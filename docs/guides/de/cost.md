[Alle Anleitungen](README.md) · [English](../en/cost.md) · [Nederlands](../nl/cost.md)

C.R.A.P. Covers 2.2.0 · Große Sammlungen

# Wie viel Platz brauchen 1.000 Cover?

Die Vorschauen zeigen fünf Test-MP3s mit je 8 KiB freiem Platz im Tag. Für Deine Schätzung prüfe einige typische Titel aus Deiner Sammlung. Du musst nichts anwenden.

## 1. Stichprobe nehmen

Wähle ein Bild und hake einige Titel an. Für die Zahlen unten nutzten wir ein JPEG mit 94.420 Byte, **Keep image format**, **Max edge (px)** 0 und **Front cover**.

Lass **Reclaim unused tag space** zuerst aus. Öffne **Review changes** und lies in jeder Zeile die Zunahme oder Ersparnis ab.

## 2. Gleiche Bedingungen

Bei uns zeigte die Vorschau rund 84,2 KiB mehr je Datei. Schließe sie, aktiviere die Freigabe und prüfe erneut.

Die Zunahme blieb gleich. Das Bild hatte die Reserve bereits verbraucht. Ein zweites eingebettetes Bild belegt tatsächlich Platz.

[![Fünf geprüfte MP3s mit aktiver Sicherung und voraussichtlich 84,2 KiB Zuwachs je Datei.](../images/12-cost.png)](../images/12-cost.png)

Jede Zeile zeigt die Änderung für eine Datei. Du siehst noch die Vorschau. · [Bildschirmfoto in voller Größe öffnen](../images/12-cost.png)

## 3. Nur die Reserve messen

Schließe die Vorschau und wähle unter **Action** den Eintrag **Reclaim unused space only**.

Ohne neues Bild lassen sich am Original 8,0 KiB pro Datei einsparen. Schließe wieder, ohne zu schreiben. Ziehe die Ersparnis kein zweites Mal ab.

[![Die Vorschau zeigt für dieselben fünf MP3s je 8,0 KiB Ersparnis.](../images/13-padding.png)](../images/13-padding.png)

Hier wird nur Platz freigegeben. Es kommt kein Bild hinzu. · [Bildschirmfoto in voller Größe öffnen](../images/13-padding.png)

## 4. Ganze Dateien einrechnen

Bei 84,2 KiB pro Titel wachsen 1.000 ähnliche Dateien um rund 82 MiB. Sind die Originale im Schnitt 8 MiB groß, brauchen allein die automatischen Sicherungen etwa 7,8 GiB.

Plane Platz für temporäre Dateien neben den Titeln ein. Prüfe auch das Sicherungslaufwerk.

> Nimm Stichproben je Format und Albumtyp. Ersetzt Du ein größeres Bild, kann die Datei sogar schrumpfen.

## Passende Anleitungen

- [Warum ändert sich die Dateigröße?](changes.md)
- [Was bedeutet „verified“?](verify.md)
- [Das falsche Cover rückgängig machen](undo.md)

---

← [Zurück · Alben mit fehlenden Bildern finden](scan.md)

[Weiter · Wenn nur ein Teil gelingt](partial.md) →
