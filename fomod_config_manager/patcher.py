"""Fomod & Config Manager - patch-only changes.

Adds or removes just the files a changed FOMOD choice needs, straight in the existing mod folder
(no MO2 reinstall, so no Merge / Replace question), and keeps every change so it can be reverted.
No MO2 or Qt imports: the plugin passes in what MO2 knows.
"""
import copy
import datetime
import json
import os
import re
import shutil
import stat

from . import engine
from . import fomod as fm
from .lang import tr

TOO_BIG = 0.6        # a change touching more than this share of the mod's files -> use a full reinstall
TOO_BIG_MIN = 60     # ...but small mods can always be patched


def _safe(name):
    return re.sub(r'[<>:"/\\|?*]', '_', name).strip() or '_'


# --------------------------------------------------------------------------- choices -> files
# NOTE: Goes through the installer on paper with your saved choices. Nothing is installed.
# More: docs/how-it-was-made/patch-only-changes.md#installing-twice-on-paper
def session_from_record(module, env, rec):
    """A Session with the choices in `rec` applied page by page (later pages can depend on earlier ones)."""
    s = fm.Session(module, env, fm.previous_from_record(rec), fm.own_from_record(rec))
    done = set()
    while True:
        todo = [k for k in s.visible_steps() if k not in done]
        if not todo:
            return s
        k = todo[0]
        s.defaults(k)
        s.visited.add(k)
        done.add(k)


def plan_map(session, names, prefix):
    """{target (lower): (source in archive, target)} the session would install."""
    return fm.expand(session.plan(), names, prefix)


# NOTE: Compares two file lists: what to add, and what to remove.
# More: docs/how-it-was-made/patch-only-changes.md#installing-twice-on-paper
def diff(old_map, new_map):
    """(add, remove): add = {tgt_lower: (src, tgt)} new or from a different source; remove = {tgt_lower: tgt}."""
    add = {k: v for k, v in new_map.items() if k not in old_map or old_map[k][0] != v[0]}
    remove = {k: v[1] for k, v in old_map.items() if k not in new_map}
    return add, remove


def has_unsure(rec):
    return any(g.get('unsure') for st in (rec or {}).get('steps', []) for g in st.get('groups', []))


def with_options(rec, rows):
    """A copy of the choice record with the given patch rows (dicts with step/group/option/gtype) picked."""
    new = copy.deepcopy(rec or {'v': 1, 'steps': []})
    new['steps'] = new.get('steps') or []
    for r in rows:
        st = next((s for s in new['steps'] if s.get('name', '').lower() == (r.get('step') or '').lower()), None)
        if st is None:
            st = {'name': r.get('step') or '', 'groups': []}
            new['steps'].append(st)
        g = next((x for x in st['groups'] if x.get('name', '').lower() == r['group'].lower()), None)
        if g is None:
            g = {'name': r['group'], 'selected': []}
            st['groups'].append(g)
        g.pop('unsure', None)
        if r.get('gtype') in engine.SINGLE:
            g['selected'] = [r['option']]
        elif r['option'].lower() not in [x.lower() for x in g.get('selected', [])]:
            g.setdefault('selected', []).append(r['option'])
    new['source'] = 'installer'
    new['date'] = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    return new


def without_options(rec, rows):
    """A copy of the choice record with the given rows unpicked."""
    new = copy.deepcopy(rec or {'v': 1, 'steps': []})
    for r in rows:
        for st in new.get('steps') or []:
            if st.get('name', '').lower() != (r.get('step') or '').lower():
                continue
            for g in st.get('groups') or []:
                if g.get('name', '').lower() == r['group'].lower():
                    g['selected'] = [x for x in g.get('selected', []) if x.lower() != r['option'].lower()]
                    g.pop('unsure', None)
    new['source'] = 'installer'
    new['date'] = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    return new


def picked_in(session, rows):
    """Which of the rows the session really selected (an option can be hidden or not usable)."""
    out = []
    for r in rows:
        for i in session.visible_steps():
            st = session.m.steps[i]
            if st.name.lower() != (r.get('step') or '').lower():
                continue
            for gi, g in enumerate(st.groups):
                if g.name.lower() == r['group'].lower() and \
                        r['option'].lower() in [x.lower() for x in session.sel.get((i, gi), [])]:
                    out.append(r)
    return out


