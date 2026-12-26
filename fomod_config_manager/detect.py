"""Fomod & Config Manager - finds config files that were edited outside the plugin.

Every installed config file is compared with the same file inside the mod's own download. It counts as unedited when it
matches any version of it in there (whatever installer option it came from), or when it's just as Swap, Merge or a patch
wrote it. Files the download doesn't have are left alone: mods make those themselves. Nothing in the mod folder is
changed here."""
import datetime
import json
import os
import re
import shutil
import xml.etree.ElementTree as ET
import zipfile
import zlib
from collections import Counter

from . import aside, engine
from .lang import tr

MAX_SIZE = 2_000_000
# NOTE: This many differing files usually means another download, not a lot of editing.
# More: docs/how-it-was-made/config-files.md#finding-edits-made-in-another-program
MANY = 20                # more edited files than this in one mod: it's not from this download, so nothing is listed
ORIGINAL = 'original (from the mod\'s download)'


def decode(raw):
    """-> (text with plain newlines, encoding, newline)"""
    enc = 'utf-8'
    if raw.startswith(b'\xef\xbb\xbf'):
        enc, raw = 'utf-8-sig', raw[3:]
    elif raw.startswith((b'\xff\xfe', b'\xfe\xff')):
        enc = 'utf-16'
    try:
        text = raw.decode('utf-16' if enc == 'utf-16' else 'utf-8')
    except UnicodeDecodeError:
        enc = 'cp1252'
        text = raw.decode('cp1252', 'replace')
    nl = '\r\n' if '\r\n' in text else '\n'
    return text.replace('\r\n', '\n'), enc, nl


# NOTE: Leaves out differences that aren't edits, like line endings.
# More: docs/how-it-was-made/config-files.md#finding-edits-made-in-another-program
def plain(raw):
    """The text without what isn't an edit: line endings, spaces at the end of a line, empty lines at the end."""
    return '\n'.join(x.rstrip() for x in decode(raw)[0].split('\n')).strip()


def key(mod, rel):
    return f'{mod}|{engine.norm(rel)}'.lower()


def _sig(path, archive=''):
    st = os.stat(path)
    return [st.st_size, int(st.st_mtime), os.path.basename(archive or '').lower()]


# NOTE: Reads the checksums a download already has, so most files are compared without unpacking.
# More: docs/how-it-was-made/config-files.md#finding-edits-made-in-another-program, docs/how-it-was-made/speed.md#not-reading-more-than-needed
def list_archive(path, extractors):
    """{file in the archive: (size, checksum or None)}, or None if it can't be read."""
    if path.lower().endswith('.zip'):
        try:
            with zipfile.ZipFile(path) as z:
                return {i.filename: (i.file_size, i.CRC) for i in z.infolist() if not i.is_dir()}
        except Exception:
            pass
    for kind, exe in extractors:
        try:
            if kind == 'tar':
                r = engine._run([exe, '-tvf', path])
                got = {n: (s, None) for n, s in engine._parse_tar_v(r.stdout.decode('utf-8', 'replace')).items()
                       if not n.endswith('/')}
            else:
                r = engine._run([exe, 'l', '-slt', '-ba', '-sccUTF-8', path])
                got, cur, size = {}, None, 0
                for line in r.stdout.decode('utf-8', 'replace').splitlines():
                    if line.startswith('Path = '):
                        cur, size = line[7:], 0
                    elif line.startswith('Size = '):
                        size = int(line[7:] or 0)
                    elif line.startswith('CRC = ') and cur is not None:
                        got[cur] = (size, int(line[6:], 16) if line[6:].strip() else None)
            if r.returncode == 0 and got:
                return got
        except Exception:
            continue
    return None


def installer_sources(xml, names):
    """What the FOMOD can install where: rel -> set of files in the archive (all lower case)."""
    root = ''
    for n in names:
        if engine.norm(n).endswith('fomod/moduleconfig.xml'):
            root = engine.norm(n)[:-len('fomod/moduleconfig.xml')]
            break
    files, folders = {}, []
    try:
        tree = ET.fromstring(re.sub(r'^\s*<\?xml[^>]*\?>', '', xml.lstrip('\ufeff')))
    except ET.ParseError:
        return lambda rel: set()
    tidy = lambda s: engine.norm((s or '').strip()).strip('/')
    for e in tree.iter():
        tag = str(e.tag).split('}')[-1]
        if tag not in ('file', 'folder') or e.get('source') is None:
            continue
        src, dst = tidy(e.get('source')), e.get('destination')
        if tag == 'folder':
            folders.append((root + src, tidy(dst)))
        else:                                           # no destination: same place as in the archive
            d = tidy(dst) if dst is not None else src
            if dst is not None and (not d or dst.strip().endswith(('/', '\\'))):
                d = (d + '/' if d else '') + src.split('/')[-1]
            files.setdefault(d, set()).add(root + src)

    def sources(rel):
        out = set(files.get(rel, ()))
        for src, dst in folders:
            if not dst or rel.startswith(dst + '/'):
                rest = rel[len(dst) + 1:] if dst else rel
                out.add((src + '/' if src else '') + rest)
        return out
    return sources


