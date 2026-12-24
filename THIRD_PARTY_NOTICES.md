# Dependencies and licensing

C.R.A.P. Covers source is **GPL-3.0-or-later**; see LICENSE. Mutagen is GPL-2.0-or-later and is used with the GPLv3-or-later option.

No proprietary music APIs, Gracenote data, remote artwork services, external fonts or frontend libraries are included. The application fetches nothing at runtime and bundles no audio encoder. FFmpeg generates/decodes disposable test media only.

## Runtime

- **Mutagen 1.47.0**, GPL-2.0-or-later: https://github.com/quodlibet/mutagen . Its COPYING is included in each executable; exact source is in `downloads/source-dependencies`.
- **Pillow 10.4.0** (Linux/current Python) / **9.5.0** (Windows/Python 3.8), HPND and third-party imaging-library licenses: https://github.com/python-pillow/Pillow . The complete wheel LICENSE, including its native-library notices, is bundled.
- **CPython**, PSF license and included third-party notices: https://docs.python.org/3/license.html . Windows uses 3.8.10; the Debian build uses the exact 3.11 package recorded by its native manifest.
- **Expat 2.11.0** in Linux packages, MIT license. The pinned source is from [the upstream release](https://github.com/libexpat/libexpat/releases/tag/R_2_11_0). The native manifest records the source and binary hashes. See `_internal/licenses/native-linux/expat-COPYING.txt` for the license.
- **Linux native libraries:** the directory build and packages contain full copyright notices for the exact Debian packages used, referenced common-license texts, and `licenses/native-linux/manifest.json` with binary hashes, versions and source-package identities. This covers Tcl/Tk, BLT, X11/Xau/Xdmcp/Xext/Xft/Xrender/Xss, Brotli, libbsd/libmd, bzip2, OpenSSL, Expat, libffi, Fontconfig, FreeType, liblzma, libpng, libuuid, zlib and libpython as actually detected. Wheel-supplied JPEG, LCMS, TIFF, WebP, OpenJPEG, XCB and other imaging dependencies are identified separately under Pillow's notices. File-specific upstream licenses apply; build-tool GPL notices in a source package do not automatically apply to its permissively licensed runtime library.
- **FreeType:** used under the FreeType License (FTL) option. Portions of this software are copyright The FreeType Project (www.freetype.org). All rights reserved.
- **Microsoft Windows runtimes:** unmodified UCRT redistributable DLLs from `Microsoft.Windows.SDK.CPP 10.0.19041.5`, and CPython's Visual C++ runtime. These retain Microsoft terms, not the C.R.A.P. Covers GPL. Original package metadata, runtime notice and SDK checksum are embedded. See `licenses/WINDOWS-RUNTIME-STATUS.md` for the applicable conditions.
- The operating system and installed browser are separate software, not included in the app.

## Build, tests and fixtures

- **PyInstaller 5.13.2 / 6.11.1**, GPL-2.0-or-later with its bootloader exception: https://pyinstaller.org/en/stable/license.html . The exception permits bundled applications under their own license. Its license is embedded and exact source archives, including bootloader build source, accompany publication bundles.
- PyInstaller hook collections 2024.10 retain their original license/exception notices and exact source alongside the bootloader. Frozen `pkg_resources`/packaging helpers retain setuptools and packaging/vendor licenses, collected with their original paths to avoid overwriting notices with the same basename.
- pytest: MIT; optional Playwright: Apache-2.0. These tools are not bundled into the application.
- `tests/fixtures/click.mpc` and `covr-with-name.m4a` are tiny upstream Mutagen fixtures; original GPL terms are retained in `tests/fixtures/MUTAGEN-LICENSE`. The M4A fixture has two 2×2 pixel covers; the MPC fixture is a short click. Application packages exclude tests. Other audio and screenshots use generated test data.

## Distribution

Retain LICENSE, this file, component notices and the matching source/build materials. Exact GPL dependency source archives and verified provenance are supplied in `downloads/source-dependencies`.
