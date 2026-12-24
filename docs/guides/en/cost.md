[All guides](README.md) · [Deutsch](../de/cost.md) · [Nederlands](../nl/cost.md)

C.R.A.P. Covers 2.2.0 · Work with larger collections

# How much space for 1,000 covers?

These reviews use five test MP3s. Each has 8 KiB of empty space in its tag. Your estimate will be more useful if You review a few typical tracks from Your own collection. No need to apply anything.

## 1. Take a sample

Choose a picture and check a few tracks. For the figures below we used a 94,420-byte JPEG with **Keep image format**, **Max edge (px)** 0 and **Front cover**.

Leave **Reclaim unused tag space** off at first. Open **Review changes** and look at the increase or saving on each row.

## 2. Compare like with like

Our files grew by about 84.2 KiB each in the preview. Close it, enable reclaiming and review again.

We saw the same increase. The picture already used the spare space. A second embedded picture would occupy real bytes.

[![Five verified MP3s with backups enabled and a predicted increase of 84.2 KiB each.](../images/12-cost.png)](../images/12-cost.png)

Each line gives the change for one file. This is still a preview. · [Open full-size screenshot](../images/12-cost.png)

## 3. Isolate the padding

Close the review. Under **Action** choose **Reclaim unused space only**.

Review now predicts a saving of 8.0 KiB per original with no artwork added. Close without applying. Do not subtract that saving a second time.

[![Review predicts a reduction of 8.0 KiB on each of the same five MP3s.](../images/13-padding.png)](../images/13-padding.png)

Here the only action is to reclaim padding. No cover is being added. · [Open full-size screenshot](../images/13-padding.png)

## 4. Budget for full files

At 84.2 KiB each, 1,000 similar changes add about 82 MiB. If Your originals average 8 MiB each, automatic backups alone need about 7.8 GiB.

Allow extra room beside the tracks for temporary files and check the backup disk separately.

> Sample each format and album type in Your own collection. Replacing a larger picture can even shrink a file.

## Related guides

- [Why did the file size change?](changes.md)
- [What does “verified” mean?](verify.md)
- [Undo the wrong cover](undo.md)

---

← [Previous · Find albums that need attention](scan.md)

[Next · When only part of a batch succeeds](partial.md) →
