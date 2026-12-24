"""Attach exact Debian/Pillow/Python notices to a frozen Linux directory build."""
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import sysconfig


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect(bundle, output, expat=None):
    bundle, output = Path(bundle), Path(output)
    destination = output / 'native-linux'
    destination.mkdir(parents=True, exist_ok=True)
    candidates = {}
    for root in ('/usr/lib', '/usr/local/lib'):
        for directory, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in ('node_modules', '__pycache__', 'locale', 'gcc', 'jvm')]
            for name in files:
                if '.so' in name:
                    candidates.setdefault(name, []).append(Path(directory) / name)
    pillow = importlib.metadata.distribution('Pillow')
    pillow_files = {}
    for entry in pillow.files or []:
        path = Path(pillow.locate_file(entry))
        if path.is_file() and '.so' in path.name:
            pillow_files.setdefault(path.name, []).append(path)
    python_extensions = Path(sysconfig.get_path('stdlib')) / 'lib-dynload'
    manifest, packages = [], {}
    for binary in sorted(p for p in bundle.rglob('*') if p.is_file() and '.so' in p.name):
        checksum = sha256(binary)
        record = {'file': str(binary.relative_to(bundle)), 'sha256': checksum}
        if expat and binary.name == 'libexpat.so.1':
            from linux_release import EXPAT_VERSION, EXPAT_SHA256, EXPAT_URL
            if sha256(expat) != checksum:
                raise RuntimeError('Unexpected Expat binary')
            shutil.copyfile(Path(__file__).resolve().parents[1]/'build/expat/COPYING', destination/'expat-COPYING.txt')
            record.update(component='Expat', version=EXPAT_VERSION, source_url=EXPAT_URL,
                          source_sha256=EXPAT_SHA256, notices='native-linux/expat-COPYING.txt')
        elif any(sha256(path) == checksum for path in pillow_files.get(binary.name, [])):
            record.update(component='Pillow '+pillow.version+' and its wheel libraries', notices='Pillow-LICENSE')
        elif (python_extensions / binary.name).is_file() and sha256(python_extensions / binary.name) == checksum:
            record.update(component='CPython '+sys.version.split()[0], notices='PYTHON-LICENSE.txt')
        else:
            owner = None
            for path in candidates.get(binary.name, []):
                if sha256(path) != checksum:
                    continue
                for query in dict.fromkeys([str(path), str(path.resolve()), str(path).replace('/usr/lib/', '/lib/')]):
                    result = subprocess.run(['dpkg-query', '-S', query], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
                    if result.returncode == 0:
                        owner = result.stdout.split(': ', 1)[0].strip()
                        break
                if owner:
                    break
            if not owner:
                raise RuntimeError('No verified license provenance for '+record['file'])
            fields = subprocess.check_output(['dpkg-query', '-W', '-f=${binary:Package}\t${Version}\t${source:Package}\t${source:Version}', owner], text=True).split('\t')
            package = fields[0].split(':')[0]
            copyright_file = Path('/usr/share/doc') / package / 'copyright'
            if not copyright_file.is_file():
                raise RuntimeError('Missing Debian copyright for '+owner)
            target = destination / (package+'-copyright.txt')
            shutil.copyfile(str(copyright_file), str(target))
            text = copyright_file.read_text(errors='replace')
            for name in set(re.findall(r'common-licenses/([A-Za-z0-9.+-]+)', text)):
                source = Path('/usr/share/common-licenses') / name.rstrip('.')
                if source.is_file():
                    shutil.copyfile(str(source), str(destination / ('LICENSE-'+source.name+'.txt')))
            record.update(component=fields[0], version=fields[1], source_package=fields[2], source_version=fields[3], notices='native-linux/'+target.name)
            packages[fields[0]] = fields[1:]
        manifest.append(record)
    (destination / 'manifest.json').write_text(json.dumps({'schema':1, 'libraries':manifest}, indent=2)+'\n')
    (destination / 'README.md').write_text(
        'These are the copyright files for bundled Debian libraries and the source-built Expat library when present. '
        'The manifest records their hashes and package/source versions. Pillow wheel libraries are covered by Pillow-LICENSE; '
        'CPython extensions by PYTHON-LICENSE.txt. Full referenced common-license texts are copied here as well. '
        'File-specific licenses apply: GPL/LGPL notices for build tools elsewhere in an upstream source package do not automatically license every runtime library under GPL/LGPL.\n\n'
        'FreeType is used under the FreeType License (FTL) option. Portions of this software are copyright The FreeType Project (www.freetype.org). All rights reserved.\n')
    print('Collected native notices for',len(manifest),'libraries from',len(packages),'Debian packages.')
    return destination


if __name__ == '__main__':
    collect(Path(sys.argv[1]), Path(sys.argv[2]))
