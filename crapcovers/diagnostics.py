"""Read-only nearby artwork and content-free tag layout diagnostics.

Folder images are deliberately separate from embedded art.  A car or player
may show ``folder.jpg`` even when an MP3 contains only an ID3v1 text trailer.
Neither helper writes an audio file or an external image.
"""
import copy
import hashlib
import heapq
import os
import re
import stat
import threading
from collections import OrderedDict
from pathlib import Path

from .tags import Art, EXTENSIONS, MAX_IMAGE, UnsafeFile, image_info


_FOLDER_ART = re.compile(
    r'^\.?(?:folder|cover|front|album|albumart|albumartsmall|'
    r'albumart_\{[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\}_(?:large|small))'
    r'\.(?:jpe?g|png|gif|bmp|webp)$', re.IGNORECASE)


_IMAGE_FILE = re.compile(r'\.(?:jpe?g|png|gif|bmp|webp|tiff?|ico)$', re.IGNORECASE)


def _fingerprint(info):
    return (info.st_dev, info.st_ino, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns)


def _art_key(path):
    # Never turn a supplied key into a filesystem path.
    return 'nearby:' + hashlib.sha256(os.fsencode(os.path.normcase(str(path)))).hexdigest()


def _name_order(name):
    stem = Path(name).stem.lower().lstrip('.')
    # A folder.jpg should remain visible even when Windows Media Player left
    # hundreds of per-album GUID variants beside a mixed music collection.
    priority = {'folder': 0, 'cover': 1, 'front': 2, 'album': 3,
                'albumart': 4, 'albumartsmall': 5}.get(stem, 6)
    return priority, name.lower(), name


def _read_image(path):
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode) or not 0 < before.st_size <= MAX_IMAGE:
        raise UnsafeFile('Nearby artwork must be a regular, non-symlink file of at most 20 MiB.')
    flags = os.O_RDONLY | getattr(os, 'O_BINARY', 0) | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0)
    descriptor = os.open(str(path), flags)
    try:
        with os.fdopen(descriptor, 'rb') as stream:
            descriptor = None
            opened = os.fstat(stream.fileno())
            if not stat.S_ISREG(opened.st_mode) or _fingerprint(opened) != _fingerprint(before):
                raise UnsafeFile('Nearby artwork changed during inspection; inspect it again.')
            data = stream.read(MAX_IMAGE + 1)
            after = os.fstat(stream.fileno())
        if len(data) != before.st_size or len(data) > MAX_IMAGE or _fingerprint(after) != _fingerprint(before):
            raise UnsafeFile('Nearby artwork changed during inspection; inspect it again.')
        if _fingerprint(path.lstat()) != _fingerprint(before) or path.is_symlink():
            raise UnsafeFile('Nearby artwork changed during inspection; inspect it again.')
        return data, _fingerprint(before)
    finally:
        if descriptor is not None:
            os.close(descriptor)


