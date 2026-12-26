"""Work that runs beside MO2, without getting in the way of its windows, or of the game."""
import os
import sys
import threading
import time

FAST = .0003                                            # seconds. Python's own is .005
_lock, _jobs, _was = threading.Lock(), [0], [None]


_free = threading.Event()                               # set: nobody is playing
_free.set()
_game = {'exe': '', 'since': 0., 'held': 0}
LOOK, STARTS = 5, 90                                    # seconds: how often it looks if the game is still there, and how long a start may take


def busy():
    return _jobs[0] > _game['held']


# ---------------------------------------------------------------- while you play
# NOTE: The game gets the whole PC. If mods are still being read when you start it, that stops where it is, and goes on when the game
# has closed. MO2 says when the game starts. That it closed is looked up in Windows, because you can unlock MO2 while the game runs.
# More: docs/how-it-was-made/speed.md#while-you-play
def started(path, game):
    """MO2 starts a program. game: the name of the game's own .exe"""
    name = os.path.basename(str(path).replace('\\', '/')).lower()
    if game and (name == game.lower() or name.endswith('_loader.exe')):
        _game.update(exe=game, since=time.monotonic())
        _free.clear()


def finished():
    """A program that MO2 started has closed, or you unlocked MO2"""
    _game['since'] = float('-inf')


def go_on():
    """You asked for it yourself, so it doesn't wait for the game"""
    _free.set()


def playing():
    return not _free.is_set()


def held():
    """Is work waiting for the game to close?"""
    return _game['held'] > 0


def turn():
    """Called between two mods by the work that starts by itself. Waits here for as long as you play."""
    if _free.is_set():
        return
    with _lock:
        _game['held'] += 1
    try:
        while not _free.is_set():
            if time.monotonic() - _game['since'] > STARTS and not running(_game['exe']):
                _free.set()
            _free.wait(LOOK)
    finally:
        with _lock:
            _game['held'] -= 1


def running(exe):
    """Is there a program with this name? Windows' own list of programs."""
    import ctypes
    if not hasattr(ctypes, 'WinDLL'):
        return False
    try:
        class Entry(ctypes.Structure):
            _fields_ = [('size', ctypes.c_uint32), ('usage', ctypes.c_uint32), ('pid', ctypes.c_uint32), ('heap', ctypes.c_size_t), ('module', ctypes.c_uint32),
                        ('threads', ctypes.c_uint32), ('parent', ctypes.c_uint32), ('priority', ctypes.c_int32), ('flags', ctypes.c_uint32), ('name', ctypes.c_wchar * 260)]
        k = ctypes.WinDLL('kernel32')
        k.CreateToolhelp32Snapshot.restype = ctypes.c_void_p
        k.CreateToolhelp32Snapshot.argtypes = [ctypes.c_uint32, ctypes.c_uint32]
        k.Process32FirstW.argtypes = k.Process32NextW.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
        k.CloseHandle.argtypes = [ctypes.c_void_p]
        snap = k.CreateToolhelp32Snapshot(2, 0)                                 # TH32CS_SNAPPROCESS
        if snap in (None, ctypes.c_void_p(-1).value):
            return False
        try:
            e = Entry()
            e.size = ctypes.sizeof(Entry)
            more = k.Process32FirstW(snap, ctypes.byref(e))
            while more:
                if e.name.lower() == exe.lower():
                    return True
                more = k.Process32NextW(snap, ctypes.byref(e))
        finally:
            k.CloseHandle(snap)
    except (OSError, AttributeError, ValueError):
        pass
    return False


_bell = [None]


# NOTE: The windows used to look every quarter of a second if the work in the background was done, so every page came up to that much
# too late, and some waited twice. Now the work rings a bell. Qt passes that on to the thread of the windows, right away.
# More: docs/how-it-was-made/speed.md#right-away
def _ring():
    if _bell[0] is None:
        from PyQt6.QtCore import QObject, pyqtSignal

        class Bell(QObject):
            ring = pyqtSignal(object)

            def __init__(self):
                super().__init__()
                self.ring.connect(self.heard)

            def heard(self, then):
                then()
        _bell[0] = Bell()
    return _bell[0].ring


# NOTE: Python does one thing at a time: a window has to wait until the work in the background lets it have a turn. Python does that
# only every 5 thousandths of a second, and drawing a list full of tags needs dozens of turns. So it could freeze for 0.2 seconds.
# While there's work, the turns are much shorter. Afterwards it's put back, because all plugins share this setting.
# More: docs/how-it-was-made/speed.md#in-the-background
def start(work, name=None, then=None):
    """A thread that runs work(). then() is called in the window's own thread, the moment it's done."""
    ring = _ring() if then is not None else None

    def run():
        try:
            work()
        finally:
            if ring is not None:
                try:
                    ring.emit(then)
                except RuntimeError:                    # MO2 is closing
                    pass
            with _lock:
                _jobs[0] -= 1
                if not _jobs[0]:
                    sys.setswitchinterval(_was[0])
    with _lock:
        if not _jobs[0]:
            _was[0] = sys.getswitchinterval()
            sys.setswitchinterval(min(FAST, _was[0]))
        _jobs[0] += 1
    t = threading.Thread(target=run, name=name, daemon=True)
    try:
        t.start()
    except Exception:
        with _lock:
            _jobs[0] -= 1
            if not _jobs[0]:
                sys.setswitchinterval(_was[0])
        raise
    return t
