# Downloads · C.R.A.P. Covers 2.2.0

## Ready-to-run packages

Choose one package for Your system. The packaged app includes Python. You need a graphical desktop and a compatible browser. Covers runs locally with or without internet.

| System | Download | Start |
| --- | --- | --- |
| Windows 7 SP1, 10 or 11 · x64 | [Windows EXE](CRAPCovers-Windows-x64.exe?raw=1) | Double-click the EXE. No installation needed. |
| Debian 12+, Ubuntu 22.04+, Mint 21+ · x86-64 | [DEB](crapcovers_2.2.0_amd64.deb?raw=1) | Open with Your package manager. |
| Fedora · x86-64 | [RPM](crapcovers-2.2.0-1.x86_64.rpm?raw=1) | Open with Your package manager. |
| Arch · x86-64 | [pacman package](crapcovers-2.2.0-1-x86_64.pkg.tar.zst?raw=1) | Install with pacman or use the offline installer. |
| Raspberry Pi OS · 64-bit desktop, Bookworm or newer | [arm64 DEB](crapcovers_2.2.0_arm64.deb?raw=1) | Right-click → **Install Package**. |
| Portable Linux · x86-64 | [tar.gz](crapcovers-2.2.0-linux-x86_64.tar.gz?raw=1) | Extract the whole folder and run `crapcovers` inside it. No installation needed. |

Use a trusted source. The files are unsigned. Check Your download against the [SHA-256 list](SHA256SUMS.txt). Close Covers with **×** before updating an existing installation.

## Without installation

Linux packages need glibc 2.35 or newer and the required system libraries. To see the installed glibc version, run `ldd --version` in a terminal.

- **Portable x86-64** · Extract the [portable archive](crapcovers-2.2.0-linux-x86_64.tar.gz?raw=1) into a writable folder. Keep the executable `crapcovers` and the folder `_internal` together.
- **DEB or RPM** · Open the package with an archive manager. For a DEB, unpack the inner `data.tar.*` archive too. Keep the extracted folder structure intact. Run `opt/crapcovers/crapcovers` from that folder.

Extraction skips menu registration. The app still uses Your normal profile and backup settings. You can check both paths in **Info → Settings and backups**.

## Offline installers

Some Linux desktop installers try to refresh online repositories, even for a local file. On Ubuntu 22.04 and Fedora 45 the standalone scripts installed Covers offline after the desktop installer failed.

Each standalone script contains its matching native package. Already have that package? Save the smaller [Install-Covers.sh](Install-Covers.sh?raw=1) beside the exact package instead and run it the same way.

| System | Standalone installer |
| --- | --- |
| Debian, Ubuntu or Mint · x86-64 | [Download Debian-amd64](Install-Covers-2.2.0-Debian-amd64.sh?raw=1) |
| Fedora · x86-64 | [Download Fedora-x86_64](Install-Covers-2.2.0-Fedora-x86_64.sh?raw=1) |
| Arch Linux · x86-64 | [Download Arch-x86_64](Install-Covers-2.2.0-Arch-x86_64.sh?raw=1) |
| Raspberry Pi OS · 64-bit desktop | [Download Pi-arm64](Install-Covers-2.2.0-Pi-arm64.sh?raw=1) |

1. Quit Covers. Save one matching script under Your home folder. If Your browser shows text, choose **Save link as**. USB drives may block execution.
2. Allow execution as a program under **Properties → Permissions**. Choose **Run** or **Run in Terminal**.
3. Confirm the installation and enter Your administrator password if prompted by the package manager.
4. Open **C.R.A.P. Covers** from the applications menu as Your normal user.

The script verifies the package and uses APT, DNF or pacman. The required libraries must already be present and local policy must allow unsigned packages. You can reinstall the same version without removing it first.

## Run from source

Use the [source ZIP](crapcovers-2.2.0-source.zip?raw=1) or a checkout of the [2.2.0 source](https://github.com/TehStroj/CRAPCovers/tree/v2.2.0). The setup instructions cover Python and the dependencies. Installing them may require internet access.

[English](../docs/USER-INSTRUCTIONS.en.md) · [Deutsch](../docs/USER-INSTRUCTIONS.de.md) · [Nederlands](../docs/USER-INSTRUCTIONS.nl.md)

## Other downloads

- [Windows ZIP](CRAPCovers-Windows-x64.zip?raw=1) and [amd64 DEB ZIP](crapcovers_2.2.0_amd64.zip?raw=1) contain the same EXE or DEB as the direct downloads.
- [Python source ZIP](crapcovers-2.2.0-source.zip?raw=1) · [Arch PKGBUILD](PKGBUILD) · [Build notes](../docs/BUILD.md)
- [Dependency sources](source-dependencies) · [Linux notices](linux-notices) · [Windows runtime conditions](../licenses/WINDOWS-RUNTIME-STATUS.md)

## Compatibility checks

The same Linux packages support X11 and Wayland. The desktop determines which file chooser appears, how it looks and whether it opens in front.

| Platform | What we checked |
| --- | --- |
| Windows x64 | Earlier builds ran natively on Windows 7 SP1 and 10. The 2.2.0 Windows check passed. Native Windows 11 confirmation is welcome. Windows 7 needs a compatible browser. |
| Debian and Ubuntu | Built on Debian 12. Ubuntu 22.04 and 26.04 desktop runs were reported. On Ubuntu 22.04 the offline script and manual extraction worked after the graphical installer failed. Package checks also covered Ubuntu 22.04.5 and 26.04.1 in containers. |
| Linux Mint | Mint 22.3 Cinnamon on X11 upgraded successfully. A chooser can appear behind the browser. |
| Fedora | Fedora 45 KDE Plasma on Wayland ran in a VM. The offline script and manual extraction worked. DNF also passed container checks. |
| Raspberry Pi OS | The Pi 400 ran the arm64 package on 64-bit Bookworm and Trixie. The revised package installed offline through the Trixie desktop. A 32-bit OS cannot run it. |
| Arch Linux | A rolling x86-64 container with glibc 2.44 passed pacman install, file verification, app checks, removal and offline reinstall. Desktop reports are welcome. |

Tried another distribution or desktop? [Tell us what worked or where You got stuck](https://github.com/TehStroj/CRAPCovers/issues/new). Include Your release, architecture, desktop and package. Remove personal paths and session details.