class NearbyArtwork:
    """Bounded cache of image pages directly beside selected audio.

    Directory entries are cached by directory stat; image metadata is cached
    separately by file stat, so inspecting hundreds of songs in one album does
    not repeatedly decode the same cover.  Image bytes are never retained.
    """
    def __init__(self, max_images=32, max_folders=64, max_cached_images=256):
        self.max_images = max(1, min(int(max_images), 128))
        self.max_folders = max(1, int(max_folders))
        self.max_cached_images = max(1, int(max_cached_images))
        self._folders, self._images = OrderedDict(), OrderedDict()
        self._lock = threading.RLock()

    @staticmethod
    def _parent(audio_path):
        path = Path(audio_path).resolve(strict=True)
        if path.suffix.lower() not in EXTENSIONS or not path.is_file():
            raise UnsafeFile('Nearby artwork requires a selected audio file.')
        return path.parent

    def _candidates(self, parent, all_images=False, offset=0):
        stamp = _fingerprint(parent.stat())
        cache_key = (parent, all_images, offset)
        cached = self._folders.get(cache_key)
        if cached and cached[0] == stamp:
            self._folders.move_to_end(cache_key)
            return cached[1]
        with os.scandir(str(parent)) as entries:
            # nsmallest bounds memory even in folders with many thousands of
            # old Windows Media Player AlbumArt GUID images.
            names = heapq.nsmallest(offset + self.max_images + (1 if all_images else 0),
                (entry.name for entry in entries
                 if (_IMAGE_FILE.search(entry.name) if all_images else _FOLDER_ART.fullmatch(entry.name))
                 and entry.is_file(follow_symlinks=False)),
                key=_name_order)
        names = names[offset:]
        self._folders[cache_key] = (stamp, tuple(names))
        self._folders.move_to_end(cache_key)
        while len(self._folders) > self.max_folders:
            self._folders.popitem(last=False)
        return names

    def stores(self, audio_path, all_images=False, offset=0):
        try:
            return self.folder_stores(self._parent(audio_path), all_images, offset)
        except (OSError, ValueError):
            return []

    def folder_stores(self, folder, all_images=False, offset=0):
        artwork = []
        with self._lock:
            try:
                parent = Path(folder).resolve(strict=True)
                if not parent.is_dir():
                    return []
                candidates = self._candidates(parent, all_images, offset)
            except (OSError, ValueError):
                return []
            for name in candidates[:self.max_images]:
                path = parent / name
                try:
                    metadata = path.lstat()
                    if not stat.S_ISREG(metadata.st_mode) or not 0 < metadata.st_size <= MAX_IMAGE:
                        continue
                    stamp = _fingerprint(metadata)
                    cached = self._images.get(path)
                    if cached and cached[0] == stamp:
                        public = cached[1]
                        self._images.move_to_end(path)
                    else:
                        data, stamp = _read_image(path)
                        public = Art(data, description=name).public(_art_key(path))
                        # A loose image file has no ID3/FLAC embedded role.
                        # Its filename is a discovery hint, never a tag value.
                        public.update(type=None, type_name='Folder image (no embedded role)')
                        if public.get('error'):
                            continue
                        self._images[path] = (stamp, public)
                        self._images.move_to_end(path)
                        while len(self._images) > self.max_cached_images:
                            self._images.popitem(last=False)
                    artwork.append(copy.deepcopy(public))
                except (OSError, ValueError):
                    continue
        if not artwork and not all_images:
            return []
        return [{'key': 'nearby', 'family': 'external', 'label': 'Nearby folder artwork',
                 'writable': False, 'artwork_capable': False,
                 'offset': offset, 'page_size': self.max_images, 'has_more': len(candidates) > self.max_images,
                 'reason': ('Images in this audio folder, %d candidates per page; unreadable, linked, or over-20-MiB files are skipped. Read-only here.' % self.max_images) if all_images else ('Up to %d common image files in this audio folder; external, not embedded in the music file. Read-only here.' % self.max_images),
                 'artwork': artwork}]

    def load_artwork(self, audio_path, art_key):
        with self._lock:
            parent = self._parent(audio_path)
            if not isinstance(art_key, str) or not re.fullmatch(r'nearby:[0-9a-f]{64}', art_key):
                raise UnsafeFile('Unknown nearby artwork key.')
            # Inspection has already authorized and cached the current page.
            # Avoid enumerating a large directory once for every thumbnail.
            names = [path.name for path in self._images
                     if path.parent == parent and _art_key(path) == art_key]
            if not names:
                with os.scandir(str(parent)) as entries:
                    names = [entry.name for entry in entries if _IMAGE_FILE.search(entry.name)
                             and entry.is_file(follow_symlinks=False)
                             and _art_key(parent / entry.name) == art_key]
            for name in names:
                path = parent / name
                if _art_key(path) == art_key:
                    try:
                        data, _ = _read_image(path)
                    except OSError:
                        raise UnsafeFile('Nearby artwork is no longer readable.')
                    if image_info(data).get('error'):
                        raise UnsafeFile('Nearby artwork cannot be decoded safely.')
                    return data
        raise UnsafeFile('Nearby artwork is not available beside this audio file.')


_DEFAULT_NEARBY = NearbyArtwork()


def nearby_artwork(audio_path, cache=None):
    return (cache if cache is not None else _DEFAULT_NEARBY).stores(audio_path)


def load_artwork(audio_path, art_key, cache=None):
    return (cache if cache is not None else _DEFAULT_NEARBY).load_artwork(audio_path, art_key)


def _header_type(data):
    if data.startswith(b'\xff\xd8'):
        return 'JPEG'
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'PNG'
    if data.startswith((b'GIF87a', b'GIF89a')):
        return 'GIF'
    if data.startswith(b'BM'):
        return 'BMP'
    if data.startswith((b'II*\0', b'MM\0*')):
        return 'TIFF'
    if data.startswith(b'RIFF') and data[8:12] == b'WEBP':
        return 'WEBP'
    return 'unknown'


