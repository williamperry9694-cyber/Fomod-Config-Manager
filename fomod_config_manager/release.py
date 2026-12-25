"""Release space: pack what can be packed, and let go of the oldest, instead of clearing everything (Memory and Backups)."""
import datetime
import json
import os
import zlib

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QCheckBox, QComboBox, QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QProgressBar, QPushButton, QVBoxLayout

from . import crashcatch, crashlog, editor, engine, look, patcher
from .lang import tr
from .memory import trash

GREEN, GREY = '#7ddc8a', '#8a8a8a'
MB = 1048576
SAMPLE = 262144         # so much of each file is really packed, to say how small it gets
# choice: (what you can pick, what's picked at first)
PICKS = {'changes': ((7, 14, 30, 60, 90, 180, 365), 30), 'versions': ((1, 3, 5, 10, 20), 5), 'orders': ((3, 5, 10, 20), 10),
         'logs': ((30, 90, 180, 365), 90), 'limit': ((50, 100, 250, 500, 1024, 2048), 100)}
WARN, WARN_AT = (50, 100, 250, 500, 1024, 2048, 5120, 0), 500       # MB, 0 = never
OLD = ('undone', 'changes', 'versions', 'orders', 'logs', 'gone')


def size_text(n):
    return tr('{n:.1f} MB', n=n / MB) if n >= MB else tr('{n} KB', n=max(1, round(n / 1024))) if n else tr('0 KB')


