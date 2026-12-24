[Alle handleidingen](README.md) · [English](../en/settings.md) · [Deutsch](../de/settings.md)

C.R.A.P. Covers 2.2.0 · Aan de slag

# Waar zijn mijn instellingen gebleven?

Na een update lijken je voorinstellingen verdwenen. Controleer welk gebruikersprofiel Covers heeft geopend voordat je bestanden verplaatst.

## 1. Lees de paden

Lees onder **Info → Settings and backups** apart het pad naar het instellingenbestand en de back-upmap af.

Voor nieuwe profielen zijn de volgende locaties gebruikelijk.

**Windows** · `%LOCALAPPDATA%\CRAPCovers`, meestal `C:\Users\<USERNAME>\AppData\Local\CRAPCovers`.

**Linux** · `$XDG_DATA_HOME/crapcovers`, meestal `~/.local/share/crapcovers`.

Bij een update kan een ouder profiel actief blijven. Opnieuw installeren zet dat profiel niet terug.

De submap backups bevat normaal de volledige originelen en hun herstelgegevens.

[![Info met versie, ondersteunde formaten en actieve paden onder Settings and backups.](../images/08-info.png)](../images/08-info.png)

De paden in het voorbeeld horen bij een testprofiel. Kijk welke twee locaties jouw versie van Covers toont. · [Schermafbeelding op ware grootte openen](../images/08-info.png)

## 2. Vergelijk de opstartwijze

In `preferences.json` staan je indeling, voorinstellingen, schaal, laatste map en back-upkeuzes. Gekozen afbeeldingen en niet-opgeslagen controles zijn tijdelijk.

Controleer met welk account je Covers hebt gestart. Kies je bij het starten een gegevensmap, dan gaat `--data-dir` vóór `CRAPCOVERS_DATA_DIR`.

Open het oorspronkelijke profiel voordat je voorinstellingen opnieuw maakt.

## 3. Zoek oudere back-ups

Kies in **Backups & undo** de vroegere map via **Choose folder** of vul het pad in.

Bevestig met **Use this folder**. Is de inhoud veranderd terwijl Covers openstond, kies dan **Refresh history**.

Bij het wisselen blijven eerdere back-ups op hun oude plek.

Je kunt een map per collectie, artiest of sessie gebruiken. Ga terug naar die map voor de bijbehorende geschiedenis.

[![Back-upinstellingen en het opgeslagen origineel van Landing met de herstelknop.](../images/07-undo.png)](../images/07-undo.png)

Landing staat hier in de testgeschiedenis. Controleer het oorspronkelijke pad en tijdstip van je eigen bewerking. · [Schermafbeelding op ware grootte openen](../images/07-undo.png)

> Maak voor een verhuizing een kopie van beide locaties. Met alleen voorkeuren herstel je geen muziek. Een eigen back-upmap kan buiten het profiel liggen.

## Verwante handleidingen

- [Een indeling voor je laptop en een voor je grote scherm](layouts.md)
- [Een verkeerde hoes terugdraaien](undo.md)
- [Kies een download en vind je sessie terug](start.md)

---

← [Vorige · Volg één bestand door de vier panelen](panels.md)

[Volgende · Welke afbeelding toont een speler?](files.md) →
