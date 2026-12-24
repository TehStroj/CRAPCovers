<div align="center">
  <img src="assets/crap-covers-transparent.png" alt="C.R.A.P. Covers" width="100%">
  <h1><strong>Comprehensive Record Artwork Pilot</strong></h1>
  <h3>by</h3><img src="assets/wordmark.png" alt="C.R.A.P. Software" width="200"><hr>
  <p><a href="https://crap.co.at/covers">Website</a> · <a href="https://crap.co.at/docs/covers">Website Documentation</a> · <a href="docs/USER-INSTRUCTIONS.en.md">English setup notes</a> · <a href="docs/USER-INSTRUCTIONS.de.md">Deutsche Installationshinweise</a> · <a href="docs/USER-INSTRUCTIONS.nl.md">Nederlandse installatie-instructies</a></p>
  <p><a href="docs/guides/en/README.md">English guides</a> · <a href="docs/guides/de/README.md">Deutsche Anleitungen</a> · <a href="docs/guides/nl/README.md">Nederlandse handleidingen</a></p>
</div>

Inspect the artwork in Your music files and add or replace covers for a track, an album, an artist’s whole folder or several folders in Your collection.

Resize images, convert formats, add multiple pictures where the tag format supports them and reclaim unused tag space.

C.R.A.P. Covers verifies the audio in a temporary copy before replacing each file. It compares audio data without re-encoding it. **Automatic backups are on by default.** Restore originals in **Backups & undo**.

**Supported music file formats** include MP3, FLAC, M4A, Ogg Vorbis, Opus and Musepack SV7/SV8.

**Supported artwork file formats** include JPEG and PNG, with RGB JPEG available for compatibility.

## Get started · 2.2.0

**The app works offline.** The same features are available with or without internet. Download a package on another computer if needed. The interface opens in Your browser and connects to a local HTTP server on Your computer. Your music and images stay on Your device. There is no telemetry.

