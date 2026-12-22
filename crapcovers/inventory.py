"""Bounded, cancellable artwork badges using metadata instead of full-file scans."""
import itertools
import os
import queue
import stat
import threading
import time
from collections import OrderedDict, deque
from pathlib import Path

from mutagen.flac import Picture
from mutagen.mp4 import MP4
from mutagen.oggopus import OggOpus
from mutagen.oggvorbis import OggVorbis

from .folders import is_link, selected_files
from .tags import Document, MAX_FILE, UnsafeFile, parse_comment_arts, unpack_comments, mp4_padding


class TagView:
    """Seek over audio while reusing the exact outer-tag parser."""
    def __init__(self, stream, size):
        self.stream, self.size, self.read_bytes, self.calls = stream, size, 0, 0

    def __getitem__(self, key):
        if not isinstance(key, slice) or key.step not in (None, 1):
            raise UnsafeFile('Unsupported metadata read.')
        start, end, step = key.indices(self.size)
        size = max(0, end-start)
        self.read_bytes += size
        self.calls += 1
        if self.read_bytes > 64 * 1024 * 1024 or self.calls > 4096:
            raise UnsafeFile('Large or complex tags: open the artwork inspector for details.')
        self.stream.seek(start)
        return self.stream.read(size)

    def rfind(self, value, start, end):
        offset = self[start:end].rfind(value)
        return start+offset if offset >= 0 else -1

    def __len__(self):
        return self.size


def embedded_artwork(path):
    return metadata_probe(path)['embedded']


def metadata_probe(path):
    """Read recognized tag regions, never whole MP3/MPC/FLAC audio streams."""
    with Path(path).open('rb') as stream:
        size = os.fstat(stream.fileno()).st_size
        if size > MAX_FILE:
            raise UnsafeFile('Files above 1 GiB cannot be checked.')
        view = TagView(stream, size)
        doc = Document.__new__(Document)
        doc.data, doc.start, doc.end = view, 0, size
        doc.head, doc.tail, doc.stores, doc.notes = [], [], [], []
        doc._outer()
        result = {'embedded': any(store.arts for store in doc.stores),
                  'reclaimable_bytes': sum(s.attrs.get('padding', 0) for s in doc.stores if s.family == 'id3' and s.writable)}
        if not result['embedded'] and any(not store.writable and store.attrs.get('artwork_capable', True) for store in doc.stores):
            raise UnsafeFile('An artwork-capable tag could not be fully parsed; inspect this file.')
        suffix = Path(path).suffix.lower()
        if suffix in ('.mp3', '.mpc'):
            return result
        if suffix == '.flac':
            offset = doc.start
            if view[offset:offset+4] != b'fLaC':
                raise UnsafeFile('Missing FLAC signature.')
            offset += 4
            for unused in range(4096):
                header = view[offset:offset+4]
                if len(header) != 4:
                    raise UnsafeFile('Truncated FLAC metadata.')
                size = int.from_bytes(header[1:], 'big')
                end = offset+4+size
                if end > doc.end:
                    raise UnsafeFile('Truncated FLAC metadata block.')
                kind = header[0] & 127
                if kind == 6 and Picture(view[offset+4:end]).data:
                    result['embedded'] = True
                if kind == 4 and parse_comment_arts(unpack_comments(view[offset+4:end])[1]):
                    result['embedded'] = True
                if kind == 1 and not view[offset+4:end].strip(b'\0'):
                    result['reclaimable_bytes'] += size+4
                if header[0] & 128:
                    return result
                offset = end
            raise UnsafeFile('Too many FLAC metadata blocks.')
        if doc.start or doc.end != os.fstat(stream.fileno()).st_size:
            raise UnsafeFile('Unsupported outer tags on this container.')
        stream.seek(0)
        if suffix == '.m4a':
            result['embedded'] = bool((MP4(stream).tags or {}).get('covr'))
            result['reclaimable_bytes'] += sum(end-start for start, end in mp4_padding(view))
            return result
        signature = stream.read(64)
        stream.seek(0)
        audio = (OggOpus if b'OpusHead' in signature else OggVorbis)(stream)
        result['embedded'] = bool(audio.get('metadata_block_picture') or audio.get('coverart'))
        result['reclaimable_bytes'] += max(0, getattr(audio.tags, '_padding', 0))
        return result


def fingerprint(path, folder=False):
    info = path.lstat()
    if is_link(info) or not (stat.S_ISDIR(info.st_mode) if folder else stat.S_ISREG(info.st_mode)):
        raise UnsafeFile('Linked or non-regular entries are not checked.')
    stamp = (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)
    if not folder:
        parent = path.parent.stat()
        stamp += (parent.st_mtime_ns, parent.st_ctime_ns)
    return stamp


def outcome(state, source='', error='', embedded=False, nearby=False, reclaimable_bytes=0):
    return {'state': state, 'source': source, 'error': error, 'embedded': embedded or source == 'embedded',
            'nearby': nearby or source == 'nearby', 'reclaimable_bytes': reclaimable_bytes}


