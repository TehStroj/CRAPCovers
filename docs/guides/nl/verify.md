[Alle handleidingen](README.md) · [English](../en/verify.md) · [Deutsch](../de/verify.md)

C.R.A.P. Covers 2.2.0 · Problemen oplossen en verdieping

# Wat betekent ‘verified’?

De vijf groene regels in dit testvoorbeeld beschrijven voorgestelde wijzigingen. Er is nog niets opgeslagen. Bij jou kunnen ook fouten staan. Lees elke regel vóór je beslist.

> Controleer vóór het toepassen de bestandsnamen en laat automatische back-ups aan. Gebruik de eerste keer kopieën van je bestanden. [Een verkeerde hoes terugdraaien](undo.md)

## 1. Controleer het proefbestand

**Review changes** schrijft een tijdelijk bestand naast het origineel, leest het terug en controleert het resultaat.

De bron blijft staan. Zelfs deze stap kan dus mislukken in een map zonder schrijfrechten.

[![Vijf gecontroleerde MP3’s met back-ups aan en een verwachte toename van 84,2 KiB per bestand.](../images/12-cost.png)](../images/12-cost.png)

Elke regel geeft het verschil voor één bestand. Dit is nog een voorbeeld. · [Schermafbeelding op ware grootte openen](../images/12-cost.png)

## 2. Begrijp de vergelijking

Covers controleert het gecodeerde geluid zonder het opnieuw te coderen. Het vergelijkt bij MP3 en MPC de audiogegevens, bij FLAC de audioframes, bij Ogg de audiopakketten en timing en bij MP4 de mediagegevens en structuur.

Het controleert ook beschermde metadata. Afbeeldingen, vrije ruimte en posities kunnen veranderen. De controlesom van het hele bestand verandert meestal.

De beschermde audiogegevens moeten byte voor byte overeenkomen. Mislukt de controle, dan weigert Covers die wijziging.

## 3. Als de bron verandert

Een titelwijziging in een ander programma na de controle verandert de controlesom van het bestand.

Vóór het schrijven vergelijkt Covers het hele bestand met de eerder vastgelegde SHA-256-waarde.

Zie je **File changed since preview**, sluit dan de andere editor en bekijk het nummer opnieuw. Controleer de huidige versie vóór het toepassen.

## 4. Controleer de back-up

Met back-ups aan controleert Covers een nieuw proefbestand en bewaart het volledige origineel vóór de vervanging.

Kijk in **Backups & undo** en speel het resultaat af. Zonder back-ups blijft de controle actief maar kun je deze wijziging in Covers niet ongedaan maken.

Vóór de atomaire vervanging controleert Covers de back-up en nogmaals de bron. In een reeks wordt elk bestand afzonderlijk vervangen.

> De controle voorspelt niet wat een speler zal tonen. Bewaar een aparte kopie voor het geval een schijf uitvalt.

## Verwante handleidingen

- [Waarom verandert de bestandsgrootte?](changes.md)
- [Als maar een deel lukt](partial.md)
- [Een verkeerde hoes terugdraaien](undo.md)

---

← [Vorige · Ik klik op Open folder en er gebeurt niets](picker.md)

[Volgende · Een probleem privé melden](private.md) →