def limit_text(n):
    return tr('{n} GB', n=n // 1024) if n >= 1024 and n % 1024 == 0 else tr('{n} MB', n=n) if n else tr('never')


def options(ui):
    """What you picked last time: {'pack': True, 'changes': [False, 30], …, 'auto': [False, 100]}"""
    o = ui.setdefault('release', {})
    o.setdefault('pack', True)
    for k in OLD:
        o.setdefault(k, [False, PICKS[k][1] if k in PICKS else 0])
    o.setdefault('auto', [False, PICKS['limit'][1]])
    return o


_guessed = {}


def guess(folder, size):
    """About how small a backup gets: a piece from the middle of each file is really packed."""
    if folder not in _guessed:
        took = left = 0
        for r, _ds, fs in os.walk(folder):
            for f in fs:
                p = os.path.join(r, f)
                try:
                    n = os.path.getsize(p)
                    with open(p, 'rb') as h:
                        h.seek(max(0, n // 2 - SAMPLE // 2))
                        part = h.read(SAMPLE)
                except OSError:
                    continue
                took += n
                left += min(n, len(zlib.compress(part, 1)) / max(1, len(part)) * n) + 120
        _guessed[folder] = left / took if took else 1
    return round(size * min(1, _guessed[folder]))


def _log_days(path, history):
    """[(day, bytes)] of a log"""
    out = {}
    try:
        with open(path, encoding='utf-8') as f:
            day = ''
            for l in f:
                if l.startswith('## 20' if history else '| 20'):
                    day = l[3:13] if history else l[2:12]
                if day:
                    out[day] = out.get(day, 0) + len(l.encode())
    except OSError:
        pass
    return sorted(out.items())


# NOTE: What there is, and how much of it could go. Nothing is changed here, and it runs beside Mod Organizer.
# More: docs/how-it-was-made/storage.md#release-space
def scan(tool, keep_names=(), guesses=True):
    """keep_names: downloads that installed mods came from. Their index is needed for Swap, also when the download is gone."""
    s = {'changes': [], 'versions': [], 'orders': [], 'logs': [], 'gone': [], 'total': 0}
    for mod in tool._changes.mods():
        for c in tool._changes.list(mod):
            if c.get('kind') != 'patch':
                continue
            path, n, done = patcher.backup_of(tool._changes, mod, c)
            if path:
                s['changes'].append({'mod': mod, 'change': c, 'path': path, 'size': n, 'packed': done, 'time': c.get('time', ''),
                                     'after': n if done or not guesses else guess(path, n)})
                s['total'] += n
    base = os.path.join(tool._data_dir, editor.FOLDER)
    for m in os.listdir(base) if os.path.isdir(base) else []:
        for f in os.listdir(os.path.join(base, m)) if os.path.isdir(os.path.join(base, m)) else []:
            d = os.path.join(base, m, f)
            try:
                bk = editor.Backups.at(d)
                mine, sizes = bk.mine(), {}
                for n in os.listdir(d):
                    sizes[n] = os.path.getsize(os.path.join(d, n))
            except OSError:
                continue
            s['total'] += sum(sizes.values())
            s['versions'].append((d, [(e['file'], sizes.get(e['file'], 0)) for e in mine]))
    s['orders'] = [(x, len(json.dumps(x, ensure_ascii=False))) for x in tool.orders.items]
    for p, history in ((tool._history.path, True), (tool._activity.path, False)):
        s['logs'].append((p, history, _log_days(p, history)))
    here = {n.lower() for n in _names(tool)} | {n.lower() for n in keep_names if n}
    cache = tool._store.cache
    s['gone'] = [(k, cache.size(k)) for k in cache if not k.startswith('__') and k.rsplit('|', 1)[0].lower() not in here]
    for p in (tool._store.cache_path, tool._results_path, tool.edits.path, tool.answers.path, tool.orders.path, tool._history.path, tool._activity.path, crashlog.path()):
        try:
            s['total'] += os.path.getsize(p)
        except (OSError, TypeError):
            pass
    s['total'] += patcher._bytes(tool.form_log.root)
    return s


def _names(tool):
    try:
        return os.listdir(tool._org.downloadsPath())
    except OSError:
        return []


def came_from(tool):
    """The downloads your mods were installed from, from the last scan and what MO2 says."""
    out = []
    for m in tool._org.modList().allModsByProfilePriority():
        try:
            out.append(os.path.basename(engine.read_meta(os.path.join(tool._org.modsPath(), m))['general'].get('installationFile', '').strip().strip('"').replace('\\', '/')))
        except Exception:
            pass
    return out


def picked(s, o, today=None):
    """What your choices come to: {choice: (how many, bytes, [the things])}. A backup that goes isn't packed first."""
    today = today or datetime.date.today()
    out, going = {}, set()
    before = lambda days: (today - datetime.timedelta(days=days)).isoformat()
    undone = [x for x in s['changes'] if x['change'].get('reverted')]
    old = [x for x in s['changes'] if x['time'][:10] < before(o['changes'][1])]
    for k, things in (('undone', undone), ('changes', old)):
        out[k] = len(things), sum(x['size'] for x in things), things
        if o[k][0]:
            going |= {x['path'] for x in things}
    to_pack = [x for x in s['changes'] if not x['packed'] and x['path'] not in going and x['after'] < x['size'] * 0.95]
    out['pack'] = len(to_pack), sum(x['size'] - x['after'] for x in to_pack), to_pack
    n = o['versions'][1]                                # the first one is how the mod shipped the file: that one stays too
    v = [(d, f, z) for d, files in s['versions'] for f, z in files[1:-n]]
    out['versions'] = len(v), sum(z for _d, _f, z in v), v
    seen, lo = {}, []
    for x, z in s['orders']:
        seen[x['profile']] = seen.get(x['profile'], 0) + 1
        if seen[x['profile']] > o['orders'][1]:
            lo.append((x, z))
    out['orders'] = len(lo), sum(z for _x, z in lo), lo
    cut = before(o['logs'][1])
    days = [(p, h, d, z) for p, h, ds in s['logs'] for d, z in ds if d < cut]
    out['logs'] = len({d for _p, _h, d, _z in days}), sum(z for *_a, z in days), [(p, h, cut) for p, h in dict.fromkeys((p, h) for p, h, _d, _z in days)]
    out['gone'] = len(s['gone']), sum(z for _k, z in s['gone']), [k for k, _z in s['gone']]
    return out


def freed(got, o):
    return sum(got[k][1] for k in OLD if o[k][0] and not (k == 'changes' and o['undone'][0])) + (got['pack'][1] if o['pack'] else 0) + (
        sum(x['size'] for x in got['changes'][2] if not x['change'].get('reverted')) if o['changes'][0] and o['undone'][0] else 0)


# ------------------------------------------------------------------- doing it
def _cut_log(path, history, cut):
    """The older days go to the recycle bin as a file of their own."""
    with open(path, encoding='utf-8') as f:
        lines = f.readlines()
    keep, old, day = [], [], ''
    for l in lines:
        if l.startswith('## 20' if history else '| 20'):
            day = l[3:13] if history else l[2:12]
        (old if day and day < cut else keep).append(l)
    if not old:
        return
    part = f'{os.path.splitext(path)[0]} (before {cut}).md'
    with open(part, 'w', encoding='utf-8') as f:
        f.writelines(old)
    with open(path + '.tmp', 'w', encoding='utf-8') as f:
        f.writelines(keep)
    os.replace(path + '.tmp', path)
    trash(part)


def steps(tool, got, o):
    """The work in small pieces: a generator of (text, function, does it run beside MO2)."""
    gone = {}
    for k in ('undone', 'changes'):
        for x in got[k][2] if o[k][0] else []:
            gone[x['path']] = x
    by = {}
    for x in gone.values():
        by.setdefault(x['mod'], []).append(x)

    def drop(mod, xs):
        for x in xs:
            trash(x['path'])
        ids, items = {x['change']['id'] for x in xs}, tool._changes.list(mod)
        for c in items:
            if c.get('id') in ids:
                c['nobackup'], c['released'] = True, datetime.date.today().isoformat()
        tool._changes.save(mod, items)
    for mod, xs in by.items():
        yield mod, lambda mod=mod, xs=xs: drop(mod, xs), False
    if o['versions'][0]:
        byd = {}
        for d, f, _z in got['versions'][2]:
            byd.setdefault(d, []).append(f)

        def thin(d, fs):
            bk = editor.Backups.at(d)
            left = [e for e in bk.index() if e['file'] not in fs]
            for f in fs:
                trash(os.path.join(d, f))
            bk._save_index(left)
        for d, fs in byd.items():
            yield os.path.basename(d), lambda d=d, fs=set(fs): thin(d, fs), False
    if o['orders'][0] and got['orders'][2]:
        def fewer():
            out = [id(x) for x, _z in got['orders'][2]]
            tool.orders.items = [x for x in tool.orders.items if id(x) not in out]
            tool.orders.save()
        yield tr('Saved load orders'), fewer, False
    if o['logs'][0]:
        for p, h, cut in got['logs'][2]:
            yield os.path.basename(p), lambda p=p, h=h, cut=cut: _cut_log(p, h, cut), False
    if o['gone'][0] and got['gone'][2]:
        def forget():
            for k in got['gone'][2]:
                tool._store.cache.pop(k, None)
            tool._store.save_cache()
        yield tr('Installer index'), forget, False
    if o['pack']:
        for x in got['pack'][2]:
            yield x['mod'], lambda x=x: patcher.pack(tool._changes, x['mod'], x['change']), True


_running = []           # Qt doesn't hold on to a job, so it's kept here until it's done


class Job:
    """Does the steps one after another, without holding MO2 up."""

    def __init__(self, tool, got, o, say, then):
        self.tool, self.say, self.then, self.bad, self.stop = tool, say, then, [], False
        self.todo = list(steps(tool, got, o))
        self.n = len(self.todo)
        _running.append(self)
        QTimer.singleShot(0, self._next)

    def _next(self):
        end = datetime.datetime.now() + datetime.timedelta(milliseconds=40)
        while self.todo and not self.stop:
            name, fn, beside = self.todo.pop(0)
            self.say(self.n - len(self.todo), self.n, name)
            if beside:
                self.tool.run_bg(lambda: self._try(name, fn), lambda _r: self._next())
                return
            self._try(name, fn)
            if datetime.datetime.now() > end:
                QTimer.singleShot(0, self._next)
                return
        _running.remove(self)
        self.then(self.bad)

    def _try(self, name, fn):
        try:
            fn()
        except Exception as e:
            crashlog.log('Error releasing space', repr(e))
            self.bad.append(f'{name}: {e}')


def log(tool, before, after, bad, by_itself=False):
    tool._history.add(tr('Released space by itself') if by_itself else tr('Released space'),
                      [f'{size_text(before)} → {size_text(after)}'] + [tr('Couldn\'t release {what}', what=b) for b in bad])


# NOTE: Only if you ticked it: when everything together is over your limit, your last choices are done once more.
# More: docs/how-it-was-made/storage.md#release-space
def by_itself(tool, ui):
    o = options(ui)
    if not o['auto'][0]:
        return
    names = came_from(tool)

    def found(s):
        if not s or s['total'] < o['auto'][1] * MB:
            return
        got = picked(s, o)
        if freed(got, o) < MB:
            return                                      # nothing worth doing
        Job(tool, got, o, lambda *_a: None, lambda bad: tool.run_bg(lambda: scan(tool, names, False)['total'], lambda t: log(tool, s['total'], t or 0, bad, True)))
    tool.run_bg(lambda: scan(tool, names), found)


# ------------------------------------------------------------------- the window
class ReleaseDialog(QDialog):
    def __init__(self, parent, tool, ui, save):
        super().__init__(parent)
        self.tool, self.o, self._save, self.s, self.job = tool, options(ui), save, None, None
        self.setWindowTitle(tr('Release space'))
        self.setStyleSheet(look.sheet(look.accent()) + '#card { border: 1px solid #6a6d73; border-radius: 6px; }')
        self.setFixedWidth(780)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 16, 20, 14)
        lay.setSpacing(12)
        top = QHBoxLayout()
        top.addWidget(QLabel('<span style="font-size:15pt"><b>' + tr('Release space') + '</b></span>'), 1)
        self.sum = QLabel(tr('⏳ Measuring…'))
        top.addWidget(self.sum)
        lay.addLayout(top)
        self.rows = {}
        g = self._card(lay, tr('Pack it: you lose nothing'), tr('Like a zip. A backup opens by itself when you undo something. The installer index and the last results are always packed.'))
        self._row(g, 'pack', tr('Backups of changes to mods'), tr('Each backup becomes one zip. Every file in it is compared with the original before that\'s deleted.'))
        g = self._card(lay, tr('Let go of the oldest'), tr('These go to the recycle bin, so the space is free after you empty it. The rest stays.'))
        days, newest = lambda n: tr('{n} days', n=n), str
        self._row(g, 'undone', tr('Backups of changes you already undid'), tr('The mod is back to how it was, so nothing needs them any more.'))
        self._row(g, 'changes', tr('Backups of changes older than'), tr('You can\'t undo those changes any more. The mods stay as they are.'), days)
        self._row(g, 'versions', tr('Older versions of config files: keep the newest'), tr('For each file. Your copy, and the version the mod came with, always stay.'), newest)
        self._row(g, 'orders', tr('Saved load orders: keep the newest'), tr('For each profile. The order you have now stays.'), newest)
        self._row(g, 'logs', tr('History and activity log older than'), tr('Only the older days go. The rest of the log stays as it is.'), days)
        self._row(g, 'gone', tr('Index of downloads you don\'t have any more'), tr('Only for downloads that none of your mods came from. If you download one again, it\'s read again.'))
        auto = QHBoxLayout()
        self.auto = QCheckBox(tr('Do this by itself when it\'s more than'))
        self.auto.setToolTip(tr('Checked a little after MO2 starts. It does what\'s ticked here, and writes it in the History.'))
        self.auto.setChecked(self.o['auto'][0])
        self.limit = self._combo('limit', self.o['auto'], limit_text)
        self.auto.toggled.connect(lambda on: (self.o['auto'].__setitem__(0, on), self._save()))
        auto.addWidget(self.auto)
        auto.addWidget(self.limit)
        auto.addStretch(1)
        lay.addLayout(auto)
        self.bar = QProgressBar()
        self.bar.hide()
        lay.addWidget(self.bar)
        foot = QHBoxLayout()
        foot.addStretch(1)
        self.no = look.style(QPushButton(tr('Cancel')), 'quiet')
        self.no.setToolTip(tr('Close without releasing anything'))
        self.no.clicked.connect(self.reject)
        self.go = look.style(QPushButton(tr('Release')), 'main')
        self.go.setToolTip(tr('Does what\'s ticked. Your mods and downloads aren\'t touched'))
        self.go.setEnabled(False)
        self.go.clicked.connect(self._go)
        foot.addWidget(self.no)
        foot.addWidget(self.go)
        lay.addLayout(foot)
        crashcatch.watch(self, tr('Release space'))
        from .installer import wrap_tips
        wrap_tips(self)
        self._names = came_from(tool)
        tool.run_bg(lambda: scan(tool, self._names), self._found)

    def _card(self, lay, title, note):
        f = QFrame()
        f.setObjectName('card')
        g = QGridLayout(f)
        g.setContentsMargins(14, 10, 14, 12)
        g.setHorizontalSpacing(12)
        g.setVerticalSpacing(8)
        g.setColumnStretch(0, 1)
        g.addWidget(QLabel(f'<b>{title}</b>'), 0, 0, 1, 3)
        n = QLabel(note)
        n.setWordWrap(True)
        n.setStyleSheet(f'color: {GREY}')
        g.addWidget(n, 1, 0, 1, 3)
        lay.addWidget(f)
        return g

    def _combo(self, k, keep, text):
        c = QComboBox()
        c.setFixedWidth(120)
        have = sorted(set(PICKS[k][0]) | {keep[1]})
        for n in have:
            c.addItem(text(n), n)
        c.setCurrentIndex(have.index(keep[1]))
        c.activated.connect(lambda _i: (keep.__setitem__(1, c.currentData()), self._save(), self._count()))
        return c

    def _row(self, g, k, text, tip, pick=None):
        i, c = g.rowCount(), QCheckBox(text)
        c.setToolTip(tip)
        c.setChecked(self.o[k] if k == 'pack' else self.o[k][0])

        def on(v):
            if k == 'pack':
                self.o[k] = v
            else:
                self.o[k][0] = v
            self._save()
            self._count()
        c.toggled.connect(on)
        g.addWidget(c, i, 0)
        combo = None
        if pick:
            combo = self._combo(k, self.o[k], pick)
            combo.setToolTip(tip)
            g.addWidget(combo, i, 1)
        n = QLabel('…')
        n.setMinimumWidth(150)
        n.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        g.addWidget(n, i, 2)
        self.rows[k] = c, combo, n

    def _found(self, s):
        if s is None:
            self.sum.setText(tr('Couldn\'t measure it. It\'s in the crash log.'))
            return
        self.s = s
        self._count()

    def _count(self):
        if self.s is None or self.job is not None:
            return
        self.got = picked(self.s, self.o)
        for k, (_c, _combo, n) in self.rows.items():
            many, size, _t = self.got[k]
            n.setText(tr('frees {size}', size=size_text(size)) if size >= 1024 else tr('nothing yet') if not many else tr('less than 1 KB'))
            n.setStyleSheet(f'color: {GREEN}; font-weight: bold' if size >= 1024 else f'color: {GREY}')
        f = freed(self.got, self.o)
        t = self.s['total']
        self.sum.setText(f'<span style="font-size:13pt">{size_text(t)} → <b style="color:{GREEN}">{size_text(max(0, t - f))}</b></span>' if f else
                         f'<span style="font-size:13pt">{size_text(t)}</span>')
        self.go.setText(tr('Release {size}', size=size_text(f)) if f else tr('Nothing to release'))
        self.go.setEnabled(bool(f))

    def _go(self):
        if self.tool.scanning():
            self.sum.setText(tr('A scan is still running. Try again when it\'s done.'))
            return
        for c, combo, _n in self.rows.values():
            c.setEnabled(False)
            if combo:
                combo.setEnabled(False)
        self.go.setEnabled(False)
        self.no.setText(tr('Stop'))
        self.no.setToolTip(tr('Stops after the one it\'s on. What\'s done stays done'))
        self.bar.show()

        def say(i, n, name):
            self.bar.setRange(0, n)
            self.bar.setValue(i - 1)
            self.bar.setFormat(name.replace('%', '') + '  %p%')
        self.job = Job(self.tool, self.got, self.o, say, self._done)

    def _done(self, bad):
        self.bar.setValue(self.bar.maximum())

        def then(total):
            total = total or 0
            log(self.tool, self.s['total'], total, bad)
            self.result = self.s['total'], total, bad
            super(ReleaseDialog, self).accept()
        self.tool.run_bg(lambda: scan(self.tool, self._names, False)['total'], then)

    def reject(self):
        if self.job is not None:                        # it's busy: finish the one it's on
            self.job.stop = True
            return
        super().reject()
