"""Download exact GPL component sources with hashes verified against PyPI metadata."""
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent
COMPONENTS = [('mutagen','1.47.0'), ('pyinstaller','5.13.2'), ('pyinstaller','6.11.1'),
              ('pyinstaller-hooks-contrib','2023.10'), ('pyinstaller-hooks-contrib','2024.10')]


def prepare():
    output = ROOT / 'downloads/source-dependencies'
    output.mkdir(parents=True, exist_ok=True)
    from linux_release import EXPAT_VERSION, EXPAT_ARCHIVE, EXPAT_SHA256, EXPAT_URL
    expat = output / EXPAT_ARCHIVE
    if not expat.exists():
        with urlopen(EXPAT_URL, timeout=60) as response:
            expat.write_bytes(response.read())
    if hashlib.sha256(expat.read_bytes()).hexdigest() != EXPAT_SHA256:
        raise ValueError('Expat source checksum mismatch')
    manifest = [dict(component='expat', version=EXPAT_VERSION, file=EXPAT_ARCHIVE,
                     url=EXPAT_URL, sha256=EXPAT_SHA256)]
    for name, version in COMPONENTS:
        with urlopen('https://pypi.org/pypi/'+name+'/'+version+'/json', timeout=30) as response:
            metadata = json.load(response)
        source = next(entry for entry in metadata['urls'] if entry['packagetype'] == 'sdist')
        path = output / source['filename']
        if not path.is_file():
            with urlopen(source['url'], timeout=60) as response:
                path.write_bytes(response.read())
        checksum = hashlib.sha256(path.read_bytes()).hexdigest()
        if checksum != source['digests']['sha256']:
            raise ValueError('Source checksum mismatch: '+path.name)
        manifest.append({'component':name,'version':version,'file':path.name,'url':source['url'],'sha256':checksum})
    (output / 'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    (output / 'README.md').write_text('Exact upstream source distributions for Expat, Mutagen, both PyInstaller bootloader versions and their matching hook collections used in the Windows and Linux packages. '
        'Their original licenses and build instructions are inside each archive. Expat is pinned by SHA-256 from the upstream release. Python sources are checked against PyPI. '
        'Keep these archives, the application source, build scripts, LICENSE, and third-party notices accessible alongside distributed binaries. '
        'Application code is outside these archives in this repository; source-only publication does not require distributing installed Python dependencies.\n')
    print('Verified',len(manifest),'source archives.')


if __name__ == '__main__':
    prepare()
