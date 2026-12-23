"""Everything the plugin remembers, listed so you can clear any of it (Storage tab → What it remembers).

Files go to the Windows recycle bin, so clearing one by mistake can be undone there. Mods, downloads and MO2's own
files are never touched, apart from the plugin's own line in a mod's meta.ini ("Installer choices")."""
import datetime
import json
import os

from PyQt6.QtCore import QFile

from . import crashlog, editor, engine
from .installer import SHARED

# key: (title, what clearing it does, important = your own work, ticked one by one)
KINDS = {
    'copies': ('Your copies of config files', 'The plugin\'s own copy and the older versions of each file you edited. The '
               'files in your mods stay as they are, but you can\'t put your version back any more.', True),
    'choices': ('Installer choices', 'What you picked in each mod\'s installer. It gets worked out from the mod\'s files at '
                'the next start, which can be less exact.', True),
    'changes': ('Backups of changes to mods', 'What Swap, Merge and Install needed patches replaced or removed. The mods stay '
                'as they are, but Revert change stops working for them.', True),
    'tags': ('Tags you set', 'The option goes back to the tag the plugin gives it.', True),
    'ignored': ('Ignored options', 'The option can show up as a needed patch again.', True),
    'expected': ('Files marked as expected', 'The file counts as overridden again in Preferences.', True),
    'reports': ('Tag reports', 'Tag changes waiting to be reported on GitHub, and ones already sent.', False),
    'window': ('Window layout and favourites', 'Column widths and starred mods.', False),
    'index': ('Installer index and last results', 'Nothing is lost: it\'s all read again at the next scan, which takes longer '
              'that one time.', False),
    'logs': ('History and logs', 'History, the activity log and the crash log start again from empty.', False),
}


def _size(path):
    if os.path.isfile(path):
        return os.path.getsize(path)
    return sum(os.path.getsize(os.path.join(r, f)) for r, ds, fs in os.walk(path) for f in fs)


def _when(path):
    try:
        return datetime.datetime.fromtimestamp(os.path.getmtime(path)).strftime('%Y-%m-%d %H:%M')
    except OSError:
        return ''


def trash(path):
    """To the recycle bin. Raises if that fails: nothing is ever deleted for good instead."""
    if not os.path.exists(path):
        return
    r = QFile.moveToTrash(path)
    if not (r[0] if isinstance(r, tuple) else r):
        raise OSError('Windows couldn\'t move it to the recycle bin')
    engine.act('delete', path, 'You cleared it (moved to the recycle bin)')


class _Copies:
    """One edited file's folder in <data>/backups. Other MO2 instances' copies in the same folder are left alone."""

    def __init__(self, folder):
        self.folder = folder
        self.bk = editor.Backups.__new__(editor.Backups)
        self.bk.dir, self.bk.index_path = folder, os.path.join(folder, 'index.json')
        stem = f'your copy - {editor.safe(editor.INSTANCE[0])}.'
        names = os.listdir(folder)
        self.copy = [n for n in names if n.startswith(stem)]
        self.others = [n for n in names if n.startswith('your copy - ') and n not in self.copy]
        self.versions = self.bk.mine()
        self.other_versions = len(self.bk.index()) - len(self.versions)

    def remove(self):
        if not self.others and not self.other_versions:
            trash(self.folder)
            return
        for n in self.copy + [e['file'] for e in self.versions]:
            trash(os.path.join(self.folder, n))
        self.bk._save_index([e for e in self.bk.index() if e not in self.versions])


