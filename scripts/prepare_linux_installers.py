"""Wrap the existing Linux release packages for offline desktop installation."""
import base64
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from crapcovers import __version__ as VERSION

PACKAGES = {
    'Pi-arm64': f'crapcovers_{VERSION}_arm64.deb',
    'Debian-amd64': f'crapcovers_{VERSION}_amd64.deb',
    'Fedora-x86_64': f'crapcovers-{VERSION}-1.x86_64.rpm',
    'Arch-x86_64': f'crapcovers-{VERSION}-1-x86_64.pkg.tar.zst',
}
COMPANION = 'Install-Covers.sh'


def render(downloads, target=None):
    """With a target, embed just that package. Otherwise pin the sibling files."""
    template = Path(__file__).with_name('linux_installer.sh.in').read_text(encoding='utf-8')
    cases = []
    payload = b''
    for platform, name in PACKAGES.items():
        if target and target != platform:
            continue
        path = downloads / name
        if not target and not path.is_file():
            continue
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        cases.append(f'    {platform}) name={name} digest={digest} ;;')
        if target:
            # Keep the entire download a text script, even to file managers.
            payload = b'# COVERS_PACKAGE\n#' + base64.encodebytes(data).rstrip().replace(b'\n', b'\n#') + b'\n'
    if not cases:
        raise ValueError('Build the Linux packages first.')
    template = (template.replace('@VERSION@', VERSION)
                .replace('@TARGET@', target or '')
                .replace('@PACKAGES@', '\n'.join(cases)))
    return template.encode('utf-8') + payload


def prepare(downloads=ROOT / 'downloads', output=ROOT / 'dist/installers'):
    output.mkdir(parents=True, exist_ok=True)
    checksums = []
    for target in PACKAGES:
        file = output / f'Install-Covers-{VERSION}-{target}.sh'
        data = render(downloads, target)
        file.write_bytes(data)
        file.chmod(0o755)
        checksums.append(f'{hashlib.sha256(data).hexdigest()}  {file.name}\n')
    (output / 'INSTALLER-SHA256SUMS.txt').write_bytes(''.join(checksums).encode('ascii'))
    companion = downloads / COMPANION
    companion.write_bytes(render(downloads))
    companion.chmod(0o755)
    print(f'Created {companion} and standalone installers in {output}')


if __name__ == '__main__':
    prepare()
