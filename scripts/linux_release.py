"""Build the common Linux runtime, verify its ABI and wrap it for each desktop."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
EXPAT_VERSION = '2.11.0'
EXPAT_SHA256 = '61e7614b602201c28a189dafee78f5bceaee192bbde46a930752ff09cf5542fa'
EXPAT_ARCHIVE = 'expat-' + EXPAT_VERSION + '.tar.xz'
EXPAT_URL = ('https://github.com/libexpat/libexpat/releases/download/R_' +
             EXPAT_VERSION.replace('.', '_') + '/' + EXPAT_ARCHIVE)
FLOOR = '2.35'
ARCHITECTURES = {'amd64': ('x86_64', 'Advanced Micro Devices X86-64'),
                 'arm64': ('aarch64', 'AArch64')}


def compatible_expat():
    # Build the same verified source on Bookworm amd64 and arm64. Expat's
    # supported getrandom backend needs no symbols introduced with glibc 2.36.
    archive = ROOT/'downloads/source-dependencies'/EXPAT_ARCHIVE
    if not archive.exists() or hashlib.sha256(archive.read_bytes()).hexdigest() != EXPAT_SHA256:
        raise ValueError('Missing or incorrect Expat archive. Run scripts/prepare_source_dependencies.py.')
    out = ROOT/'build/expat'
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    subprocess.run(['tar', '-xf', str(archive), '--strip-components=1', '-C', str(out)], check=True)
    build = out/'build'
    subprocess.run(['cmake', '-S', str(out), '-B', str(build), '-DCMAKE_BUILD_TYPE=Release',
                    '-DEXPAT_SHARED_LIBS=ON', '-DEXPAT_BUILD_TESTS=OFF', '-DEXPAT_BUILD_TOOLS=OFF',
                    '-DEXPAT_BUILD_EXAMPLES=OFF', '-DEXPAT_BUILD_DOCS=OFF',
                    '-DEXPAT_WITH_ARC4RANDOM=OFF', '-DEXPAT_WITH_ARC4RANDOM_BUF=OFF',
                    '-DEXPAT_WITH_GETRANDOM=ON', '-DEXPAT_DEV_URANDOM=ON'], check=True)
    subprocess.run(['cmake', '--build', str(build), '--parallel', '2'], check=True)
    binary = next(build.rglob('libexpat.so.1'))
    symbols = subprocess.check_output(['readelf', '-Ws', str(binary)], text=True)
    if 'getrandom@GLIBC_' not in symbols or 'arc4random' in symbols:
        raise ValueError('Expat did not select the expected Linux getrandom backend.')
    return binary


def verify_runtime(bundle, arch):
    machine = ARCHITECTURES[arch][1]
    count = 0
    for path in bundle.rglob('*'):
        if not path.is_file() or path.is_symlink():
            continue
        with path.open('rb') as binary:
            if binary.read(4) != b'\x7fELF':
                continue
        count += 1
        elf = subprocess.check_output(['readelf', '-W', '-h', '-V', '-d', str(path)],
                                      env=dict(os.environ, LC_ALL='C'), text=True)
        if not re.search(r'Machine:\s+' + re.escape(machine) + r'\s*$', elf, re.M):
            raise ValueError('Unexpected machine in '+str(path))
        versions = re.findall(r'Name: GLIBC_([0-9.]+)', elf)
        if ('(RELR)' in elf or 'GLIBC_ABI_DT_RELR' in elf or
                any(tuple(map(int, v.split('.'))) > tuple(map(int, FLOOR.split('.'))) for v in versions)):
            raise ValueError('Incompatible glibc requirements in '+str(path))
    if not count:
        raise ValueError('Empty Linux runtime')
    print('Checked', count, 'ELF files for', arch, 'and glibc', FLOOR)


def portable(stage, version, arch):
    name = 'crapcovers-' + version + '-linux-' + ARCHITECTURES[arch][0]
    archive = ROOT/'dist'/(name+'.tar.gz')

    def metadata(entry):
        entry.uid = entry.gid = 0
        entry.uname = entry.gname = 'root'
        return entry

    with tarfile.open(archive, 'w:gz') as tar:
        tar.add(stage/'opt/crapcovers', arcname=name, filter=metadata)
    return archive


def rpm(stage, version, arch):
    # The payload is already frozen, licensed and checked. Do not rewrite
    # RPATHs, strip binaries or infer dependencies on libraries we ship.
    with tempfile.TemporaryDirectory(prefix='crapcovers-rpm-') as tmp:
        spec = Path(tmp)/'crapcovers.spec'
        spec.write_text(f"""%global __os_install_post %{{nil}}
%global debug_package %{{nil}}
%global _build_id_links none
Name: crapcovers
Version: {version}
Release: 1
Summary: Local album artwork manager
License: GPL-3.0-or-later
URL: https://github.com/TehStroj/CRAPCovers
AutoReqProv: no
Requires: glibc >= {FLOOR}, libz.so.1()(64bit), libzstd.so.1()(64bit)
Recommends: xdg-utils, libxcb.so.1()(64bit)
%description
Inspect and edit embedded album covers offline, with verified writes and backups.
%install
mkdir -p "%{{buildroot}}"
cp -a "$COVERS_STAGE/opt" "$COVERS_STAGE/usr" "%{{buildroot}}/"
%files
/opt/crapcovers
/usr/share/applications/crapcovers.desktop
/usr/share/icons/hicolor/*/apps/crapcovers.*
/usr/share/doc/crapcovers
""", encoding='utf-8')
        subprocess.run(['rpmbuild', '-bb', '--define', '_topdir '+tmp, '--target',
                        ARCHITECTURES[arch][0], str(spec)], env=dict(os.environ, COVERS_STAGE=str(stage)),
                       check=True)
        result = next((Path(tmp)/'RPMS').rglob('*.rpm'))
        return Path(shutil.copyfile(result, ROOT/'dist'/result.name))


def arch_recipe(package, version):
    """Ship the exact same files through pacman, including icons and .desktop."""
    checksum = hashlib.sha256(package.read_bytes()).hexdigest()
    recipe = package.parent/'PKGBUILD'
    recipe.write_text(f"""pkgname=crapcovers
pkgver={version}
pkgrel=1
pkgdesc='Local album artwork manager'
arch=('x86_64')
url='https://github.com/TehStroj/CRAPCovers'
license=('GPL-3.0-or-later')
depends=('glibc>={FLOOR}' 'zlib' 'zstd')
optdepends=('kdialog: KDE file chooser' 'zenity: GTK file chooser'
            'libxcb: X11 or XWayland for the Tk fallback' 'xdg-utils: open the default browser and file manager')
options=('!strip' '!debug')
source=('{package.name}')
noextract=('{package.name}')
sha256sums=('{checksum}')

package() {{
    bsdtar -xOf "$srcdir/{package.name}" 'data.tar.*' | bsdtar -xf - -C "$pkgdir"
    test -x "$pkgdir/opt/crapcovers/crapcovers"
}}
""", encoding='utf-8')
    return recipe
