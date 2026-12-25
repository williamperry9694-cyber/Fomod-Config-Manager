"""Saved data that's kept packed, on the disk and in memory. Files without the mark at the start are the older, plain ones."""
import json
import os
import threading
import zlib
from collections import OrderedDict
from collections.abc import MutableMapping

MARK = b'FCM packed 1\n'
RECENT = 6              # so many entries stay unpacked, for asking about the same download again and again


def dumps(value, level=6, default=None):
    return zlib.compress(json.dumps(value, separators=(',', ':'), ensure_ascii=False, default=default).encode('utf-8', 'surrogatepass'), level)


def loads(data):
    return json.loads(zlib.decompress(data).decode('utf-8', 'surrogatepass'))


def write(path, data):
    with open(path + '.tmp', 'wb') as f:
        f.write(MARK + data)
    os.replace(path + '.tmp', path)


def read(path):
    """What was saved with write(path, dumps(value)), or a plain JSON file."""
    with open(path, 'rb') as f:
        data = f.read()
    return loads(data[len(MARK):]) if data.startswith(MARK) else json.loads(data.decode('utf-8'))


# NOTE: What's inside every download you have. Unpacked, a few thousand downloads took over 400 MB of Mod Organizer's memory. So
# each download is a small packed piece, and only the ones that are asked for are unpacked.
# More: docs/how-it-was-made/speed.md#the-index-stays-packed
class Index(MutableMapping):
    """Like a dict. Entries come out as copies: to change one, put it back in. Keys with __ in front are the plugin's own small
    lists: those are kept as they are."""

    def __init__(self, path=None):
        self._packed, self._own, self._recent, self._lock = {}, {}, OrderedDict(), threading.RLock()
        self.plain = False                              # read from an older, plain file
        if path is None:
            return
        with open(path, 'rb') as f:
            data = f.read()
        if not data.startswith(MARK):
            self.plain = True
            for k, v in json.loads(data.decode('utf-8')).items():
                self[k] = v
            self._recent.clear()
            return
        at = data.index(b'\n', len(MARK))
        head = json.loads(data[len(MARK):at])
        self._own, at = head['own'], at + 1
        for k, n in head['parts']:
            self._packed[k] = data[at:at + n]
            at += n
        if at != len(data):
            raise ValueError('cut off')

    def save(self, path):
        with self._lock:
            parts = list(self._packed.items())
            head = json.dumps({'own': self._own, 'parts': [(k, len(v)) for k, v in parts]}).encode()
        write(path, b''.join([head, b'\n'] + [v for _k, v in parts]))

    def __getitem__(self, k):
        if k.startswith('__'):
            return self._own[k]
        with self._lock:
            if k in self._recent:
                self._recent.move_to_end(k)
                return self._recent[k]
            v = self._recent[k] = loads(self._packed[k])
            while len(self._recent) > RECENT:
                self._recent.popitem(last=False)
            return v

    def __setitem__(self, k, v):
        if k.startswith('__'):
            self._own[k] = v
            return
        data = dumps(v)
        with self._lock:
            self._packed[k] = data
            self._recent.pop(k, None)

    def __delitem__(self, k):
        if k.startswith('__'):
            del self._own[k]
            return
        with self._lock:
            del self._packed[k]
            self._recent.pop(k, None)

    def __contains__(self, k):
        return k in self._own or k in self._packed

    def __iter__(self):
        return iter(list(self._own) + list(self._packed))

    def __len__(self):
        return len(self._own) + len(self._packed)

    def items(self):
        """One at a time, without keeping them unpacked."""
        for k in self:
            v = self._own.get(k) if k.startswith('__') else self._packed.get(k)
            if v is not None:
                yield k, v if k.startswith('__') else loads(v)

    def size(self, k):
        return len(self._packed.get(k, b''))