**New in [2.2.0](https://github.com/TehStroj/CRAPCovers/releases/tag/v2.2.0)** · More Linux packages, desktop-aware file pickers and smoother resizing. Put page scroll strips on either side or both, and set each row as high as 10,000 px.

| System | Download | Start |
| --- | --- | --- |
| Windows 7 SP1, 10 or 11 · x64 | [Windows EXE](downloads/CRAPCovers-Windows-x64.exe?raw=1) | Double-click the EXE. No installation needed. |
| Debian 12+, Ubuntu 22.04+, Mint 21+ · x86-64 | [DEB](downloads/crapcovers_2.2.0_amd64.deb?raw=1) | Open in Your package manager. |
| Fedora · x86-64 | [RPM](downloads/crapcovers-2.2.0-1.x86_64.rpm?raw=1) | Open in Your package manager. |
| Arch Linux · x86-64 | [pacman package](downloads/crapcovers-2.2.0-1-x86_64.pkg.tar.zst?raw=1) | Install with pacman or use the offline installer. |
| Raspberry Pi OS · 64-bit desktop, Bookworm or newer | [arm64 DEB](downloads/crapcovers_2.2.0_arm64.deb?raw=1) | Right-click → **Install Package**. |
| Portable Linux · x86-64 | [tar.gz](downloads/crapcovers-2.2.0-linux-x86_64.tar.gz?raw=1) | Extract the whole folder and run `crapcovers` inside it. |

All packages include Python. Use a graphical desktop and a compatible browser. Linux requires glibc 2.35 or later. Windows 11 is a target with native testing still open. On Windows 7 use a compatible browser such as Firefox 115 ESR, Supermium or Chrome 109. The packages are unsigned.

**Installing Linux offline?** Some desktop installers try to contact repositories. On Ubuntu 22.04 and Fedora 45 the [standalone offline installers](downloads/README.md#offline-installers) worked when the desktop installer did not. They include the package and need no typed commands. Open **C.R.A.P. Covers** from the applications menu after installation.

[All downloads and alternatives](downloads/README.md) · [SHA-256 checksums](downloads/SHA256SUMS.txt) · [Earlier releases](https://github.com/TehStroj/CRAPCovers/releases)

### Updating

Close the running app with **×** before updating. Replace the Windows EXE, install the newer Linux package over the existing one, or unpack the portable version into a fresh folder. For source installs, replace the `crapcovers/` folder and install any updated dependencies from the matching `requirements.txt`. Existing settings and backups stay in Your profile.

![The workspace shows existing artwork in the same folder alongside the proposed cover](docs/collection.png)

## Change Your first cover

The screenshots show a test collection. Your own folders and tracks appear when You open them in Covers.

1. **Open a folder** and load the album. Click a track to inspect its embedded artwork. A folder image is a separate file.
2. **Select the tracks** You want to change using the checkboxes. Clicking a filename alone only inspects it.
3. In **New Artwork**, drop or paste an image, or pick **Use for batch** on an existing cover. "Nearby images" discovery can find artwork files in the audio file's folder. Choose the action and picture type.
4. Choose **Review changes** and check the proposed changes before applying them. Automatic backups are on by default. You can restore originals under **Backups & undo**.

Use **×** in the top right to stop the local app when You finish. Closing the browser tab alone can leave it running.

<details>
<summary>Choose individual albums and discs</summary>

Expand the folder tree and check the folders You want. Uncheck any subfolders to leave them out.

![Nested disc selection in the folder tree](docs/folder-tree.png)
</details>

<details>
<summary>Adjust the workspace to Your screen</summary>

Choose **Edit layout** to set the window scale, arrange panels and resize rows. Choose **Page scroll strips** to scroll the whole workspace from the left, right or both sides. Adjust each width independently. Drag a row divider into the striped space to resize beyond the visible area, or enter a height from 220 to 10,000 px. Drag the thin scrollbars inside panels to move through their contents. Press Enter to confirm a preset name, then save the layout to keep it.

![Panel positions, row heights and page scroll controls](docs/layout-editor.png)
</details>

## Settings, presets and backups

Open **Info → Settings and backups** to see Your exact paths. New installations use the following locations.

| System | User data folder |
| --- | --- |
| Windows | `%LOCALAPPDATA%\CRAPCovers` |
| Linux | `$XDG_DATA_HOME/crapcovers`, usually `~/.local/share/crapcovers` |

The file `preferences.json` holds Your saved layouts, window scale, last folder and backup options. The `backups` subfolder holds full originals and restore records by default. Upgrades can continue using an earlier profile folder. The `--data-dir` option or `CRAPCOVERS_DATA_DIR` environment variable overrides the default location.

**Apply** updates the selected music files in place. Changing the backup folder under **Backups & undo** leaves old backups where they are. Switch back to that folder to access them. Keep a separate copy of Your music. Uploaded images and unsaved reviews are temporary.

## Feedback and collaboration

We welcome reports from other distributions and desktops, including successful installs. On Linux, tell us the distribution and version, desktop, X11 or Wayland if known, and which download You used. To report a bug or request a feature, sign in to GitHub and [open an issue](https://github.com/TehStroj/CRAPCovers/issues/new). Include Your app version, operating system, browser, file format, steps and expected result. Remove personal paths and private material before posting.

For a code change, fork the repository, commit Your change on a branch and open a pull request describing how You tested it. Send a private message to [office@trappl.net](mailto:office@trappl.net). Use email for cross-links with related software, cooperation, sponsorship or advertising enquiries for the app or website.

## Run from source

Download the repository and open a terminal in its root folder. Use Python 3.11 for the commands below. Windows 7 requires Python 3.8.10. Installing dependencies requires internet access. The app works offline afterward.

**Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m crapcovers
```

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m crapcovers
```

For native builds, install the pinned dependencies from `requirements-build.txt` and run `python scripts/build.py`. Windows builds download and verify the Microsoft SDK runtime files. For Linux packaging see the [build notes](docs/BUILD.md).

## License

[GPL-3.0-or-later](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md) · [Dependency sources](downloads/source-dependencies) · [Linux notices](downloads/linux-notices)
