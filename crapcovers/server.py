"""Loopback-only, capability-authenticated HTTP adapter. No external assets."""
import hmac
import io
import json
import os
import tempfile
import threading
import mimetypes
import secrets
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from .library import Library
from .tags import MAX_IMAGE, UnsafeFile

STATIC = Path(__file__).parent / 'static'


def thumbnail(data):
    """Use the same EXIF-aware display path for embedded and prepared art."""
    from PIL import Image, ImageOps
    from .tags import image_info
    info = image_info(data)
    if info['error']:
        raise UnsafeFile(info['error'])
    with Image.open(io.BytesIO(data)) as source:
        image = ImageOps.exif_transpose(source)
        image.thumbnail((800, 800))
        image = image.convert('RGBA')
        image.info.clear()
        out = io.BytesIO()
        image.save(out, 'PNG')
        return out.getvalue()


class LocalServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False

    def __init__(self, port=0, data_dir=None):
        self.token = secrets.token_urlsafe(32)
        self.library = Library(data_dir)
        self.picker_lock = threading.Lock()
        self.picker = None
        super().__init__(('127.0.0.1', port), Handler)
        if sys.platform == 'win32':
            from .picker_service import PickerService
            self.picker = PickerService()

    def pick(self, mode, initial_dir=None, remember=True):
        if mode not in ('folder', 'files'):
            raise UnsafeFile('Choose either files or a folder.')
        if not self.picker_lock.acquire(False):
            raise UnsafeFile('A file or folder dialog is already open. Complete or cancel it first.')
        try:
            directory = initial_dir or self.library.last_directory
            if not isinstance(directory, str) or '\0' in directory:
                raise UnsafeFile('Invalid initial folder.')
            if self.picker is not None:
                result = self.picker.pick(mode, directory)
            else:
                args = [sys.executable] if getattr(sys, 'frozen', False) else [sys.executable, '-m', 'crapcovers']
                handle, output = tempfile.mkstemp(prefix='crapcovers-picker-', suffix='.json')
                os.close(handle)
                try:
                    args += ['--pick', mode, '--pick-output', output, '--initial-dir', directory]
                    completed = subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
                    if completed.returncode:
                        raise UnsafeFile('Native picker unavailable. Enter a folder path instead.')
                    result = json.loads(Path(output).read_text(encoding='utf-8'))
                finally:
                    Path(output).unlink()
            if 'error' in result:
                raise UnsafeFile('Native picker: '+result['error']+'. Enter a folder path instead.')
            if remember and result.get('folder'):
                self.library.remember_directory(result['folder'])
            elif remember and result.get('paths'):
                self.library.remember_directory(Path(result['paths'][0]).parent)
            return result
        finally:
            self.picker_lock.release()

    def server_close(self):
        self.library.inventory.close()
        if self.picker is not None:
            self.picker.close()
        super().server_close()

    @property
    def url(self):
        return 'http://127.0.0.1:%d/#%s' % (self.server_port, self.token)


