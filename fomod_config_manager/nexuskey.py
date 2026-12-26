"""Your own Nexus key (optional): with it, the Updates tab can see all files of a mod, not just yours.

Nexus allows a personal key for your own use, not in a plugin for everybody. So the setting only shows up if there's a file
called personal_use.txt next to this one. That file isn't part of the public plugin.
"""
import ctypes
import json
import os
import re
import time

from PyQt6.QtCore import QObject, QUrl
from PyQt6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest

from . import crashlog
from . import engine

SITE = 'https://api.nexusmods.com'
KEYS_PAGE = 'https://next.nexusmods.com/settings/api-keys'
NAME = 'Fomod & Config Manager: Nexus key'
AT_ONCE = 3
PER_PRESS = 250                                     # one question per page
KEEP_FREE = 60                                      # leave the rest of the hour's limit to MO2
_kept = ['']                                        # without Windows' password store: only until MO2 closes


def offered():
    return os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'personal_use.txt'))


# ------------------------------------------------------------------- where the key is kept
class _Cred(ctypes.Structure):
    _fields_ = [('Flags', ctypes.c_uint32), ('Type', ctypes.c_uint32), ('TargetName', ctypes.c_wchar_p), ('Comment', ctypes.c_wchar_p),
                ('LastWritten', ctypes.c_uint32 * 2), ('BlobSize', ctypes.c_uint32), ('Blob', ctypes.c_void_p),
                ('Persist', ctypes.c_uint32), ('AttributeCount', ctypes.c_uint32), ('Attributes', ctypes.c_void_p),
                ('TargetAlias', ctypes.c_wchar_p), ('UserName', ctypes.c_wchar_p)]


def _store():
    return ctypes.WinDLL('advapi32', use_last_error=True) if hasattr(ctypes, 'WinDLL') else None


# NOTE: The key is kept in Windows' own password store (Credential Manager), like MO2 keeps its own. It's never written to a
# file, the history, the crash log or a report.
# More: docs/how-it-was-made/updates.md#your-own-nexus-key
def load():
    w = _store()
    if w is None:
        return _kept[0]
    w.CredReadW.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.POINTER(ctypes.POINTER(_Cred))]
    w.CredFree.argtypes = [ctypes.c_void_p]
    got = ctypes.POINTER(_Cred)()
    if not w.CredReadW(NAME, 1, 0, ctypes.byref(got)):
        return _kept[0]
    try:
        return ctypes.string_at(got.contents.Blob, got.contents.BlobSize).decode('utf-8', 'replace')
    finally:
        w.CredFree(got)


def save(key):
    """True if it was saved. An empty key deletes it."""
    _kept[0] = key
    w = _store()
    if w is None:
        return not key
    if not key:
        w.CredDeleteW.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32]
        w.CredDeleteW(NAME, 1, 0)
        return True
    raw = key.encode('utf-8')
    blob = ctypes.create_string_buffer(raw, len(raw))
    c = _Cred(Type=1, TargetName=NAME, BlobSize=len(raw), Blob=ctypes.cast(blob, ctypes.c_void_p), Persist=2, UserName='Nexus Mods')
    w.CredWriteW.argtypes = [ctypes.POINTER(_Cred), ctypes.c_uint32]
    return bool(w.CredWriteW(ctypes.byref(c), 0))


# ------------------------------------------------------------------- asking
# NOTE: One connection for as long as MO2 is open, and the questions that are on their way are kept here. If only Qt knows the
# function that waits for an answer, Python can empty it as garbage, and MO2 crashes when the answer comes.
# More: docs/how-it-was-made/updates.md#the-crash-on-check-now
_net = {'manager': None, 'waiting': {}, 'n': 0}


def _finished(reply):
    done = _net['waiting'].pop(reply.property('question'), None)
    if done is not None:
        done(reply)
    reply.deleteLater()


def _send(request, done):
    if _net['manager'] is None:
        _net['manager'] = QNetworkAccessManager()
        _net['manager'].finished.connect(_finished)
    _net['n'] += 1
    reply = _net['manager'].get(request)
    reply.setProperty('question', _net['n'])
    _net['waiting'][_net['n']] = done


