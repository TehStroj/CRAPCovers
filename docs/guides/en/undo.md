[All guides](README.md) · [Deutsch](../de/undo.md) · [Nederlands](../nl/undo.md)

C.R.A.P. Covers 2.2.0 · Basic workflows

# Undo the wrong cover

The example shows a test track called Landing. For Your own edit, the path and time identify the right backup. Two files can have the same name.

## 1. Check for a recovery point

If You already changed a cover, go straight to **Backups & undo**. Automatic backups are on by default.

When **Automatically back up changed files** was off for that write, turning it on now cannot recreate the original.

For future changes, look for **backup on** in the review before applying.

> Restoring replaces the whole file, including its non-picture tags. Keep any later work separately first.

## 2. Find the right original

Open **Backups & undo**. Match filename, full path and time. If the list is empty, check the active backup folder.

The original and its record survive a restart. **Refresh history** reads the active folder again.

[![Backup settings and the saved original of Landing with its restore button.](../images/07-undo.png)](../images/07-undo.png)

Match the path in the history to the file You changed before restoring. · [Open full-size screenshot](../images/07-undo.png)

## 3. Restore and check

**Restore original** replaces the entire edited file. Check the path again first. Covers verifies both the current file and backup.

After **1 restored**, inspect the file again. Our test restored the original bytes exactly.

> Undo successive Covers edits newest first. Even a later title edit can block restoration. Preserve that file and investigate. **Delete backup** and **Clean up backups** remove recovery copies without undoing edits.

## Related guides

- [Where did my settings go?](settings.md)
- [What does “verified” mean?](verify.md)

---

← [Previous · Give four tracks the cover from the first track](reuse.md)

[Next · Change one album without catching the whole library](album.md) →