class _Archive:
    """A download, by file name."""

    def __init__(self, path, extractors, xml=None):
        self.path, self.extractors = path, extractors
        self.files = list_archive(path, extractors)
        self.by_name, self.by_path = {}, {}
        for n in self.files or ():
            self.by_path[engine.norm(n)] = n
            self.by_name.setdefault(engine.norm(n).split('/')[-1], []).append(n)
        self.fomod = bool(xml)
        self.sources = installer_sources(xml, list(self.files or ())) if xml else (lambda rel: set())

    def same_name(self, rel):
        return [n for n in self.by_name.get(rel.split('/')[-1], []) if self.files[n][0] <= MAX_SIZE]

    def places(self, rel):
        """The files in it that this one can have come from."""
        src, named = self.sources(rel), self.same_name(rel)
        exact = [n for n in named if engine.norm(n) in src or engine.norm(n) == rel or engine.norm(n).endswith('/' + rel)]
        exact += [self.by_path[s] for s in src if s in self.by_path and self.by_path[s] not in exact]   # renamed by it
        if exact:
            return exact
        return named if self.fomod or engine.DISTRIBUTOR.search(rel.split('/')[-1]) else []

    def read(self, members):
        """{file in the archive: its bytes}"""
        if not members:
            return {}
        tmp, got = engine.extract_members(self.path, members, self.extractors, tr('to compare with your config files'))
        try:
            out = {}
            for m, p in got.items():
                with open(p, 'rb') as f:
                    out[m] = f.read()
            return out
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
            engine.io_seen('delete', tmp)


class State:
    """<data>/edited files - <instance>.json: what was compared already, and the files you said aren't your edits."""

    def __init__(self, path):
        self.path = path
        try:
            with open(path, encoding='utf-8') as f:
                d = json.load(f)
        except Exception:
            d = {}
        self.seen, self.not_mine = d.get('seen', {}), d.get('not_mine', {})

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        tmp = self.path + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            f.write(json.dumps({'seen': self.seen, 'not_mine': self.not_mine}, indent=0, ensure_ascii=False))
        os.replace(tmp, self.path)


def _other_downloads(downloads, taken):
    """Mod id -> installed downloads that no mod in the list says it came from (merged into one of them)."""
    out = {}
    try:
        names = [n for n in os.listdir(downloads) if n.lower().endswith('.meta')]
    except OSError:
        return out
    for n in names:
        try:
            with open(os.path.join(downloads, n), encoding='utf-8', errors='replace') as f:
                t = f.read()
        except OSError:
            continue
        i = re.search(r'(?mi)^modid=(\d+)', t)
        p = os.path.join(downloads, n[:-5])
        if i and i[1] != '0' and re.search(r'(?mi)^installed=true', t) and n[:-5].lower() not in taken and os.path.isfile(p):
            out.setdefault(i[1], []).append(p)
    return out


def _written(changes, mod, rel, path):
    """Is it just as Swap, Merge or a patch wrote it?"""
    st = os.stat(path)
    now = [st.st_size, int(st.st_mtime)]
    return any(engine.norm(t) == rel and s == now for c in changes.list(mod) if not c.get('reverted')
               for t, s in (c.get('after') or {}).items())


