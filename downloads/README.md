# Downloads · C.R.A.P. Covers 2.2.0

Choose one [package for your system](../README.md). The same app works online and offline. Use a trusted source and check the [SHA-256 list](SHA256SUMS.txt) if needed. The files are unsigned.

## Offline installers

Linux desktop installers may need internet to refresh their repositories. On **Ubuntu 22.04** and **Fedora 45**, the scripts below installed Covers offline after the desktop installer failed. Each script includes the matching native package.

| System | Standalone installer |
| --- | --- |
| Debian, Ubuntu or Mint · x86-64 | [Download Debian-amd64](Install-Covers-2.2.0-Debian-amd64.sh?raw=1) |
| Fedora · x86-64 | [Download Fedora-x86_64](Install-Covers-2.2.0-Fedora-x86_64.sh?raw=1) |
| Arch Linux · x86-64 | [Download Arch-x86_64](Install-Covers-2.2.0-Arch-x86_64.sh?raw=1) |
| Raspberry Pi OS · 64-bit desktop | [Download Pi-arm64](Install-Covers-2.2.0-Pi-arm64.sh?raw=1) |

1. Close Covers. Save **one** script to a folder under Home. If your browser shows text, use **Save link as**. USB drives can block execution.
2. In **Properties → Permissions** allow execution as a program. Choose **Run** or **Run in Terminal**.
3. Confirm the installation and enter your administrator password if prompted. Open Covers from the applications menu as your normal user.

No typed commands, prior removal or unpacking needed. The script verifies its package, then uses APT, DNF or pacman. System libraries must already be present and your system must allow local unsigned packages. If you already have a native package, save the small [Install-Covers.sh](Install-Covers.sh?raw=1) beside that exact file and run it the same way.

## Without installation

On x86-64 Linux, extract the [portable archive](crapcovers-2.2.0-linux-x86_64.tar.gz?raw=1) into a writable folder. Keep the executable and `_internal` together. If using an archive manager with a DEB or RPM instead, extract the application payload and run `opt/crapcovers/crapcovers` inside the extracted folder. With a DEB, the payload is in `data.tar.*`. Extraction skips menu registration. Your preferences and backups still use your normal profile.

## Other downloads

- [Windows ZIP](CRAPCovers-Windows-x64.zip?raw=1) and [amd64 DEB ZIP](crapcovers_2.2.0_amd64.zip?raw=1) contain the same EXE or DEB as the direct downloads.
- [Python source ZIP](crapcovers-2.2.0-source.zip?raw=1) · [Arch PKGBUILD](PKGBUILD) · [Build notes](../docs/BUILD.md)
- [Dependency sources](source-dependencies) · [Linux notices](linux-notices) · [Windows runtime conditions](../licenses/WINDOWS-RUNTIME-STATUS.md)

Tried a different distribution or desktop? [Tell us what worked or where you got stuck](https://github.com/TehStroj/CRAPCovers/issues/new). Include the version, architecture, desktop and package used. Remove private details.