def _jpeg_structure(data):
    """Report only JPEG structural numbers, never APP/COM payloads."""
    result = {'frame': None, 'precision': None, 'components': None,
              'jfif': False, 'exif': False, 'icc_segments': 0, 'comment_segments': 0,
              'quantization_16bit': False, 'header_status': 'incomplete'}
    offset = 2
    frames = {0xc0, 0xc1, 0xc2, 0xc3, 0xc5, 0xc6, 0xc7,
              0xc9, 0xca, 0xcb, 0xcd, 0xce, 0xcf}
    segments = 0
    while offset < len(data) and segments < 4096:
        if data[offset] != 0xff:
            result['header_status'] = 'invalid_marker'
            return result
        while offset < len(data) and data[offset] == 0xff:
            offset += 1
        if offset >= len(data):
            return result
        marker = data[offset]
        offset += 1
        if marker == 0xd9:
            result['header_status'] = 'no_scan'
            return result
        if marker in (0x00, 0xd8) or 0xd0 <= marker <= 0xd7:
            result['header_status'] = 'unexpected_marker'
            return result
        if marker == 0x01:
            continue
        if offset + 2 > len(data):
            return result
        size = int.from_bytes(data[offset:offset + 2], 'big')
        end = offset + size
        if size < 2 or end > len(data):
            result['header_status'] = 'invalid_segment_length'
            return result
        payload = data[offset + 2:end]
        segments += 1
        if marker in frames and len(payload) >= 6:
            result.update(frame='SOF%d' % (marker - 0xc0), precision=payload[0],
                          height=int.from_bytes(payload[1:3], 'big'),
                          width=int.from_bytes(payload[3:5], 'big'), components=payload[5])
        elif marker == 0xe0:
            result['jfif'] = result['jfif'] or payload.startswith(b'JFIF\0')
        elif marker == 0xe1:
            result['exif'] = result['exif'] or payload.startswith(b'Exif\0\0')
        elif marker == 0xe2 and payload.startswith(b'ICC_PROFILE\0'):
            result['icc_segments'] += 1
        elif marker == 0xfe:
            result['comment_segments'] += 1
        elif marker == 0xdb:
            position = 0
            while position < len(payload):
                precision = payload[position] >> 4
                result['quantization_16bit'] |= precision == 1
                if precision not in (0, 1):
                    break
                position += 1 + 64 * (precision + 1)
        if marker == 0xda:
            result['header_status'] = 'scan_reached'
            return result
        offset = end
    if segments >= 4096:
        result['header_status'] = 'segment_limit'
    return result


_MIMES = {'image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/bmp',
          'image/webp', 'image/tiff', 'image/x-ms-bmp', 'image/x-icon'}
_FORMATS = {'JPEG', 'PNG', 'GIF', 'BMP', 'WEBP', 'TIFF', 'ICO', 'PCX', 'PPM', 'TGA'}
_MODES = {'1', 'L', 'P', 'RGB', 'RGBA', 'CMYK', 'YCbCr', 'I', 'F', 'LA', 'PA', 'I;16', 'I;16B', 'I;16L'}
_LABELS = re.compile(r'^(?:ID3v[12]\.\d|ID3v1 enhanced TAG\+|APEv\d+|Lyrics3v[12]|FLAC PICTURE|FLAC Vorbis comments|Ogg Vorbis comments|MP4 covr)$')


def _image_report(art):
    info = image_info(art.data)
    declared = art.mime.lower().strip()
    result = {'bytes': len(art.data), 'picture_type': art.kind if isinstance(art.kind, int) and 0 <= art.kind <= 255 else None,
              'header': _header_type(art.data), 'format': info['format'] if info['format'] in _FORMATS else 'unknown',
              'declared_mime': declared if declared in _MIMES else ('unrecognized' if declared else ''),
              'detected_mime': info['mime'] if info['mime'] in _MIMES else '',
              'width': info['width'], 'height': info['height'],
              'mode': info['mode'] if info['mode'] in _MODES else None,
              'orientation': info.get('orientation', 1), 'progressive': bool(info.get('progressive')),
              'decode_error': bool(info.get('error'))}
    if result['header'] == 'JPEG':
        result['jpeg'] = _jpeg_structure(art.data)
    return result


def _outer_blocks(doc):
    result, locations = [], {}
    offset = 0
    for item in doc.head:
        raw = item.raw if hasattr(item, 'raw') else item
        entry = {'offset': offset, 'bytes': len(raw), 'location': 'leading'}
        if hasattr(item, 'key'):
            locations[id(item)] = [entry]
        result.append((item, entry))
        offset += len(raw)
    offset = doc.end
    for item in doc.tail:
        raw = item.raw if hasattr(item, 'raw') else item
        entry = {'offset': offset, 'bytes': len(raw), 'location': 'trailing'}
        if hasattr(item, 'key'):
            locations[id(item)] = [entry]
        result.append((item, entry))
        offset += len(raw)
    return result, locations


