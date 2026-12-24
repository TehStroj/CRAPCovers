[All guides](README.md) · [Deutsch](../de/verify.md) · [Nederlands](../nl/verify.md)

C.R.A.P. Covers 2.2.0 · Troubleshooting and details

# What does “verified” mean?

The five green rows in this test review describe proposed changes. Nothing has been saved yet. Your review can also include failures. Read each row before deciding whether to apply.

> Before applying, check the filenames and keep automatic backups on. For a first attempt, use copies of Your files. [Undo the wrong cover](undo.md)

## 1. Inspect a candidate

**Review changes** writes a temporary candidate beside the original, reads it back and checks the result.

The source stays in place. A read-only folder can therefore block even this step.

[![Five verified MP3s with backups enabled and a predicted increase of 84.2 KiB each.](../images/12-cost.png)](../images/12-cost.png)

Each line gives the change for one file. This is still a preview. · [Open full-size screenshot](../images/12-cost.png)

## 2. Understand the comparison

Covers checks the encoded sound without decoding and re-encoding it. It compares the audio payload in MP3 and MPC, FLAC audio frames, Ogg audio packets and timing, or MP4 media data and structure.

It also checks protected metadata. Picture bytes, padding and offsets may change. The entire edited file will usually have a different checksum.

The protected audio bytes must match exactly. If those checks fail, Covers refuses that edit.

## 3. If the source changed

A title edit in another program after Review changes the file’s fingerprint.

Before writing, Covers compares the whole file against the SHA-256 value recorded during review.

If You see **File changed since preview**, close the other editor and inspect the track again. Review the current version before applying.

## 4. Check the recovery point

With backups on, Covers verifies a fresh candidate and saves the full original before replacing the file.

Check **Backups & undo** and play the result. With backups off You still get verification but no Covers undo for that write.

It checks the backup and makes one final source check before an atomic replacement. A whole batch consists of separate replacements.

> Verification cannot predict what a particular player displays or protect against losing a drive. Keep an independent copy.

## Related guides

- [Why did the file size change?](changes.md)
- [When only part of a batch succeeds](partial.md)
- [Undo the wrong cover](undo.md)

---

← [Previous · I clicked Open folder and nothing happened](picker.md)

[Next · Report a problem privately](private.md) →
