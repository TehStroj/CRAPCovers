[All guides](README.md) · [Deutsch](../de/changes.md) · [Nederlands](../nl/changes.md)

C.R.A.P. Covers 2.2.0 · General information

# Why did the file size change?

A cover can change the size of a file without altering the recording. The screenshot uses five test MP3s. Your result depends on the pictures and the space already available in each track.

## 1. Measure first

Note its size and any gold badge. A tag can reserve empty bytes for future changes.

A picture may fit there without making the file larger. This padding is separate from a player’s artwork cache.

## 2. Compare two reviews

Choose a JPEG and run **Review changes**. Note the growth or saving, close and repeat with **Reclaim unused tag space**.

A large image can use up all padding, so the results may match. Close again to leave the file alone.

[![Five verified MP3s with backups enabled and a predicted increase of 84.2 KiB each.](../images/12-cost.png)](../images/12-cost.png)

Here each file would grow by 84.2 KiB. The backup setting appears separately. The review has left the originals untouched. · [Open full-size screenshot](../images/12-cost.png)

## 3. What happens on disk

Review builds and checks a temporary file beside the original. Apply starts with a fresh check and makes another verified copy before replacing the original.

Covers checks that the encoded sound stays the same. The size of the tags, positions inside the file and the whole-file checksum can change.

> Allow room for a temporary file and a complete backup per edit. Keep a separate copy. After checking the result in Your player, review old backups before deleting any.

## Related guides

- [What does “verified” mean?](verify.md)
- [How much space for 1,000 covers?](cost.md)
- [Undo the wrong cover](undo.md)

---

← [Previous · Which picture does a player show?](files.md)

[Next · Report an unexpected result](report.md) →