class ArtworkInventory:
    def __init__(self, nearby, probe=metadata_probe, max_entries=8192):
        self.nearby, self.probe, self.max_entries = nearby, probe, max_entries
        self.entries = OrderedDict()
        self.lock, self.read_lock = threading.RLock(), threading.RLock()
        self.pending = queue.PriorityQueue(maxsize=512)
        self.sequence = itertools.count()
        self.stopped = threading.Event()
        self.thread = None

    def _trim(self):
        while len(self.entries) > self.max_entries:
            self.entries.popitem(last=False)

    def _queue(self, key, entry):
        if entry.get('queued') or self.stopped.is_set():
            return
        if self.thread is None:
            self.thread = threading.Thread(target=self._run, name='C.R.A.P. Covers artwork badges', daemon=True)
            self.thread.start()
        try:
            self.pending.put_nowait((0 if key[0] == 'file' else 1, next(self.sequence), key, entry))
            entry['queued'] = True
        except queue.Full:
            pass  # A later status request schedules this entry when space exists.

    def request(self, path, folder=False):
        path = Path(path)
        key = ('folder' if folder else 'file', str(path))
        try:
            stamp = fingerprint(path, folder)
        except (OSError, ValueError) as exc:
            return outcome('unavailable', error=str(exc))
        with self.lock:
            entry = self.entries.get(key)
            # Keep completed recursive scans across navigation. Descendant
            # changes made outside C.R.A.P. Covers are picked up by explicit Refresh.
            if entry is None or entry['stamp'] != stamp:
                entry = {'path': path, 'stamp': stamp, 'result': outcome('checking'), 'requested': time.monotonic()}
                self.entries[key] = entry
            entry['requested'] = time.monotonic()
            self.entries.move_to_end(key)
            if entry['result']['state'] == 'checking':
                self._queue(key, entry)
            self._trim()
            return dict(entry['result'])

    def _file_result(self, path):
        key = ('file', str(path))
        # Batch jobs hold this lock while writing/restoring. Badge readers never
        # keep a Windows file handle open across an atomic replacement.
        with self.read_lock:
            stamp = fingerprint(path)
            with self.lock:
                entry = self.entries.get(key)
                if entry and entry['stamp'] == stamp and entry['result']['state'] != 'checking':
                    return dict(entry['result'])
            metadata = self.probe(path)
            has_art = metadata['embedded'] if isinstance(metadata, dict) else bool(metadata)
            reclaimable = metadata.get('reclaimable_bytes', 0) if isinstance(metadata, dict) else 0
            nearby = bool(self.nearby.stores(path))
            if fingerprint(path) != stamp:
                raise UnsafeFile('File changed during the artwork check. Refresh to check it again.')
            result = outcome('present' if has_art or nearby else 'absent', 'embedded' if has_art else 'nearby' if nearby else '', embedded=has_art, nearby=nearby, reclaimable_bytes=reclaimable)
            with self.lock:
                if entry is not None and self.entries.get(key) is not entry:
                    return result  # A collection change cancelled this request.
                entry = self.entries.get(key)
                if entry is None or entry['stamp'] != stamp:
                    entry = {'path': path, 'stamp': stamp, 'requested': time.monotonic()}
                    self.entries[key] = entry
                entry['result'] = result
                self.entries.move_to_end(key)
                self._trim()
            return result

    def _folder_step(self, entry):
        if 'iterator' not in entry:
            entry['nearby'] = bool(self.nearby.folder_stores(entry['path']))
            entry['embedded'], entry['reclaimable'] = False, 0
            entry['errors'] = deque(maxlen=32)
            entry['iterator'] = iter(selected_files(entry['path'], None, entry['errors']))
        start = time.monotonic()
        for unused in range(8):
            if self.stopped.is_set() or time.monotonic()-entry['requested'] > 20:
                return outcome('checking')
            try:
                path = next(entry['iterator'])
            except StopIteration:
                present = entry['embedded'] or entry['nearby']
                return outcome('present' if present else 'unavailable' if entry['errors'] else 'absent',
                               'embedded' if entry['embedded'] else 'nearby' if entry['nearby'] else '',
                               error='Some entries could not be checked.' if entry['errors'] else '',
                               embedded=entry['embedded'], nearby=entry['nearby'], reclaimable_bytes=entry['reclaimable'])
            try:
                result = self._file_result(path)
                entry['embedded'] = entry['embedded'] or result.get('embedded', False)
                entry['nearby'] = entry['nearby'] or result.get('nearby', False)
                entry['reclaimable'] = max(entry['reclaimable'], result.get('reclaimable_bytes', 0))
                if result['state'] == 'unavailable':
                    entry['errors'].append(result['error'])
            except (OSError, ValueError) as exc:
                entry['errors'].append(str(exc))
            if time.monotonic()-start > 0.05:
                break
        entry['result'] = outcome('checking', embedded=entry['embedded'], nearby=entry['nearby'], reclaimable_bytes=entry['reclaimable'])
        return None

    def _run(self):
        while not self.stopped.is_set():
            try:
                priority, number, key, entry = self.pending.get(timeout=0.25)
            except queue.Empty:
                continue
            with self.lock:
                if self.entries.get(key) is not entry:
                    continue
                entry['queued'] = False
                if entry['result']['state'] != 'checking':
                    continue
            try:
                result = self._file_result(entry['path']) if key[0] == 'file' else self._folder_step(entry)
            except Exception as exc:
                result = outcome('unavailable', error=str(exc))
            with self.lock:
                if self.entries.get(key) is not entry:
                    continue
                if result is not None:
                    entry['result'] = result
                elif time.monotonic()-entry['requested'] <= 20:
                    self._queue(key, entry)

    def cancel_folders(self):
        with self.lock:
            for key in list(self.entries):
                if key[0] == 'folder' and self.entries[key]['result']['state'] == 'checking':
                    del self.entries[key]

    def invalidate(self, path=None):
        with self.lock:
            for key in list(self.entries):
                if key[0] == 'folder' or path is None or key[1] == str(path):
                    del self.entries[key]

    def close(self):
        self.stopped.set()
