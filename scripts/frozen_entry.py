import sys
from crapcovers.__main__ import main

if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        if sys.platform == 'win32' and sys.stderr is None:
            import ctypes
            from ctypes import wintypes
            message = ctypes.WinDLL('user32').MessageBoxW
            message.argtypes = [wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.UINT]
            message.restype = ctypes.c_int
            message(None, str(exc), 'C.R.A.P. Covers could not start', 0x10)
            raise SystemExit(1)
        raise