class Client(QObject):
    """Asks Nexus with your key. Only reads."""

    def __init__(self, key, version):
        super().__init__()
        self.key, self.version, self.left = key, version, None

    def get(self, path, then):
        """then(status, data): the HTTP status (0 = no connection), and what came back"""
        q = QNetworkRequest(QUrl(SITE + path))
        q.setRawHeader(b'apikey', self.key.encode('utf-8'))
        q.setRawHeader(b'accept', b'application/json')
        q.setRawHeader(b'Application-Name', b'Fomod & Config Manager')
        q.setRawHeader(b'Application-Version', self.version.encode())
        # never follow Nexus to another address: the key would go along
        q.setAttribute(QNetworkRequest.Attribute.RedirectPolicyAttribute, QNetworkRequest.RedirectPolicy.ManualRedirectPolicy)
        q.setTransferTimeout(30000)

        def done(r):
            try:
                code = r.attribute(QNetworkRequest.Attribute.HttpStatusCodeAttribute) or 0
                hour = bytes(r.rawHeader(b'x-rl-hourly-remaining')).decode('ascii', 'replace')
                day = bytes(r.rawHeader(b'x-rl-daily-remaining')).decode('ascii', 'replace')
                # Nexus uses the hourly limit only once the daily one is used up
                self.left = max([int(x) for x in (hour, day) if x.isdigit()], default=None)
                data = None
                if code == 200 and r.error() == QNetworkReply.NetworkError.NoError:
                    try:
                        data = json.loads(bytes(r.readAll()).decode('utf-8', 'replace'))
                    except ValueError:
                        code = 0
                then(int(code), data)
            except Exception as e:
                crashlog.log('Error reading an answer from Nexus', type(e).__name__)
                then(0, None)
        _send(q, done)

    def who(self, then):
        """then(status, your name on Nexus). Nothing else of your account is looked at or kept."""
        self.get('/v1/users/validate.json', lambda code, d: then(code, str((d or {}).get('name') or '')))


def pack(data, lines):
    """A page's files, as small as they can be: [{fid, name, version, cat, date, says}], and which file replaced which."""
    out = []
    for f in (data or {}).get('files') or []:
        try:
            cat = {'OLD_VERSION': 4, 'REMOVED': 6, 'DELETED': 6, 'ARCHIVED': 7}.get(str(f.get('category_name') or '').upper(), int(f.get('category_id') or 0))
            out.append({'fid': int(f['file_id']), 'name': str(f.get('name') or ''), 'version': str(f.get('version') or ''), 'cat': cat,
                        'date': int(f.get('uploaded_timestamp') or 0), 'says': lines(f'{f.get("name") or ""}\\n{f.get("description") or ""}')[:4]})
        except (KeyError, TypeError, ValueError):
            continue
    out.sort(key=lambda f: -f['fid'])
    after = []
    for u in (data or {}).get('file_updates') or []:
        try:
            after.append([int(u['old_file_id']), int(u['new_file_id'])])
        except (KeyError, TypeError, ValueError):
            continue
    return {'files': out, 'after': after}


# NOTE: With a key, one question gets every file of a page. It stops by itself when Nexus says no, or when the limit gets low.
# More: docs/how-it-was-made/updates.md#your-own-nexus-key
class Lists(QObject):
    """Works like updates.Asker, but asks for whole pages."""

    def __init__(self, client, answers, domain, lines, on_step, on_end):
        super().__init__()
        self.client, self.answers, self.domain, self.lines, self.on_step, self.on_end = client, answers, domain, lines, on_step, on_end
        self.todo, self.out, self.done, self.total, self.bad, self.stopped, self.round = [], 0, 0, 0, 0, '', 0

    def running(self):
        return bool(self.out or self.todo)

    def start(self, rows):
        if self.running() or not rows:
            return
        pages = {}
        for r in rows:
            pages.setdefault((self.domain(r), r['id']), r)
        self.todo, self.out, self.done, self.total, self.bad, self.stopped = list(pages.items()), 0, 0, len(pages), 0, ''
        self.round += 1
        engine.act('read', 'nexusmods.com', f'Asking for the files of {len(pages)} mods, with your key')
        self._next()

    def stop(self, why='you'):
        if not self.running() and why == 'you':
            return
        self.todo, self.out, self.stopped = [], 0, why
        self.round += 1                                 # answers that are still on their way don't count any more
        self._end()

    def _next(self):
        while self.todo and self.out < AT_ONCE:
            (domain, mid), r = self.todo.pop(0)
            self.out += 1
            self.client.get(f'/v1/games/{domain}/mods/{mid}/files.json', lambda code, d, r=r, n=self.round: self._answer(n, r, code, d))
        self.on_step()
        if not self.running():
            self._end()

    def _end(self):
        if self.done:
            self.answers.later()
        self.on_end()

    def _answer(self, n, r, code, data):
        if n != self.round:
            return
        self.out -= 1
        if code == 200 and isinstance(data, dict):
            self.answers.put_files(r, dict(pack(data, self.lines), time=int(time.time())))
            self.done, self.bad = self.done + 1, 0
        elif code in (403, 404):                        # the page is hidden or gone. A wrong key is 401
            self.answers.put_files(r, {'files': [], 'after': [], 'time': int(time.time()), 'closed': True})
            self.done, self.bad = self.done + 1, 0
        elif code == 401:
            return self.stop('key')
        elif code == 429:
            return self.stop('limit')
        else:
            self.bad += 1
        if self.bad >= AT_ONCE:
            return self.stop('quiet')
        if self.todo and self.client.left is not None and self.client.left < KEEP_FREE:
            return self.stop('limit')
        self._next()


def clean(text):
    """What you pasted, without spaces and quotes. '' if it can't be a key."""
    t = re.sub(r'[\s"\']+', '', text or '')
    return t if len(t) >= 20 and re.fullmatch(r'[\x21-\x7e]+', t) else ''
