[All guides](README.md) · [Deutsch](../de/stores.md) · [Nederlands](../nl/stores.md)

C.R.A.P. Covers 2.2.0 · Troubleshooting and details

# Why do I see three covers?

Our screenshot shows a test MP3 called Tide. Two copies of the picture are embedded and another picture is in the folder. If Explorer and a player such as Winamp disagree, first check where each could be looking.

> Before applying, check the filenames and keep automatic backups on. For a first attempt, use copies of Your files. [Undo the wrong cover](undo.md)

## 1. Count the sources

In **Artwork inspector** look for two embedded pictures across two stores.

ID3v2 and APEv2 each carry WAVE. The nearby cover.jpg shows BOOKLET. Only two images travel inside the MP3.

[![Tide with two embedded pictures in two stores, one nearby picture and Export tag layout.](../images/11-stores.png)](../images/11-stores.png)

Look at the counts in the inspector. Export tag layout saves structural information. · [Open full-size screenshot](../images/11-stores.png)

## 2. Compare the same path

On Windows open the same copy in File Explorer and Winamp. Check the player’s file properties for its full path. Record which picture each shows.

Copy only the MP3 to a fresh folder, refresh thumbnails and rescan the player. A remembered picture can survive the move.

## 3. Isolate a store

On a disposable copy choose **Remove artwork of this type**, **Front cover** and **APEv2 only (MP3 / MPC)**. Review the destination.

With a backup enabled, apply to that one copy. Check that the ID3 picture remains. Refresh both programs and compare again.

> Restore the original before testing the opposite case. A different result can reveal a preference in this particular player and version.

## Related guides

- [Where exactly is the picture written?](formats.md)
- [My player shows a cover. Why does the file have none?](folder.md)
- [Undo the wrong cover](undo.md)

---

← [Previous · Which part is scrolling?](scroll.md)

[Next · Where exactly is the picture written?](formats.md) →
