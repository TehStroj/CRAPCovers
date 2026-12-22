# User instructions (English)

## What this app does

C.R.A.P. Covers is an offline cover-artwork manager for music files. It runs locally on your computer and opens in your browser.

## Core usage

1. Open a folder or choose files.
2. Inspect existing artwork.
3. Check the files you want to change, then choose a new image.
4. Review changes.
5. Apply changes.

Backups are enabled by default.

## Windows quick start (x64)

Download the [Windows executable](../downloads/CRAPCovers-Windows-x64.exe?raw=1) and double-click it. A modern browser is required on all systems.

## Linux quick start (Debian 12+, amd64)

1. Download [crapcovers_2.1.6_amd64.deb](../downloads/crapcovers_2.1.6_amd64.deb?raw=1).
2. Install: `sudo apt install ./crapcovers_2.1.6_amd64.deb`
3. Start from application menu or `/opt/crapcovers/crapcovers`.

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

Open **Info → Settings and backups** to see your exact paths. New installations use the following locations.

| System | User data folder |
| --- | --- |
| Windows | `%LOCALAPPDATA%\CRAPCovers` |
| Linux | `$XDG_DATA_HOME/crapcovers`, usually `~/.local/share/crapcovers` |

The file `preferences.json` holds your saved layouts, window scale, last folder and backup options. The `backups` subfolder holds full originals and restore records by default. Upgrades can continue using an earlier profile folder. The `--data-dir` option or `CRAPCOVERS_DATA_DIR` environment variable overrides the default location.

**Apply** updates the selected music files in place. Changing the backup folder under **Backups & undo** leaves old backups where they are. Switch back to that folder to access them. Keep a separate copy of your music. Uploaded images and unsaved reviews are temporary.

## Feedback and collaboration

Tell us what went well or where you got stuck. To report a bug or request a feature, sign in to GitHub and [open an issue](https://github.com/TehStroj/CRAPCovers/issues/new). Include your app version, operating system, browser, file format, steps and expected result. Remove personal paths and private material before posting.

For a code change, fork the repository, commit your change on a branch and open a pull request describing how you tested it. Start a conversation in **Discussions** if enabled, or send a private message to [office@trappl.net](mailto:office@trappl.net). Use email for cross-links with related software, cooperation, sponsorship or advertising enquiries for the app or website.
