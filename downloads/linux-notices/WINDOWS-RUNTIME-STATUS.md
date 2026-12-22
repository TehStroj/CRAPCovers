# Windows runtime redistribution status

The Windows x64 executable bundles:

- Microsoft UCRT DLLs from `Microsoft.Windows.SDK.CPP 10.0.19041.5` (`Windows Kits/10/Redist/ucrt/DLLs`).
- `vcruntime140.dll` from the CPython 3.8.10 Windows runtime.

## Runtime notices


The required Microsoft runtime documents were retrieved and stored in this repository:

- `licenses/MICROSOFT-WINDOWS-SDK-LICENSE.rtf` (from `https://aka.ms/WinSDKLicenseURL` → `download.microsoft.com`)
  - SHA-256: `dd07eb178e00c6bba4148457fc00ff77cd4887eb521d504186fe59c9ec8bbe62`
- `licenses/MICROSOFT-PYTHON-RUNTIME-CONDITIONS.txt` (verbatim from CPython 3.8.10 `LICENSE.txt`, “Additional Conditions for this Windows binary build”)


## Distribution constraints that still apply

- Do not claim Microsoft runtime files are relicensed under GPL by C.R.A.P. Covers.
- Keep Microsoft notices and conditions with redistributed Windows binaries.
- Keep corresponding source/build materials and third-party notices with distributed packages.

This file records technical release status and retained artifacts; it is not legal advice.
