[Alle handleidingen](README.md) · [English](../en/undo.md) · [Deutsch](../de/undo.md)

C.R.A.P. Covers 2.2.0 · Basistaken

# Een verkeerde hoes terugdraaien

Het voorbeeld toont een testnummer met de naam Landing. Bij je eigen bewerking herken je de juiste back-up aan het pad en het tijdstip. Twee bestanden kunnen dezelfde naam hebben.

## 1. Controleer of er een back-up is

Heb je een hoes al gewijzigd, ga dan direct naar **Backups & undo**. Automatische back-ups staan standaard aan.

Stond **Automatically back up changed files** bij die bewerking uit, dan maakt achteraf inschakelen het origineel niet terug.

Let bij volgende wijzigingen vóór het toepassen op **backup on** in de controle.

> Herstellen vervangt het hele bestand met alle tags. Bewaar latere wijzigingen eerst apart.

## 2. Zoek het juiste origineel

Open **Backups & undo**. Vergelijk naam, volledig pad en tijdstip. Controleer bij een lege lijst de actieve back-upmap.

Het origineel en de herstelgegevens blijven na een herstart bewaard. **Refresh history** leest die map opnieuw.

[![Back-upinstellingen en het opgeslagen origineel van Landing met de herstelknop.](../images/07-undo.png)](../images/07-undo.png)

Vergelijk vóór het herstellen het pad in de geschiedenis met dat van het bewerkte bestand. · [Schermafbeelding op ware grootte openen](../images/07-undo.png)

## 3. Herstel en controleer

**Restore original** vervangt het hele bewerkte bestand. Controleer eerst het pad nogmaals.

Covers controleert zowel het huidige bestand als de back-up. Inspecteer het nummer na **1 restored**. In de test was elke byte gelijk aan het origineel.

> Draai opeenvolgende bewerkingen van nieuw naar oud terug. Zelfs een later gewijzigde titel kan herstel blokkeren. Bewaar de nieuwere versie en onderzoek de oorzaak. **Delete backup** en **Clean up backups** wissen herstelkopieën zonder bewerkingen terug te draaien.

## Verwante handleidingen

- [Waar zijn mijn instellingen gebleven?](settings.md)
- [Wat betekent ‘verified’?](verify.md)

---

← [Vorige · Gebruik de hoes van het eerste nummer voor vier andere nummers](reuse.md)

[Volgende · Wijzig één album zonder de hele bibliotheek mee te nemen](album.md) →
