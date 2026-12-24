"""The plugin's own crash log: every error in its code, with what it was doing, in one text file.

Only errors that pass through this plugin's code are logged; anything else goes on to whoever handled it before.
Your Windows user name is left out of the paths, so the file can be shared as it is."""
import collections
import datetime
import os
import re
import sys
import threading
import time
import traceback

from . import engine

KEEP = 40                       # newest entries kept
HERE = os.path.normcase(os.path.dirname(os.path.abspath(__file__)))
RECENT = collections.deque(maxlen=6)
_LINE = '=' * 78
_state = {'dir': None, 'on_error': None, 'installed': False, 'last': ('', 0.0)}
_lock = threading.Lock()


# NOTE: Takes your Windows user name out, so you can share the text.
# More: docs/how-it-was-made/storage.md#crash-log, docs/how-it-was-made/wrong-tags.md#how-reports-are-sent
def clean_paths(text):
    return re.sub(r'(?i)([a-z]:[\\/]+users[\\/]+)[^\\/\n"\']+', r'\1(you)', str(text))


def path():
    return os.path.join(_state['dir'], 'crash log.txt') if _state['dir'] else ''


def set_dir(folder):
    _state['dir'] = folder


def _entries():
    try:
        with open(path(), encoding='utf-8') as f:
            return [e.strip('\n') for e in f.read().split(_LINE + '\n')[1:] if e.strip()]
    except (OSError, UnicodeDecodeError):
        return []


# NOTE: Writes an error down, with the last things the plugin did before it.
# More: docs/how-it-was-made/storage.md#crash-log
def log(what, text, just_now=True, before=None):
    """Add an error to the crash log. Never raises: it's called while something else is already going wrong.
    just_now=False: it's from an earlier start, so later reports aren't about it. before: use these lines for "Just before that"."""
    try:
        text = clean_paths(text).strip()
        if just_now:
            engine.LAST_ERROR = {'t': time.time(), 'what': what, 'text': text}
        if not path():
            return
        with _lock:
            if _state['last'][0] == text and time.time() - _state['last'][1] < 60:
                return                                      # the same error over and over: once is enough
            _state['last'] = (text, time.time())
            ver = '.'.join(map(str, getattr(sys.modules.get(__package__), 'VERSION', ('?',))))
            entry = [datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S') + f'   {what}',
                     f'Plugin {ver} · Python {sys.version.split()[0]}', '', text]
            before = list(RECENT) if before is None else before
            if before:
                entry += ['', 'Just before that:'] + ['  ' + clean_paths(x) for x in before]
            os.makedirs(_state['dir'], exist_ok=True)
            tmp = path() + '.tmp'
            with open(tmp, 'w', encoding='utf-8') as f:
                f.write('Fomod & Config Manager crash log. Newest first.\n')
                for e in ['\n'.join(entry)] + _entries()[:KEEP - 1]:
                    f.write(_LINE + '\n' + e + '\n\n')
            os.replace(tmp, path())
    except Exception:
        pass


def from_history(heading, lines):
    """An error the plugin caught and wrote in its history: log it with the full traceback if there is one."""
    text = traceback.format_exc() if sys.exc_info()[0] else '\n'.join(map(str, lines))
    if clean_paths(text).strip() not in _state['last'][0]:      # a background error is logged in full where it happens
        log(heading, text)


# NOTE: Only errors from this plugin's own code are logged.
# More: docs/how-it-was-made/storage.md#crash-log
def _ours(tb):
    while tb is not None:
        if os.path.normcase(os.path.abspath(tb.tb_frame.f_code.co_filename)).startswith(HERE + os.sep):
            return True
        tb = tb.tb_next
    return False


def install(folder, on_error=None):
    """Start logging. on_error() is called (on the UI thread) after an error nothing else caught."""
    _state['dir'], _state['on_error'] = folder, on_error
    engine.ON_ERROR = from_history
    engine.ON_ACT = lambda action, target, detail: RECENT.append(
        f'{datetime.datetime.now():%H:%M:%S} {action}: {target}' + (f' ({detail})' if detail else ''))
    if _state['installed']:
        return
    _state['installed'] = True
    before, before_t = sys.excepthook, threading.excepthook

    def hook(et, ev, tb):
        if issubclass(et, Exception) and _ours(tb):
            log('Unexpected error', ''.join(traceback.format_exception(et, ev, tb)))
            if _state['on_error'] and threading.current_thread() is threading.main_thread():
                try:
                    _state['on_error']()
                except Exception:
                    pass
        before(et, ev, tb)

    def thread_hook(a):
        if a.exc_type and issubclass(a.exc_type, Exception) and _ours(a.exc_traceback):
            log('Unexpected error in the background',
                ''.join(traceback.format_exception(a.exc_type, a.exc_value, a.exc_traceback)))
        before_t(a)
    sys.excepthook, threading.excepthook = hook, thread_hook
