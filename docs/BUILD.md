# Build C.R.A.P. Covers

Start with the [source setup](../README.md#run-from-source) and install `requirements-build.txt` in the active environment. Build on the target operating system and architecture. Use CPython 3.8.10 x64 on Windows for the Windows 7 compatibility build. Run `python scripts/build.py` for the standalone executable.

For Linux packages use Debian 12 with Python 3.11 for the target architecture. Install `python3-venv python3-tk libpython3.11 binutils dpkg-dev build-essential cmake file xz-utils` and add `rpm` for a multi-format build. The complete repository includes the [dependency sources](../downloads/source-dependencies). With just the Python source ZIP, fetch them using `python scripts/prepare_source_dependencies.py` first.

- Run `python scripts/build.py --deb` for amd64 or arm64. This builds the pinned Expat with the Linux getrandom backend and checks the runtime for architecture, glibc 2.35 compatibility and packed relocations.
- For all x86-64 formats run `python scripts/build.py --linux`. On Arch Linux with base-devel, put the resulting PKGBUILD beside the matching DEB in an empty directory and run `makepkg` as a regular user.
- To create offline installers, place all four native packages in `downloads/` and run `python scripts/prepare_linux_installers.py`. The standalone files appear in `dist/installers/`. The helper for side-by-side installation is written to `downloads/Install-Covers.sh`.

Keep the [licenses and corresponding sources](../THIRD_PARTY_NOTICES.md) with distributed builds.
