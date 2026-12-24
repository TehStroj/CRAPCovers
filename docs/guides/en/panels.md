[All guides](README.md) · [Deutsch](../de/panels.md) · [Nederlands](../nl/panels.md)

C.R.A.P. Covers 2.2.0 · Get started

# Follow one file through the four panels

The screenshot shows a test project. The artist *Arden Vale*, the album *Glass Harbour* and its five tracks are invented. Your copy of Covers lists Your own files. Here one picture sits beside the five songs. What would it take to put it inside just one?

## 1. Folders

The example path is *Music → Albums → Arden Vale → Glass Harbour*.

Clicking a folder name lists the tracks directly inside it. **Include subfolders** adds tracks further down.

For several branches, tick the folders and choose **Load checked folders**. A checked parent includes its children unless You untick them.

**Auto-select first file** opens the first listed track for inspection. Its checkbox stays as it was.

**Green** means embedded artwork was found.

**Blue** marks a nearby cover.

**Gold** indicates unused space in the tags.

A folder can inherit a symbol from a subfolder.

## 2. Workspace

Clicking **01 - Landing.mp3** opens its details. Ticking its box separately gives **1 selected**.

**Select all matches** adds every match, including other pages. To target just one track, choose **Clear** and tick only that file.

## 3. Artwork inspector

Check the embedded and nearby counts. The headings show where each picture comes from. Compare its preview, dimensions, format and file size.

Under **Nearby images**, **Default cover names** looks for familiar filenames such as folder.jpg.

**All images in folder** also shows other supported pictures in that directory.

**Use for batch** puts the chosen picture into **New Artwork**.

[![Only Landing is checked. WAVE appears under nearby artwork and in the new picture preview.](../images/06-folder.png)](../images/06-folder.png)

On the left, **Nearby folder artwork** identifies folder.jpg as a separate file. On the right, the same picture is ready for one track. The MP3 is still unchanged. · [Open full-size screenshot](../images/06-folder.png)

## 4. New Artwork

**Output** converts the picture if needed. **Max edge (px)** shrinks a large image while keeping its proportions. Both settings can help older players.

**Picture type** describes the role. Many players look for **Front cover** first.

**Description** adds a note to the picture where supported and leaves the song’s comment alone.

**Tag destination** chooses where the picture goes. An MP3 may have both ID3v2 and APEv2 tags. Writing to both can store the same picture twice.

**Reclaim unused tag space** removes recognized empty space when writing. **Review changes** lets You check the filenames and destinations.

> Closing the review leaves Your file alone. In this example, **Apply to 1 file** would write the picture into Landing and leave folder.jpg in place.

## Related guides

- [Change one album without catching the whole library](album.md)
- [Give an album its first picture](prepare.md)
- [Why do I see three covers?](stores.md)
- [Undo the wrong cover](undo.md)

---

← [Previous · Where am I in Covers?](tour.md)

[Next · Where did my settings go?](settings.md) →
