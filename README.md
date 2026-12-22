<div align="center">
  <img src="assets/crap-covers-transparent.png" alt="C.R.A.P. Covers" width="100%">
  <h1>C.R.A.P. Covers</h1>
  <p><strong>Comprehensive Record Artwork Pilot</strong></p>
  <p><a href="https://crap.co.at/covers">Website</a> · <a href="https://crap.co.at/docs/covers">Website Documentation</a> · <a href="docs/USER-INSTRUCTIONS.en.md">English setup notes</a> · <a href="docs/USER-INSTRUCTIONS.de.md">Deutsche Installationshinweise</a> · <a href="docs/USER-INSTRUCTIONS.nl.md">Nederlandse installatie-instructies</a></p>
</div>

Inspect the artwork in your music files and add or replace covers for a track, an album, an artist’s whole folder or entire parts of Your collection. Resize images, convert formats, add multiple pictures where the tag format supports them and reclaim unused tag space.

C.R.A.P. Covers verifies the audio in a temporary copy before replacing each file. It compares audio data without re-encoding it. **Automatic backups are on by default.** Restore originals in **Backups & undo**.

**Supported music file formats** include MP3, FLAC, M4A, Ogg Vorbis, Opus and Musepack SV7/SV8.

**Supported artwork file formats** include JPEG and PNG, with RGB JPEG available for compatibility.

## Get started · 2.1.6

**The app works offline.** It can run on online and offline machines with no difference in functionality or feature set. For offline usage, download a package on another computer and transfer it to your offline machine. The tool starts a local HTTP server and the interface opens in your browser, connecting to that local server on the Your computer. There is no telemetry. Your music and images stay on your device.

| System | Download | Size | Start |
| --- | --- | --- | --- |
| Windows 7 SP1, 10 or 11 · x64 | [Windows EXE](downloads/CRAPCovers-Windows-x64.exe?raw=1) | About 9 MB. | Save the file and double-click it. No installation is needed. |
| Debian 12 or later · amd64 | [Debian package](downloads/crapcovers_2.1.6_amd64.deb?raw=1) | About 14 MB download, 44 MB installed. | Install with your package manager or run the command below in your download folder, then open **C.R.A.P. Covers** from the applications menu. |

```sh
sudo apt install ./crapcovers_2.1.6_amd64.deb
```

Both packages include Python and the application dependencies. You need a compatible browser with modern JavaScript. On Windows 7, use a browser that still runs on that system, such as <a href="https://www.firefox.com/de/download/all/desktop-esr/" target="_blank">Firefox 115 ESR</a>, <a href="https://github.com/win32ss/supermium/" target="_blank">Supermium</a>, or Chrome 109. The Windows executable is unsigned. Version 2.1.6 is the first public release. It ran on Linux Mint, Windows 7 and Windows 10, and was also tested under Wine. Windows 11 is a compatibility target and has not been tested on a native machine.

[SHA-256 checksums](downloads/SHA256SUMS.txt) · [Windows ZIP](downloads/CRAPCovers-Windows-x64.zip?raw=1) · [Debian ZIP](downloads/crapcovers_2.1.6_amd64.zip?raw=1)

### Updating

Close the running app with **×** before updating.

- **Windows** — Replace the EXE with the newer file.
- **Linux** — Install the newer DEB with your package manager to upgrade the existing installation.
- **Source** — Replace the `crapcovers/` folder with the new version and install any updated dependencies from the matching `requirements.txt`.

![The workspace shows existing artwork in the same folder alongside the proposed cover](docs/collection.png)

## Change your first cover

1. **Open a folder** and load the album. Click a track to inspect its embedded artwork. A folder image is a separate file.
2. **Select the tracks** you want to change using the checkboxes. Clicking a filename alone only inspects it.
3. In **New Artwork**, drop or paste an image, or pick **Use for batch** on an existing cover. "Nearby images" discovery can find artwork files in the audio file's folder. Choose the action and picture type.
4. Choose **Review changes** and check the proposed changes before applying them. Automatic backups are on by default. You can restore originals under **Backups & undo**.

Use **×** in the top right to stop the local app when you finish. Closing the browser tab alone can leave it running.

<details>
<summary>Choose individual albums and discs</summary>

Expand the folder tree and check the folders you want. Uncheck any subfolders to leave them out.

![Nested disc selection in the folder tree](docs/folder-tree.png)
</details>

<details>
<summary>Adjust the workspace to your screen</summary>

Choose **Edit layout** to set the window scale, arrange panels and resize rows. Hold a row divider near the bottom of the window to extend it beyond the visible area. Drag the thin scrollbars inside panels to move through their contents. Press Enter to confirm a preset name, then save the layout to keep it.

![Panel positions, row heights and page scroll controls](docs/layout-editor.png)
</details>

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

For native builds, install [build dependencies](requirements-build.txt) in the same environment and run `python scripts/build.py` with that environment active. Use `--deb` on Debian with Tk, binutils and dpkg installed. Windows builds download and verify the Microsoft SDK runtime files.

## License

[GPL-3.0-or-later](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md) · [Dependency sources](downloads/source-dependencies) · [Linux notices](downloads/linux-notices)
