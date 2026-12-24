[Alle handleidingen](README.md) · [English](../en/stores.md) · [Deutsch](../de/stores.md)

C.R.A.P. Covers 2.2.0 · Problemen oplossen en verdieping

# Waarom zie ik drie hoezen?

Het voorbeeld toont een test-MP3 met de naam Tide. Twee exemplaren van de afbeelding zijn ingesloten. Een andere afbeelding staat in de map. Tonen Verkenner en een speler zoals Winamp verschillende hoezen, controleer dan eerst de mogelijke bronnen.

> Controleer vóór het toepassen de bestandsnamen en laat automatische back-ups aan. Gebruik de eerste keer kopieën van je bestanden. [Een verkeerde hoes terugdraaien](undo.md)

## 1. Tel de bronnen

In **Artwork inspector** zie je twee ingesloten afbeeldingen in twee tags. ID3v2 en APEv2 bevatten elk WAVE.

Het losse bestand cover.jpg toont BOOKLET. Alleen de twee ingesloten afbeeldingen reizen met de MP3 mee.

[![Tide met twee ingesloten afbeeldingen in twee tags, één losse afbeelding en Export tag layout.](../images/11-stores.png)](../images/11-stores.png)

Bekijk de aantallen in het inspectiepaneel. Export tag layout bewaart informatie over de structuur. · [Schermafbeelding op ware grootte openen](../images/11-stores.png)

## 2. Vergelijk hetzelfde pad

Open in Windows dezelfde kopie in Verkenner en Winamp. Controleer het volledige pad in de bestandseigenschappen van de speler. Noteer welk beeld elk programma toont.

Kopieer alleen de MP3 naar een lege map, vernieuw de miniaturen en laat de speler opnieuw zoeken. Een afbeelding uit de cache kan nog steeds verschijnen.

## 3. Sluit één bron uit

Kies voor een wegwerpkopie **Remove artwork of this type**, **Front cover** en **APEv2 only (MP3 / MPC)**. Controleer de bestemming.

Schakel back-ups in en pas de wijziging alleen op die kopie toe. Controleer of de ID3-afbeelding is gebleven. Vernieuw beide programma’s en vergelijk opnieuw.

> Herstel het origineel vóór de omgekeerde proef. Een verschil kan de voorkeur van juist deze spelerversie verraden.

## Verwante handleidingen

- [Waar wordt de afbeelding opgeslagen?](formats.md)
- [Mijn speler toont een hoes. Waarom zit die niet in het bestand?](folder.md)
- [Een verkeerde hoes terugdraaien](undo.md)

---

← [Vorige · Welk deel scrolt er?](scroll.md)

[Volgende · Waar wordt de afbeelding opgeslagen?](formats.md) →