# --------------------------------------------------------------------------- changes store
class Changes:
    """Every patch-only change per mod, newest last: <data>/patch backups/<mod>/changes.json, plus the
    backed-up files of each change in <data>/patch backups/<mod>/<change id>/(replaced|removed)/..."""

    def __init__(self, data_dir):
        self.root = os.path.join(data_dir, 'patch backups')

    def dir(self, mod):
        return os.path.join(self.root, _safe(mod))

    def _path(self, mod):
        return os.path.join(self.dir(mod), 'changes.json')

    def list(self, mod):
        try:
            with open(self._path(mod), encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return []

    def save(self, mod, items):
        os.makedirs(self.dir(mod), exist_ok=True)
        tmp = self._path(mod) + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(items, f, indent=1, ensure_ascii=False)
        os.replace(tmp, self._path(mod))
        engine.act('write', self._path(mod), f'Saved the change list of {mod} ({len(items)} changes)')

    def add(self, mod, change):
        items = self.list(mod)
        items.append(change)
        self.save(mod, items)

    def add_full(self, mod, lines):
        self.add(mod, {'id': _stamp(), 'time': _now(), 'kind': 'full', 'label': tr('Full reinstall'),
                       'lines': list(lines)[:20]})

    def add_moved(self, mod, label, moved, lines=()):
        """Files moved to the folder they belong in (moved = [[from, to], ...], inside the mod)."""
        self.add(mod, {'id': _stamp(), 'time': _now(), 'kind': 'move', 'label': label, 'moved': list(moved),
                       'lines': list(lines)[:20]})

    def mods(self):
        try:
            return sorted(d for d in os.listdir(self.root) if os.path.isdir(os.path.join(self.root, d)))
        except OSError:
            return []


def _now():
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M')


def _stamp():
    return datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')


def _stat(p):
    try:
        st = os.stat(p)
        return [st.st_size, int(st.st_mtime)]
    except OSError:
        return None


def _same(a, b):
    try:
        if os.path.getsize(a) != os.path.getsize(b):
            return False
        with open(a, 'rb') as fa, open(b, 'rb') as fb:
            while True:
                x, y = fa.read(1 << 20), fb.read(1 << 20)
                if x != y:
                    return False
                if not x:
                    return True
    except OSError:
        return False


def _prune(mod_dir, path):
    d = os.path.dirname(path)
    while os.path.normcase(d) != os.path.normcase(mod_dir) and d.startswith(mod_dir):
        try:
            os.rmdir(d)
        except OSError:
            return
        d = os.path.dirname(d)


# NOTE: Some downloads have read-only files, which Windows won't replace. This caused "Permission denied".
# More: docs/how-it-was-made/patch-only-changes.md#what-went-wrong-first
def _unlock(path):
    """Clear the read-only mark (copied files keep it, and Windows then refuses to overwrite or delete)."""
    try:
        if os.path.exists(path) and not os.access(path, os.W_OK):
            os.chmod(path, stat.S_IREAD | stat.S_IWRITE)
    except OSError:
        pass


def _blocked(path, e):
    return RuntimeError(tr("Windows won't let the plugin change this file:\n{normpath}\n\nIt may be open in the game, xEdit, BodySlide "
                           'or another tool. Close it and try again. ({strerror})', normpath=os.path.normpath(path), strerror=e.strerror or e))


def _put(src, dst):
    """Copy a file into the mod: overwrite even a read-only file, and leave the copy writable."""
    _unlock(dst)
    try:
        shutil.copy2(src, dst)
    except PermissionError as e:
        raise _blocked(dst, e)
    _unlock(dst)


def _delete(path):
    _unlock(path)
    try:
        os.remove(path)
    except PermissionError as e:
        raise _blocked(path, e)


# --------------------------------------------------------------------------- apply / revert
# NOTE: Changes the mod's files, and first keeps a copy of everything it replaces or removes.
# More: docs/how-it-was-made/patch-only-changes.md#undo
def apply(mod_dir, mod, add, remove, fetch, changes, label, prev_rec, new_rec, lines=(), keep=True):
    """Copy `add` into the mod folder and delete `remove`, backing up whatever gets overwritten or
    deleted. fetch([source paths]) -> {source: local file}. Returns the saved change (or None if
    nothing needed doing). Without `keep` the old files are only held until everything is in, then deleted: no undo."""
    cid = _stamp()
    bdir = os.path.join(changes.dir(mod), cid)
    got = fetch([src for src, _ in add.values()]) if add else {}
    missing = [src for src, _ in add.values() if not got.get(src) or not os.path.exists(got[src])]
    if missing:
        raise RuntimeError(tr('{n} file(s) could not be read from the download, e.g. {missing}', n=len(missing), missing=missing[0]))
    change = {'id': cid, 'time': _now(), 'kind': 'patch', 'label': label, 'lines': list(lines),
              'added': [], 'replaced': [], 'removed': [], 'after': {}, 'plugins': [],
              'prev_record': prev_rec, 'new_record': new_rec}
    for key, (src, tgt) in sorted(add.items()):
        if os.path.isdir(got[src]):
            continue
        dst = os.path.join(mod_dir, *tgt.replace('\\', '/').split('/'))
        if os.path.exists(dst):
            if _same(dst, got[src]):
                continue
            b = os.path.join(bdir, 'replaced', *tgt.replace('\\', '/').split('/'))
            os.makedirs(os.path.dirname(b), exist_ok=True)
            shutil.copy2(dst, b)
            change['replaced'].append(tgt)
        else:
            change['added'].append(tgt)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        _put(got[src], dst)
        change['after'][tgt] = _stat(dst)
        if tgt.lower().endswith(engine.PLUGIN_EXTS) and '/' not in tgt.replace('\\', '/'):
            change['plugins'].append(tgt)
    for key, tgt in sorted(remove.items()):
        dst = os.path.join(mod_dir, *tgt.replace('\\', '/').split('/'))
        if not os.path.exists(dst) or os.path.isdir(dst):
            continue                 # folders (7z lists them) aren't removed as files; empty ones are pruned
        b = os.path.join(bdir, 'removed', *tgt.replace('\\', '/').split('/'))
        os.makedirs(os.path.dirname(b), exist_ok=True)
        shutil.copy2(dst, b)
        _delete(dst)
        _prune(mod_dir, dst)
        change['removed'].append(tgt)
    if not (change['added'] or change['replaced'] or change['removed']):
        shutil.rmtree(bdir, ignore_errors=True)
        return None
    if not keep:
        shutil.rmtree(bdir, ignore_errors=True)
        change['nobackup'] = True
    changes.add(mod, change)
    for t in change['added'] + change['replaced']:
        engine.io_seen('write', os.path.join(mod_dir, t))
    engine.act('write', mod_dir, f'Patch-only change "{label}": +{len(change["added"])} added, '
                                 f'{len(change["replaced"])} replaced, −{len(change["removed"])} removed '
                                 + (f'(backups in {bdir})' if keep else '(no backup, as you chose)'))
    return change


# NOTE: Did something else change these files after us? Then undoing could throw that away.
# More: docs/how-it-was-made/patch-only-changes.md#undo
def modified_since(mod_dir, change):
    """Files of the change that something else changed afterwards."""
    out = []
    for t, st in (change.get('after') or {}).items():
        now = _stat(os.path.join(mod_dir, *t.replace('\\', '/').split('/')))
        if now is not None and st is not None and now != st:
            out.append(t)
    return out


# NOTE: Puts the old files back, removes the added ones, and brings back your earlier choices.
# More: docs/how-it-was-made/patch-only-changes.md#undo
def revert(mod_dir, mod, change, changes):
    """Undo one patch-only change. Returns the choice record from before it."""
    bdir = os.path.join(changes.dir(mod), change['id'])
    for t in change.get('added', []):
        p = os.path.join(mod_dir, *t.replace('\\', '/').split('/'))
        if os.path.isfile(p):
            _delete(p)
            _prune(mod_dir, p)
    for kind in ('replaced', 'removed'):
        for t in change.get(kind, []):
            src = os.path.join(bdir, kind, *t.replace('\\', '/').split('/'))
            dst = os.path.join(mod_dir, *t.replace('\\', '/').split('/'))
            if os.path.exists(src):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                _put(src, dst)
    items = changes.list(mod)
    for c in items:
        if c.get('id') == change['id']:
            c['reverted'] = _now()
    changes.save(mod, items)
    engine.act('write', mod_dir, f'Reverted patch-only change "{change.get("label")}" from {change.get("time")}')
    return change.get('prev_record')
