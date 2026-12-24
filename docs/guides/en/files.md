[All guides](README.md) · [Deutsch](../de/files.md) · [Nederlands](../nl/files.md)

C.R.A.P. Covers 2.2.0 · General information

# Which picture does a player show?

A player can get a cover from the track, the album folder or its own library. Check where it comes from before changing Your files.

## 1. Look inside

The audio stream carries the sound. Tags are extra information inside the file, such as the title, artist, album and track number. Some tags also hold several pictures.

Click a filename. **Artwork inspector** groups the pictures by where they are stored. MP3 often uses ID3v2.

Other formats keep their pictures in different places. The format table explains the names.

## 2. Look beside it

Players may prefer folder.jpg, AlbumArt.jpg or cover.jpg, or choose any image in the directory.

Copy just the track into a fresh empty folder and inspect it there. A folder image stays behind.

A JPEG is usually smaller for photographs. PNG is lossless and can preserve transparency. Players may support only the first embedded image.

[![Tide with two embedded pictures in two stores, one nearby picture and Export tag layout.](../images/11-stores.png)](../images/11-stores.png)

In this test project, Tide contains two pictures and a third sits in the folder. The counts in Your inspector depend on Your track and folder. · [Open full-size screenshot](../images/11-stores.png)

## 3. Check the player

Some cars have local Gracenote data. Players may cache earlier covers or look up a release via TheAudioDB, MusicBrainz and the Cover Art Archive.

Covers reads local files. It does not query these services. Refresh the player library before editing again.

> A baseline RGB JPEG is a good starting point for compatibility. C.R.A.P. Music is in development. A slideshow of multiple embedded pictures is planned.

## Related guides

- [My player shows a cover. Why does the file have none?](folder.md)
- [Where exactly is the picture written?](formats.md)
- [My car ignores the picture](car.md)

---

← [Previous · Where did my settings go?](settings.md)

[Next · Why did the file size change?](changes.md) →
