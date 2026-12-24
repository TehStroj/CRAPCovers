import argparse
import json
import signal
import shutil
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


def picker(mode, initial_dir=None):
    if sys.platform == 'win32':
        from .windows_picker import pick
        return pick(mode, initial_dir)
    directory = _dialog_initial_dir(initial_dir)
    if sys.platform.startswith('linux'):
        from .linux_desktop import pick
        return pick(mode, directory, _picker_icon(), _tk_picker)
    return _tk_picker(mode, directory)


def _tk_picker(mode, directory):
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
    if mode == 'files':
        paths = filedialog.askopenfilenames(parent=root, initialdir=directory, title='Choose music files', filetypes=[('Music files', '*.mp3 *.ogg *.oga *.opus *.m4a *.flac *.mpc'), ('All files', '*')])
        result = {'paths': list(paths)}
    else:
        result = {'folder': filedialog.askdirectory(parent=root, initialdir=directory, title='Choose an album or collection', mustexist=True)}
    root.destroy()
    return result


def launch_browser(url):
    if sys.platform.startswith('linux'):
        from .linux_desktop import open_target
        if not open_target(url, browser=True) and sys.stdout is not None:
            print('Could not launch the browser. Open the local session URL above.', flush=True)
    else:
        webbrowser.open(url)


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
        threading.Timer(0.5, launch_browser, args=(server.url,)).start()
    try:
        server.serve_forever(poll_interval=0.3)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
