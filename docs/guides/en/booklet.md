[All guides](README.md) · [Deutsch](../de/booklet.md) · [Nederlands](../nl/booklet.md)

C.R.A.P. Covers 2.2.0 · Find and prepare pictures

# Replace a tiny front cover and keep the booklet

Our test album has an MP3 and an M4A with the same two pictures. The MP3 labels their roles. The M4A relies on order. Check which case applies to Your file before replacing a front cover.

> Before applying, check the filenames and keep automatic backups on. For a first attempt, use copies of Your files. [Undo the wrong cover](undo.md)

## 1. Inventory the pictures

In **02 - Pages.mp3**, FIRST is a 120 × 120 **Front cover** and BOOKLET is a 600 × 600 **Leaflet**.

Compare the types in Your inspector. If both pictures are marked **Front cover**, replacing that role can remove both. Export irreplaceable pictures first.

[![Front cover and Leaflet on Pages with replacement set to Front cover.](../images/10-leaflet.png)](../images/10-leaflet.png)

Check the picture type beside each embedded image before choosing a replacement. · [Open full-size screenshot](../images/10-leaflet.png)

## 2. Replace one role

Check one file. Choose **Replace artwork of this type** and **Front cover**.

For the example we converted SUNSET with **JPEG (compatible RGB)** and **Max edge (px)** set to 900.

Review shows the destination and size change. Check backups before applying.

Reopen the inspector to confirm what survived. Our MP3 kept the leaflet and gained a 900 × 600 front cover.

[![The small FIRST cover and a preview of SUNSET as a 900 × 600 JPEG.](../images/09-size.png)](../images/09-size.png)

Compare the current picture on the left with the prepared output on the right. · [Open full-size screenshot](../images/09-size.png)

## 3. Compare actions

**Add artwork, keep existing** retains existing pictures where supported. **Remove artwork of this type** removes every match in the targeted stores.

**Remove all embedded artwork** also takes the booklet. Close rather than applying these comparisons.

> APEv2 has one slot per supported picture role. Here You can use Front cover, Back cover or Other. Review a new role before adding it.

## 4. Check M4A order

In the test file **03 - Order.m4a**, Covers reads the first MP4 covr picture as the front. Later pictures have no explicit role.

Replacing the front kept the second picture. Removing the first would make the next one appear as the front when the file is opened again.

## Related guides

- [Save an embedded picture for reuse](export.md)
- [Where exactly is the picture written?](formats.md)
- [Undo the wrong cover](undo.md)

---

← [Previous · Give an album its first picture](prepare.md)

[Next · Save an embedded picture for reuse](export.md) →
