[All guides](README.md) · [Deutsch](../de/formats.md) · [Nederlands](../nl/formats.md)

C.R.A.P. Covers 2.2.0 · Troubleshooting and details

# Where exactly is the picture written?

Click a filename and compare the headings in **Artwork inspector** with this table. A store is a place inside a file where pictures can be saved. One track can have several.

| Format | Picture storage | What matters for playback |
| --- | --- | --- |
| MP3 | ID3v2.2 PIC · ID3v2.3/2.4 APIC · APEv2 | ID3v1 stores text only. Player support for APEv2 varies. |
| Musepack SV7/SV8 (.mpc) | APEv2 · ID3v2 | APEv2 holds one picture per named role. |
| FLAC | PICTURE | Also check existing Vorbis comments for METADATA_BLOCK_PICTURE or COVERART. |
| Ogg Vorbis | METADATA_BLOCK_PICTURE · COVERART | Vorbis comments. COVERART is the older form. Use a single stream. |
| Opus | METADATA_BLOCK_PICTURE · COVERART | Ogg Opus comments. A player may ignore embedded art entirely. |
| M4A | MP4 covr | No explicit roles. Covers treats the first as Front cover and later images as Other. |

## 1. Follow the default

Choose **Use existing artwork stores**. Covers first targets stores that already hold pictures. If none do, it uses existing picture-capable tags.

For an MP3 with no tags or only ID3v1 it creates ID3v2.3 when adding a picture. For untagged MPC it creates APEv2.

## 2. Compare destinations

On an MP3 or MPC copy, compare **ID3 only (MP3 / MPC)** and **APEv2 only (MP3 / MPC)**. **All compatible stores** can create both families.

For FLAC try **Native container only** to target PICTURE blocks. Removal affects matching artwork in the selected stores. Separate image files stay put.

[![Front cover and Leaflet on Pages with replacement set to Front cover.](../images/10-leaflet.png)](../images/10-leaflet.png)

The test MP3 shows a front cover and a leaflet in one tag. Two pictures do not necessarily mean two stores. **Tag destination** controls where changes go. · [Open full-size screenshot](../images/10-leaflet.png)

## 3. Check before writing

In **Review changes** compare the listed destinations against what the player can read.

Close if another store appears or a format is protected. Try a copy in the intended player before doing a batch.

> If artwork returns after removal, check the other tags, nearby files and the player’s cache.

## Links

- [Wikipedia · ID3](https://en.wikipedia.org/wiki/ID3)

## Related guides

- [Why do I see three covers?](stores.md)
- [Replace a tiny front cover and keep the booklet](booklet.md)
- [Undo the wrong cover](undo.md)

---

← [Previous · Why do I see three covers?](stores.md)

[Next · I clicked Open folder and nothing happened](picker.md) →
