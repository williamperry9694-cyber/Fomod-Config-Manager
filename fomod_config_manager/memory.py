"""Everything the plugin remembers, listed so you can clear any of it (the Memory and Backups page).

Files go to the Windows recycle bin, so clearing one by mistake can be undone there. Mods, downloads and MO2's own
files are never touched, apart from the plugin's own line in a mod's meta.ini ("Installer choices")."""
import datetime
import json
import os
import re

from PyQt6.QtCore import QFile

from . import crashlog, editor, engine, forms, patcher, saving
from .installer import SHARED
from .lang import tr

# key: (title, what clearing it does, important = your own work, ticked one by one)
KINDS = {
    'copies': (tr('Your copies of config files'), tr('You can\'t put your version back any more. The files in your mods stay as '
                  'they are.'), True),
    'choices': (tr('Installer choices'), tr('It forgets what you picked in that mod\'s installer, and guesses it from the mod\'s '
                   'files at the next start.'), True),
    'changes': (tr('Backups of changes to mods'), tr('You can\'t undo that change any more, or earlier ones to the same mod. The mod stays as it is.'), True),
    'updates': (tr('Backups of updates'), tr('You can\'t undo that update any more, or earlier changes to the same mod. The mod stays as it is.'), True),
    'tags': (tr('Tags you set'), tr('The option goes back to the tag the plugin gives it.'), True),
    'ignored': (tr('Ignored options'), tr('The option can show up as a needed patch again.'), True),
    'expected': (tr('Files marked as expected'), tr('The file shows as overridden again in Preferences.'), True),
    'notmine': (tr('Files that aren\'t your edit'), tr('If the file still differs from the mod\'s download, the next scan lists it '
                   'with the tag Edited again.'), True),
    'forms': (tr('Originals of converted plugins'), tr('You can\'t put that plugin\'s original back any more, and it leaves the Form 43 converter\'s list. '
                 'The converted plugin stays in the mod.'), True),
    'orders': (tr('Saved load orders'), tr('You can\'t go back to that order any more. The order you have now stays.'), True),
    'cats': (tr('Categories you changed'), tr('The mod keeps its category in MO2. You can\'t put the old one back any more, and it won\'t be in a report.'), False),
    'reports': (tr('Tag reports'), tr('Tag changes you haven\'t reported on GitHub yet won\'t be offered again.'), False),
    'window': (tr('Window layout and favourites'), tr('Column widths go back to normal, and mods lose their star.'), False),
    'index': (tr('Installer index and last results'), tr('You lose nothing. The next scan just takes longer.'), False),
    'logs': (tr('History and logs'), tr('They start again from empty.'), False),
}


# what the text in the Details column stands for (tooltips)
MEANS = {
    'copies': tr('"Your copy" is your latest version of this file, kept by the plugin. "Older versions" are backups made each '
                 'time the file was about to change: the first one is how the mod shipped it.'),
    'choices': tr('How many options you picked in this mod\'s installer. The plugin uses them to fill in the installer when you '
                  'reinstall, and to know which patches you still need.'),
    'changes': tr('Each change is one time Swap, Merge, Install needed patches or Remove unneeded patches changed this mod. The '
                  'files it replaced or removed are kept so Revert change can undo it.'),
    'tags': tr('The tag you gave this option by right-clicking it in the installer, instead of the one the plugin worked out.'),
    'ignored': tr('The reason you gave when you skipped this option. It isn\'t suggested as a patch while it\'s on this list.'),
    'expected': tr('You said it\'s fine that another mod replaces this file, so it isn\'t marked as a problem.'),
    'forms': tr('You converted this plugin with the Form 43 converter. The file from before, and a report of what changed, are kept.'),
    'orders': tr('Your load order at that moment, for Go back to this one in the Load order tab.'),
    'notmine': tr('You clicked Not my edit on this file, so scans don\'t list it as edited.'),
    'Edited files check': tr('Which config files were compared with their mod\'s download already. Only new or changed ones are '
                             'compared again.'),
    'cats': tr('The category this mod had before you changed it.'),
    'reports': tr('"Waiting" means the next installer\'s summary page offers to report it on GitHub. "Already reported" ones are '
                  'only kept as a record.'),
    'Last page': tr('The window opens on the page you were on last. Without this it opens on FOMODs.'),
    'Column widths': tr('The widths you gave columns by dragging them, and the ones you hid.'),
    'favourite': tr('You starred this mod, so it\'s at the top of the lists.'),
    'Installer index': tr('What\'s inside each installer you\'ve downloaded: pages, options and files. It saves reading them all '
                          'again at every start.'),
    'Your Nexus key': tr('Lets the Updates tab see all files of a mod. Without it, the tab only sees the one you have.'),
    'What Nexus said': tr('Updates tab: whether each file you have is still current on Nexus, and which ones you chose to leave as they are.'),
    'Last scan results': tr('What the last scan found, shown when the window opens while a new scan runs.'),
    'History': tr('The day-by-day list in the History tab.'),
    'Activity log': tr('The list on the Storage page.'),
    'Crash log': tr('Errors in this plugin, for bug reports. Open it with Open crash log.'),
}


