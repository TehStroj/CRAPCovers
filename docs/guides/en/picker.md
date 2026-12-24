[All guides](README.md) · [Deutsch](../de/picker.md) · [Nederlands](../nl/picker.md)

C.R.A.P. Covers 2.2.0 · Troubleshooting and details

# I clicked Open folder and nothing happened

A separate system dialog may be waiting behind the browser. Try a local folder You own first.

## 1. Find the chooser

Look at the taskbar and use Alt+Tab. Finish or cancel the chooser itself. **Close** on the status banner only hides the notice.

In **Folders** You can instead paste a full directory path and press **Go**.

## 2. Compare desktops

On Mint 22.3 Cinnamon with X11 the chooser sometimes stayed behind the browser. On Fedora 45 Plasma Wayland, KDialog opened in front during the VM test.

On the Pi 400 with labwc it also opened in front, with a different icon. Focus depends on desktop policy. A successful X11 focus request cannot be assumed on Wayland.

The same package handles both. Covers tries KDialog first on KDE and Zenity first elsewhere, then another available helper. Tk needs X11 or XWayland.

## 3. Check which window You need

In **Backups & undo**, **Choose folder** picks a destination.

**Open backup folder** asks the system file manager to show the current directory. Switching destinations leaves earlier backups where they are.

[![Backup settings and the saved original of Landing with its restore button.](../images/07-undo.png)](../images/07-undo.png)

This test profile has a saved backup. **Open backup folder** also works independently of the restore button for an individual file. · [Open full-size screenshot](../images/07-undo.png)

## 4. Rule out access problems

Unlock and mount authorized volumes in the operating system first. Test a regular copy with write access to the file and parent directory.

Symbolic file links may be skipped and multiple hard links are protected. Never start Covers as root to force an edit.

> If **Go** works but the chooser fails, report the desktop, session type and exact dialog error.

## Related guides

- [Choose a download and find Your running session](start.md)
- [Where did my settings go?](settings.md)
- [Report an unexpected result](report.md)

---

← [Previous · Where exactly is the picture written?](formats.md)

[Next · What does “verified” mean?](verify.md) →