def _native_regions(doc, locations):
    if doc.native == 'flac':
        offset = doc.start + 4
        for index, (kind, body) in enumerate(doc.blocks):
            for store in doc.stores:
                if (kind == 6 and store.key == 'flac-pictures') or (kind == 4 and store.attrs.get('block') == index):
                    locations.setdefault(id(store), []).append({'offset': offset, 'bytes': len(body) + 4, 'location': 'FLAC metadata block', 'block_type': kind})
            offset += 4 + len(body)
    elif doc.native == 'mp4':
        regions = []
        def walk(start, end, depth=0):
            if depth > 6:
                return
            offset = start
            while offset + 8 <= end:
                size = int.from_bytes(doc.data[offset:offset + 4], 'big')
                kind, header = doc.data[offset + 4:offset + 8], 8
                if size == 1:
                    if offset + 16 > end:
                        return
                    size, header = int.from_bytes(doc.data[offset + 8:offset + 16], 'big'), 16
                if size == 0:
                    size = end - offset
                if size < header or offset + size > end:
                    return
                if kind == b'covr':
                    regions.append({'offset': offset, 'bytes': size, 'location': 'MP4 covr atom'})
                elif kind in (b'moov', b'udta', b'meta', b'ilst'):
                    walk(offset + header + (4 if kind == b'meta' else 0), offset + size, depth + 1)
                offset += size
        walk(0, len(doc.data))
        for store in doc.stores:
            if store.key == 'mp4':
                locations[id(store)] = regions
    elif doc.native == 'ogg':
        offset, packet, regions = 0, 0, []
        while offset + 27 <= len(doc.data) and doc.data[offset:offset + 4] == b'OggS':
            count = doc.data[offset + 26]
            lacing = doc.data[offset + 27:offset + 27 + count]
            body = offset + 27 + count
            region_start, region_size = None, 0
            for size in lacing:
                if packet == 1:
                    if region_start is None:
                        region_start = body
                    region_size += size
                body += size
                if size < 255:
                    packet += 1
            if region_start is not None:
                regions.append({'offset': region_start, 'bytes': region_size, 'location': 'Ogg comment packet fragment'})
            if packet > 1:
                break
            offset = body
        for store in doc.stores:
            if store.key == 'ogg-comments':
                locations[id(store)] = regions


def diagnostic_report(doc):
    """Return shareable structural JSON, with no song, path or binary contents.

    Only parsed, bounded tag blocks are reported as tags.  Byte patterns found
    inside audio are never guessed to be hidden metadata.  Offsets are relative
    to the beginning of the selected file, and hashes are intentionally omitted.
    """
    outer, locations = _outer_blocks(doc)
    _native_regions(doc, locations)
    stores = []
    for index, store in enumerate(doc.stores):
        regions = locations.get(id(store), [])
        raw_size = len(store.raw) if store.raw else (sum(r['bytes'] for r in regions) if regions else None)
        stores.append({'index': index, 'family': store.family if store.family in ('id3', 'id3v1', 'lyrics3', 'ape', 'comments', 'native') else 'other',
                       'label': store.label if _LABELS.fullmatch(store.label) else 'Other tag store',
                       'writable': bool(store.writable), 'artwork_capable': bool(store.attrs.get('artwork_capable', True)),
                       'bytes': raw_size, 'region_count': len(regions), 'regions': regions[:128],
                       'artwork': [_image_report(art) for art in store.arts]})
    boundary_tags = []
    for item, region in outer:
        raw = item.raw if hasattr(item, 'raw') else item
        if raw.startswith(b'ID3'):
            kind = 'ID3v2'
        elif raw.startswith(b'TAG+'):
            kind = 'ID3v1 TAG+'
        elif raw.startswith(b'TAG') and len(raw) == 128:
            kind = 'ID3v1'
        elif raw.startswith(b'APETAGEX') or raw[-32:-24] == b'APETAGEX':
            kind = 'APE'
        elif raw.startswith(b'LYRICSBEGIN') and raw.endswith(b'LYRICS200'):
            kind = 'Lyrics3v2'
        elif raw.startswith(b'LYRICSBEGIN') and raw.endswith(b'LYRICSEND'):
            kind = 'Lyrics3v1'
        else:
            kind = 'Other preserved trailer'
        boundary_tags.append(dict(region, type=kind))
    suffix = doc.path.suffix.lower().lstrip('.')
    return {'schema': 'crapcovers-structure-v1',
            'privacy': 'Contains structural measurements only. No paths, song names, text tags, hashes, audio or image contents.',
            'format': suffix.upper() if '.' + suffix in EXTENSIONS else 'unknown',
            'container': doc.native if doc.native in ('raw', 'flac', 'ogg', 'mp4') else 'unknown',
            'file_bytes': len(doc.data), 'core': {'offset': doc.start, 'bytes': doc.end - doc.start},
            'embedded_art_count': sum(len(s.arts) for s in doc.stores),
            'stores': stores, 'boundary_tags': boundary_tags,
            'id3v1_artwork': 'ID3v1 and TAG+ contain text only; artwork shown by a player may come from another tag, a neighboring image or its own cache.'}
