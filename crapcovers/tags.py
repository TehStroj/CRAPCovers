"""Artwork stores, byte-preserving tag edits, and container invariants.

Outer ID3 and APE tags are parsed independently: opening an MP3 through a
single tagging-library class would hide a second tag family.
"""
import base64
import hashlib
import io
import struct
import warnings
import zlib
from dataclasses import dataclass, field
from pathlib import Path

import mutagen
from mutagen.flac import Picture
from mutagen.id3 import ID3
from mutagen.mp4 import MP4, MP4Cover
from mutagen.oggvorbis import OggVorbis
from mutagen.oggopus import OggOpus
from PIL import Image, ImageOps, UnidentifiedImageError

EXTENSIONS = {'.mp3', '.ogg', '.oga', '.opus', '.m4a', '.flac', '.mpc'}
PICTURE_TYPES = {0: 'Other', 1: 'Icon', 2: 'Other icon', 3: 'Front cover', 4: 'Back cover', 5: 'Leaflet', 6: 'Media', 7: 'Lead artist', 8: 'Artist', 9: 'Conductor', 10: 'Band', 11: 'Composer', 12: 'Lyricist', 13: 'Recording location', 14: 'During recording', 15: 'During performance', 16: 'Video capture', 17: 'Fish', 18: 'Illustration', 19: 'Band logo', 20: 'Publisher logo'}
MAX_IMAGE = 20 * 1024 * 1024
MAX_FILE = 1024 * 1024 * 1024
Image.MAX_IMAGE_PIXELS = 40000000


class UnsafeFile(ValueError):
    pass


def digest(data):
    return hashlib.sha256(data).hexdigest()


def image_info(data):
    info = {'bytes': len(data), 'sha256': digest(data), 'format': 'Unknown', 'width': None, 'height': None, 'mode': None, 'mime': '', 'orientation': 1, 'display_width': None, 'display_height': None, 'progressive': False, 'compatibility_warning': '', 'error': None}
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(data)) as image:
                orientation = image.getexif().get(274, 1)
                orientation = orientation if orientation in range(1, 9) else 1
                progressive = bool(image.info.get('progressive') or image.info.get('progression'))
                info.update(format=image.format, width=image.width, height=image.height, mode=image.mode,
                            mime=Image.MIME.get(image.format, ''), orientation=orientation,
                            display_width=image.height if orientation in (5, 6, 7, 8) else image.width,
                            display_height=image.width if orientation in (5, 6, 7, 8) else image.height,
                            progressive=progressive)
                issues = []
                if image.format == 'JPEG' and (progressive or image.mode not in ('RGB', 'L')):
                    issues.append('Some older players cannot decode %s JPEG; choose JPEG encoding for baseline RGB output.' % ('progressive' if progressive else image.mode))
                if orientation != 1:
                    issues.append('EXIF orientation changes the displayed rotation; uploads normalize it into the image pixels.')
                info['compatibility_warning'] = ' '.join(issues)
            # PNG getexif() can load pixels, after which verify() on that
            # instance is no longer valid. Check a fresh decoder instead.
            with Image.open(io.BytesIO(data)) as checked:
                checked.verify()
    except (Exception,) as exc:
        info['error'] = 'Image cannot be safely decoded: ' + str(exc)
    return info


def prepare_image(data, output='original', max_edge=0, quality=90, rotation=0):
    if not data or len(data) > MAX_IMAGE:
        raise UnsafeFile('Artwork must be between 1 byte and 20 MiB.')
    info = image_info(data)
    if info['error']:
        raise UnsafeFile(info['error'])
    if info['format'] not in ('JPEG', 'PNG'):
        raise UnsafeFile('New artwork must be JPEG or PNG for player compatibility.')
    try:
        max_edge, quality, rotation = int(max_edge), int(quality), int(rotation)
    except (TypeError, ValueError, OverflowError):
        raise UnsafeFile('Invalid resize, JPEG quality or rotation setting.')
    if not 0 <= max_edge <= 8192 or not 1 <= quality <= 100 or rotation not in (0, 90, 180, 270):
        raise UnsafeFile('Invalid resize or JPEG quality setting.')
    if output not in ('original', 'jpeg', 'png'):
        raise UnsafeFile('Unknown image encoding.')
    # A browser may honor EXIF orientation while a player ignores it. Normalize
    # orientation before resizing/rotating so the preview and written pixels
    # agree, including when the source encoding is otherwise retained.
    reencode = output != 'original' or max_edge or rotation or info['orientation'] != 1
    try:
        with Image.open(io.BytesIO(data)) as source:
            source.load()  # verify() alone does not decode a truncated JPEG.
            image = ImageOps.exif_transpose(source)
            if rotation:
                image = image.transpose({90: Image.Transpose.ROTATE_270, 180: Image.Transpose.ROTATE_180, 270: Image.Transpose.ROTATE_90}[rotation])
            if max_edge:
                image.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)
            if reencode:
                target = output.upper() if output != 'original' else info['format']
                if target == 'JPEG':
                    rgba = image.convert('RGBA')
                    image = Image.new('RGB', image.size, 'white')
                    image.paste(rgba, mask=rgba.getchannel('A'))
                elif image.mode not in ('RGB', 'RGBA', 'L', 'LA', 'P'):
                    image = image.convert('RGBA')
                result = io.BytesIO()
                # RGB, baseline SOF0, standard JFIF and no EXIF/ICC metadata
                # avoid progressive/CMYK/profile issues in older decoders.
                options = {'quality': quality, 'progressive': False, 'optimize': False, 'subsampling': 2} if target == 'JPEG' else {}
                image.save(result, format=target, **options)
                data = result.getvalue()
    except (OSError, ValueError) as exc:
        raise UnsafeFile('Image cannot be safely decoded: ' + str(exc))
    info = image_info(data)
    if len(data) > MAX_IMAGE or max(info['width'], info['height']) > 8192:
        raise UnsafeFile('New artwork is limited to 20 MiB and 8192 pixels per side; resize it first.')
    return data, info


