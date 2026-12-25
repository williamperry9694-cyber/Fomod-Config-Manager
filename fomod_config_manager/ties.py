"""Which plugins matter to each other: they change the same entry (a sword, a place, a person), but not in the same way. Then
the lower one wins, so their order makes a difference in the game. It only reads."""
import contextlib
import mmap
import os
import struct
import threading
import time
import zlib

HEAD = struct.Struct('<4sIII').unpack_from
PACKED = 0x40000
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
    """Remembers what it found, as long as the files stay the same."""

    def __init__(self):
        self.known = {}                                 # (locked file, other file), each with size and time -> number of entries
        self.lock = threading.Lock()

    @staticmethod
    def _id(path):
        s = os.stat(path)
        return path.lower(), s.st_size, s.st_mtime_ns

    # NOTE: Reads the locked plugins fully, and then looks for the same entries in all others. An entry only counts if the two say
    # something different about it: if both say the same, it doesn't matter which one wins.
    # More: docs/how-it-was-made/load-order.md#locked
    def find(self, picked, files):
        """picked: [plugin]; files: {plugin: path}. {picked (lower): {other plugin: how many entries they both change differently}}"""
        with self.lock:
            ids = {}
            for n, p in files.items():
                try:
                    ids[n] = self._id(p)
                except OSError:
                    continue
            want = [n for n in picked if n in ids]
            new = [n for n in want if any((ids[n], ids[o]) not in self.known for o in ids if o != n)]
            if new:
                needed = set()                          # plugins that others need: only then their own new entries matter
                for o in ids:
                    try:
                        with opened(files[o]) as d:
                            needed.update(masters(d)[0])
                    except (OSError, ValueError, struct.error, IndexError):
                        pass
                mine = {}                               # plugin an entry comes from -> {its number: [(locked plugin, what it says)]}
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
                for o in ids:
                    got = dict.fromkeys(new, 0)
                    time.sleep(0.001)                   # let the window have a turn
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
                    for n in new:
                        if n != o:
                            self.known[ids[n], ids[o]] = got[n]
            return {n.lower(): {o: self.known[ids[n], ids[o]] for o in ids if o != n and self.known.get((ids[n], ids[o]))} for n in want}
