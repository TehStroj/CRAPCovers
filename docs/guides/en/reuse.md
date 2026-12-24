[All guides](README.md) · [Deutsch](../de/reuse.md) · [Nederlands](../nl/reuse.md)

C.R.A.P. Covers 2.2.0 · Basic workflows

# Give four tracks the cover from the first track

*Night Studies* is the test album in these screenshots. Its first track has the right cover. Tracks 2–5 have none. In Your album, use whichever track has the picture and tick only the ones that need it. The source track stays unchanged.

> Before applying, check the filenames and keep automatic backups on. For a first attempt, use copies of Your files. [Undo the wrong cover](undo.md)

## 1. Find the picture

Open Your album with **Open folder**. Click the **filename** of the track with the desired cover. In our example this is track 1. Look for an embedded front cover in **Artwork inspector**.

A picture marked as a folder image can appear in Your player even if the file itself has no cover.

Under the picture, choose **Use for batch**. The picture now appears in **New Artwork**. No music file has changed.

## 2. Select the four destinations

The screenshot shows tracks 2–5 checked and track 1 highlighted but unchecked. The filename chooses what You inspect. The boxes choose what You change.

Here **4 selected** means four destinations. Check that the number matches Your own selection.

[![Track 1 is open in the inspector while only tracks 2–5 are checked](../images/01-selection.png)](../images/01-selection.png)

Only tracks 2–5 are selected. Track 1 supplies the cover. · [Open full-size screenshot](../images/01-selection.png)

> On a longer album, the checkbox above the list selects one page. **Select all matches** can include other pages. Check the selection count and clear any previous selection before starting a new album.

## 3. Check what will be written

Choose **Replace artwork of this type** and **Front cover**. For this 800 × 800 JPEG, leave **Keep image format**, **Max edge (px)** at **0** and **Use existing artwork stores** unchanged.

Keep automatic backups on. Each backup needs space for a complete music file.

Choose **Review changes**. Look for four verified files and check their names. Track 1 should be absent.

The destinations differ because FLAC, M4A and Ogg store pictures differently. M4A has no explicit picture roles, so the first picture serves as the front cover.

[![Review lists four verified files and the destination for each picture](../images/02-review.png)](../images/02-review.png)

The review shows four verified changes. Check the filenames before applying. · [Open full-size screenshot](../images/02-review.png)

> **If the count is wrong**, close the review, correct the selection and review again. If a file failed verification, read its row before applying. A batch can proceed with only the files that passed.

## 4. Apply and check the result

Choose **Apply to 4 files**. Wait for **4 completed** and **0 failed**, then close the result.

Inspect track 2 and confirm it now has an embedded cover. If Your player still shows an old image, refresh its library before editing the file again.

[![All four files were saved with backups and there were no failures](../images/03-result.png)](../images/03-result.png)

Four files saved, with a backup for each original. · [Open full-size screenshot](../images/03-result.png)

> **Need to undo one track?** Open **Backups & undo**, match its path and timestamp, then choose **Restore original**. The app checks whether the edited file still matches before restoring it. Keep the backups until You have checked the album. If a later edit changed the file, do not overwrite that newer work.

## Related guides

- [Undo the wrong cover](undo.md)
- [Change one album without catching the whole library](album.md)

---

← [Previous · My player shows a cover. Why does the file have none?](folder.md)

[Next · Undo the wrong cover](undo.md) →
