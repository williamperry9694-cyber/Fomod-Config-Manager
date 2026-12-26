"""When the plugin's own notes are written to disk."""
import threading

from . import aside, crashlog

EVERY = 120                                             # seconds
_due, _lock, _writing, _timer = {}, threading.Lock(), threading.RLock(), [None]


# NOTE: What you do yourself is saved right away. What the plugin only looked up (scan results, what Nexus said, the list of what it
# read) can always be looked up again. So that waits, and is written together, at most once every two minutes. It's also written when
# MO2 closes and just before the game starts.
# More: docs/how-it-was-made/speed.md#saving
def later(name, write):
    """name: the same one again replaces the one that waits. write() can be called in the background."""
    with _lock:
        _due[name] = write
        if _timer[0] is None:
            _wake(EVERY)


def _wake(seconds):
    t = _timer[0] = threading.Timer(seconds, _time)
    t.daemon = True
    t.start()


def _time():
    with _lock:
        _timer[0] = None
    aside.start(now)


def soon():
    """In the background, right away"""
    with _lock:
        if not _due:
            return
        if _timer[0] is not None:
            _timer[0].cancel()
        _wake(0)


def now():
    """Everything that waits. After this the files are up to date."""
    again = []
    with _writing:
        while True:
            with _lock:
                name = next((n for n in _due if n != 'activity'), 'activity' if _due else None)     # last: the others add to it
                if name is None:
                    if _timer[0] is not None:
                        _timer[0].cancel()
                        _timer[0] = None
                    break
                write = _due.pop(name)
            try:
                write()
            except RuntimeError:                        # it changed while it was written: next time
                again.append((name, write))
            except Exception as e:                      # not worth bothering you: it's looked up again next time
                crashlog.log('Error saving', repr(e))
    for name, write in again:
        later(name, write)


def waiting():
    return list(_due)
