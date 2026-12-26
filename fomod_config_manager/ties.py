"""Which plugins matter to each other: they change the same entry (a sword, a place, a person), but not in the same way. Then
the lower one wins, so their order makes a difference in the game. It only reads."""
import contextlib
import json
import mmap
import os
import struct
import threading
import zlib

from . import aside, saving

HEAD = struct.Struct('<4sIII').unpack_from
PACKED = 0x40000
VERSION = 1                                             # go up when content() changes: old answers don't count then
SKIP = (b'OFST', b'MHDT', b'RNAM')                      # in a world: lists the Creation Kit makes by itself


def _same(sig, t, v):
    """One field, without what the game ignores."""
    if sig == b'WRLD':
        return b'' if t in SKIP else v.lower() if t in (b'TNAM', b'UNAM', b'XWEM', b'MODL') else v     # Data\\Textures is data\\textures
    if t == b'XCLC':
        return v[:9]                                    # the rest is whatever was in memory when it was saved
    if t == b'XCLR':
        return b''.join(sorted(v[k:k + 4] for k in range(0, len(v), 4)))
    return v


def masters(d):
    """([master names, lower case], where the entries start)"""
    out, i, end = [], 24, 24 + HEAD(d, 0)[1]
    while i + 6 <= end:
        n = d[i + 4] | d[i + 5] << 8
        if d[i:i + 4] == b'MAST':
            out.append(d[i + 6:i + 6 + n].split(b'\0')[0].decode('cp1252', 'replace').lower())
        i += 6 + n
    return out, end


# NOTE: What an entry says, in a form that can be compared. Packed entries are unpacked first, because the same content can be
# packed in different ways. What the Creation Kit adds by itself is left out.
# More: docs/how-it-was-made/load-order.md#locked
def content(d, i):
    sig, size, flags, _id = HEAD(d, i)
    body = d[i + 24:i + 24 + size]
    if flags & PACKED:
        try:
            body = zlib.decompress(body[4:])
        except zlib.error:
            pass
    if sig in (b'WRLD', b'CELL'):
        keep, j, big = [], 0, 0
        while j + 6 <= len(body):
            t, n = body[j:j + 4], body[j + 4] | body[j + 5] << 8
            if t == b'XXXX':                            # the next field is too long for its own size
                big = int.from_bytes(body[j + 6:j + 10], 'little')
            else:
                n, big = big or n, 0
                v = _same(sig, t, body[j + 6:j + 6 + n])
                if v:
                    keep.append(t + v)
            j += 6 + n
        body = b'\0'.join(keep)
    return hash((flags & ~PACKED, body))


def entries(d):
    """(form id, where it is) of every entry."""
    _m, i = masters(d)
    end = len(d)
    while i + 24 <= end:
        t, size, _f, fid = HEAD(d, i)
        if t == b'GRUP':
            i += 24                                     # go inside
        else:
            yield fid, i
            i += 24 + size


def full(fid, ms, me):
    k = fid >> 24
    return (ms[k] if k < len(ms) else me), fid & 0xFFFFFF


# NOTE: Opens a plugin without loading it into memory. Some are over 60 MB, and only a small part of each is needed.
# More: docs/how-it-was-made/load-order.md#locked
@contextlib.contextmanager
def opened(path):
    with open(path, 'rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as d:
        yield d


class Ties:
    """Remembers what it found in <data>/plugin ties.json, as long as the files stay the same."""

    def __init__(self, path=None):
        self.path, self.lock, self.known = path, threading.Lock(), {}
        try:                                            # {locked file: {'at': size and time, 'seen': {file: size and time}, 'same': {file: entries}}}
            with open(path, encoding='utf-8') as f:
                got = json.load(f)
            self.known = got['known'] if got.get('version') == VERSION else {}
        except (OSError, ValueError, TypeError, KeyError, AttributeError):
            pass

    @staticmethod
    def _at(path):
        s = os.stat(path)
        return f'{s.st_size}-{s.st_mtime_ns}'

    # NOTE: Reads the locked plugins fully, and then looks for the same entries in the others. An entry only counts if the two say
    # something different about it: if both say the same, it doesn't matter which one wins. Only pairs that are new or changed are
    # read, so one new mod means reading one file more, not all of them.
    # More: docs/how-it-was-made/load-order.md#locked
    def find(self, picked, files):
        """picked: [plugin]; files: {plugin: path}. {picked (lower): {other plugin: how many entries they both change differently}}"""
        with self.lock:
            at = {}
            for n, p in files.items():
                try:
                    at[n] = self._at(p)
                except OSError:
                    continue
            key = {n: files[n].lower() for n in at}
            want, todo = [n for n in picked if n in at], {}         # other plugin -> the locked ones to compare it with
            for n in want:
                e = self.known.get(key[n])
                if e is None or e['at'] != at[n]:
                    e = self.known[key[n]] = {'at': at[n], 'seen': {}, 'same': {}}
                for o in at:
                    if o != n and e['seen'].get(key[o]) != at[o]:
                        todo.setdefault(o, []).append(n)
            if todo:
                self._read(files, at, key, todo)
                saving.later('ties', self.save)
            return {n.lower(): {o: c for o in at for c in [self.known[key[n]]['same'].get(key[o])] if c} for n in want}

    def _read(self, files, at, key, todo):
        needed = set()                                  # plugins that others need: only then their own new entries matter
        for o in todo:
            try:
                with opened(files[o]) as d:
                    needed.update(masters(d)[0])
            except (OSError, ValueError, struct.error, IndexError):
                pass
        new = sorted({n for ns in todo.values() for n in ns})
        mine = {}                                       # plugin an entry comes from -> {its number: [(locked plugin, what it says)]}
        for n in new:
            try:
                with opened(files[n]) as d:
                    ms, _i = masters(d)
                    for fid, i in entries(d):
                        m, low = full(fid, ms, n.lower())
                        if m != n.lower() or m in needed:
                            mine.setdefault(m, {}).setdefault(low, []).append((n, content(d, i)))
            except (OSError, ValueError, struct.error, IndexError):
                pass
        for o, ns in todo.items():
            got = dict.fromkeys(new, 0)
            aside.turn()
            try:
                with opened(files[o]) as d:
                    ms, _i = masters(d)
                    by = [mine.get(m) for m in ms] + [mine.get(o.lower())]
                    last = len(by) - 1
                    if any(by):
                        for fid, i in entries(d):
                            k = fid >> 24
                            there = by[k if k < last else last]
                            hit = there and there.get(fid & 0xFFFFFF)
                            if hit:
                                said = content(d, i)
                                for n, h in hit:
                                    got[n] += h != said
            except (OSError, ValueError, struct.error, IndexError):
                pass
            for n in ns:
                e = self.known[key[n]]
                e['seen'][key[o]] = at[o]
                e['same'].pop(key[o], None)
                if got[n]:
                    e['same'][key[o]] = got[n]

    def save(self):
        if not self.path:
            return
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path + '.tmp', 'w', encoding='utf-8') as f:
                f.write(json.dumps({'version': VERSION, 'known': self.known}, ensure_ascii=False, separators=(',', ':')))
            os.replace(self.path + '.tmp', self.path)
        except OSError:
            pass                                        # then it reads them again next time

    def forget(self, keep):
        """Drops plugins that aren't locked any more. keep: their files."""
        keep = {p.lower() for p in keep}
        with self.lock:
            gone = [k for k in self.known if k not in keep]
            for k in gone:
                del self.known[k]
            if gone:
                saving.later('ties', self.save)