class Handler(BaseHTTPRequestHandler):
    from . import __version__
    server_version = 'CRAP-Covers/' + __version__

    def log_message(self, fmt, *args):
        pass  # Paths and authentication tokens should never enter access logs.

    def reply(self, status=200, data=None, mime='application/json', headers=None):
        if mime == 'application/json':
            body = json.dumps(data, ensure_ascii=False).encode('utf-8')
        else:
            body = data
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', "default-src 'self'; img-src 'self' blob:; style-src 'self'; script-src 'self'; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def authorized(self):
        host = self.headers.get('Host', '')
        expected = '127.0.0.1:%d' % self.server.server_port
        if host != expected:
            self.reply(403, {'error': 'Invalid host.'})
            return False
        origin = self.headers.get('Origin')
        if origin and origin != 'http://' + expected:
            self.reply(403, {'error': 'Cross-origin requests are not allowed.'})
            return False
        if self.path.startswith('/api/'):
            actual = self.headers.get('X-CrapCovers-Token', '')
            if not hmac.compare_digest(actual, self.server.token):
                self.reply(403, {'error': 'Session is not authenticated. Reopen the URL printed by C.R.A.P. Covers.'})
                return False
        return True

    def do_GET(self):
        if not self.authorized():
            return
        route = urlsplit(self.path)
        q = {k: v[0] for k, v in parse_qs(route.query).items()}
        lib = self.server.library
        try:
            if route.path == '/api/library':
                self.reply(data=lib.listing(q.get('search', ''), q.get('format', ''), max(0, int(q.get('offset', 0))), min(100000, max(1, int(q.get('limit', 100))))))
            elif route.path == '/api/inspect':
                self.reply(data=lib.inspect(q['id'], q.get('nearby', 'default'), int(q.get('nearby_offset', 0))))
            elif route.path == '/api/diagnostics':
                self.reply(data=lib.diagnostics(q['id']), headers={'Content-Disposition': 'attachment; filename="crap-covers-tag-layout.json"'})
            elif route.path == '/api/uploaded':
                self.reply(data=thumbnail(lib.uploaded(q['id'])), mime='image/png')
            elif route.path == '/api/artwork':
                data = lib.artwork(q['id'], q['art'])
                if q.get('download'):
                    from .tags import image_info
                    ext = {'JPEG': 'jpg', 'PNG': 'png', 'GIF': 'gif', 'WEBP': 'webp', 'BMP': 'bmp', 'TIFF': 'tiff', 'ICO': 'ico'}.get(image_info(data)['format'], 'bin')
                    self.reply(data=data, mime='application/octet-stream', headers={'Content-Disposition': 'attachment; filename="cover.'+ext+'"'})
                else:
                    self.reply(data=thumbnail(data), mime='image/png')
            elif route.path == '/api/job':
                self.reply(data=lib.job(q['id'], max(0, int(q.get('since', 0)))))
            elif route.path == '/api/history':
                self.reply(data={'items': lib.history(), 'directory': str(lib.backups_dir)})
            elif route.path == '/api/preferences':
                self.reply(data=lib.preferences())
            elif route.path == '/api/info':
                from . import __version__
                self.reply(data={'version': __version__, 'preferences_file': str(lib.data_dir.absolute() / 'preferences.json'), 'backup_dir': str(lib.backups_dir.absolute()), 'formats': ['MP3', 'Ogg Vorbis', 'Ogg Opus', 'M4A', 'FLAC', 'MPC'], 'limits': 'New images: JPEG/PNG, 20 MiB, 8192 px per side. Audio files: up to 1 GiB.'})
            else:
                paths = {'/': 'index.html', '/app.js': 'app.js', '/folders.js': 'folders.js',
                         '/workspace.js': 'workspace.js', '/style.css': 'style.css',
                         '/layout.css': 'layout.css', '/icon.svg': 'icon.svg',
                         '/brand-icon.png': 'brand-icon.png', '/brand-hero.png': 'brand-hero.png',
                         '/brand-wordmark.png': 'brand-wordmark.png', '/trappl-logo.png': 'trappl-logo.png'}
                name = paths.get(route.path)
                if not name:
                    self.reply(404, {'error': 'Not found.'})
                else:
                    mime = mimetypes.guess_type(name)[0] or 'application/octet-stream'
                    self.reply(data=(STATIC / name).read_bytes(), mime=mime + ('; charset=utf-8' if name.endswith(('.html', '.js', '.css', '.svg')) else ''))
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as exc:
            self.reply(400, {'error': str(exc)})

    def do_POST(self):
        if not self.authorized():
            return
        route = urlsplit(self.path)
        q = {k: v[0] for k, v in parse_qs(route.query).items()}
        try:
            length = int(self.headers.get('Content-Length', '0'))
            maximum = MAX_IMAGE if route.path == '/api/upload' else 8 * 1024 * 1024
            if length <= 0 or length > maximum:
                raise UnsafeFile('Request is empty or too large.')
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise UnsafeFile('Incomplete request.')
            lib = self.server.library
            if route.path == '/api/upload':
                result = lib.upload(raw, q.get('output', 'original'), int(q.get('max_edge', 0)), int(q.get('quality', 90)), int(q.get('rotation', 0)))
            else:
                body = json.loads(raw)
                if route.path == '/api/load':
                    result = lib.load(body.get('folder'), body.get('paths'), bool(body.get('recursive')), body.get('folder_selection'), body.get('tree_root'))
                elif route.path == '/api/reload':
                    result = lib.reload()
                elif route.path == '/api/folders/tree':
                    from .folders import folder_page
                    if body.get('refresh'):
                        lib.inventory.invalidate()
                    result = folder_page(body.get('root'), body.get('path', ''), body.get('offset', 0), body.get('limit', 250))
                elif route.path == '/api/artwork/status':
                    result = lib.artwork_status(body.get('ids'), body.get('root'), body.get('folders'))
                elif route.path == '/api/pick':
                    result = self.server.pick(body.get('mode', 'folder'), body.get('initial_dir'), body.get('purpose') != 'backup')
                elif route.path == '/api/restart':
                    if not self.server.picker_lock.acquire(False):
                        raise UnsafeFile('Complete or cancel the file dialog before restarting the workspace.')
                    try:
                        result = lib.restart_workspace()
                    finally:
                        self.server.picker_lock.release()
                elif route.path == '/api/backups/delete':
                    result = lib.delete_backups(body.get('ids'))
                elif route.path == '/api/backups/open':
                    result = lib.open_backup_folder()
                elif route.path == '/api/preferences':
                    result = lib.update_preferences(body)
                elif route.path == '/api/workspace':
                    result = lib.update_workspace(body)
                elif route.path == '/api/quit':
                    if self.server.picker_lock.locked():
                        raise UnsafeFile('Complete or cancel the file dialog before closing C.R.A.P. Covers.')
                    if lib.operation_lock.locked():
                        raise UnsafeFile('A batch is running. Stop it or wait for it to finish before closing C.R.A.P. Covers.')
                    self.reply(data={'ok': True})
                    threading.Timer(0.25, self.server.shutdown).start()
                    return
                elif route.path == '/api/jobs':
                    result = lib.start_job(body['operation'], body)
                elif route.path == '/api/cancel':
                    result = lib.cancel(body['id'])
                else:
                    raise UnsafeFile('Unknown endpoint.')
            self.reply(data=result)
        except Exception as exc:
            self.reply(400, {'error': str(exc)})
