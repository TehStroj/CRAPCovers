"""Local library, batch planning, verified commits and durable undo."""
import copy
import json
import math
import os
import shutil
import stat
import subprocess
import tempfile
import threading
import time
import uuid
from pathlib import Path

from .tags import Document, EXTENSIONS, UnsafeFile, digest, prepare_image
from .diagnostics import NearbyArtwork, diagnostic_report
from .folders import FolderSelection, root_folder, selected_files, child_folder
from .inventory import ArtworkInventory


WORKSPACE_DEFAULTS = {'top_split': 32, 'bottom_split': 50, 'top_height': None,
                      'bottom_height': None, 'auto_inspect': False, 'layout': None,
                      'page_scroll_enabled': False, 'page_scroll_width': 48,
                      'page_scroll_side': 'right', 'page_scroll_left_width': 48,
                      'layout_presets': [], 'ui_scale': 100}


def workspace_rows(rows):
    if not isinstance(rows, list) or not 1 <= len(rows) <= 4:
        raise UnsafeFile('A workspace layout needs one to four rows.')
    result, panels = [], []
    for row in rows:
        if not isinstance(row, dict) or set(row) != {'panels', 'sizes', 'height'}:
            raise UnsafeFile('Invalid workspace row.')
        names, sizes, height = row['panels'], row['sizes'], row['height']
        if (not isinstance(names, list) or not 1 <= len(names) <= 4
                or any(name not in ('folders', 'collection', 'inspector', 'editor') for name in names)
                or not isinstance(sizes, list) or len(sizes) != len(names)
                or any(type(size) not in (int, float) or not math.isfinite(size)
                       or not 0 < size <= 100 for size in sizes)
                or not math.isclose(sum(sizes), 100, abs_tol=0.00001)
                or type(height) not in (int, float) or not math.isfinite(height)
                or not 220 <= height <= 2400):
            raise UnsafeFile('Invalid workspace row sizes or panels.')
        panels.extend(names)
        result.append({'panels': list(names), 'sizes': list(sizes), 'height': height})
    if sorted(panels) != ['collection', 'editor', 'folders', 'inspector']:
        raise UnsafeFile('Each of the four workspace panels must appear exactly once.')
    return result


def workspace_options(values, previous=None):
    if not isinstance(values, dict) or any(key not in WORKSPACE_DEFAULTS for key in values):
        raise UnsafeFile('Unknown workspace preference.')
    result = copy.deepcopy(WORKSPACE_DEFAULTS if previous is None else previous)
    for key, value in values.items():
        if key == 'layout':
            result[key] = None if value is None else workspace_rows(value)
            continue
        if key == 'layout_presets':
            if not isinstance(value, list) or len(value) > 40:
                raise UnsafeFile('Save at most 40 layout presets.')
            presets, seen = [], set()
            for preset in value:
                if (not isinstance(preset, dict) or set(preset) - {'id', 'name', 'layout', 'ui_scale'}
                        or not isinstance(preset['id'], str) or not preset['id'] or len(preset['id']) > 64
                        or not isinstance(preset['name'], str) or not preset['name'].strip() or len(preset['name']) > 64
                        or preset['id'] in seen):
                    raise UnsafeFile('Invalid saved layout preset.')
                scale = preset.get('ui_scale', 100)
                if (type(scale) not in (int, float) or not math.isfinite(scale)
                        or not 80 <= scale <= 150 or int(scale) % 10 != 0):
                    raise UnsafeFile('Saved preset scale must be 80% to 150% in 10% steps.')
                seen.add(preset['id'])
                presets.append({'id': preset['id'], 'name': preset['name'].strip(),
                                'layout': workspace_rows(preset['layout']), 'ui_scale': int(scale)})
            result[key] = presets
            continue
        if key == 'page_scroll_side':
            if value not in ('left', 'right', 'both'):
                raise UnsafeFile('Choose left, right or both page scroll strips.')
            result[key] = value
            continue
        if key == 'ui_scale':
            valid = type(value) in (int, float) and math.isfinite(value) and 80 <= value <= 150 and int(value) % 10 == 0
            if not valid:
                raise UnsafeFile('Window scale must be 80% to 150% in 10% steps.')
            result[key] = int(value)
            continue
        if key in ('auto_inspect', 'page_scroll_enabled'):
            valid = isinstance(value, bool)
        elif value is None and key.endswith('_height'):
            valid = True
        else:
            minimum, maximum = ((24, 240) if key in ('page_scroll_width', 'page_scroll_left_width') else
                                (10, 90) if key.endswith('_split') else (220, 2400))
            valid = (type(value) in (int, float) and math.isfinite(value)
                     and minimum <= value <= maximum)
        if not valid:
            raise UnsafeFile('Invalid workspace preference: ' + key)
        result[key] = value
    return result


