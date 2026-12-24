# Gebruikersinstructies (Nederlands)

## Wat deze app doet

C.R.A.P. Covers is een offline beheerprogramma voor albumhoezen in muziekbestanden. De app draait lokaal op je computer en opent in je browser.

## Basisgebruik

1. Open een map of kies bestanden.
2. Controleer bestaande artwork.
3. Vink de bestanden aan die je wilt wijzigen en kies een nieuwe afbeelding.
4. Controleer wijzigingen.
5. Pas wijzigingen toe.

Back-ups staan standaard aan.

[Stapsgewijze handleidingen voor C.R.A.P. Covers](guides/nl/README.md)

## Snel aan de slag met Windows (x64)

Download het [Windows-programma](../downloads/CRAPCovers-Windows-x64.exe?raw=1) en dubbelklik erop. Op alle systemen is een moderne browser nodig.

## Snel aan de slag met Linux

Je hebt een 64-bits desktop, glibc 2.35 of hoger en een recente browser nodig. Sluit Covers voordat je een update installeert.

1. Kies voor x86-64 het [DEB-pakket voor Debian, Ubuntu en Mint](../downloads/crapcovers_2.2.0_amd64.deb?raw=1), het [RPM-pakket voor Fedora](../downloads/crapcovers-2.2.0-1.x86_64.rpm?raw=1) of het [Arch-pakket](../downloads/crapcovers-2.2.0-1-x86_64.pkg.tar.zst?raw=1). Gebruik voor de 64-bits versie van Raspberry Pi OS het [arm64-DEB-pakket](../downloads/crapcovers_2.2.0_arm64.deb?raw=1).
2. Open het pakket met je pakketbeheerder en bevestig de installatie. Klik op de Pi met de rechtermuisknop en kies **Pakket installeren**.
3. Start **C.R.A.P. Covers** via het toepassingenmenu.

**Offline** · Vraagt de pakketbeheerder om internet of sluit hij vanzelf? Sla het juiste [installatiescript](../downloads/README.md#offline-installers) op in je persoonlijke map. Sta onder **Eigenschappen → Rechten** toe dat het bestand als programma wordt uitgevoerd. Kies **Uitvoeren** of **Uitvoeren in terminal**, bevestig en voer zo nodig je wachtwoord in. Dit werkte op Ubuntu 22.04 en Fedora 45. De vereiste systeembibliotheken moeten al geïnstalleerd zijn.

**Zonder installatie** · Pak op x86-64 het [draagbare archief](../downloads/crapcovers-2.2.0-linux-x86_64.tar.gz?raw=1) uit en start `crapcovers` in die map. Houd alle bestanden bij elkaar. Je kunt ook de inhoud van een DEB of RPM uitpakken en daarin `opt/crapcovers/crapcovers` starten. Er wordt dan geen menu-item aangemaakt.

## Snelle start (Python)

1. Installeer Python 3.11 (of Python 3.8.10 voor oudere Windows 7-compatibiliteit).
2. In de projectmap:
   - `python3 -m venv .venv` (Linux/macOS)
   - `python -m venv .venv` (Windows)
   - `.venv/bin/python -m pip install -r requirements.txt` (Linux/macOS)
   - `.venv\Scripts\python -m pip install -r requirements.txt` (Windows)
3. Start:
   - `.venv/bin/python -m crapcovers` (Linux/macOS)
   - `.venv\Scripts\python -m crapcovers` (Windows)

## Instellingen en back-ups

Onder **Info → Settings and backups** zie je de exacte paden. Nieuwe installaties gebruiken in Windows `%LOCALAPPDATA%\CRAPCovers` en in Linux `$XDG_DATA_HOME/crapcovers` (meestal `~/.local/share/crapcovers`). Na een update blijft het bestaande profiel beschikbaar. In `preferences.json` staan je opgeslagen indelingen, schaal, laatste map en back-upinstellingen. De submap `backups` bevat standaard de originele bestanden en herstelgegevens.

**Apply** wijzigt de geselecteerde muziekbestanden ter plaatse. Kies een andere map via **Backups & undo**. Eerdere back-ups blijven in de oude map staan. Geüploade afbeeldingen en niet-opgeslagen controles zijn tijdelijk.

## Feedback en samenwerking

Meld fouten en wensen via [een nieuw GitHub-issue](https://github.com/TehStroj/CRAPCovers/issues/new). Vermeld versie, besturingssysteem, browser, bestandsformaat en stappen om het probleem te reproduceren. Verwijder privégegevens. Voor codebijdragen maak je een fork, leg je de wijzigingen vast op een eigen branch en open je een pull request met testinformatie.

Deel goede en slechte ervaringen via **Discussions** als dat is ingeschakeld, of stuur een privébericht naar [office@trappl.net](mailto:office@trappl.net). Ook voor samenwerking, wederzijdse links naar verwante software, sponsoring of advertenties in de app of op de website kun je mailen.
