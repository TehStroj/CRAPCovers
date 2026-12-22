"""Fetch Microsoft's redistributable UCRT, preserving TLS and catalog checksums.

Build-time only. The resulting EXE has no network/install dependency.
"""
import base64
import hashlib
import json
from pathlib import Path
import shutil
import struct
from urllib.request import urlopen
import zipfile

SDK_VERSION = '10.0.19041.5'
SDK_ID = 'microsoft.windows.sdk.cpp'
ROOT = Path(__file__).resolve().parent.parent


def prepare(architecture=None):
    architecture = architecture or ('x64' if struct.calcsize('P') == 8 else 'x86')
    if architecture not in ('x86', 'x64'):
        raise ValueError('Only x86 and x64 Windows builds are supported.')
    cache = ROOT/'build/windows'
    cache.mkdir(parents=True, exist_ok=True)
    base = 'https://api.nuget.org/v3/'
    with urlopen(base+'registration5-semver1/'+SDK_ID+'/'+SDK_VERSION+'.json', timeout=60) as response:
        registration = json.load(response)
    catalog_url = registration['catalogEntry']
    if not catalog_url.startswith(base+'catalog0/'):
        raise ValueError('Unexpected NuGet catalog origin.')
    with urlopen(catalog_url, timeout=60) as response:
        catalog = json.load(response)
    if catalog['id'].lower() != SDK_ID or catalog['version'] != SDK_VERSION or catalog['packageHashAlgorithm'] != 'SHA512':
        raise ValueError('Unexpected SDK identity or hash algorithm.')
    archive = cache/('windows-sdk.'+SDK_VERSION+'.nupkg')
    if not archive.exists():
        temporary = archive.with_suffix('.download')
        try:
            with urlopen(base+'flatcontainer/'+SDK_ID+'/'+SDK_VERSION+'/'+SDK_ID+'.'+SDK_VERSION+'.nupkg', timeout=120) as response, temporary.open('wb') as target:
                shutil.copyfileobj(response, target)
            temporary.replace(archive)
        finally:
            if temporary.exists():
                temporary.unlink()
    actual = base64.b64encode(hashlib.sha512(archive.read_bytes()).digest()).decode('ascii')
    if actual != catalog['packageHash']:
        raise ValueError('Microsoft SDK SHA-512 verification failed; remove the corrupt build cache before retrying.')
    destination = cache/('ucrt-'+architecture)
    destination.mkdir(parents=True, exist_ok=True)
    prefix = 'c/Redist/10.0.19041.0/ucrt/DLLs/'+architecture+'/'
    with zipfile.ZipFile(archive) as package:
        for entry in package.namelist():
            if entry.startswith(prefix) and entry.endswith('.dll'):
                (destination/Path(entry).name).write_bytes(package.read(entry))
            elif entry.lower().endswith('.nuspec'):
                (destination/'MICROSOFT-SDK-PACKAGE.nuspec').write_bytes(package.read(entry))
    if not (destination/'ucrtbase.dll').is_file():
        raise ValueError('The SDK contained no UCRT for this architecture.')
    (destination/'MICROSOFT-UCRT-NOTICE.txt').write_text(
        'Microsoft Universal C Runtime, unmodified redistributable DLLs from Microsoft.Windows.SDK.CPP '+SDK_VERSION+'\n'
        'Copyright Microsoft Corporation. All rights reserved.\n'
        'Package: https://www.nuget.org/packages/Microsoft.Windows.SDK.CPP/'+SDK_VERSION+'\n'
        'License terms linked by the original package: https://aka.ms/WinSDKLicenseURL\n'
        'SDK package SHA-512 (base64): '+actual+'\n', encoding='utf-8')
    return destination


if __name__ == '__main__':
    print(prepare())