# NOTE: Finds settings files you edited in another program, by comparing them with the mod's download.
# More: docs/how-it-was-made/config-files.md#finding-edits-made-in-another-program
def find(ctx, rows, scanner, changes, state, tracked):
    """(background thread) Compare what's new or changed since last time.
    tracked(row) -> 'yours' (leave it alone), 'found' (found before, compare again) or None.
    -> {'found': [...], 'seen': {...}, 'many': [(mod, how many)], 'errors': [...]}"""
    out = {'found': [], 'seen': {}, 'many': [], 'errors': [], 'checked': 0}
    by = {}
    for r in rows:
        if r['mod'] != 'Overwrite' and r['path'].lower().endswith(engine.CONFIG_EXTS):
            by.setdefault(r['mod'], []).append(r)
    metas = {m: engine.read_meta(os.path.join(ctx.mods_path, m))['general'] for m in ctx.mods if not m.endswith('_separator')}
    first = lambda g: os.path.basename(g.get('installationFile', '').strip().strip('"').replace('\\', '/'))
    others = None
    todo = []
    for mod, rs in by.items():
        arch = scanner._archive_for(ctx, {'general': metas.get(mod, {})})
        if not arch:
            continue
        need = []
        for r in rs:
            k = key(mod, r['rel'])
            if k in state.not_mine:
                continue
            try:
                sig = _sig(r['path'], arch)
            except OSError:
                continue
            if state.seen.get(k) != sig and sig[0] <= MAX_SIZE:
                need.append((r, k, sig))
        if need:
            todo.append((mod, arch, need))
    for n, (mod, arch, need) in enumerate(todo):
        aside.turn()
        scanner.progress = (n, len(todo), tr('Looking for edited config files'), mod)
        try:
            left, seen, edits = [], {}, []
            for r, k, sig in need:
                if tracked(r) == 'yours':
                    continue
                seen[k] = sig
                rel = engine.norm(r['rel'])
                if _written(changes, mod, rel, r['path']):
                    continue
                with open(r['path'], 'rb') as f:
                    left.append((r, rel, f.read()))
            out['checked'] += len(left)
            more = [(c.get('new_record') or {}).get('archive') for c in changes.list(mod) if not c.get('reverted')]
            more = [os.path.join(ctx.downloads_path, a) for a in dict.fromkeys(more) if a]
            queue, closest = [arch], {}
            while left and queue is not None:
                for path in queue:
                    if not left or not os.path.isfile(path):
                        continue
                    a = _Archive(path, scanner.extractors, scanner.index_archive(path).get('xml'))
                    if a.files is None:
                        if path == arch:
                            raise OSError(tr("{path} can't be read", path=os.path.basename(path)))
                        continue
                    left = _compare(a, left, closest)
                if more is None:
                    queue = None
                else:                                   # not settled: anything else that went into this mod?
                    if others is None and left:
                        others = _other_downloads(ctx.downloads_path, {first(g).lower() for g in metas.values()})
                    mid = str(metas.get(mod, {}).get('modid', '')).strip().strip('"')
                    queue, more = [p for p in more if p != arch] + (others or {}).get(mid, []), None
            for r, rel, raw in left:
                if r['path'] in closest:
                    _, orig, member, path = closest[r['path']]
                    edits.append({'row': r, 'original': orig, 'member': member, 'archive': path})
            if len(edits) > MANY:
                out['many'].append((mod, len(edits)))
            else:
                out['found'] += edits
            out['seen'].update(seen)
        except Exception as e:
            out['errors'].append(f'{mod}: {e}')
    return out


# NOTE: Is your file the same as any version in the download? Then you picked it, and didn't edit it.
# More: docs/how-it-was-made/config-files.md#finding-edits-made-in-another-program
def _compare(a, left, closest):
    """The ones that aren't in this download as they are. closest: path -> the version in there that's most like it."""
    rest, want = [], set()
    for r, rel, raw in left:
        named = set(a.same_name(rel)) | set(a.places(rel))
        crc = zlib.crc32(raw)
        if any(a.files[n] == (len(raw), crc) for n in named):
            continue
        rest.append((r, rel, raw, named))
        want |= named
    got = a.read(sorted(want))
    out = []
    for r, rel, raw, named in rest:
        text = plain(raw)
        if any(n in got and (got[n] == raw or plain(got[n]) == text) for n in named):
            continue
        mine = Counter(text.split('\n'))
        for n in a.places(rel):
            if n in got and len(got[n]) <= MAX_SIZE:
                theirs = Counter(plain(got[n]).split('\n'))
                like = 2 * sum((theirs & mine).values()) / max(1, sum(theirs.values()) + sum(mine.values()))
                if r['path'] not in closest or like > closest[r['path']][0]:
                    closest[r['path']] = (like, got[n], n, a.path)
        out.append((r, rel, raw))
    return out


def keep(item, data_dir):
    """Put a found file on the list of your edited files: the download's version becomes the original in its history, and
    the file as it is now your copy."""
    from . import editor
    r, arch = item['row'], item['archive']
    bk = editor.Backups(data_dir, r['mod'], r['rel'])
    with open(r['path'], 'rb') as f:
        now = f.read()
    n_add = n_rem = 0
    for tag, i1, i2, j1, j2 in editor.line_changes(decode(item['original'])[0].split('\n'), decode(now)[0].split('\n')):
        if tag != 'equal':
            n_add, n_rem = n_add + j2 - j1, n_rem + i2 - i1
    if not bk.index():
        bk.add_original(item['original'], ORIGINAL, os.path.getmtime(arch), n_add, n_rem)
    when = datetime.datetime.fromtimestamp(os.path.getmtime(r['path'])).strftime('%Y-%m-%d %H:%M:%S')
    bk.set_master(r['path'], r['mod'], r['rel'], when=when, found=os.path.basename(arch))
    return n_add, n_rem
