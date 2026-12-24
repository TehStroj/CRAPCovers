# User instructions (English)

## What this app does

C.R.A.P. Covers is an offline cover-artwork manager for music files. It runs locally on Your computer and opens in Your browser.

## Core usage

1. Open a folder or choose files.
2. Inspect existing artwork.
3. Check the files You want to change, then choose a new image.
4. Review changes.
5. Apply changes.

Backups are enabled by default.

[Step-by-step guides for C.R.A.P. Covers](guides/en/README.md)

## Windows quick start (x64)

Download the [Windows executable](../downloads/CRAPCovers-Windows-x64.exe?raw=1) and double-click it. A modern browser is required on all systems.

## Linux quick start

Use a 64-bit desktop, glibc 2.35 or later and a current browser. Close Covers before an update.

1. Choose the [DEB for Debian, Ubuntu and Mint](../downloads/crapcovers_2.2.0_amd64.deb?raw=1), [Fedora RPM](../downloads/crapcovers-2.2.0-1.x86_64.rpm?raw=1) or [Arch package](../downloads/crapcovers-2.2.0-1-x86_64.pkg.tar.zst?raw=1) for x86-64. On Raspberry Pi OS 64-bit, use the [arm64 DEB](../downloads/crapcovers_2.2.0_arm64.deb?raw=1).
2. Open the package with Your package manager and confirm installation. On the Pi, right-click and choose **Install Package**.
3. Start **C.R.A.P. Covers** from the applications menu.

**Offline** · If the installer asks for internet or closes, save the matching [standalone script](../downloads/README.md#offline-installers) to Your home folder. Allow execution in **Properties → Permissions** and choose **Run** or **Run in Terminal**. Confirm and enter Your password if asked. This worked on Ubuntu 22.04 and Fedora 45. The required libraries must be installed.

**Without installation** · On x86-64, extract the [portable archive](../downloads/crapcovers-2.2.0-linux-x86_64.tar.gz?raw=1) and launch `crapcovers` inside it. Keep the folder intact. [Manual extraction](../downloads/README.md#without-installation) also works for a DEB or RPM.

## Quick start (Python)

1. Install Python 3.11 (or Python 3.8.10 for legacy Windows 7 compatibility).
2. In the project folder:
   - `python3 -m venv .venv` (Linux/macOS)
   - `python -m venv .venv` (Windows)
   - `.venv/bin/python -m pip install -r requirements.txt` (Linux/macOS)
   - `.venv\Scripts\python -m pip install -r requirements.txt` (Windows)
3. Run:
   - `.venv/bin/python -m crapcovers` (Linux/macOS)
   - `.venv\Scripts\python -m crapcovers` (Windows)

## Settings, presets and backups

Open **Info → Settings and backups** to see Your exact paths. New installations use the following locations.

| System | User data folder |
| --- | --- |
| Windows | `%LOCALAPPDATA%\CRAPCovers` |
| Linux | `$XDG_DATA_HOME/crapcovers`, usually `~/.local/share/crapcovers` |

The file `preferences.json` holds Your saved layouts, window scale, last folder and backup options. The `backups` subfolder holds full originals and restore records by default. Upgrades can continue using an earlier profile folder. The `--data-dir` option or `CRAPCOVERS_DATA_DIR` environment variable overrides the default location.

**Apply** updates the selected music files in place. Changing the backup folder under **Backups & undo** leaves old backups where they are. Switch back to that folder to access them. Keep a separate copy of Your music. Uploaded images and unsaved reviews are temporary.

## Feedback and collaboration

Tell us what went well or where You got stuck. To report a bug or request a feature, sign in to GitHub and [open an issue](https://github.com/TehStroj/CRAPCovers/issues/new). Include Your app version, operating system, browser, file format, steps and expected result. Remove personal paths and private material before posting.

For a code change, fork the repository, commit Your change on a branch and open a pull request describing how You tested it. Start a conversation in **Discussions** if enabled, or send a private message to [office@trappl.net](mailto:office@trappl.net). Use email for cross-links with related software, cooperation, sponsorship or advertising enquiries for the app or website.
