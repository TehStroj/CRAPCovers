import argparse
import json
import signal
import shutil
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path


def _dialog_initial_dir(initial_dir):
    if not isinstance(initial_dir, str) or not initial_dir or '\0' in initial_dir:
        return str(Path.home())
    candidate = Path(initial_dir).expanduser()
    if candidate.is_file():
        candidate = candidate.parent
    try:
        return str(candidate.resolve(strict=True))
    except OSError:
        return str(Path.home())


def _picker_icon():
    app_dir = Path(__file__).resolve().parent
    return next((candidate for candidate in (
        app_dir / 'static' / 'brand-icon.png',
        app_dir.parent.parent / 'assets' / 'icon.png',
        Path('/opt/crapcovers/icon.png'),
    ) if candidate.is_file()), None)


def _linux_native_picker(mode, initial_dir):
    directory = _dialog_initial_dir(initial_dir)
    icon_path = _picker_icon()
    window_icon = str(icon_path) if icon_path else 'crapcovers'
    icon_name = 'crapcovers'
    icon_token = icon_name if Path('/opt/crapcovers/icon.png').is_file() else window_icon
    active_window = ''
    if shutil.which('xprop'):
        completed = subprocess.run(['xprop', '-root', '_NET_ACTIVE_WINDOW'], stdout=subprocess.PIPE,
                                   stderr=subprocess.DEVNULL, text=True, check=False)
        if completed.returncode == 0:
            parts = completed.stdout.strip().rsplit(' ', 1)
            if parts and parts[-1].startswith('0x') and parts[-1] != '0x0':
                try:
                    active_window = str(int(parts[-1], 16))
                except ValueError:
                    active_window = ''
    if shutil.which('zenity'):
        title = 'Choose an album or collection' if mode == 'folder' else 'Choose music files'
        args = ['zenity', '--class=crapcovers', '--name=C.R.A.P. Covers', '--file-selection',
                '--title', title, '--filename', directory.rstrip('/') + '/', '--modal',
                '--window-icon', icon_token]
        if active_window:
            args += ['--attach', active_window]
        if mode == 'folder':
            args.append('--directory')
        else:
            args += ['--multiple', '--separator=\n']
        completed = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False)
        if completed.returncode == 1:
            return {'folder': ''} if mode == 'folder' else {'paths': []}
        if completed.returncode:
            message = completed.stderr.strip() or 'Native picker unavailable.'
            raise RuntimeError(message)
        lines = [line for line in completed.stdout.splitlines() if line.strip()]
        if mode == 'folder':
            return {'folder': lines[0] if lines else ''}
        return {'paths': lines}
    if shutil.which('kdialog'):
        if mode == 'folder':
            args = ['kdialog', '--title', 'C.R.A.P. Covers', '--icon', icon_token, '--getexistingdirectory', directory]
        else:
            args = ['kdialog', '--title', 'C.R.A.P. Covers', '--icon', icon_token, '--getopenfilename', directory, '*.mp3 *.ogg *.oga *.opus *.m4a *.flac *.mpc|Music files', '--multiple', '--separate-output']
        if active_window:
            args += ['--attach', active_window]
        completed = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False)
        if completed.returncode in (0, 1):
            lines = [line for line in completed.stdout.splitlines() if line.strip()]
            if mode == 'folder':
                return {'folder': lines[0] if lines else ''}
            return {'paths': lines}
        message = completed.stderr.strip() or 'Native picker unavailable.'
        raise RuntimeError(message)
    return None


def picker(mode, initial_dir=None):
    if sys.platform == 'win32':
        from .windows_picker import pick
        result = pick(mode, initial_dir)
    else:
        if sys.platform.startswith('linux'):
            native = _linux_native_picker(mode, initial_dir)
            if native is not None:
                return native
        import tkinter as tk
        from tkinter import filedialog
        icon_path = _picker_icon()
        root = tk.Tk()
        if icon_path and icon_path.is_file():
            image = tk.PhotoImage(file=str(icon_path))
            root.iconphoto(True, image)
            root._icon_image = image
        root.withdraw()
        root.deiconify()
        root.lift()
        root.attributes('-topmost', True)
        root.update_idletasks()
        root.after(100, lambda: root.attributes('-topmost', False))
        root.focus_force()
        root.withdraw()
        directory = _dialog_initial_dir(initial_dir)
        if mode == 'files':
            paths = filedialog.askopenfilenames(parent=root, initialdir=directory, title='Choose music files', filetypes=[('Music files', '*.mp3 *.ogg *.oga *.opus *.m4a *.flac *.mpc'), ('All files', '*')])
            result = {'paths': list(paths)}
        else:
            result = {'folder': filedialog.askdirectory(parent=root, initialdir=directory, title='Choose an album or collection', mustexist=True)}
        root.destroy()
    return result


def main():
    parser = argparse.ArgumentParser(description='C.R.A.P. Covers — offline album artwork manager')
    parser.add_argument('--port', type=int, default=0, help='Loopback port (default: automatic)')
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--data-dir', help='Backup and application data directory')
    parser.add_argument('--folder', help='Open a music folder at startup')
    parser.add_argument('--pick', choices=('folder', 'files'), help=argparse.SUPPRESS)
    parser.add_argument('--session-output', help=argparse.SUPPRESS)
    parser.add_argument('--pick-output', help=argparse.SUPPRESS)
    parser.add_argument('--initial-dir', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.pick:
        try:
            result = picker(args.pick, args.initial_dir)
        except Exception as exc:
            result = {'error': str(exc)}
        if args.pick_output:
            from pathlib import Path
            Path(args.pick_output).write_text(json.dumps(result, ensure_ascii=False), encoding='utf-8')
        elif sys.stdout is not None:
            sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
        return
    from .server import LocalServer
    server = LocalServer(args.port, args.data_dir)
    if args.folder:
        server.library.load(folder=args.folder)
    if args.session_output:
        from pathlib import Path
        Path(args.session_output).write_text(server.url, encoding='utf-8')
    if sys.stdout is not None:
        print('C.R.A.P. Covers is running locally. Open this session URL:', flush=True)
        print(server.url, flush=True)
        print('Keep this process running. Press Ctrl+C to stop.', flush=True)
    if not args.no_browser:
        threading.Timer(0.5, lambda: webbrowser.open(server.url)).start()
    try:
        server.serve_forever(poll_interval=0.3)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
