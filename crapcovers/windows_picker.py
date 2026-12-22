"""Windows 7 common item dialogs, without a second executable or GUI runtime.

All COM objects and windows belong to the calling STA thread. The server uses
``PickerService`` to keep that thread alive between requests.
"""
import ctypes
import uuid
from contextlib import contextmanager
from ctypes import wintypes


HRESULT = ctypes.c_int32
DWORD = ctypes.c_uint32
UINT = ctypes.c_uint32
LPVOID = ctypes.c_void_p


class GUID(ctypes.Structure):
    _fields_ = [('data1', ctypes.c_uint32), ('data2', ctypes.c_uint16),
                ('data3', ctypes.c_uint16), ('data4', ctypes.c_ubyte * 8)]

    @classmethod
    def parse(cls, value):
        return cls.from_buffer_copy(uuid.UUID(value).bytes_le)


CLSID_FILE_OPEN_DIALOG = GUID.parse('dc1c5a9c-e88a-4dde-a5a1-60f82a20aef7')
IID_FILE_OPEN_DIALOG = GUID.parse('d57c7288-d4ad-4768-be02-9d969532d960')
IID_SHELL_ITEM = GUID.parse('43826d1e-e718-42ee-bc55-a1e261c37bfe')
CANCELLED = 0x800704C7


class FlashWindowInfo(ctypes.Structure):
    _fields_ = [('size', UINT), ('window', wintypes.HWND), ('flags', DWORD),
                ('count', UINT), ('timeout', DWORD)]


def check_result(result, operation):
    if result < 0:
        raise OSError('%s failed (HRESULT 0x%08X).' % (operation, result & 0xffffffff))


def com_call(pointer, index, result_type, argument_types, *arguments):
    """Call a COM vtable entry with an explicit stdcall/pointer-size signature."""
    table = ctypes.cast(pointer, ctypes.POINTER(ctypes.POINTER(LPVOID))).contents
    function = ctypes.WINFUNCTYPE(result_type, LPVOID, *argument_types)(table[index])
    return function(pointer, *arguments)


def release(pointer):
    if pointer:
        com_call(pointer, 2, DWORD, [])


def split_selection(buffer):
    """Decode legacy OPENFILENAME selections, retained for existing callers."""
    import ntpath
    values = buffer.split('\0')
    values = values[:values.index('')] if '' in values else values
    if len(values) <= 1:
        return values
    return [ntpath.join(values[0], name) for name in values[1:]]


