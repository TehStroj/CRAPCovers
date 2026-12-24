[Alle handleidingen](README.md) · [English](../en/picker.md) · [Deutsch](../de/picker.md)

C.R.A.P. Covers 2.2.0 · Problemen oplossen en verdieping

# Ik klik op Open folder en er gebeurt niets

Er kan een systeemvenster achter de browser wachten. Probeer eerst een eigen lokale map.

## 1. Zoek het keuzevenster

Kijk op de taakbalk en gebruik Alt+Tab. Bevestig of annuleer in het keuzevenster zelf.

**Close** op de melding verbergt alleen de melding. Je kunt ook in **Folders** een volledig mappad plakken en op **Go** drukken.

## 2. Vergelijk bureaubladen

Op Mint 22.3 Cinnamon met X11 bleef het venster soms achter de browser. Op Fedora 45 Plasma Wayland verscheen KDialog in de VM-test op de voorgrond.

Op de Pi 400 met labwc kwam de mapkeuze ook naar voren, met een ander pictogram. Het bureaublad bepaalt de focus. Wat onder X11 werkt, kan onder Wayland anders uitpakken.

Hetzelfde pakket ondersteunt beide. Covers probeert op KDE eerst KDialog en elders eerst Zenity, daarna een ander beschikbaar hulpprogramma. Tk vereist X11 of XWayland.

## 3. Kies het juiste venster

Bij **Backups & undo** kiest **Choose folder** een bestemming.

**Open backup folder** toont de huidige map in de bestandsbeheerder. Bij wisselen blijven oudere back-ups op hun oude plek.

[![Back-upinstellingen en het opgeslagen origineel van Landing met de herstelknop.](../images/07-undo.png)](../images/07-undo.png)

Dit testprofiel bevat een back-up. **Open backup folder** opent de map onafhankelijk van de herstelknop bij een bestand. · [Schermafbeelding op ware grootte openen](../images/07-undo.png)

## 4. Controleer de toegang

Ontgrendel en koppel toegestane volumes eerst in het besturingssysteem. Test een gewone kopie met schrijfrechten voor het bestand en de map.

Symbolische bestandskoppelingen kunnen worden overgeslagen en bestanden met meerdere harde koppelingen zijn beschermd. Start Covers nooit als root om een wijziging af te dwingen.

> Werkt **Go** wel maar het keuzevenster niet, meld dan je bureaublad, sessietype en de precieze foutmelding.

## Verwante handleidingen

- [Kies een download en vind je sessie terug](start.md)
- [Waar zijn mijn instellingen gebleven?](settings.md)
- [Meld een onverwacht resultaat](report.md)

---

← [Vorige · Waar wordt de afbeelding opgeslagen?](formats.md)

[Volgende · Wat betekent ‘verified’?](verify.md) →