@dataclass
class Art:
    data: bytes
    kind: int = 3
    description: str = ''
    mime: str = ''
    locator: int = 0

    def public(self, key):
        info = image_info(self.data)
        actual = info['mime']
        declared = self.mime.lower().strip()
        # ID3v2.2 PIC stores a three-letter format code instead of a MIME.
        declared = {'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'png': 'image/png'}.get(declared, declared)
        mismatch = bool(actual and declared and declared != actual and not (actual == 'image/jpeg' and declared == 'image/jpg'))
        warning = 'Tag declares %s but the image header is %s.' % (self.mime, actual) if mismatch else ''
        return dict(info, key=key, type=self.kind, type_name=PICTURE_TYPES.get(self.kind, 'Unknown'), description=self.description, mime=self.mime or actual, detected_mime=actual, mime_mismatch=mismatch, mime_warning=warning)


@dataclass
class Store:
    key: str
    family: str
    label: str
    raw: bytes = b''
    arts: list = field(default_factory=list)
    writable: bool = True
    reason: str = ''
    parts: list = field(default_factory=list)
    attrs: dict = field(default_factory=dict)

    def public(self):
        return {'key': self.key, 'family': self.family, 'label': self.label, 'writable': self.writable, 'reason': self.reason, 'artwork_capable': self.attrs.get('artwork_capable', True), 'linked_artwork': self.attrs.get('linked_artwork', []), 'artwork': [a.public(self.key + ':' + str(i)) for i, a in enumerate(self.arts)]}


def synchsafe(value):
    if len(value) != 4 or any(b & 128 for b in value):
        raise UnsafeFile('Invalid ID3 synchsafe size.')
    return sum(b << (7 * (3-i)) for i, b in enumerate(value))


def syncbytes(value):
    if not 0 <= value < 1 << 28:
        raise UnsafeFile('ID3 tag is too large.')
    return bytes((value >> shift) & 127 for shift in (21, 14, 7, 0))


def parse_id3(raw, key):
    version = raw[3]
    store = Store(key, 'id3', 'ID3v2.%d' % version, raw, attrs={'version': version})
    try:
        decoded = ID3(io.BytesIO(raw), translate=False)
        for frame in decoded.getall('APIC'):
            store.arts.append(Art(frame.data, int(frame.type), frame.desc, frame.mime))
        if decoded.getall('ASPI') or decoded.getall('SEEK') or decoded.getall('RBUF') or any(c.start_offset != 0xffffffff or c.end_offset != 0xffffffff for c in decoded.getall('CHAP')):
            raise UnsafeFile('Tag contains file-offset references; inspection only to preserve their destinations.')
        # Mutagen translates PIC to APIC even with translate=False.
        if version not in (2, 3, 4) or raw[5] != 0:
            raise UnsafeFile('Unsynchronisation, extended headers, compression or footer flags: inspection only.')
        offset, header = 10, 6 if version == 2 else 10
        while offset < len(raw):
            if raw[offset:] == b'\0' * (len(raw)-offset):
                store.attrs['padding'] = len(raw)-offset
                break
            if offset + header > len(raw):
                raise UnsafeFile('Truncated ID3 frame.')
            fid = raw[offset:offset+(3 if version == 2 else 4)]
            if not all(c in b'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789' for c in fid):
                raise UnsafeFile('Unrecognised ID3 frame layout.')
            if version == 2:
                size = int.from_bytes(raw[offset+3:offset+6], 'big')
            else:
                size_data = raw[offset+4:offset+8]
                size = synchsafe(size_data) if version == 4 else int.from_bytes(size_data, 'big')
            end = offset + header + size
            if not size or end > len(raw):
                raise UnsafeFile('Invalid ID3 frame length.')
            art = fid in (b'APIC', b'PIC')
            if art and version != 2 and raw[offset+8:offset+10] != b'\0\0':
                raise UnsafeFile('Flagged picture frames cannot be safely rewritten.')
            store.parts.append((art, raw[offset:end]))
            offset = end
        # Decode pictures in physical order, including duplicate descriptions.
        # Each locator belongs to its original raw frame, so untouched pictures
        # retain their exact framing/encoding rather than being regenerated.
        pictures = []
        for is_art, frame in store.parts:
            if is_art:
                tag = b'ID3' + bytes([version, 0, 0]) + syncbytes(len(frame)) + frame
                decoded_pictures = ID3(io.BytesIO(tag), translate=False).getall('APIC')
                if len(decoded_pictures) != 1:
                    raise UnsafeFile('Some picture frames could not be decoded.')
                pic = decoded_pictures[0]
                pictures.append(Art(pic.data, int(pic.type), pic.desc, pic.mime, len(pictures)))
        store.arts = pictures
    except Exception as exc:
        store.writable, store.reason = False, str(exc)
    return store


def id3_art_frame(art, version):
    if '\0' in art.description:
        raise UnsafeFile('Picture descriptions cannot contain a NUL character.')
    info = image_info(art.data)
    mime = b'image/png' if info['format'] == 'PNG' else b'image/jpeg'
    # Latin-1 descriptions with a single NUL terminator have the broadest
    # compatibility with old APIC readers. Use Unicode only when
    # needed; existing frames are still retained byte-for-byte.
    try:
        desc, encoding = art.description.encode('latin-1'), 0
    except UnicodeEncodeError:
        encoding = 3 if version == 4 else 1
        desc = art.description.encode('utf-8' if encoding == 3 else 'utf-16')
    terminator = b'\0\0' if encoding == 1 else b'\0'
    body = bytes([encoding]) + (b'PNG' if info['format'] == 'PNG' else b'JPG') + bytes([art.kind]) + desc + terminator + art.data if version == 2 else bytes([encoding]) + mime + b'\0' + bytes([art.kind]) + desc + terminator + art.data
    if version == 2:
        if len(body) >= 1 << 24:
            raise UnsafeFile('ID3v2.2 pictures must fit a 24-bit frame size.')
        return b'PIC' + len(body).to_bytes(3, 'big') + body
    return b'APIC' + (syncbytes(len(body)) if version == 4 else struct.pack('>I', len(body))) + b'\0\0' + body


def render_id3(store, arts, reclaim=False):
    frames = b''.join(raw for art, raw in store.parts if not art)
    # Keep every untouched picture frame byte-for-byte, including descriptions.
    originals = [raw for art, raw in store.parts if art]
    for art in arts:
        if art.locator >= 0 and art.locator < len(originals) and art is store.arts[art.locator]:
            frames += originals[art.locator]
        else:
            frames += id3_art_frame(art, store.attrs['version'])
    original_size = max(0, len(store.raw) - 10)
    padding = 0 if reclaim else max(0, original_size - len(frames))
    payload = frames + b'\0' * padding
    return b'ID3' + bytes([store.attrs['version'], 0, 0]) + syncbytes(len(payload)) + payload


def id3_picture_description(kind, requested, arts):
    """Give each new frame an unambiguous descriptor without changing old ones."""
    base = requested if requested.strip() else PICTURE_TYPES.get(kind, 'Artwork')
    used = {art.description.strip().casefold() for art in arts}
    description, number = base, 2
    while description.strip().casefold() in used:
        suffix = ' (%d)' % number
        description = base[:500-len(suffix)] + suffix
        number += 1
    return description


def parse_ape(raw, key):
    version, size, count, flags = struct.unpack('<4I', raw[-24:-8])
    store = Store(key, 'ape', 'APEv%d' % (version // 1000), raw, attrs={'header': raw.startswith(b'APETAGEX') and len(raw) > size, 'flags': flags})
    try:
        if version != 2000:
            raise UnsafeFile('Only APEv2 is writable.')
        if count > 100000 or size < 32:
            raise UnsafeFile('Invalid APE tag size or item count.')
        offset = 32 if store.attrs['header'] else 0
        for _ in range(count):
            start = offset
            length, item_flags = struct.unpack('<II', raw[offset:offset+8])
            offset += 8
            endkey = raw.index(b'\0', offset)
            name = raw[offset:endkey].decode('ascii')
            offset = endkey + 1
            value = raw[offset:offset+length]
            offset += length
            if offset > len(raw)-32:
                raise UnsafeFile('Truncated APE item.')
            is_art = name.lower().startswith('cover art (')
            store.parts.append((is_art, raw[start:offset]))
            if is_art:
                if item_flags & 1:
                    store.writable, store.reason = False, 'Read-only APE artwork item.'
                if (item_flags >> 1) & 3 != 1 or b'\0' not in value:
                    raise UnsafeFile('Non-binary or malformed APE cover item.')
                filename, data = value.split(b'\0', 1)
                kind = 3 if name.lower() == 'cover art (front)' else 4 if name.lower() == 'cover art (back)' else 0
                store.arts.append(Art(data, kind, filename.decode('utf-8', 'replace'), locator=len(store.arts)))
        if offset != len(raw)-32:
            raise UnsafeFile('Unparsed APE bytes; inspection only.')
        if flags & 1 or flags & (1 << 29):
            raise UnsafeFile('Read-only or header-only APE tag.')
    except Exception as exc:
        store.writable, store.reason = False, str(exc)
    return store


def render_ape(store, arts):
    parts = [raw for art, raw in store.parts if not art]
    originals = [raw for art, raw in store.parts if art]
    seen = set()
    for art in arts:
        if art.kind not in (0, 3, 4) and art not in store.arts:
            raise UnsafeFile('APEv2 supports front, back and other cover roles here.')
        key = {3: 'Cover Art (Front)', 4: 'Cover Art (Back)'}.get(art.kind, 'Cover Art (Other)')
        if art.locator >= 0 and art.locator < len(originals) and art is store.arts[art.locator]:
            item = originals[art.locator]
            key = item[8:item.index(b'\0', 8)].decode('ascii')
        else:
            suffix = '.png' if image_info(art.data)['format'] == 'PNG' else '.jpg'
            value = ('cover' + suffix).encode() + b'\0' + art.data
            item = struct.pack('<II', len(value), 2) + key.encode('ascii') + b'\0' + value
        if key.lower() in seen:
            raise UnsafeFile('APEv2 has one item per role. Use replace instead of add for this role.')
        seen.add(key.lower())
        parts.append(item)
    body = b''.join(parts)
    flags = store.attrs.get('flags', 0) & (1 << 31)
    header = store.attrs.get('header', True)
    if header:
        flags |= 1 << 31
    def descriptor(f):
        return b'APETAGEX' + struct.pack('<4I', 2000, len(body)+32, len(parts), f) + b'\0'*8
    return (descriptor(flags | (1 << 29)) if header else b'') + body + descriptor(flags)


def parse_lyrics(raw, key, version):
    store = Store(key, 'lyrics3', 'Lyrics3v%d' % version, raw, writable=False,
                  reason='Lyrics3 trailer is preserved byte-for-byte; image references are external filenames, not embedded pictures.',
                  attrs={'artwork_capable': False, 'linked_artwork': []})
    if version == 2:
        # Lyrics3v2 fields have a three-byte identifier and five decimal
        # length bytes. IMG lines are filename||description||timestamp.
        # Never follow these paths: they may be absolute, remote or stale.
        offset, end = 11, len(raw) - 15
        try:
            while offset < end:
                header = raw[offset:offset+8]
                if len(header) != 8 or not header[3:].isdigit():
                    raise ValueError('Malformed Lyrics3 field header.')
                size = int(header[3:])
                offset += 8
                if offset+size > end:
                    raise ValueError('Truncated Lyrics3 field.')
                value = raw[offset:offset+size]
                offset += size
                if header[:3] == b'IMG':
                    for line in value.decode('latin-1').splitlines():
                        pieces = line.split('||', 2)
                        if len(pieces) > 1 and pieces[0]:
                            store.attrs['linked_artwork'].append({'filename': pieces[0], 'description': pieces[1], 'timestamp': pieces[2] if len(pieces) > 2 else ''})
        except ValueError as exc:
            store.reason += ' ' + str(exc)
    return store


def unpack_comments(raw, framing=False):
    offset = 0
    def value():
        nonlocal offset
        if offset+4 > len(raw):
            raise UnsafeFile('Truncated Vorbis comment.')
        size = struct.unpack_from('<I', raw, offset)[0]
        offset += 4
        data = raw[offset:offset+size]
        if len(data) != size:
            raise UnsafeFile('Truncated Vorbis comment value.')
        offset += size
        return data
    vendor = value()
    if offset+4 > len(raw):
        raise UnsafeFile('Missing Vorbis comment count.')
    count = struct.unpack_from('<I', raw, offset)[0]
    offset += 4
    if count > 1000000:
        raise UnsafeFile('Excessive Vorbis comment count.')
    entries = [value() for _ in range(count)]
    return vendor, entries, raw[offset:]


def comment_art(entry):
    key, sep, val = entry.partition(b'=')
    return key.upper() in (b'METADATA_BLOCK_PICTURE', b'COVERART', b'COVERARTMIME')


def parse_comment_arts(entries):
    result = []
    for i, entry in enumerate(entries):
        key, _, value = entry.partition(b'=')
        if key.upper() == b'METADATA_BLOCK_PICTURE':
            pic = Picture(base64.b64decode(value, validate=True))
            result.append(Art(pic.data, pic.type, pic.desc, pic.mime, i))
        elif key.upper() == b'COVERART':
            result.append(Art(base64.b64decode(value, validate=True), 3, 'Legacy COVERART', '', i))
    return result


def picture_bytes(art):
    pic = Picture()
    pic.data, pic.type, pic.desc = art.data, art.kind, art.description
    info = image_info(art.data)
    pic.mime = 'image/png' if info['format'] == 'PNG' else 'image/jpeg'
    pic.width, pic.height = info['width'] or 0, info['height'] or 0
    pic.depth = 32 if info['mode'] == 'RGBA' else 24
    return pic.write()


def render_comments(store, arts):
    vendor, entries, tail = store.attrs['comments']
    keep = [e for e in entries if not comment_art(e)]
    for art in arts:
        if art in store.arts:
            keep.append(entries[art.locator])
        else:
            keep.append(b'METADATA_BLOCK_PICTURE=' + base64.b64encode(picture_bytes(art)))
    if any(e.partition(b'=')[0].upper() == b'COVERART' for e in keep):
        keep.extend(e for e in entries if e.partition(b'=')[0].upper() == b'COVERARTMIME')
    def packed(v):
        return struct.pack('<I', len(v)) + v
    return packed(vendor) + struct.pack('<I', len(keep)) + b''.join(packed(e) for e in keep) + tail


class Document:
    def __init__(self, path):
        self.path = Path(path)
        if self.path.stat().st_size > MAX_FILE:
            raise UnsafeFile('Files above 1 GiB are inspection/write protected in this version.')
        self.data = self.path.read_bytes()
        self.head, self.tail, self.stores, self.notes = [], [], [], []
        self.start, self.end = 0, len(self.data)
        self.native = None
        self._outer()
        suffix = self.path.suffix.lower()
        core = self.data[self.start:self.end]
        if suffix in ('.mp3', '.mpc'):
            if suffix == '.mpc' and not core.startswith((b'MP+', b'MPCK')):
                raise UnsafeFile('Only Musepack SV7/SV8 streams are supported.')
            try:
                # Parse the unwrapped stream, so stacked leading ID3 tags do
                # not hide the audio header from Mutagen.
                from mutagen.mp3 import MP3
                from mutagen.musepack import Musepack
                audio = (MP3 if suffix == '.mp3' else Musepack)(io.BytesIO(core))
                self.duration = audio.info.length
            except Exception as exc:
                raise UnsafeFile('Invalid audio stream: ' + str(exc))
            self.native = 'raw'
        elif suffix == '.flac':
            self._flac(core)
        elif suffix in ('.m4a',):
            if self.start or self.end != len(self.data):
                raise UnsafeFile('MP4 with outer tags is not supported for safe editing.')
            self.native = 'mp4'
            audio = MP4(self.path)
            self.duration = audio.info.length
            store = Store('mp4', 'native', 'MP4 covr')
            store.arts = [Art(bytes(c), 3 if i == 0 else 0, 'Cover %d' % (i+1)) for i, c in enumerate((audio.tags or {}).get('covr', []))]
            self.stores.append(store)
        elif suffix in ('.ogg', '.oga', '.opus'):
            if self.start or self.end != len(self.data):
                raise UnsafeFile('Ogg with outer tags is not supported for safe editing.')
            self._ogg()
        else:
            raise UnsafeFile('Unsupported audio extension.')
        for store in self.stores:
            if store.family not in ('comments',):
                for i, art in enumerate(store.arts):
                    art.locator = i
        self.duration = getattr(self, 'duration', None)

    def _outer(self):
        # Repeated leading ID3 blocks and stacked trailers are kept separate.
        while self.data[self.start:self.start+3] == b'ID3' or self.data[self.start:self.start+8] == b'APETAGEX':
            if self.data[self.start:self.start+8] == b'APETAGEX':
                header = self.data[self.start:self.start+32]
                if len(header) != 32:
                    raise UnsafeFile('Truncated leading APE header.')
                size = struct.unpack_from('<I', header, 12)[0] + 32
                flags = struct.unpack_from('<I', header, 20)[0]
                if not flags & (1 << 29) or size < 64 or self.start+size > self.end:
                    raise UnsafeFile('Invalid leading APE tag boundary.')
                raw = self.data[self.start:self.start+size]
                if raw[-32:-24] != b'APETAGEX':
                    raise UnsafeFile('Missing leading APE footer.')
                store = parse_ape(raw, 'ape-head-%d' % len(self.head))
                self.head.append(store)
                self.stores.append(store)
                self.start += size
                continue
            header = self.data[self.start:self.start+10]
            if len(header) != 10:
                raise UnsafeFile('Truncated ID3 header.')
            size = 10 + synchsafe(header[6:10]) + (10 if header[3] == 4 and header[5] & 16 else 0)
            if self.start + size > self.end:
                raise UnsafeFile('ID3 tag extends beyond file.')
            raw = self.data[self.start:self.start+size]
            store = parse_id3(raw, 'id3-%d' % len(self.head))
            self.head.append(store)
            self.stores.append(store)
            self.start += size
        while True:
            if self.end - self.start >= 128 and self.data[self.end-128:self.end-125] == b'TAG':
                raw = self.data[self.end-128:self.end]
                version = '1.1' if raw[125] == 0 and raw[126] != 0 else '1.0'
                store = Store('id3v1-%d' % len(self.tail), 'id3v1', 'ID3v' + version, raw,
                              writable=False, reason='ID3v1 has no embedded artwork field; this text trailer is preserved byte-for-byte.',
                              attrs={'artwork_capable': False})
                stores, size = [store], 128
                if self.end-self.start >= 355 and self.data[self.end-355:self.end-351] == b'TAG+':
                    extra = Store('tagplus-%d' % len(self.tail), 'id3v1', 'ID3v1 enhanced TAG+', self.data[self.end-355:self.end-128],
                                  writable=False, reason='TAG+ extends text fields, with no embedded artwork field; preserved byte-for-byte.',
                                  attrs={'artwork_capable': False})
                    stores.insert(0, extra)
                    size += 227
                self.tail[0:0] = stores
                self.stores.extend(stores)
                self.end -= size
                self.notes.append('ID3v1 / TAG+ trailer preserved (no embedded artwork support).')
            elif self.end - self.start >= 32 and self.data[self.end-32:self.end-24] == b'APETAGEX':
                footer = self.data[self.end-32:self.end]
                size = struct.unpack_from('<I', footer, 12)[0]
                flags = struct.unpack_from('<I', footer, 20)[0]
                total = size + (32 if flags & (1 << 31) else 0)
                if size < 32 or total > self.end-self.start:
                    raise UnsafeFile('Invalid APE tag boundary.')
                raw = self.data[self.end-total:self.end]
                if flags & (1 << 31) and raw[:8] != b'APETAGEX':
                    raise UnsafeFile('Missing declared APE header.')
                store = parse_ape(raw, 'ape-%d' % len(self.tail))
                self.tail.insert(0, store)
                self.stores.append(store)
                self.end -= total
            elif self.data[self.end-10:self.end-7] == b'3DI':
                header = self.data[self.end-10:self.end]
                size = 20 + synchsafe(header[6:10])
                raw = self.data[self.end-size:self.end]
                if size > self.end-self.start or raw[:3] != b'ID3':
                    raise UnsafeFile('Malformed appended ID3v2.4 tag.')
                store = parse_id3(raw, 'id3-tail-%d' % len(self.tail))
                store.writable, store.reason = False, 'Appended ID3v2.4 footer tag: inspection only.'
                self.tail.insert(0, store)
                self.stores.append(store)
                self.end -= size
            elif self.data[self.end-9:self.end] == b'LYRICS200':
                try:
                    size = int(self.data[self.end-15:self.end-9]) + 15
                except ValueError:
                    raise UnsafeFile('Invalid Lyrics3v2 size.')
                if size > self.end-self.start or self.data[self.end-size:self.end-size+11] != b'LYRICSBEGIN':
                    raise UnsafeFile('Invalid Lyrics3 boundary.')
                store = parse_lyrics(self.data[self.end-size:self.end], 'lyrics3-%d' % len(self.tail), 2)
                self.tail.insert(0, store)
                self.stores.append(store)
                self.end -= size
                self.notes.append('Lyrics3v2 trailer preserved.')
            elif self.data[self.end-9:self.end] == b'LYRICSEND':
                pos = self.data.rfind(b'LYRICSBEGIN', max(self.start, self.end-5120), self.end)
                if pos < 0:
                    raise UnsafeFile('Invalid Lyrics3v1 boundary.')
                store = parse_lyrics(self.data[pos:self.end], 'lyrics3-%d' % len(self.tail), 1)
                self.tail.insert(0, store)
                self.stores.append(store)
                self.end = pos
                self.notes.append('Lyrics3v1 trailer preserved.')
            else:
                break

    def _flac(self, core):
        if core[:4] != b'fLaC':
            raise UnsafeFile('Missing native FLAC signature.')
        self.native, self.blocks = 'flac', []
        pictures = Store('flac-pictures', 'native', 'FLAC PICTURE')
        offset = 4
        while True:
            if offset+4 > len(core):
                raise UnsafeFile('Truncated FLAC metadata block.')
            flags = core[offset]
            size = int.from_bytes(core[offset+1:offset+4], 'big')
            body = core[offset+4:offset+4+size]
            if len(body) != size:
                raise UnsafeFile('Truncated FLAC metadata payload.')
            kind = flags & 127
            index = len(self.blocks)
            self.blocks.append((kind, body))
            if kind == 6:
                pic = Picture(body)
                pictures.arts.append(Art(pic.data, pic.type, pic.desc, pic.mime))
                pictures.parts.append((True, body))
            elif kind == 4:
                comments = unpack_comments(body)
                store = Store('flac-comments-%d' % index, 'comments', 'FLAC Vorbis comments', body, attrs={'block': index, 'comments': comments})
                try:
                    store.arts = parse_comment_arts(comments[1])
                except Exception as exc:
                    store.writable, store.reason = False, 'Malformed legacy picture comment: ' + str(exc)
                self.stores.append(store)
            offset += size + 4
            if flags & 128:
                break
        if not self.blocks or self.blocks[0][0] != 0 or len(self.blocks[0][1]) != 34:
            raise UnsafeFile('Invalid FLAC STREAMINFO block.')
        self.flac_audio = core[offset:]
        stream = self.blocks[0][1]
        packed = int.from_bytes(stream[10:18], 'big')
        rate = packed >> 44
        self.duration = (packed & ((1 << 36)-1)) / rate if rate else None
        self.stores.append(pictures)

    def _ogg(self):
        self.native = 'ogg'
        packets = ogg_packets(self.data)
        if packets[0].startswith(b'\x01vorbis'):
            self.ogg_class, self.comment_prefix = OggVorbis, b'\x03vorbis'
        elif packets[0].startswith(b'OpusHead'):
            self.ogg_class, self.comment_prefix = OggOpus, b'OpusTags'
        else:
            raise UnsafeFile('Only single-stream Ogg Vorbis and Opus are supported. Ogg FLAC/Speex are inspection protected.')
        if len(packets) < 2 or not packets[1].startswith(self.comment_prefix):
            raise UnsafeFile('Missing Ogg comment packet.')
        comments = unpack_comments(packets[1][len(self.comment_prefix):])
        store = Store('ogg-comments', 'comments', 'Ogg Vorbis comments', attrs={'comments': comments})
        try:
            store.arts = parse_comment_arts(comments[1])
            # Library round-trips valid UTF-8 only. Refuse invalid comments.
            for entry in comments[1]:
                entry.decode('utf-8')
                if b'=' not in entry:
                    raise UnsafeFile('A comment has no field separator.')
        except Exception as exc:
            store.writable, store.reason = False, str(exc)
        self.stores.append(store)
        self.duration = self.ogg_class(self.path).info.length

    def public(self):
        return {'path': str(self.path), 'name': self.path.name, 'format': self.path.suffix[1:].upper(), 'bytes': len(self.data), 'duration': self.duration, 'sha256': digest(self.data), 'stores': [s.public() for s in self.stores], 'notes': self.notes, 'art_count': sum(len(s.arts) for s in self.stores), 'reclaimable_bytes': self.reclaimable_bytes()}

    def reclaimable_bytes(self):
        total = sum(s.attrs.get('padding', 0) for s in self.stores if s.family == 'id3' and s.writable)
        if self.native == 'flac':
            total += sum(len(raw)+4 for kind, raw in self.blocks if kind == 1 and not raw.strip(b'\0'))
        elif self.native == 'mp4':
            total += sum(end-start for start, end in mp4_padding(self.data))
        elif self.native == 'ogg':
            tail = self.stores[0].attrs['comments'][2]
            if self.comment_prefix == b'\x03vorbis':
                tail = tail[1:]  # The framing byte is required, not padding.
            if not tail.strip(b'\0'):
                total += len(tail)
        return total

    def targets(self, policy, action):
        # Text-only legacy stores are visible for inspection but can never
        # receive artwork or prevent creation of a real ID3v2/APE art store.
        editable = [s for s in self.stores if s.attrs.get('artwork_capable', True)]
        if action == 'compact':
            return [s for s in editable if s.writable]
        if self.native == 'flac':
            editable = [s for s in editable if s.family != 'comments' or s.arts]
        if policy == 'existing':
            with_art = [s for s in editable if s.arts]
            chosen = with_art or editable
        elif policy == 'all':
            chosen = editable
        elif policy in ('id3', 'ape', 'native'):
            chosen = [s for s in editable if s.family == policy or (policy == 'native' and self.native == 'ogg' and s.family == 'comments')]
        else:
            raise UnsafeFile('Unknown tag destination policy.')
        if action.startswith('remove'):
            chosen = [s for s in chosen if s.arts]
            for store in chosen:
                if not store.writable:
                    raise UnsafeFile(store.label + ': ' + store.reason)
            return chosen
        if self.native == 'raw':
            families = {s.family for s in chosen}
            required = ['id3', 'ape'] if policy == 'all' else [policy] if policy in ('id3', 'ape') else []
            if not chosen and not required and policy == 'existing':
                required = ['ape' if self.path.suffix.lower() == '.mpc' else 'id3']
            for family in required:
                if family not in families:
                    chosen.append(Store('new-'+family, family, 'ID3v2.3 (new)' if family == 'id3' else 'APEv2 (new)', attrs={'version': 3} if family == 'id3' else {'header': True}))
        if not chosen:
            raise UnsafeFile('This tag family is not supported by this container.')
        for store in chosen:
            if not store.writable:
                raise UnsafeFile(store.label + ': ' + store.reason)
        return chosen

    def invariant(self, reclaim=False):
        # Exact non-art bytes for hand-written containers; structural invariants
        # for formats whose offsets / checksums must change after tag growth.
        outer = []
        for s in self.head + self.tail:
            if isinstance(s, bytes):
                outer.append(('trailer', digest(s)))
            elif s.family == 'id3':
                if not s.writable:
                    outer.append(('id3-protected', digest(s.raw)))
                else:
                    outer.extend(('id3-frame', digest(raw)) for art, raw in s.parts if not art)
            elif s.family == 'ape':
                outer.extend(('ape-item', digest(raw)) for art, raw in s.parts if not art)
                if not s.writable:
                    outer.append(('ape-protected', digest(s.raw)))
            else:
                outer.append(('trailer', digest(s.raw)))
        if self.native == 'raw':
            payload = digest(self.data[self.start:self.end])
        elif self.native == 'flac':
            payload = [digest(self.flac_audio)]
            for kind, raw in self.blocks:
                if kind == 6:
                    continue
                if reclaim and kind == 1 and not raw.strip(b'\0'):
                    continue
                if kind == 4:
                    vendor, entries, tail = unpack_comments(raw)
                    payload.append((4, vendor, sorted(e for e in entries if not comment_art(e)), tail))
                else:
                    payload.append((kind, digest(raw)))
        elif self.native == 'ogg':
            packets = ogg_packets(self.data)
            vendor, entries, tail = unpack_comments(packets[1][len(self.comment_prefix):])
            trailing = tail[1:] if self.comment_prefix == b'\x03vorbis' else tail
            protected_tail = tail if trailing.strip(b'\0') else b''
            payload = ([digest(p) for i, p in enumerate(packets) if i != 1], vendor, sorted(e for e in entries if not comment_art(e)), protected_tail, ogg_timing(self.data))
        else:
            payload = mp4_invariant(self.data)
        return outer, payload

    def write(self, destination, action, policy, image=None, kind=3, description='', reclaim=False):
        if action not in ('replace', 'add', 'remove_type', 'remove_all', 'compact'):
            raise UnsafeFile('Unknown artwork action.')
        if not isinstance(reclaim, bool):
            raise UnsafeFile('Invalid reclaim setting.')
        reclaim = reclaim or action == 'compact'
        if not 0 <= kind <= 20 or len(description) > 500 or '\0' in description:
            raise UnsafeFile('Invalid artwork type or description.')
        if any('file-offset references' in s.reason for s in self.stores):
            raise UnsafeFile('File contains metadata with file-offset references; edits are disabled to preserve their destinations.')
        targets = self.targets(policy, action)
        replacements = {}
        for store in targets:
            if action == 'compact':
                continue
            arts = list(store.arts)
            if action in ('replace', 'remove_type'):
                arts = [a for a in arts if a.kind != kind]
            elif action == 'remove_all':
                arts = []
            if action in ('replace', 'add'):
                if image is None:
                    raise UnsafeFile('Choose a JPEG or PNG image first.')
                if store.key == 'mp4' and kind != 3:
                    raise UnsafeFile('MP4 covr does not store picture roles. Choose front cover.')
                new_description = description
                if store.family == 'id3':
                    new_description = id3_picture_description(kind, description, arts)
                new_art = Art(image, kind, new_description, locator=-1)
                if kind == 3:
                    arts.insert(0, new_art)
                else:
                    arts.append(new_art)
                # Many players/thumbnails only use the first stored image.
                # Prioritize front covers without relabelling any other role.
                arts.sort(key=lambda art: art.kind != 3)
            replacements[store.key] = arts
        if self.native in ('raw', 'flac'):
            def rendered(s):
                if isinstance(s, bytes):
                    return s
                if reclaim and s.family == 'id3' and s.writable:
                    return render_id3(s, replacements.get(s.key, s.arts), reclaim=True)
                if s.key not in replacements:
                    return s.raw
                return (render_id3 if s.family == 'id3' else render_ape)(s, replacements[s.key])
            head = b''.join(rendered(s) for s in self.head)
            tail = b''.join(rendered(s) for s in self.tail)
            for s in targets:
                if s.key.startswith('new-'):
                    if s.family == 'id3':
                        head += render_id3(s, replacements[s.key])
                    else:
                        tail = render_ape(s, replacements[s.key]) + tail
            core = self.data[self.start:self.end]
            if self.native == 'flac':
                blocks = []
                by_block = {s.attrs.get('block'): s for s in targets if s.family == 'comments' and s.key in replacements}
                pictures = next((s for s in targets if s.key == 'flac-pictures' and s.key in replacements), None)
                inserted = False
                for i, (block_kind, raw) in enumerate(self.blocks):
                    if reclaim and block_kind == 1 and not raw.strip(b'\0'):
                        continue
                    if block_kind == 6 and pictures is not None:
                        if not inserted:
                            blocks.extend((6, pictures.parts[a.locator][1] if a in pictures.arts else picture_bytes(a)) for a in replacements[pictures.key])
                            inserted = True
                        continue
                    store = by_block.get(i)
                    if store is None:
                        blocks.append((block_kind, raw))
                    elif store.family == 'comments':
                        blocks.append((4, render_comments(store, replacements[store.key])))
                    else:
                        for art in replacements[store.key]:
                            blocks.append((6, store.raw if art in store.arts else picture_bytes(art)))
                if pictures is not None and not inserted:
                    blocks.extend((6, picture_bytes(a)) for a in replacements[pictures.key])
                core = b'fLaC'
                for i, (block_kind, raw) in enumerate(blocks):
                    if len(raw) >= 1 << 24:
                        raise UnsafeFile('FLAC metadata blocks are limited to 16 MiB each.')
                    core += bytes([block_kind | (128 if i == len(blocks)-1 else 0)]) + len(raw).to_bytes(3, 'big') + raw
                core += self.flac_audio
            Path(destination).write_bytes(head + core + tail)
        elif self.native == 'mp4':
            Path(destination).write_bytes(self.data)
            audio = MP4(destination)
            if audio.tags is None:
                audio.add_tags()
            if 'mp4' in replacements:
                covers = [MP4Cover(a.data, imageformat=MP4Cover.FORMAT_PNG if image_info(a.data)['format'] == 'PNG' else MP4Cover.FORMAT_JPEG) for a in replacements['mp4']]
                if covers:
                    audio.tags['covr'] = covers
                else:
                    audio.tags.pop('covr', None)
                audio.save(padding=(lambda info: 0) if reclaim else None)
            if reclaim:
                Path(destination).write_bytes(compact_mp4(Path(destination).read_bytes()))
        elif self.native == 'ogg':
            Path(destination).write_bytes(self.data)
            if 'ogg-comments' in replacements or reclaim:
                store = self.stores[0]
                if not store.writable:
                    raise UnsafeFile(store.reason)
                comments = unpack_comments(render_comments(store, replacements.get(store.key, store.arts)))[1]
                audio = self.ogg_class(destination)
                # Retain order, spelling, duplicate values and vendor. Dict-style
                # assignment would normalise keys and collapse duplicate fields.
                audio.tags[:] = [tuple(e.decode('utf-8').split('=', 1)) for e in comments]
                audio.save(padding=(lambda info: 0) if reclaim else None)
        after = Document(destination)
        if self.invariant(reclaim) != after.invariant(reclaim):
            raise UnsafeFile('Verification failed: unrelated metadata, audio bytes or timing changed. Original was not touched.')
        # Verify the requested cover bytes actually survived serialization.
        expected = []
        for store in self.stores:
            arts = replacements.get(store.key, store.arts)
            expected.extend(digest(a.data) for a in arts)
        for store in targets:
            if store.key.startswith('new-'):
                expected.extend(digest(a.data) for a in replacements[store.key])
        actual = [digest(a.data) for s in after.stores for a in s.arts]
        if sorted(expected) != sorted(actual):
            raise UnsafeFile('Artwork verification failed; original was not touched.')
        expected_id3 = []
        for store in self.stores + [s for s in targets if s.key.startswith('new-')]:
            if store.family == 'id3':
                expected_id3.extend((digest(a.data), a.kind, a.description)
                                    for a in replacements.get(store.key, store.arts))
        actual_id3 = [(digest(a.data), a.kind, a.description)
                      for store in after.stores if store.family == 'id3' for a in store.arts]
        if sorted(expected_id3) != sorted(actual_id3):
            raise UnsafeFile('ID3 picture type/description verification failed; original was not touched.')
        return after


def ogg_pages(data):
    offset = 0
    while offset < len(data):
        if data[offset:offset+4] != b'OggS' or offset+27 > len(data):
            raise UnsafeFile('Invalid Ogg page boundary.')
        count = data[offset+26]
        lacing = data[offset+27:offset+27+count]
        end = offset+27+count+sum(lacing)
        if len(lacing) != count or end > len(data):
            raise UnsafeFile('Truncated Ogg page.')
        page = data[offset:end]
        swap = bytes(int('{:08b}'.format(i)[::-1], 2) for i in range(256))
        checked = page[:22] + b'\0'*4 + page[26:]
        crc = (~zlib.crc32(checked.translate(swap), -1)) & 0xffffffff
        if crc.to_bytes(4, 'big').translate(swap) != page[22:26]:
            raise UnsafeFile('Ogg page checksum is invalid; original was not touched.')
        yield page, lacing
        offset = end


def ogg_packets(data):
    packets, packet = [], b''
    serial, sequence, saw_eos = None, None, False
    for page, lacing in ogg_pages(data):
        current = struct.unpack_from('<I', page, 14)[0]
        number = struct.unpack_from('<I', page, 18)[0]
        if serial is not None and (current != serial or saw_eos or number != sequence+1):
            raise UnsafeFile('Chained, multiplexed or discontinuous Ogg streams are inspection protected.')
        if bool(page[5] & 1) != bool(packet):
            raise UnsafeFile('Ogg continuation flag mismatch.')
        serial, sequence, saw_eos = current, number, bool(page[5] & 4)
        offset = 27+len(lacing)
        for size in lacing:
            packet += page[offset:offset+size]
            offset += size
            if size < 255:
                packets.append(packet)
                packet = b''
    if packet or not packets or not saw_eos:
        raise UnsafeFile('Incomplete Ogg stream.')
    return packets


def ogg_timing(data):
    # Mutagen may repaginate comments, but the audio page timestamps must match.
    return [page[6:14] for page, _ in ogg_pages(data) if page[6:14] not in (b'\0'*8, b'\xff'*8)]


def mp4_atoms(data, start=0, end=None):
    end = len(data) if end is None else end
    offset = start
    while offset < end:
        if offset+8 > end:
            raise UnsafeFile('Truncated MP4 atom.')
        size, kind = struct.unpack('>I4s', data[offset:offset+8])
        header = 8
        if size == 1:
            if offset+16 > end:
                raise UnsafeFile('Truncated extended MP4 atom.')
            size = struct.unpack('>Q', data[offset+8:offset+16])[0]
            header = 16
        elif size == 0:
            size = end-offset
        if size < header or offset+size > end:
            raise UnsafeFile('Invalid MP4 atom length.')
        yield kind, offset, offset+header, offset+size
        offset += size


MP4_CONTAINERS = {b'moov', b'trak', b'mdia', b'minf', b'stbl', b'udta', b'meta'}


def mp4_padding(data):
    """Only explicit free boxes are disposable; never guess from zero bytes."""
    found = []
    def visit(start, end):
        for kind, offset, payload, stop in mp4_atoms(data, start, end):
            if kind == b'free':
                found.append((offset, stop))
            elif kind in MP4_CONTAINERS:
                visit(payload + (4 if kind == b'meta' else 0), stop)
    visit(0, len(data))
    return sorted(found)


def compact_mp4(data):
    # Validate supported offset layouts before moving any media bytes.
    mp4_invariant(data)
    removed = mp4_padding(data)
    if not removed:
        return data
    def moved(offset):
        return offset-sum(stop-start for start, stop in removed if stop <= offset)
    def render(start, end):
        pieces = []
        for kind, offset, payload, stop in mp4_atoms(data, start, end):
            if kind == b'free':
                continue
            body = data[payload:stop]
            if kind in MP4_CONTAINERS:
                prefix = 4 if kind == b'meta' else 0
                body = body[:prefix]+render(payload+prefix, stop)
            elif kind in (b'stco', b'co64'):
                width, fmt = (4, '>I') if kind == b'stco' else (8, '>Q')
                count = struct.unpack_from('>I', body, 4)[0]
                body = body[:8]+b''.join(struct.pack(fmt, moved(struct.unpack_from(fmt, body, 8+i*width)[0])) for i in range(count))
            original_size = struct.unpack_from('>I', data, offset)[0]
            if original_size == 1:
                header = struct.pack('>I4sQ', 1, kind, len(body)+16)
            else:
                header = struct.pack('>I4s', len(body)+8 if original_size else 0, kind)
            pieces.append(header+body)
        return b''.join(pieces)
    return render(0, len(data))


def mp4_invariant(data):
    atoms = list(mp4_atoms(data))
    mdats = [(payload, end) for kind, _, payload, end in atoms if kind == b'mdat']
    if not mdats:
        raise UnsafeFile('No MP4 media payload.')
    leaves = []
    containers = {b'moov', b'trak', b'mdia', b'minf', b'stbl', b'udta', b'meta', b'ilst'}
    def visit(start, end, path):
        for kind, _, payload, stop in mp4_atoms(data, start, end):
            current = path + (kind,)
            if kind in (b'moof', b'mvex', b'sidx', b'saio', b'iloc'):
                raise UnsafeFile('Fragmented MP4 or auxiliary offset tables are not supported for safe editing.')
            if kind == b'free':
                continue
            if kind == b'covr' and path and path[-1] == b'ilst':
                # Supplemental covr children (such as a name atom) are metadata,
                # not pictures. A library that drops them must fail verification.
                for child, _, child_payload, child_end in mp4_atoms(data, payload, stop):
                    if child != b'data':
                        leaves.append((current+(child,), digest(data[child_payload:child_end])))
                continue
            if kind in containers:
                if kind == b'meta':
                    leaves.append((current, digest(data[payload:payload+4])))
                    payload += 4
                visit(payload, stop, current)
            elif kind in (b'stco', b'co64'):
                raw = data[payload:stop]
                if len(raw) < 8:
                    raise UnsafeFile('Invalid MP4 chunk offset table.')
                count = struct.unpack_from('>I', raw, 4)[0]
                width, fmt = (4, '>I') if kind == b'stco' else (8, '>Q')
                if len(raw) != 8+count*width:
                    raise UnsafeFile('Invalid MP4 chunk offset count.')
                normalized = []
                for i in range(count):
                    offset = struct.unpack_from(fmt, raw, 8+i*width)[0]
                    match = [(j, offset-a) for j, (a, b) in enumerate(mdats) if a <= offset < b]
                    if len(match) != 1:
                        raise UnsafeFile('MP4 chunk offset points outside media payload.')
                    normalized.append(match[0])
                leaves.append((path+(b'chunk-offsets',), (raw[:4], tuple(normalized))))
            else:
                leaves.append((current, digest(data[payload:stop])))
    visit(0, len(data), ())
    return sorted(leaves, key=repr)