class WindowsPicker:
    """An STA-owned, reusable picker. Construct and close on the same thread."""

    def __init__(self):
        self.ole = ctypes.WinDLL('ole32', use_last_error=True)
        self.shell = ctypes.WinDLL('shell32', use_last_error=True)
        self.user = ctypes.WinDLL('user32', use_last_error=True)
        self.ole.OleInitialize.argtypes = [LPVOID]
        self.ole.OleInitialize.restype = HRESULT
        self.ole.OleUninitialize.argtypes = []
        self.ole.OleUninitialize.restype = None
        self.ole.CoCreateInstance.argtypes = [ctypes.POINTER(GUID), LPVOID, DWORD,
                                             ctypes.POINTER(GUID), ctypes.POINTER(LPVOID)]
        self.ole.CoCreateInstance.restype = HRESULT
        self.ole.CoTaskMemFree.argtypes = [LPVOID]
        self.ole.CoTaskMemFree.restype = None
        self.shell.SHCreateItemFromParsingName.argtypes = [wintypes.LPCWSTR, LPVOID,
                                                          ctypes.POINTER(GUID), ctypes.POINTER(LPVOID)]
        self.shell.SHCreateItemFromParsingName.restype = HRESULT
        self.user.CreateWindowExW.argtypes = [DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR,
                                              DWORD, ctypes.c_int, ctypes.c_int,
                                              ctypes.c_int, ctypes.c_int, wintypes.HWND,
                                              wintypes.HMENU, wintypes.HINSTANCE, LPVOID]
        self.user.CreateWindowExW.restype = wintypes.HWND
        self.user.GetForegroundWindow.argtypes = []
        self.user.GetForegroundWindow.restype = wintypes.HWND
        self.user.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        self.user.GetWindowRect.restype = wintypes.BOOL
        self.user.GetSystemMetrics.argtypes = [ctypes.c_int]
        self.user.GetSystemMetrics.restype = ctypes.c_int
        self.user.SetForegroundWindow.argtypes = [wintypes.HWND]
        self.user.SetForegroundWindow.restype = wintypes.BOOL
        self.user.FlashWindowEx.argtypes = [ctypes.POINTER(FlashWindowInfo)]
        self.user.FlashWindowEx.restype = wintypes.BOOL
        self.user.DestroyWindow.argtypes = [wintypes.HWND]
        self.user.DestroyWindow.restype = wintypes.BOOL
        check_result(self.ole.OleInitialize(None), 'Initialize the Windows dialog thread')
        self.closed = False

    def close(self):
        if not self.closed:
            self.closed = True
            self.ole.OleUninitialize()

    @contextmanager
    def owner_window(self):
        """A topmost owner prevents dialogs hiding behind the browser.

        The one-pixel app window is centered on the foreground window, so Windows
        positions its owned dialog on the same monitor. No foreign browser window
        is disabled, and no cross-thread input queues are attached. APPWINDOW
        provides a taskbar button even when Windows denies a foreground request.
        """
        foreground = self.user.GetForegroundWindow()
        rect = wintypes.RECT()
        if foreground and self.user.GetWindowRect(foreground, ctypes.byref(rect)):
            x, y = (rect.left + rect.right) // 2, (rect.top + rect.bottom) // 2
        else:
            x = self.user.GetSystemMetrics(0) // 2
            y = self.user.GetSystemMetrics(1) // 2
        # WS_EX_TOPMOST | WS_EX_APPWINDOW, WS_POPUP | WS_VISIBLE. The owner and
        # its taskbar entry exist only for the lifetime of this modal dialog.
        window = self.user.CreateWindowExW(0x8 | 0x40000, 'STATIC', 'C.R.A.P. Covers',
                                           0x80000000 | 0x10000000, x, y, 1, 1,
                                           None, None, None, None)
        if not window:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            if not self.user.SetForegroundWindow(window):
                # FLASHW_ALL | FLASHW_TIMERNOFG. Windows may refuse to transfer
                # focus from another process; make the taskbar entry discoverable.
                flash = FlashWindowInfo(ctypes.sizeof(FlashWindowInfo), window,
                                        0x3 | 0xC, 0, 0)
                self.user.FlashWindowEx(ctypes.byref(flash))
            yield window
        finally:
            self.user.DestroyWindow(window)

    def _path(self, item):
        path = LPVOID()
        # SIGDN_FILESYSPATH returns the full Unicode path, not MAX_PATH buffers.
        check_result(com_call(item, 5, HRESULT, [DWORD, ctypes.POINTER(LPVOID)],
                              0x80058000, ctypes.byref(path)), 'Read the selected path')
        try:
            return ctypes.wstring_at(path)
        finally:
            self.ole.CoTaskMemFree(path)

    def __call__(self, mode, initial_dir=None):
        if self.closed:
            raise RuntimeError('The Windows picker has closed.')
        if mode not in ('folder', 'files'):
            raise ValueError('Choose either files or a folder.')
        dialog = LPVOID()
        # CLSCTX_INPROC_SERVER. IFileOpenDialog is supported by Windows Vista/7.
        check_result(self.ole.CoCreateInstance(ctypes.byref(CLSID_FILE_OPEN_DIALOG),
                     None, 1, ctypes.byref(IID_FILE_OPEN_DIALOG), ctypes.byref(dialog)),
                     'Create the Windows file dialog')
        try:
            options = DWORD()
            check_result(com_call(dialog, 10, HRESULT, [ctypes.POINTER(DWORD)],
                                  ctypes.byref(options)), 'Read file dialog options')
            # NOCHANGEDIR | FORCEFILESYSTEM | PATHMUSTEXIST | DONTADDTORECENT.
            options.value |= 0x8 | 0x40 | 0x800 | 0x2000000
            if mode == 'folder':
                options.value |= 0x20  # FOS_PICKFOLDERS, the modern folder picker.
            else:
                options.value |= 0x200 | 0x1000  # ALLOWMULTISELECT | FILEMUSTEXIST.
            check_result(com_call(dialog, 9, HRESULT, [DWORD], options), 'Configure the Windows file dialog')
            title = 'Choose an album or collection' if mode == 'folder' else 'Choose music files'
            check_result(com_call(dialog, 17, HRESULT, [wintypes.LPCWSTR], title), 'Set the file dialog title')
            if mode == 'files':
                class FilterSpec(ctypes.Structure):
                    _fields_ = [('name', wintypes.LPCWSTR), ('pattern', wintypes.LPCWSTR)]
                filters = (FilterSpec * 2)(
                    FilterSpec('Music files', '*.mp3;*.ogg;*.oga;*.opus;*.m4a;*.flac;*.mpc'),
                    FilterSpec('All files', '*.*'))
                check_result(com_call(dialog, 4, HRESULT, [UINT, ctypes.POINTER(FilterSpec)],
                                      2, filters), 'Set music file filters')
            if initial_dir:
                item = LPVOID()
                try:
                    result = self.shell.SHCreateItemFromParsingName(str(initial_dir), None,
                             ctypes.byref(IID_SHELL_ITEM), ctypes.byref(item))
                    # A remembered removable/network folder may no longer exist.
                    # Let Windows choose its default instead of losing the picker.
                    if result >= 0 and item:
                        com_call(dialog, 12, HRESULT, [LPVOID], item)
                finally:
                    release(item)
            with self.owner_window() as owner:
                result = com_call(dialog, 3, HRESULT, [wintypes.HWND], owner)
            if result & 0xffffffff == CANCELLED:
                return {'folder': ''} if mode == 'folder' else {'paths': []}
            check_result(result, 'Show the Windows file dialog')
            if mode == 'folder':
                item = LPVOID()
                check_result(com_call(dialog, 20, HRESULT, [ctypes.POINTER(LPVOID)],
                                      ctypes.byref(item)), 'Read the selected folder')
                try:
                    return {'folder': self._path(item)}
                finally:
                    release(item)
            items = LPVOID()
            check_result(com_call(dialog, 27, HRESULT, [ctypes.POINTER(LPVOID)],
                                  ctypes.byref(items)), 'Read the selected files')
            try:
                count = DWORD()
                check_result(com_call(items, 7, HRESULT, [ctypes.POINTER(DWORD)],
                                      ctypes.byref(count)), 'Count selected files')
                paths = []
                for index in range(count.value):
                    item = LPVOID()
                    check_result(com_call(items, 8, HRESULT, [DWORD, ctypes.POINTER(LPVOID)],
                                          index, ctypes.byref(item)), 'Read a selected file')
                    try:
                        paths.append(self._path(item))
                    finally:
                        release(item)
                return {'paths': paths}
            finally:
                release(items)
        finally:
            release(dialog)


def pick(mode, initial_dir=None):
    picker = WindowsPicker()
    try:
        return picker(mode, initial_dir)
    finally:
        picker.close()


def pick_files():
    return pick('files')['paths']


def pick_folder():
    return pick('folder')['folder']
