[Alle handleidingen](README.md) · [English](../en/formats.md) · [Deutsch](../de/formats.md)

C.R.A.P. Covers 2.2.0 · Problemen oplossen en verdieping

# Waar wordt de afbeelding opgeslagen?

Klik op een bestandsnaam en vergelijk de koppen in **Artwork inspector** met de tabel. Een ‘store’ is een plaats binnen het bestand waar afbeeldingen kunnen staan. Eén nummer kan er meer dan één hebben.

| Formaat | Afbeeldingen | Waar de speler op let |
| --- | --- | --- |
| MP3 | ID3v2.2 PIC · ID3v2.3/2.4 APIC · APEv2 | ID3v1 bewaart alleen tekst. Ondersteuning voor APEv2 verschilt per speler. |
| Musepack SV7/SV8 (.mpc) | APEv2 · ID3v2 | APEv2 bewaart één afbeelding per benoemde rol. |
| FLAC | PICTURE | Controleer ook bestaande Vorbis-commentaren op METADATA_BLOCK_PICTURE of COVERART. |
| Ogg Vorbis | METADATA_BLOCK_PICTURE · COVERART | Vorbis-commentaren. COVERART is de oudere vorm. Gebruik één stream. |
| Opus | METADATA_BLOCK_PICTURE · COVERART | Commentaren in Ogg Opus. Een speler kan ingesloten afbeeldingen helemaal negeren. |
| M4A | MP4 covr | Geen vaste rollen. Covers toont de eerste als Front cover en de overige als Other. |

## 1. Volg de standaardkeuze

**Use existing artwork stores** kiest eerst de plaatsen waar al afbeeldingen staan. Anders gebruikt Covers bestaande tags die afbeeldingen ondersteunen.

Bij een MP3 zonder tags of met alleen ID3v1 maakt het bij het toevoegen ID3v2.3 aan. Bij een MPC zonder tags wordt dat APEv2.

## 2. Vergelijk bestemmingen

Vergelijk op een MP3- of MPC-kopie **ID3 only (MP3 / MPC)** met **APEv2 only (MP3 / MPC)**. **All compatible stores** kan beide soorten tags aanmaken.

Kies bij FLAC **Native container only** voor PICTURE-blokken. Verwijderen raakt de overeenkomende afbeeldingen op de gekozen plaatsen. Losse afbeeldingsbestanden blijven staan.

[![Front cover en Leaflet in Pages met Front cover als doel van de vervanging.](../images/10-leaflet.png)](../images/10-leaflet.png)

De test-MP3 toont een voorkant en een boekje in één tag. Twee afbeeldingen kunnen dus in dezelfde tag staan. **Tag destination** bepaalt waar de wijziging terechtkomt. · [Schermafbeelding op ware grootte openen](../images/10-leaflet.png)

## 3. Controleer vóór het schrijven

Vergelijk de bestemmingen in **Review changes** met de formaten die de speler leest.

Sluit het venster bij onverwachte bestemmingen of beschermde formaten. Test een kopie in de bedoelde speler voordat je veel bestanden bewerkt.

> Komt een verwijderde afbeelding terug, controleer dan andere tags, losse afbeeldingen en de cache van de speler.

## Links

- [Wikipedia (Engels) · ID3](https://en.wikipedia.org/wiki/ID3)

## Verwante handleidingen

- [Waarom zie ik drie hoezen?](stores.md)
- [Vervang een kleine voorkant en bewaar het boekje](booklet.md)
- [Een verkeerde hoes terugdraaien](undo.md)

---

← [Vorige · Waarom zie ik drie hoezen?](stores.md)

[Volgende · Ik klik op Open folder en er gebeurt niets](picker.md) →