def meaning(x):
    """A tooltip for the Details text of one line."""
    text = MEANS.get(x['about'][0]) or MEANS.get(x['about'][1]) or MEANS.get(x['kind'], '')
    if x['kind'] == 'tags' and x.get('tag'):
        from .installer import TAGS
        tag = TAGS.get('need' if x['tag'] == 'patch' else x['tag'])
        if tag:
            text += tr('\n\nWhat "{get}" means: {tag}', get=engine.TAG_NAMES.get(x["tag"], tr("Needs patch")), tag=tag[2])
    return text


def _size(path):
    if os.path.isfile(path):
        return os.path.getsize(path)
    return sum(os.path.getsize(os.path.join(r, f)) for r, ds, fs in os.walk(path) for f in fs)


def _when(path):
    try:
        return datetime.datetime.fromtimestamp(os.path.getmtime(path)).strftime('%Y-%m-%d %H:%M')
    except OSError:
        return ''


# NOTE: Clearing means the recycle bin. If that fails, nothing is deleted.
# More: docs/how-it-was-made/storage.md#memory-and-backups
def trash(path):
    """To the recycle bin. Raises if that fails: nothing is ever deleted for good instead."""
    if not os.path.exists(path):
        return
    r = QFile.moveToTrash(path)
    if not (r[0] if isinstance(r, tuple) else r):
        raise OSError(tr('Windows couldn\'t move it to the recycle bin'))
    engine.act('delete', path, 'You cleared it (moved to the recycle bin)')


class _Copies:
    """One edited file's folder in <data>/Config Changes. Other MO2 instances' copies in the same folder are left alone."""

    def __init__(self, folder):
        self.folder = folder
        self.bk = editor.Backups.at(folder)
        stem = tr('your copy - {safe}.', safe=editor.safe(editor.INSTANCE[0]))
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


def _short(v):
    return re.sub(r'(?<=\d\.\d)(?:\.0)+$', '', v or '') or '?'


def drop_change(tool, mod, changes):
    """The backups of these changes go to the recycle bin. The list of the mod's changes stays, and says so."""
    for c in changes:
        p = patcher.backup_of(tool._changes, mod, c)[0]
        if p:
            trash(p)
    ids, items_ = {c['id'] for c in changes}, tool._changes.list(mod)
    for c in items_:
        if c.get('id') in ids:
            c['nobackup'], c['released'] = True, datetime.date.today().isoformat()
    tool._changes.save(mod, items_)