def default_data_dir():
    # Upgrades continue using their existing profile and backup history.
    # Only new installations create a directory under the current app name.
    legacy = ''.join(('Cover', 'man'))
    override = os.environ.get('CRAPCOVERS_DATA_DIR') or os.environ.get(legacy.upper() + '_DATA_DIR')
    if override:
        return Path(override)
    if os.name == 'nt':
        base = Path(os.environ.get('LOCALAPPDATA') or Path.home())
        current = base / 'CRAPCovers'
        previous = base / legacy
    else:
        base = Path(os.environ.get('XDG_DATA_HOME') or Path.home() / '.local/share')
        current = base / 'crapcovers'
        previous = base / legacy.lower()
    if not current.exists() and (previous.is_dir() and not previous.is_symlink()):
        return previous
    return current


def sync_directory(path):
    if os.name != 'nt' and hasattr(os, 'O_DIRECTORY'):
        fd = os.open(str(path), os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def file_hash(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, 'rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


class Library:
    def __init__(self, data_dir=None):
        self.data_dir = Path(data_dir) if data_dir else default_data_dir()
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.files, self.images, self.jobs, self.plans = {}, {}, {}, {}
        self.root, self.scan_warnings = '', []
        self.source = {}
        self.lock = threading.RLock()
        self.operation_lock = threading.Lock()
        self.nearby = NearbyArtwork()
        self.inventory = ArtworkInventory(self.nearby)
        self.generation = 0
        self.last_directory = str(Path.home())
        self.automatic_backups = True
        self.prompt_cleanup = True
        self.workspace = dict(WORKSPACE_DEFAULTS)
        self.backups_dir = self.data_dir / 'backups'
        self.backup_error = ''
        try:
            preferences = json.loads((self.data_dir / 'preferences.json').read_text(encoding='utf-8'))
            directory = preferences.get('last_directory')
            if isinstance(directory, str) and 0 < len(directory) < 32768 and '\0' not in directory:
                self.last_directory = directory
            for name in ('automatic_backups', 'prompt_cleanup'):
                if isinstance(preferences.get(name), bool):
                    setattr(self, name, preferences[name])
            directory = preferences.get('backup_directory')
            if isinstance(directory, str) and directory and '\0' not in directory:
                self.backups_dir = Path(directory).expanduser().absolute()
            self.workspace = workspace_options(preferences.get('workspace', {}))
        except (OSError, ValueError, AttributeError):
            pass
        try:
            self.backups_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            self.backup_error = str(exc)

    def preferences(self):
        return {'last_directory': self.last_directory, 'automatic_backups': self.automatic_backups,
                'prompt_cleanup': self.prompt_cleanup, 'backup_directory': str(self.backups_dir),
                'backup_error': self.backup_error, 'workspace': copy.deepcopy(self.workspace)}

    def update_workspace(self, values):
        # Layout and focus settings do not alter audio or invalidate a review.
        with self.lock:
            previous = self.workspace
            self.workspace = workspace_options(values, previous)
            try:
                self._save_preferences()
            except Exception:
                self.workspace = previous
                raise
            return copy.deepcopy(self.workspace)

    def _save_preferences(self):
        handle, name = tempfile.mkstemp(prefix='.preferences-', dir=str(self.data_dir))
        try:
            with os.fdopen(handle, 'w', encoding='utf-8') as stream:
                json.dump(self.preferences(), stream, ensure_ascii=False)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(name, str(self.data_dir / 'preferences.json'))
            sync_directory(self.data_dir)
        finally:
            if os.path.exists(name):
                os.unlink(name)

    def update_preferences(self, values):
        if not isinstance(values, dict) or any(k not in ('automatic_backups', 'prompt_cleanup', 'backup_directory') for k in values):
            raise UnsafeFile('Unknown backup preference.')
        for name in ('automatic_backups', 'prompt_cleanup'):
            if name in values and not isinstance(values[name], bool):
                raise UnsafeFile('Backup preferences must be true or false.')
        if not self.operation_lock.acquire(False):
            raise UnsafeFile('Wait for the current operation before changing backup preferences.')
        previous = self.preferences()
        try:
            if 'backup_directory' in values:
                directory = root_folder(values['backup_directory'])
                handle, name = tempfile.mkstemp(prefix='.crapcovers-check-', dir=str(directory))
                os.close(handle)
                Path(name).unlink()
                self.backups_dir = directory
                self.backup_error = ''
            for name in ('automatic_backups', 'prompt_cleanup'):
                if name in values:
                    setattr(self, name, values[name])
            self._save_preferences()
            self.plans.clear()
            return self.preferences()
        except Exception:
            self.last_directory = previous['last_directory']
            self.automatic_backups = previous['automatic_backups']
            self.prompt_cleanup = previous['prompt_cleanup']
            self.backups_dir = Path(previous['backup_directory'])
            self.backup_error = previous['backup_error']
            raise
        finally:
            self.operation_lock.release()

    def remember_directory(self, directory):
        """Persist the last successful selection without affecting audio edits."""
        directory = str(directory)
        if not directory or len(directory) >= 32768 or '\0' in directory:
            return
        with self.lock:
            self.last_directory = directory
            try:
                self._save_preferences()
            except OSError:
                # A read-only preferences directory must not lose a selection.
                pass

    def load(self, folder=None, paths=None, recursive=False, folder_selection=None, tree_root=None):
        if not self.operation_lock.acquire(False):
            raise UnsafeFile('Wait for the current batch operation to finish before changing the library.')
        try:
            return self._load(folder, paths, recursive, folder_selection, tree_root)
        finally:
            self.operation_lock.release()

    def _load(self, folder=None, paths=None, recursive=False, folder_selection=None, tree_root=None):
        candidates, warnings = [], []
        if folder:
            root = root_folder(folder)
            selection = FolderSelection(root, folder_selection) if folder_selection is not None else None
            if recursive or selection is not None:
                candidates = selected_files(root, selection, warnings)
            else:
                candidates = sorted((p for p in root.iterdir() if p.suffix.lower() in EXTENSIONS), key=lambda p: p.name.lower())
            label = str(root)
            source = {'folder': str(root), 'recursive': bool(recursive), 'folder_selection': folder_selection}
            if tree_root:
                base = root_folder(tree_root)
                try:
                    root.relative_to(base)
                except ValueError:
                    raise UnsafeFile('The selected folder is outside the folder tree.')
                source['tree_root'] = str(base)
        else:
            if folder_selection is not None:
                raise UnsafeFile('A folder selection needs a root folder.')
            candidates = [Path(p).expanduser().absolute() for p in paths or []]
            label = 'Selected files'
            source = {'paths': [str(p) for p in candidates]}
        found = {}
        for p in candidates:
            if p.is_symlink():
                warnings.append('Skipped symbolic link: ' + str(p))
                continue
            if not p.is_file() or p.suffix.lower() not in EXTENSIONS:
                continue
            key = digest(os.fsencode(str(p)))[:24]
            try:
                size = p.stat().st_size
            except OSError as exc:
                warnings.append(str(exc))
                continue
            found[key] = {'id': key, 'name': p.name, 'path': str(p), 'folder': str(p.parent), 'format': p.suffix[1:].upper(), 'bytes': size}
        with self.lock:
            self.files, self.scan_warnings = found, warnings
            self.root, self.source = label, source
            self.plans.clear()
        # Browsing changes the selection, not the underlying artwork. Keep
        # completed badges; reload and writes explicitly invalidate them.
        if folder:
            self.remember_directory(root)
        elif found:
            self.remember_directory(next(iter(found.values()))['folder'])
        return {'count': len(found), 'root': label, 'warnings': warnings, 'source': self.source_info()}

    def source_info(self):
        return {k: v for k, v in self.source.items() if k != 'paths'}

    def reload(self):
        with self.lock:
            source = dict(self.source)
        if not source:
            raise UnsafeFile('Open a collection first.')
        self.inventory.invalidate()
        return self.load(**source)

    def artwork_status(self, ids=None, root=None, folders=None):
        ids = ids or []
        if not isinstance(ids, list) or len(ids) > 250:
            raise UnsafeFile('Check up to 250 files at a time.')
        result = {'files': {key: self.inventory.request(self.path(key)) for key in ids}, 'folders': {}}
        if folders is not None:
            if not isinstance(folders, list) or len(folders) > 250:
                raise UnsafeFile('Check up to 250 folders at a time.')
            if not folders:
                self.inventory.cancel_folders()
            else:
                base = root_folder(root)
                for relative in folders:
                    try:
                        path = child_folder(base, relative)
                        result['folders'][relative] = self.inventory.request(path, folder=True)
                    except OSError as exc:
                        result['folders'][relative] = {'state': 'unavailable', 'source': '', 'error': str(exc)}
        return result

    def listing(self, search='', fmt='', offset=0, limit=100):
        with self.lock:
            items = [v for v in self.files.values() if search.lower() in (v['name']+' '+v['folder']).lower() and (not fmt or v['format'] == fmt.upper())]
            items.sort(key=lambda v: (v['folder'].lower(), v['name'].lower()))
            return {'items': items[offset:offset+limit], 'total': len(items), 'library_total': len(self.files), 'root': self.root, 'source': self.source_info(), 'warnings': self.scan_warnings, 'formats': sorted({v['format'] for v in self.files.values()})}

    def path(self, key):
        with self.lock:
            if key not in self.files:
                raise UnsafeFile('File is not in the loaded library.')
            return Path(self.files[key]['path'])

    def inspect(self, key, nearby_mode='default', nearby_offset=0):
        path = self.path(key)
        result = Document(path).public()
        if nearby_mode not in ('default', 'all') or nearby_offset < 0:
            raise UnsafeFile('Invalid nearby image selection.')
        nearby = self.nearby.stores(path, nearby_mode == 'all', nearby_offset if nearby_mode == 'all' else 0)
        result['nearby_cover_count'] = sum(len(s['artwork']) for s in self.nearby.stores(path))
        result['nearby_art_count'] = sum(len(s['artwork']) for s in nearby)
        result['stores'].extend(nearby)
        result['id'] = key
        return result

    def diagnostics(self, key):
        return diagnostic_report(Document(self.path(key)))

    def upload(self, data, output='original', max_edge=0, quality=90, rotation=0):
        with self.lock:
            generation = self.generation
        data, info = prepare_image(data, output, max_edge, quality, rotation)
        key = digest(data)
        with self.lock:
            if generation != self.generation:
                raise UnsafeFile('Workspace restarted. Choose the image again.')
            if len(self.images) >= 12 and key not in self.images:
                self.images.pop(next(iter(self.images)))
            self.images[key] = data
        return {'id': key, 'info': info}

    def uploaded(self, key):
        with self.lock:
            if key not in self.images:
                raise UnsafeFile('Prepared image expired. Choose it again.')
            return self.images[key]

    def artwork(self, key, art_key):
        path = self.path(key)
        if art_key.startswith('nearby:'):
            return self.nearby.load_artwork(path, art_key)
        doc = Document(path)
        for store in doc.stores:
            for i, art in enumerate(store.arts):
                if store.key + ':' + str(i) == art_key:
                    return art.data
        raise UnsafeFile('Artwork no longer exists. Refresh this file.')

    def restart_workspace(self):
        if not self.operation_lock.acquire(False):
            raise UnsafeFile('Wait for the current operation to finish before restarting the workspace.')
        try:
            with self.lock:
                self.generation += 1
                self.images.clear()
                self.plans.clear()
                self.jobs.clear()
            return {'ok': True}
        finally:
            self.operation_lock.release()

    def start_job(self, operation, payload):
        if operation not in ('inspect', 'plan', 'apply', 'restore'):
            raise UnsafeFile('Unknown operation.')
        if not self.operation_lock.acquire(False):
            raise UnsafeFile('A batch is already running. Wait for it to finish.')
        key = uuid.uuid4().hex
        with self.lock:
            # Keep a bounded number of job summaries; backup history is durable.
            if len(self.jobs) > 30:
                for old in list(self.jobs)[:-20]:
                    if self.jobs[old]['state'] != 'running':
                        del self.jobs[old]
            self.jobs[key] = {'id': key, 'operation': operation, 'state': 'running', 'done': 0, 'total': 0, 'results': [], 'error': None, 'cancel': False}
        threading.Thread(target=self._run, args=(key, operation, payload), daemon=True).start()
        return {'id': key}

    def job(self, key, since=0):
        with self.lock:
            if key not in self.jobs:
                raise UnsafeFile('Unknown job.')
            job = self.jobs[key]
            errors = sum(r['status'] == 'error' for r in job['results'])
            return dict(job, results=list(job['results'][since:]), result_count=len(job['results']), errors=errors)

    def cancel(self, key):
        with self.lock:
            self.jobs[key]['cancel'] = True
        return {'ok': True}

    def _run(self, key, operation, payload):
        job = self.jobs[key]
        self.inventory.read_lock.acquire()
        try:
            if operation == 'restore':
                items = payload.get('backups', [])
            elif operation == 'apply':
                plan = self.plans.get(payload.get('plan_id'))
                if not plan:
                    raise UnsafeFile('Plan expired. Preview the batch again.')
                items = plan['files']
            else:
                items = list(dict.fromkeys(payload.get('ids', [])))
            if not items:
                raise UnsafeFile('Select at least one file.')
            job['total'] = len(items)
            plan_files = []
            if operation == 'plan':
                action = payload.get('action', 'replace')
                image = self.images.get(payload.get('image_id'))
                if action in ('replace', 'add') and image is None:
                    raise UnsafeFile('Choose artwork first.')
                options = {'action': action, 'policy': payload.get('policy', 'existing'), 'kind': int(payload.get('kind', 3)), 'description': payload.get('description', ''), 'reclaim': payload.get('reclaim', False)}
            for item in items:
                if job['cancel']:
                    break
                result = {'id': item if isinstance(item, str) else item['id']}
                try:
                    if operation == 'restore':
                        result.update(self.restore(item), status='restored')
                        with self.lock:
                            for entry in self.files.values():
                                if entry['path'] == result['path']:
                                    entry['bytes'] = Path(result['path']).stat().st_size
                    else:
                        file_id = item['id'] if operation == 'apply' else item
                        path = self.path(file_id)
                        result.update(name=path.name, path=str(path))
                        if operation == 'inspect':
                            result.update(self.inspect(file_id), status='inspected')
                        elif operation == 'plan':
                            self._check_writable(path)
                            doc = Document(path)
                            targets = doc.targets(options['policy'], options['action'])
                            candidate = self._trial(doc, options, image)
                            entry = {'id': file_id, 'sha256': digest(doc.data), 'targets': [s.label for s in targets]}
                            plan_files.append(entry)
                            result.update(status='verified', targets=entry['targets'], art_count=sum(len(s.arts) for s in doc.stores), before_bytes=len(doc.data), bytes=len(candidate.data), saved_bytes=len(doc.data)-len(candidate.data), backup_enabled=self.automatic_backups)
                        else:
                            result.update(self.commit(path, item['sha256'], plan['options'], plan['image']), status='saved')
                            with self.lock:
                                self.files[file_id]['bytes'] = path.stat().st_size
                except Exception as exc:
                    result.update(status='error', error=str(exc))
                with self.lock:
                    job['results'].append(result)
                    job['done'] += 1
            if operation == 'plan':
                plan_id = uuid.uuid4().hex
                # Store the image bytes inside the plan, so changing the upload
                # after preview cannot change what an existing plan will write.
                self.plans[plan_id] = {'files': plan_files, 'options': options, 'image': image}
                for old in list(self.plans)[:-5]:
                    del self.plans[old]
                job['plan_id'] = plan_id
            job['state'] = 'cancelled' if job['cancel'] else 'complete'
        except Exception as exc:
            job.update(state='error', error=str(exc))
        finally:
            if operation in ('apply', 'restore'):
                self.inventory.invalidate()
            self.inventory.read_lock.release()
            self.operation_lock.release()

    @staticmethod
    def _has_visible_hardlink(path, info):
        try:
            with os.scandir(str(path.parent)) as entries:
                for entry in entries:
                    if entry.name == path.name:
                        continue
                    try:
                        sibling = entry.stat(follow_symlinks=False)
                    except OSError:
                        continue
                    if sibling.st_ino == info.st_ino and sibling.st_dev == info.st_dev:
                        return True
        except OSError:
            return info.st_nlink > 1
        return False

    @staticmethod
    def _check_writable(path):
        info = path.lstat()
        if stat.S_ISLNK(info.st_mode):
            raise UnsafeFile('Symbolic links are write protected.')
        if not stat.S_ISREG(info.st_mode):
            raise UnsafeFile('Only regular files can be edited.')
        if info.st_nlink > 1 and Library._has_visible_hardlink(path, info):
            raise UnsafeFile('Files with hard links are write protected.')
        if not info.st_mode & stat.S_IWUSR or not os.access(str(path), os.W_OK):
            raise UnsafeFile('File is read only.')
        if not os.access(str(path.parent), os.W_OK):
            raise UnsafeFile('The containing folder is not writable.')

    def _trial(self, doc, options, image):
        handle, name = tempfile.mkstemp(prefix='.crapcovers-preview-', suffix=doc.path.suffix, dir=str(doc.path.parent))
        os.close(handle)
        try:
            return doc.write(name, image=image, **options)
        finally:
            Path(name).unlink()

    def commit(self, path, expected, options, image):
        self._check_writable(path)
        if file_hash(path) != expected:
            raise UnsafeFile('File changed since preview. Preview again before writing.')
        doc = Document(path)
        if digest(doc.data) != expected:
            raise UnsafeFile('File changed while opening it.')
        original_stat = path.stat()
        handle, name = tempfile.mkstemp(prefix='.crapcovers-write-', suffix=path.suffix, dir=str(path.parent))
        os.close(handle)
        backup_id, backup_path = None, None
        try:
            after = doc.write(name, image=image, **options)
            if after.data == doc.data:
                return {'changed': False, 'message': 'Already matches; no file was rewritten.'}
            shutil.copystat(str(path), name)
            with open(name, 'r+b') as stream:
                os.fsync(stream.fileno())
            record = None
            if self.automatic_backups:
                backup_id = uuid.uuid4().hex
                backup_path = self.backups_dir / (backup_id + '.audio')
                with backup_path.open('xb') as stream:
                    stream.write(doc.data)
                    stream.flush()
                    os.fsync(stream.fileno())
                if file_hash(backup_path) != expected:
                    raise UnsafeFile('Backup verification failed.')
                record = {'id': backup_id, 'path': str(path), 'name': path.name, 'before': expected, 'after': digest(after.data), 'created': time.time(), 'size': len(doc.data), 'restored': False, 'state': 'prepared'}
                self._record(record)
            if file_hash(path) != expected or path.stat().st_ino != original_stat.st_ino:
                raise UnsafeFile('Original changed during verification; it was not replaced.')
            os.replace(name, str(path))
            warning = None
            try:
                sync_directory(path.parent)
                if record:
                    record['state'] = 'saved'
                    self._record(record)
            except OSError as exc:
                warning = 'Saved'+(' with backup '+backup_id if backup_id else ' without an undo backup')+'; finalization failed: '+str(exc)
            return {'changed': True, 'backup_id': backup_id, 'bytes': len(after.data), 'saved_bytes': len(doc.data)-len(after.data), 'warning': warning}
        finally:
            if os.path.exists(name):
                os.unlink(name)
            # Prepared backup records remain recoverable after interruption.

    def _record(self, record):
        dest = self.backups_dir / (record['id'] + '.json')
        handle, name = tempfile.mkstemp(prefix='.record-', dir=str(self.backups_dir))
        try:
            with os.fdopen(handle, 'w', encoding='utf-8') as stream:
                json.dump(record, stream, ensure_ascii=False, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(name, str(dest))
            sync_directory(self.backups_dir)
        finally:
            if os.path.exists(name):
                os.unlink(name)

    def history(self):
        entries = []
        for p in self.backups_dir.glob('*.json'):
            try:
                entries.append(self._backup_record(p.stem))
            except (OSError, ValueError, KeyError, TypeError, UnsafeFile):
                continue
        return sorted(entries, key=lambda e: e['created'], reverse=True)

    def _backup_record(self, backup_id):
        if not isinstance(backup_id, str) or len(backup_id) != 32 or any(c not in '0123456789abcdef' for c in backup_id):
            raise UnsafeFile('Invalid backup identifier.')
        record_path = self.backups_dir / (backup_id + '.json')
        source = self.backups_dir / (backup_id + '.audio')
        if not stat.S_ISREG(record_path.lstat().st_mode) or not stat.S_ISREG(source.lstat().st_mode):
            raise UnsafeFile('Backup files must be regular, non-symlink files.')
        record = json.loads(record_path.read_text(encoding='utf-8'))
        if record['id'] != backup_id or not isinstance(record['created'], (int, float)) or not isinstance(record['size'], int):
            raise UnsafeFile('Invalid backup record.')
        return record

    def delete_backups(self, ids):
        if not isinstance(ids, list) or not ids or any(not isinstance(key, str) for key in ids):
            raise UnsafeFile('Choose the backup identifiers to delete.')
        if not self.operation_lock.acquire(False):
            raise UnsafeFile('Wait for the current operation to finish before deleting backups.')
        result = {'deleted': [], 'errors': [], 'freed_bytes': 0}
        try:
            for key in dict.fromkeys(ids):
                try:
                    self._backup_record(key)
                    source = self.backups_dir / (key + '.audio')
                    size = source.stat().st_size
                    source.unlink()
                    result['deleted'].append(key)
                    result['freed_bytes'] += size
                    (self.backups_dir / (key + '.json')).unlink()
                except (OSError, ValueError, KeyError, TypeError, UnsafeFile) as exc:
                    result['errors'].append({'id': key, 'error': str(exc)})
            sync_directory(self.backups_dir)
            return result
        finally:
            self.operation_lock.release()

    def open_backup_folder(self):
        if os.name == 'nt':
            os.startfile(str(self.backups_dir))
        else:
            opener = shutil.which('xdg-open')
            if not opener:
                raise UnsafeFile('File manager unavailable. Open the displayed backup path manually.')
            subprocess.Popen([opener, str(self.backups_dir)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return {'ok': True}

    def restore(self, backup_id):
        record = self._backup_record(backup_id)
        path = Path(record['path'])
        self._check_writable(path)
        current = file_hash(path)
        if current != record['after']:
            raise UnsafeFile('File changed after this edit. Restore refused to protect newer changes.')
        source = self.backups_dir / (backup_id + '.audio')
        if file_hash(source) != record['before']:
            raise UnsafeFile('Backup is damaged; restore refused.')
        handle, name = tempfile.mkstemp(prefix='.crapcovers-restore-', suffix=path.suffix, dir=str(path.parent))
        os.close(handle)
        try:
            shutil.copyfile(str(source), name)
            shutil.copystat(str(path), name)
            with open(name, 'r+b') as stream:
                os.fsync(stream.fileno())
            if file_hash(path) != current:
                raise UnsafeFile('File changed while preparing restore.')
            os.replace(name, str(path))
            record.update(restored=True, state='restored')
            warning = None
            try:
                sync_directory(path.parent)
                self._record(record)
            except OSError as exc:
                warning = 'Original restored; history finalization failed: '+str(exc)
        finally:
            if os.path.exists(name):
                os.unlink(name)
        return {'name': path.name, 'path': str(path), 'backup_id': backup_id, 'warning': warning}