def items(tool, ui_state, ui_save):
    """[{'kind', 'name', 'detail', 'when', 'size', 'path', 'remove'}]"""
    out, data, store = [], tool._data_dir, tool._store

    def add(kind, name, detail, remove, path='', when='', size=None):
        out.append(dict(kind=kind, name=name, detail=detail, remove=remove, path=path, when=when, size=size))

    def rewrite(path, value):
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(value, f, indent=1, ensure_ascii=False)
        engine.act('write', path, 'You cleared an entry')

    base = os.path.join(data, 'backups')
    for m in sorted(os.listdir(base), key=str.lower) if os.path.isdir(base) else []:
        for f in sorted(os.listdir(os.path.join(base, m))) if os.path.isdir(os.path.join(base, m)) else []:
            p = os.path.join(base, m, f)
            try:
                c = _Copies(p)
            except OSError:
                continue
            if c.copy or c.versions:
                n = len(c.versions)
                add('copies', f'{m}: {f.replace("__", "/")}', ' + '.join(
                    (['your copy'] if c.copy else []) + ([f'{n} older version{"s" * (n != 1)}'] if n else [])),
                    c.remove, p, _when(p), _size(p))

    def forget_choice(mod):
        m = tool._org.modList().getMod(mod)
        if m is not None:
            m.setPluginSetting(engine.KEY, 'choices', '')
            engine.act('write', os.path.join(tool._org.modsPath(), mod, 'meta.ini'), 'You cleared the saved choices')
        SHARED['records'].pop(mod, None)
    for mod, rec in sorted(SHARED['records'].items(), key=lambda x: x[0].lower()):
        n = sum(len(g.get('selected') or []) for s in rec.get('steps', []) for g in s.get('groups', []))
        add('choices', mod, f'{n} option{"s" * (n != 1)} picked', lambda mod=mod: forget_choice(mod),
            os.path.join(tool._org.modsPath(), mod))

    for mod in tool._changes.mods():
        p, n = tool._changes.dir(mod), len(tool._changes.list(mod))
        add('changes', mod, f'{n} change{"s" * (n != 1)}', lambda p=p: trash(p), p, _when(p), _size(p))

    def forget_tag(k):
        store.overrides().pop(k, None)
        rewrite(store.overrides_path, store.overrides())
    for k, v in sorted(store.overrides().items()):
        mod, group, option = (k.split('|') + ['', ''])[:3]
        add('tags', f'{mod} → {option}', f'You set: {engine.TAG_NAMES.get(v, "Needs patch" if v == "patch" else v)}',
            lambda k=k: forget_tag(k), store.overrides_path)

    def forget_ignored(line):
        with open(store.ignore_path, encoding='utf-8') as f:
            lines = f.readlines()
        if line in lines:
            lines.remove(line)
        with open(store.ignore_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        engine.act('write', store.ignore_path, 'You cleared an entry')
    try:
        with open(store.ignore_path, encoding='utf-8') as f:
            for line in f:
                parts = [x.strip() for x in line.split('|')]
                if len(parts) >= 2 and not line.lstrip().startswith('#'):
                    add('ignored', f'{parts[0]} → {"every option" if parts[1] == "*" else parts[1]}',
                        parts[2] if len(parts) > 2 else '', lambda line=line: forget_ignored(line), store.ignore_path)
    except OSError:
        pass

    for mod, files in sorted(store.cache.get('__expected__', {}).items()):
        for f in files:
            add('expected', f'{mod}: {f}', '', lambda mod=mod, f=f: tool._scanner.flag_expected(mod, f, False),
                store.cache_path)

    try:
        with open(store.reports_path, encoding='utf-8') as f:
            reports = json.load(f)
    except Exception:
        reports = []

    def forget_report(r):
        with open(store.reports_path, encoding='utf-8') as f:
            rewrite(store.reports_path, [x for x in json.load(f) if x != r])
    for r in reports:
        add('reports', f'{r["mod"]} → {r["option"]}', 'already reported' if r.get('reported') else 'waiting to be reported',
            lambda r=r: forget_report(r), store.reports_path, r.get('time', ''))

    def forget_ui(fn):
        fn()
        if ui_save[0]:
            ui_save[0]()
    if ui_state.get('columns'):
        add('window', 'Column widths', f'{len(ui_state["columns"])} tables (seen after a restart)',
            lambda: forget_ui(lambda: ui_state['columns'].clear()), tool._ui_path)
    for m in sorted(ui_state.get('favorites', []), key=str.lower):
        add('window', f'★ {m}', 'favourite', lambda m=m: forget_ui(lambda: ui_state['favorites'].remove(m)), tool._ui_path)

    def forget_index():
        kept = {k: v for k, v in store.cache.items() if k == '__expected__'}
        store.cache.clear()
        store.cache.update(kept)
        store.save_cache()
    n = len([k for k in store.cache if not k.startswith('__')])
    if n:
        add('index', 'Installer index', f'{n} downloads read', forget_index, store.cache_path, _when(store.cache_path),
            _size(store.cache_path) if os.path.exists(store.cache_path) else 0)
    for name, p, kind, detail in (
            ('Last scan results', tool._results_path, 'index', 'so the window opens straight away'),
            ('History', tool._history.path, 'logs', 'installs, changes and fixes'),
            ('Activity log', tool._activity.path, 'logs', 'every file the plugin read or wrote'),
            ('Crash log', crashlog.path(), 'logs', 'errors in the plugin')):
        if p and os.path.exists(p):
            add(kind, name, detail, lambda p=p: trash(p), p, _when(p), _size(p))
    order = list(KINDS)
    return sorted(out, key=lambda x: order.index(x['kind']))