# NOTE: Lists everything the plugin has saved, with what you'd lose if you clear it.
# More: docs/how-it-was-made/storage.md#memory-and-backups
def items(tool, ui_state, ui_save):
    """[{'kind', 'name', 'detail', 'when', 'size', 'path', 'remove'}]"""
    saving.now()                                        # so that clearing something doesn't bring it back later
    out, data, store = [], tool._data_dir, tool._store

    def add(kind, name, detail, remove, path='', when='', size=None, under=(), tag='', **more):
        """under: names of the fold-outs this line sits in, inside its group."""
        out.append(dict(kind=kind, about=(name, detail), name=tr(name) if kind in ('window', 'index', 'logs') else name, detail=tr(detail), remove=remove, path=path, when=when, size=size, under=under, tag=tag, id=(kind, name, detail, when, path, *under), **more))

    def rewrite(path, value):
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(value, f, indent=1, ensure_ascii=False)
        engine.act('write', path, 'You cleared an entry')

    known = {(r['mod'].lower(), r['rel'].replace('\\', '/').lower()): r['path'] for r in tool._config_rows}

    def where(c, m, f):
        """Which file it is, and if your copy is the one in use."""
        info = c.bk.master() or {}
        mod, rel = info.get('mod') or m, (info.get('rel') or f.replace('__', '/')).replace('\\', '/')
        path = known.get((mod.lower(), rel.lower())) or os.path.join(tool._org.modsPath(), mod, *rel.split('/'))
        try:
            state = c.bk.master_state(path)
        except OSError:
            state = 'none'
        return {'mod': mod, 'rel': rel, 'file': path, 'state': state}

    base = os.path.join(data, editor.FOLDER)
    for m in sorted(os.listdir(base), key=str.lower) if os.path.isdir(base) else []:
        for f in sorted(os.listdir(os.path.join(base, m))) if os.path.isdir(os.path.join(base, m)) else []:
            p = os.path.join(base, m, f)
            try:
                c = _Copies(p)
            except OSError:
                continue
            if c.copy or c.versions:
                n = len(c.versions)
                add('copies', m, f.replace('__', '/').rsplit('/', 1)[-1] + ': ' + ' + '.join(
                    ([tr('your copy')] if c.copy else []) + ([tr('{n} older version{s}', n=n, s="s" * (n != 1))] if n else [])),
                    c.remove, p, _when(p), _size(p), **where(c, m, f))

    def forget_choice(mod):
        m = tool._org.modList().getMod(mod)
        if m is not None:
            m.setPluginSetting(engine.KEY, 'choices', '')
            engine.act('write', os.path.join(tool._org.modsPath(), mod, 'meta.ini'), 'You cleared the saved choices')
        SHARED['records'].pop(mod, None)
    for mod, rec in sorted(SHARED['records'].items(), key=lambda x: x[0].lower()):
        n = sum(len(g.get('selected') or []) for s in rec.get('steps', []) for g in s.get('groups', []))
        add('choices', mod, tr('{n} option{s} picked', n=n, s="s" * (n != 1)), lambda mod=mod: forget_choice(mod),
            os.path.join(tool._org.modsPath(), mod))

    for mod in tool._changes.mods():
        them, mdir = tool._changes.list(mod), os.path.join(tool._org.modsPath(), mod)
        for i, c in enumerate(them):
            if c.get('kind') != 'patch' or c.get('released'):
                continue                                # a full reinstall or a moved file: nothing to go back to
            p, size, _packed = patcher.backup_of(tool._changes, mod, c)
            m = c.get('meta') or {}
            what = c.get('label', '')
            if m:
                what += f': {_short(m.get("version"))} → {_short(m.get("to"))}'
            elif what in (tr('Swap'), tr('Merge'), 'Swap', 'Merge'):
                n = sum(len(c.get(k) or []) for k in ('added', 'replaced', 'removed'))
                what += ': ' + tr('{n} file{s}', n=n, s='s' * (n != 1))
            add('updates' if m else 'changes', mod, what, lambda mod=mod, c=c: drop_change(tool, mod, [c]), p or tool._changes.dir(mod), c.get('time', ''), size or None,
                mod=mod, change=c, cant=patcher.why_not(tool._changes, mod, them, i, mdir), newer=any(x.get('kind') == 'patch' and not x.get('reverted') for x in them[i + 1:]))

    def forget_tag(k):
        store.overrides().pop(k, None)
        rewrite(store.overrides_path, store.overrides())
    # the tags are saved in lower case: take the names as they're written from the installers and the reports
    real = {}
    try:
        with open(store.reports_path, encoding='utf-8') as f:
            seen = [(r['mod'], r['group'], r['option']) for r in json.load(f)]
    except Exception:
        seen = []
    seen += [(r['installer'], r['group'], r['option']) for r in tool._rows]
    for names in seen:
        for i, n in enumerate(names):
            real[(i, n.strip().lower())] = n.strip()
    for k, v in sorted(store.overrides().items()):
        mod, group, option = (real.get((i, n.strip()), n.strip()) for i, n in enumerate((k.split('|', 2) + ['', ''])[:3]))
        add('tags', option, tr('You set: {get}', get=engine.TAG_NAMES.get(v, tr("Needs patch") if v == "patch" else v)),
            lambda k=k: forget_tag(k), store.overrides_path, under=(mod, group or tr('Options')), tag=v)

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
                    add('ignored', f'{parts[0]} → {tr("every option") if parts[1] == "*" else parts[1]}',
                        parts[2] if len(parts) > 2 else '', lambda line=line: forget_ignored(line), store.ignore_path)
    except OSError:
        pass

    for mod, files in sorted(store.cache.get('__expected__', {}).items()):
        for f in files:
            add('expected', f'{mod}: {f}', '', lambda mod=mod, f=f: tool._scanner.flag_expected(mod, f, False),
                store.cache_path)

    def forget_form(x):
        trash(tool.form_log.folder(x))
        tool.form_log.forget(x)

    def form_cant(x):
        if x.get('nobackup'):
            return 'none'
        if not os.path.isdir(os.path.join(tool._org.modsPath(), x['mod'])):
            return 'other'
        if not os.path.isfile(tool.form_log.original(x)):
            return 'gone'
        return '' if forms.state(os.path.join(tool._org.modsPath(), x['mod'], x['name']), x) in ('converted', 'changed') else 'done'
    for x in tool.form_log.items:
        p = tool.form_log.folder(x)
        add('forms', x['name'], x['mod'] + ' · ' + tr('form {v_from} → {to}', v_from=x["from"], to=x["to"]), lambda x=x: forget_form(x), p, x['time'],
            _size(p) if os.path.isdir(p) else 0, item=x, file=os.path.join(tool._org.modsPath(), x['mod'], x['name']), cant=form_cant(x))

    edits = tool.edits
    for k, v in sorted(edits.not_mine.items()):
        add('notmine', f'{v["mod"]}: {v["rel"]}', tr('not your edit'),
            lambda k=k: (edits.not_mine.pop(k, None), edits.seen.pop(k, None), edits.save()), edits.path, v.get('time', ''))

    try:
        with open(store.reports_path, encoding='utf-8') as f:
            reports = json.load(f)
    except Exception:
        reports = []

    def forget_report(r):
        with open(store.reports_path, encoding='utf-8') as f:
            rewrite(store.reports_path, [x for x in json.load(f) if x != r])
    for r in reports:
        add('reports', f'{r["mod"]} → {r["option"]}', tr('already reported') if r.get('reported') else tr('waiting to be reported'),
            lambda r=r: forget_report(r), store.reports_path, r.get('time', ''))

    from . import catpage
    ch = catpage.Changes(data, tool._paths()[2])

    def forget_cat(k):
        now = catpage.Changes(data, tool._paths()[2])
        if now.items.pop(k, None):
            now.save()
        d = getattr(tool, '_dialog', None)
        if d is not None:
            d._c_done = None
            d._cats_changed()
    for k, x in sorted(ch.items.items()):
        add('cats', x['mod'], tr('before: {name}', name=', '.join(x['was']) or tr('none')), lambda k=k: forget_cat(k), ch.path, x['time'])

    def forget_ui(fn):
        fn()
        if ui_save[0]:
            ui_save[0]()
    if ui_state.get('columns') or ui_state.get('hidden'):
        add('window', 'Column widths', tr('and hidden columns, in {n} tables (seen after a restart)', n=len(set(ui_state["columns"]) | set(ui_state.get("hidden", {})))),
            lambda: forget_ui(lambda: (ui_state['columns'].clear(), ui_state.get('hidden', {}).clear())), tool._ui_path)
    if ui_state.get('page'):
        d = getattr(tool, '_dialog', None)
        add('window', 'Last page', re.sub(r'\s*[(·].*', '', d.tabs.tabText(d.last_page())) if d is not None else '', lambda: forget_ui(lambda: ui_state.pop('page', None)), tool._ui_path)
    for m in sorted(ui_state.get('favorites', []), key=str.lower):
        add('window', f'★ {m}', 'favourite', lambda m=m: forget_ui(lambda: ui_state['favorites'].remove(m)), tool._ui_path)

    profile = tool.profile_name()
    for x in list(tool.orders.items):
        add('orders', tr(x['label']), tr('{n} plugins, profile {profile}', n=len(x["order"]), profile=x["profile"]),
            lambda x=x: (tool.orders.items.remove(x), tool.orders.save()), tool.orders.path, x['time'], order=x,
            cant='' if x['profile'] == profile else 'profile')

    def forget_index():
        kept = {k: v for k, v in store.cache.items() if k == '__expected__'}
        store.cache.clear()
        store.cache.update(kept)
        store.save_cache()
    n = len([k for k in store.cache if not k.startswith('__')])
    if n:
        add('index', 'Installer index', tr('{n} downloads read', n=n), forget_index, store.cache_path, _when(store.cache_path),
            _size(store.cache_path) if os.path.exists(store.cache_path) else 0)
    if edits.seen:
        add('index', 'Edited files check', tr('{n} files compared', n=len(edits.seen)), lambda: (edits.seen.clear(), edits.save()),
            edits.path, _when(edits.path), _size(edits.path) if os.path.exists(edits.path) else 0)
    from . import nexuskey
    if nexuskey.offered() and nexuskey.load():
        add('index', 'Your Nexus key', tr('in Windows\' Credential Manager, not in a file'), lambda: nexuskey.save(''))
    ans = getattr(tool, 'answers', None)
    if ans is not None and (ans.items or ans.skips):
        add('index', 'What Nexus said', tr('{n} answers', n=len(ans.items)), lambda: (ans.items.clear(), ans.skips.clear(), ans.save()),
            ans.path, _when(ans.path), _size(ans.path) if os.path.exists(ans.path) else 0)
    for name, p, kind, detail in (
            ('Last scan results', tool._results_path, 'index', tr('so the window opens straight away')),
            ('History', tool._history.path, 'logs', tr('installs, changes and fixes')),
            ('Activity log', tool._activity.path, 'logs', tr('every file the plugin read or wrote')),
            ('Crash log', crashlog.path(), 'logs', tr('errors in the plugin'))):
        if p and os.path.exists(p):
            add(kind, name, detail, lambda p=p: trash(p), p, _when(p), _size(p))
    order = list(KINDS)
    return sorted(out, key=lambda x: order.index(x['kind']))
