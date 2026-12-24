[All guides](README.md) · [Deutsch](../de/settings.md) · [Nederlands](../nl/settings.md)

C.R.A.P. Covers 2.2.0 · Get started

# Where did my settings go?

Your presets appear to be missing after an upgrade. Check which user profile the running copy actually opened before moving files.

## 1. Read the paths

In **Info → Settings and backups**, read the preferences file and the backup folder separately. For new profiles the usual locations are below.

**Windows** · `%LOCALAPPDATA%\CRAPCovers`, usually `C:\Users\<USERNAME>\AppData\Local\CRAPCovers`.

**Linux** · `$XDG_DATA_HOME/crapcovers`, usually `~/.local/share/crapcovers`.

An upgrade can reuse an older profile. Reinstalling the program does not reset that profile.

The backups subfolder normally holds complete originals and their restore records.

[![Info with version, supported formats and the active paths under Settings and backups.](../images/08-info.png)](../images/08-info.png)

The paths in the screenshot belong to a test profile. Check the two locations shown in Your own copy of Covers. · [Open full-size screenshot](../images/08-info.png)

## 2. Compare launches

The `preferences.json` file stores Your layout, presets, scale, last folder and backup choices. Selected images and unsaved reviews are temporary.

Check which user account started Covers. If You specify a data folder when launching it, `--data-dir` takes priority over `CRAPCOVERS_DATA_DIR`.

Reopen the original profile before rebuilding presets.

## 3. Locate older backups

In **Backups & undo**, use **Choose folder** or enter the old backup path, then choose **Use this folder**.

If the contents changed while Covers was open, use **Refresh history**.

Switching folders leaves earlier backups in place. You can keep a folder per collection, artist or session. Switch back to see its history.

[![Backup settings and the saved original of Landing with its restore button.](../images/07-undo.png)](../images/07-undo.png)

Landing is the file in our test history. Check the original path and time for Your edit. · [Open full-size screenshot](../images/07-undo.png)

> Keep a copy of both locations before moving a profile. Moving preferences alone cannot restore audio. A custom backup directory can be outside the profile.

## Related guides

- [Save a laptop and a desktop layout](layouts.md)
- [Undo the wrong cover](undo.md)
- [Choose a download and find Your running session](start.md)

---

← [Previous · Follow one file through the four panels](panels.md)

[Next · Which picture does a player show?](files.md) →
