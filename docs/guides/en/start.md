[All guides](README.md) · [Deutsch](../de/start.md) · [Nederlands](../nl/start.md)

C.R.A.P. Covers 2.2.0 · Get started

# Choose a download and find Your running session

Choose the download for the computer that will run Covers. You can transfer it by USB. The packaged app includes Python and works in Your browser even when You are offline.

## 1. Picking Your file

- **Windows x64** · The same EXE targets Windows 7 SP1, 10 and 11. Double-click it to open Covers.

- **Linux x86-64** · Choose the amd64 DEB for Debian 12+, Ubuntu 22.04+ or Mint 21+, the RPM for Fedora or the pacman package for Arch. Open it with Your package manager and start Covers from the applications menu.

- **Raspberry Pi OS** · Use the arm64 DEB on a 64-bit desktop from Bookworm onward. Right-click it and choose **Install Package**. Open Covers under **Sound & Video**.

> Linux needs glibc 2.35 or later. A Pi running a 32-bit OS cannot use arm64. Windows 11 is a target, with native confirmation welcome.

- [Download packages and offline installers](../../../downloads/README.md)

## 2. If installation stalls

On Ubuntu 22.04 and Fedora 45 the offline scripts worked when the desktop installer failed.

Use a trusted download. The required system libraries must already be installed.

Save the matching standalone script in Your home folder. Under **Properties → Permissions**, allow execution.

Choose **Run** or **Run in Terminal** and confirm the installation when prompted.

Already have the package? Save the smaller `Install-Covers.sh` beside that exact file and run it the same way.

- [Short setup instructions](../../USER-INSTRUCTIONS.en.md)

## 3. Run without installing

- **Portable Linux** · On x86-64, extract the entire tar.gz archive. Run crapcovers and keep the `_internal` folder beside it.

- **DEB or RPM** · Open it with an archive manager. For a DEB, unpack the inner data.tar archive too. Open `opt/crapcovers/crapcovers` inside the extracted folder. This skips menu registration.

- **Python source** · Follow the short setup instructions above. Install the dependencies in a virtual environment and run `python -m crapcovers` from the project directory with that environment active. Keep the terminal open.

## 4. Recover a tab

Covers starts a local HTTP server in the background.

Your browser connects to 127.0.0.1 and a port chosen for this session. Closing the tab alone can leave Covers running.

The launch address also contains a secret after the # sign. Covers keeps it for that tab and removes it from the visible address.

Try Ctrl+Shift+T or the browser’s recently closed tabs.

If the browser lost the session and You started Covers in a terminal, look for “Open this session URL” and open the complete address printed below it.

If You cannot reconnect, wait for any writes to finish.

In the system task manager identify CRAPCovers-Windows-x64.exe on Windows or crapcovers on Linux. Stop that instance and launch Covers again.

> A port alone cannot restore access. A desktop launch has no built-in URL recovery screen. Never share the URL. If the tab is lost, wait for any writes to finish before stopping the identified Covers process in the system task manager and launching again.

## 5. Quit

Choose **×** inside Covers and wait for confirmation. The next launch starts a new session with Your saved settings and backup history.

## 6. Update

Quit Covers first. Replace the EXE, upgrade the Linux package or unpack the new portable archive into a fresh folder. Restart Covers.

## 7. Remove

Note Your paths in **Info → Settings and backups** before quitting.

Remove the installed package through Your package manager, or delete the standalone EXE, portable folder or dedicated source environment.

Uninstalling the package normally leaves Your settings and backups in place. Covers never prunes old backups automatically.

To remove personal data too, save anything You still need. Keep original files and restore records together.

Delete only the Covers profile and any dedicated backup folder. Leave other files in shared folders alone.

## Related guides

- [Where did my settings go?](settings.md)
- [I clicked Open folder and nothing happened](picker.md)

---

[Next · Where am I in Covers?](tour.md) →
