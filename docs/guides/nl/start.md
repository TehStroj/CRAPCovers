[Alle handleidingen](README.md) · [English](../en/start.md) · [Deutsch](../de/start.md)

C.R.A.P. Covers 2.2.0 · Aan de slag

# Kies een download en vind je sessie terug

Kies de download voor de computer waarop je Covers wilt gebruiken. Je kunt het bestand via USB overzetten. De kant-en-klare pakketten bevatten Python en werken ook offline in je browser.

## 1. Het juiste bestand kiezen

- **Windows x64** · Dezelfde EXE is bedoeld voor Windows 7 SP1, 10 en 11. Dubbelklik om Covers te openen.

- **Linux x86-64** · Kies het amd64-DEB voor Debian vanaf 12, Ubuntu vanaf 22.04 of Mint vanaf 21, het Fedora-RPM of het pacman-pakket voor Arch. Open het in je pakketbeheerder en start Covers via het toepassingenmenu.

- **Raspberry Pi OS** · Gebruik vanaf Bookworm op de 64-bits desktop het arm64-DEB. Klik met rechts en kies **Pakket installeren**. Open Covers onder **Sound & Video**.

> Linux vereist glibc 2.35 of hoger. Een Pi met een 32-bits systeem kan arm64 niet gebruiken. Ervaringen met Windows 11 op echte hardware zijn welkom.

- [Pakketten en offline-installers](../../../downloads/README.md)

## 2. Als de installatie vastloopt

Op Ubuntu 22.04 en Fedora 45 werkten de offlinescripts toen de grafische installatie mislukte.

Gebruik een vertrouwde bron. De vereiste systeembibliotheken moeten al geïnstalleerd zijn.

Bewaar het passende zelfstandige script in je persoonlijke map. Sta uitvoering toe onder **Eigenschappen → Rechten**.

Kies **Uitvoeren** of **In terminal uitvoeren** en bevestig de installatie.

Heb je het pakket al? Zet het kleinere `Install-Covers.sh` naast precies dat bestand en voer het op dezelfde manier uit.

- [Korte installatie-instructies](../../USER-INSTRUCTIONS.nl.md)

## 3. Start zonder installatie

- **Draagbaar Linux-pakket** · Pak op x86-64 het volledige tar.gz-archief uit. Start crapcovers en laat de map `_internal` ernaast staan.

- **DEB of RPM** · Open het pakket met archiefbeheer. Pak bij een DEB ook het binnenste data.tar-archief uit. Open `opt/crapcovers/crapcovers` in de uitgepakte map. Er komt geen vermelding in het menu.

- **Python-broncode** · Volg de korte instructies hierboven. Installeer de vereisten in een virtuele omgeving. Activeer die en voer in de projectmap `python -m crapcovers` uit. Houd de terminal open.

## 4. Heropen het tabblad

Covers start op de achtergrond een lokale HTTP-server. Je browser maakt verbinding met 127.0.0.1 en een poort voor deze sessie.

Als je alleen het tabblad sluit, kan Covers blijven draaien.

Het startadres bevat na het teken # een geheime sleutel. Covers bewaart die voor dat tabblad en haalt hem uit de zichtbare adresbalk.

Probeer Ctrl+Shift+T of de onlangs gesloten tabbladen.

Is de sessie verloren en heb je Covers in een terminal gestart, open dan het volledige adres onder ‘Open this session URL’.

Kun je geen verbinding meer maken, wacht dan tot alle schrijfacties klaar zijn.

Zoek in het systeembeheer naar CRAPCovers-Windows-x64.exe op Windows of crapcovers op Linux. Stop het juiste proces en start Covers opnieuw.

> De poort alleen volstaat niet. Bij een desktopstart kun je de link nergens opnieuw opvragen. Deel hem nooit. Ben je het tabblad kwijt, wacht dan tot alle schrijfacties klaar zijn, beëindig het juiste Covers-proces in Taakbeheer en start opnieuw.

## 5. Afsluiten

Klik in Covers op **×** en wacht op de bevestiging. De volgende keer begint een nieuwe sessie met je opgeslagen instellingen en back-upgeschiedenis.

## 6. Bijwerken

Sluit Covers eerst af. Vervang de EXE, werk het Linux-pakket bij of pak het nieuwe draagbare archief uit in een nieuwe map. Start Covers opnieuw.

## 7. Verwijderen

Noteer vóór het afsluiten de paden onder **Info → Settings and backups**.

Verwijder het geïnstalleerde pakket via je pakketbeheerder of verwijder de losse EXE, de draagbare map of de speciaal aangemaakte Python-omgeving.

Na het verwijderen van het pakket blijven je instellingen en back-ups meestal bewaard. Covers verwijdert oude back-ups nooit automatisch.

Wil je ook persoonlijke gegevens wissen, bewaar dan eerst wat je nog nodig hebt. Houd originelen en herstelgegevens bij elkaar.

Verwijder alleen het Covers-profiel en een aparte back-upmap die uitsluitend daarvoor dient. Laat andere bestanden in gedeelde mappen staan.

## Verwante handleidingen

- [Waar zijn mijn instellingen gebleven?](settings.md)
- [Ik klik op Open folder en er gebeurt niets](picker.md)

---

[Volgende · Waar ben ik in Covers?](tour.md) →
