"""Build a native executable, or a Debian package, on the target OS."""
import argparse
import importlib.metadata
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from crapcovers import __version__
APP_SLUG = 'crapcovers'


def build(onefile=True, expat=None):
    if sys.platform.startswith('linux'):
        try:
            import tkinter  # noqa:F401
        except Exception as exc:
            raise SystemExit('Linux packaged builds require tkinter support in the build Python (install python3-tk / python3.12-tk).') from exc
    license_dir = ROOT/'build/licenses'
    if license_dir.exists():
        shutil.rmtree(str(license_dir))
    license_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(str(ROOT/'LICENSE'), str(license_dir/'CRAPCOVERS-GPL-3.txt'))
    shutil.copyfile(str(ROOT/'THIRD_PARTY_NOTICES.md'), str(license_dir/'THIRD_PARTY_NOTICES.md'))
    # Include licenses supplied by the installed runtime dependencies.
    for name in ('mutagen', 'Pillow', 'PyInstaller', 'pyinstaller-hooks-contrib', 'setuptools', 'packaging'):
        dist = importlib.metadata.distribution(name)
        for entry in dist.files or []:
            if 'license' in entry.name.lower() or entry.name.upper().startswith('COPYING'):
                source = Path(dist.locate_file(entry))
                if source.is_file():
                    shutil.copyfile(str(source), str(license_dir/(name+'-'+source.name)))
                    # Vendored components can have several LICENSE files with
                    # the same basename. Retain every original path as well.
                    target = license_dir/'python-packages'/name/str(entry).replace('../', '_parent_/')
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(str(source), str(target))
    for source in (ROOT/'licenses').rglob('*') if (ROOT/'licenses').is_dir() else []:
        if source.is_file():
            target = license_dir / source.relative_to(ROOT/'licenses')
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(str(source), str(target))
    (license_dir/'CORRESPONDING_SOURCE.md').write_text(
        'C.R.A.P. Covers is GPL-3.0-or-later; Mutagen is GPL-2.0-or-later, used under GPLv3-or-later. '
        'The exact application source, build scripts and pinned dependency versions accompany the release. '
        'Exact Mutagen and PyInstaller source archives (including bootloader build source and exceptions) '
        'are in downloads/source-dependencies in the matching publication bundle or repository. '
        'Keep those materials available alongside the binary; do not distribute only the executable and omit its source/notices.\n', encoding='utf-8')
    python_license = Path(sys.base_prefix)/'LICENSE.txt'
    if not python_license.is_file() and sys.platform.startswith('linux'):
        python_license = Path('/usr/share/doc/python%d.%d/copyright' % sys.version_info[:2])
    if python_license.is_file():
        shutil.copyfile(str(python_license), str(license_dir/'PYTHON-LICENSE.txt'))
    extras = []
    # Some standalone CPython builds locate Tcl via a runtime search path
    # PyInstaller's ELF scanner does not know. Bundle those native libraries.
    if sys.platform.startswith('linux'):
        for pattern in ('libtcl*.so', 'libtk*.so'):
            for binary in (Path(sys.base_prefix)/'lib').glob(pattern):
                extras.extend(['--add-binary', str(binary)+os.pathsep+'.'])
    args = [sys.executable, '-m', 'PyInstaller', '--noconfirm', '--clean', '--name', APP_SLUG, '--onefile' if onefile else '--onedir', '--paths', str(ROOT), '--collect-data', 'crapcovers', '--add-data', str(license_dir)+os.pathsep+'licenses', '--distpath', str(ROOT/('dist/standalone' if onefile else 'dist')), '--workpath', str(ROOT/'build/pyinstaller'), '--specpath', str(ROOT/'build'), str(ROOT/'scripts/frozen_entry.py')]
    if sys.platform == 'win32':
        extras += ['--windowed', '--exclude-module', 'tkinter']
        icon = ROOT / 'build' / f'{APP_SLUG}.ico'
        from PIL import Image
        Image.open(ROOT / 'assets' / 'icon.png').save(icon, format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
        extras += ['--icon', str(icon)]
        runtime = os.environ.get('CRAPCOVERS_UCRT_DIR')
        if not runtime:
            from prepare_windows_runtime import prepare
            runtime = prepare()
        if not (Path(runtime)/'ucrtbase.dll').is_file():
            raise SystemExit('Windows builds require the Microsoft UCRT redistributable DLLs.')
        if runtime:
            for document in Path(runtime).iterdir():
                if document.is_file() and document.suffix.lower() != '.dll':
                    shutil.copyfile(str(document), str(license_dir/document.name))
            for binary in Path(runtime).glob('*.dll'):
                extras += ['--add-binary', str(binary)+os.pathsep+'.']
    args[3:3] = extras
    subprocess.run(args, cwd=str(ROOT), check=True)
    result = ROOT/('dist/standalone' if onefile else 'dist')/(f'{APP_SLUG}.exe' if sys.platform=='win32' and onefile else APP_SLUG)
    if sys.platform.startswith('linux'):
        from collect_native_notices import collect
        if onefile:
            from PyInstaller.archive.readers import CArchiveReader
            probe = ROOT/'build/native-license-probe'
            if probe.exists():
                shutil.rmtree(str(probe))
            probe.mkdir(parents=True)
            archive = CArchiveReader(str(result))
            for name in archive.toc:
                if '.so' in Path(name).name:
                    target = probe/name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(archive.extract(name))
            collect(probe, license_dir)
            subprocess.run(args, cwd=str(ROOT), check=True)
        else:
            if expat:
                destination = result/'_internal/libexpat.so.1'
                if not destination.is_file() or destination.is_symlink():
                    raise RuntimeError('Expected a bundled libexpat.so.1')
                shutil.copyfile(expat, destination)
            collect(result, license_dir, expat=expat)
            shutil.copytree(str(license_dir), str(result/'_internal/licenses'), dirs_exist_ok=True)
    return result


def deb(all_formats=False):
    if not sys.platform.startswith('linux') or not shutil.which('dpkg-deb'):
        raise SystemExit('Build Debian packages on Debian/Ubuntu with dpkg-deb installed.')
    arch = subprocess.check_output(['dpkg', '--print-architecture'], text=True).strip()
    from linux_release import compatible_expat
    output = build(onefile=False, expat=compatible_expat())
    return package_linux(output, arch, all_formats)


def package_linux(output, arch, all_formats=False):
    from linux_release import FLOOR, arch_recipe, portable, rpm, verify_runtime
    verify_runtime(output, arch)
    stage = ROOT/'build/deb'
    if stage.exists():
        shutil.rmtree(str(stage))
    target=stage/f'opt/{APP_SLUG}'
    shutil.copytree(str(output), str(target))
    shutil.copyfile(str(ROOT/'assets/icon.png'),str(target/'icon.png'))
    control=stage/'DEBIAN';control.mkdir(parents=True)
    size=sum(p.stat().st_size for p in target.rglob('*') if p.is_file())//1024
    # PackageKit installs Recommends by default. Missing optional desktop
    # helpers would make a local .deb require a network connection.
    (control/'control').write_text(f"""Package: {APP_SLUG}
Version: {__version__}
Section: sound
Priority: optional
Architecture: {arch}
Maintainer: C.R.A.P. Covers local build <noreply@localhost>
Depends: libc6 (>= {FLOOR}), libzstd1, zlib1g, libxcb1
Suggests: xdg-utils, libx11-6, x11-utils
Installed-Size: {size}
Description: Offline album artwork manager
 Private local browser interface for inspecting and safely changing cover art.
""", encoding='utf-8')
    applications=stage/'usr/share/applications';applications.mkdir(parents=True)
    (applications/f'{APP_SLUG}.desktop').write_text('[Desktop Entry]\nType=Application\nName=C.R.A.P. Covers\nComment=Offline album artwork manager\nExec=/opt/'+APP_SLUG+'/'+APP_SLUG+'\nIcon=/opt/'+APP_SLUG+'/icon.png\nTerminal=false\nStartupNotify=true\nCategories=AudioVideo;Audio;\n', encoding='utf-8')
    icons=stage/'usr/share/icons/hicolor/scalable/apps';icons.mkdir(parents=True)
    shutil.copyfile(str(ROOT/'crapcovers/static/icon.svg'),str(icons/f'{APP_SLUG}.svg'))
    icons_png=stage/'usr/share/icons/hicolor/256x256/apps';icons_png.mkdir(parents=True)
    shutil.copyfile(str(ROOT/'assets/icon.png'),str(icons_png/f'{APP_SLUG}.png'))
    docs=stage/f'usr/share/doc/{APP_SLUG}';docs.mkdir(parents=True)
    shutil.copyfile(str(ROOT/'LICENSE'),str(docs/'copyright'))
    shutil.copyfile(str(ROOT/'README.md'),str(docs/'README.md'))
    package=ROOT/'dist'/(APP_SLUG+'_'+__version__+'_'+arch+'.deb')
    # Package permissions must be independent of the builder's restrictive umask.
    for path in [stage]+list(stage.rglob('*')):
        path.chmod(0o755 if path.is_dir() or path.stat().st_mode & 0o111 else 0o644)
    subprocess.run(['dpkg-deb','--root-owner-group','--build',str(stage),str(package)],check=True)
    if all_formats:
        if arch == 'amd64':
            print('Built:', arch_recipe(package, __version__))
        print('Built:', portable(stage, __version__, arch))
        print('Built:', rpm(stage, __version__, arch))
    return package


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--deb', action='store_true')
    parser.add_argument('--linux', action='store_true', help='Build DEB, RPM and portable tar.gz from one runtime')
    args=parser.parse_args()
    result=deb(args.linux) if args.deb or args.linux else build()
    print('Built:',result)
