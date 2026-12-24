"""Desktop helpers are host programs, even when Covers is frozen."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading


def desktop_env():
    env = os.environ.copy()
    if getattr(sys, 'frozen', False):
        # PyInstaller puts its own native libraries ahead of the system's.
        # Let host programs load matching versions of Fontconfig, Pango, etc.
        original = env.pop('LD_LIBRARY_PATH_ORIG', None)
        if original:
            env['LD_LIBRARY_PATH'] = original
        else:
            env.pop('LD_LIBRARY_PATH', None)
    return env


def open_target(target, browser=False):
    """Try another desktop opener only after a definite startup failure."""
    env = desktop_env()
    commands = [('xdg-open',), ('gio', 'open'), ('kde-open6',), ('kde-open5',)]
    if browser:
        commands += [('firefox',), ('chromium',), ('google-chrome',)]
    for command in commands:
        if not shutil.which(command[0]):
            continue
        try:
            process = subprocess.Popen([*command, str(target)], env=env, stdin=subprocess.DEVNULL,
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if process.wait(timeout=1) == 0:
                return True
        except subprocess.TimeoutExpired:
            # Some openers stay attached for the lifetime of the window.
            threading.Thread(target=process.wait, daemon=True).start()
            return True
        except OSError:
            continue
    return False


def _active_window(env):
    session = env.get('XDG_SESSION_TYPE', '').lower()
    if session == 'wayland' or (not session and env.get('WAYLAND_DISPLAY')):
        return None
    if not env.get('DISPLAY') or not shutil.which('xprop'):
        return None
    try:
        result = subprocess.run(['xprop', '-root', '_NET_ACTIVE_WINDOW'], env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                text=True, timeout=1, check=True)
        window = int(result.stdout.split()[-1], 16)
        return str(window) if window > 0 else None
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        return None


def _commands(mode, directory, icon, env):
    desktop = (env.get('XDG_CURRENT_DESKTOP') or env.get('XDG_SESSION_DESKTOP')
               or env.get('DESKTOP_SESSION', '')).lower()
    kde = 'kde' in desktop or 'plasma' in desktop
    parent = _active_window(env)
    attach = ['--attach', parent] if parent else []
    for helper in (('kdialog', 'zenity') if kde else ('zenity', 'kdialog')):
        if not shutil.which(helper):
            continue
        if helper == 'kdialog':
            args = [helper, '--title', 'C.R.A.P. Covers', '--icon', icon] + attach
            if mode == 'folder':
                yield args + ['--getexistingdirectory', directory]
            else:
                yield args + ['--getopenfilename', directory,
                              '*.mp3 *.ogg *.oga *.opus *.m4a *.flac *.mpc|Music files',
                              '--multiple', '--separate-output']
        else:
            title = 'Choose an album or collection' if mode == 'folder' else 'Choose music files'
            args = [helper, '--file-selection', '--title', title,
                    '--filename', directory.rstrip('/') + '/']
            args += ['--directory'] if mode == 'folder' else ['--multiple', '--separator=\n']
            # Keep Mint's X11 taskbar identity. GTK4/Wayland has no X11 parent.
            if parent or (env.get('DISPLAY') and not env.get('WAYLAND_DISPLAY')
                          and env.get('XDG_SESSION_TYPE', '').lower() != 'wayland'):
                yield args + ['--class=crapcovers', '--name=C.R.A.P. Covers',
                              '--modal', '--window-icon', icon] + attach
            yield args


def pick(mode, directory, icon_path, fallback):
    env = desktop_env()
    icon = 'crapcovers' if Path('/opt/crapcovers/icon.png').is_file() else str(icon_path or 'crapcovers')
    errors = []
    failed = set()
    for args in _commands(mode, directory, icon, env):
        if args[0] in failed:
            continue
        try:
            result = subprocess.run(args, env=env, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, text=True, check=False)
        except OSError as exc:
            failed.add(args[0])
            errors.append(str(exc))
            continue
        if result.returncode == 0:
            paths = [line for line in result.stdout.split('\n') if line]
            return {'folder': paths[0] if paths else ''} if mode == 'folder' else {'paths': paths}
        # Exit 1 means Cancel, including with unrelated GTK/Qt warnings.
        # Some versions also use 1 for an unsupported option or missing display.
        message = result.stderr.strip()
        option_error = any(word in message.lower() for word in (
            'unknown option', 'unrecognized option', 'option is not available', 'invalid option'))
        if not option_error:
            failed.add(args[0])
            if result.returncode == 1 and not any(word in message.lower() for word in (
                    'cannot open display', 'could not connect to display', 'symbol lookup error')):
                return {'folder': ''} if mode == 'folder' else {'paths': []}
        errors.append(args[0] + ': ' + (message[:240] or 'exit ' + str(result.returncode)))
    try:
        return fallback(mode, directory)
    except Exception as exc:
        if errors:
            raise RuntimeError(' / '.join(errors + ['Tk: ' + str(exc)])) from exc
        raise
