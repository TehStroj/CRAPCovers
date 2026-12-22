"""Keep Windows dialogs on one STA thread inside the running application."""
import queue
import threading


class PickerBusyError(RuntimeError):
    pass


class PickerService:
    """One reusable Windows picker, with no PyInstaller child extraction.

    ``pick`` blocks only its HTTP request thread. Concurrent requests fail fast
    rather than opening another modal dialog after an old request completes.
    The factory exists so the thread/lifecycle contract can be tested off Windows.
    """

    def __init__(self, factory=None):
        if factory is None:
            from .windows_picker import WindowsPicker
            factory = WindowsPicker
        self._factory = factory
        self._queue = queue.Queue()
        self._busy = threading.Lock()
        self._state = threading.Lock()
        self._closed = False
        self._thread = threading.Thread(target=self._run, name='C.R.A.P. Covers native picker', daemon=True)
        self._thread.start()

    @property
    def busy(self):
        return self._busy.locked()

    def _run(self):
        picker = None
        error = None
        try:
            try:
                picker = self._factory()
            except Exception as exc:
                error = exc
            while True:
                request = self._queue.get()
                if request is None:
                    return
                mode, initial_dir, completed, outcome = request
                try:
                    if error is not None:
                        raise error
                    outcome['result'] = picker(mode, initial_dir)
                except Exception as exc:
                    outcome['error'] = exc
                finally:
                    completed.set()
        finally:
            if picker is not None:
                picker.close()

    def pick(self, mode, initial_dir=None):
        if mode not in ('files', 'folder'):
            raise ValueError('Choose either files or a folder.')
        if not self._busy.acquire(blocking=False):
            raise PickerBusyError('A file or folder dialog is already open. Complete or cancel it first.')
        try:
            completed = threading.Event()
            outcome = {}
            with self._state:
                if self._closed:
                    raise RuntimeError('The native picker has closed.')
                self._queue.put((mode, initial_dir, completed, outcome))
            # User interaction has no arbitrary subprocess timeout. Other HTTP
            # requests and jobs remain available while the native dialog is open.
            completed.wait()
            if 'error' in outcome:
                raise outcome['error']
            return outcome['result']
        finally:
            self._busy.release()

    def close(self):
        with self._state:
            if not self._closed:
                self._closed = True
                self._queue.put(None)
