"""Installing a newer version of a mod you already have: only what changed, everything, or as a separate mod.

For mods without a FOMOD installer. The ones with an installer have Swap for this (installer.py).
"""
import html
import os
import re
import shutil
import tempfile
import threading
import zipfile
import zlib

import mobase
from PyQt6.QtCore import QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QBrush, QColor
from PyQt6.QtWidgets import QDialog, QGridLayout, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QProgressBar, QPushButton, QSplitter, QStackedWidget, QStyledItemDelegate, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget

from . import backups, crashcatch, crashlog, editor, engine, look, merging, updates, sweep
from .lang import tr

DATA = {'meshes', 'textures', 'scripts', 'source', 'sound', 'music', 'interface', 'skse', 'seq', 'strings', 'video', 'shaders', 'shadersfx',
        'lodsettings', 'grass', 'facegen', 'calientetools', 'nemesis_engine', 'pandora_engine', 'dyndolod', 'mcm', 'materials', 'dialogueviews',
        'keyworditemdistributor', 'lightplacer', 'platform', 'root', 'tools', 'edit scripts', 'bashtags', 'docs', 'netscriptframework'}
DOCS = re.compile(r'(?i)(?:^|/)[^/]*(?:read ?me|licen[cs]e|change ?log|credits|permission|install)[^/]*$|\.(?:txt|md|pdf|rtf|docx?|jpe?g|png|webp|url)$')


# ------------------------------------------------------------------- which mod is it for
# NOTE: A download is an update if you have a mod from the same page, made from a file with the same name but another number.
# More: docs/how-it-was-made/updating.md#is-it-an-update
def find(org, archive):
    """{'mod', 'old', 'version', 'before'} if this download is another version of a mod you have, or None."""
    if not archive or not os.path.isfile(archive + '.meta'):
        return None
    g = updates.ini(archive + '.meta').get('general', {})
    mid, fid = g.get('modid', ''), g.get('fileid', '')
    if not (mid.isdigit() and fid.isdigit() and int(mid) > 0 and int(fid) > 0):
        return None
    ml, found = org.modList(), []
    for name in ml.allMods():
        m = ml.getMod(name)
        if m is None or m.nexusId() != int(mid):
            continue
        meta = updates.ini(os.path.join(org.modsPath(), name, 'meta.ini'))
        old = os.path.basename((meta.get('general', {}).get('installationfile') or '').replace('\\', '/'))
        om = updates.ini(os.path.join(os.path.dirname(archive), old + '.meta')).get('general', {}) if old else {}
        fids = [int(v) for k, v in meta.get('installedfiles', {}).items() if k.endswith('\\fileid') and v.isdigit()]
        ofid = int(om['fileid']) if (om.get('fileid') or '').isdigit() else (fids or [0])[0]
        oname = om.get('name') or re.sub(rf'[- ]{mid}[- ].*$', '', old)
        if not old or not ofid or ofid == int(fid) or updates.key(oname) != updates.key(g.get('name') or os.path.basename(archive)):
            continue
        found.append({'mod': name, 'old': old, 'before': meta['general'].get('version', ''), 'version': g.get('version', ''),
                      'older': int(fid) < ofid, 'on': bool(ml.state(name) & mobase.ModState.ACTIVE), 'fid': ofid})
    # the same file installed twice, as two mods: which one isn't known, so MO2 asks
    return found[0] if len(found) == 1 else next((f for f in found if f['on']), None) if sum(f['on'] for f in found) == 1 else None


# ------------------------------------------------------------------- what's in the files
def listing(path, tools):
    """{path in the archive: (size, checksum)}, without unpacking it. None if no tool here can tell the checksums."""
    if path.lower().endswith('.zip'):
        try:
            with zipfile.ZipFile(path) as z:
                return {i.filename.replace('\\', '/'): (i.file_size, i.CRC) for i in z.infolist() if not i.is_dir()}
        except (OSError, zipfile.BadZipFile):
            return None
    for kind, exe in tools:
        if kind != '7z':
            continue
        r = engine._run([exe, 'l', '-slt', '-ba', '-sccUTF-8', path])
        if r.returncode:
            continue
        out, cur = {}, {}
        for line in r.stdout.decode('utf-8', 'replace').splitlines() + ['Path = ']:
            k, _, v = line.partition(' = ')
            if k == 'Path':
                folder = cur.get('Folder') == '+' or 'D' in cur.get('Attributes', '').split(' ')[0]
                if cur.get('Path') and not folder:
                    size = int(cur['Size']) if cur.get('Size', '').isdigit() else 0
                    out[cur['Path'].replace('\\', '/')] = (size, int(cur['CRC'], 16) if cur.get('CRC') else 0 if not size else None)
                cur = {}
            cur[k] = v
        if out and all(c is not None for _s, c in out.values()):
            return out
    return None


def root(names):
    """The folder in the archive that goes into the mod ('' or 'Some folder/'), or None if it isn't clear."""
    names = [n for n in names if n.lower() != 'meta.ini']
    pre = ''
    for _ in range(4):
        here = [n[len(pre):] for n in names if n.startswith(pre)]
        top = {n.split('/')[0] for n in here if '/' in n}
        loose = [n for n in here if '/' not in n]
        if any(t.lower() in DATA for t in top) or any(n.lower().endswith(engine.PLUGIN_EXTS + ('.bsa',)) for n in loose):
            return pre
        if len(top) != 1 or any(not DOCS.search(n) for n in loose):
            return None
        pre += next(iter(top)) + '/'
    return None


def under(files, pre):
    """{path in the mod, lower case: (path in the archive, path in the mod, size, checksum)}"""
    return {n[len(pre):].lower(): (n, n[len(pre):], s, c) for n, (s, c) in files.items()
            if n.startswith(pre) and n[len(pre):].lower() != 'meta.ini'}


def checksum(path):
    c = 0
    with open(path, 'rb') as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                return c
            c = zlib.crc32(b, c)


# NOTE: Compares three things: the version you had, the new one, and what's in the mod now. What you changed yourself is
# therefore known, and a file the old version didn't bring is never touched.
# More: docs/how-it-was-made/updating.md#comparing-three-things
def compare(mdir, new, old, step=lambda done, total: None, edited=()):
    """{'same', 'changed', 'added', 'gone', 'yours', 'kept', 'extra'}: lists of paths in the mod. old = None: not known, then
    only the files in edited (changed in the config editor) count as yours."""
    have = {}
    for r, _ds, fs in os.walk(mdir):
        for f in fs:
            p = os.path.relpath(os.path.join(r, f), mdir).replace('\\', '/')
            if p.lower() != 'meta.ini':
                have[p.lower()] = p
    out = {k: [] for k in ('same', 'changed', 'added', 'gone', 'yours', 'kept', 'extra')}
    todo = sorted(set(have) | set(new))
    for i, k in enumerate(todo):
        if i % 10 == 0:
            step(i, len(todo))
        n, o = new.get(k), (old or {}).get(k)
        if k not in have:
            if o and o[2:] == n[2:]:                    # you deleted it, and it's still the same file
                out['kept'].append(n[1])
            else:
                out['added'].append(n[1])
            continue
        if not n and not o:
            out['extra'].append(have[k])                # yours, or made by a tool
            continue
        full = os.path.join(mdir, *have[k].split('/'))
        size, crc = os.path.getsize(full), None

        def is_(x):
            nonlocal crc
            if x[2] != size:
                return False
            crc = checksum(full) if crc is None else crc
            return crc == x[3]
        if n and is_(n):
            out['same'].append(have[k])
        elif not n:
            out['gone' if is_(o) else 'kept'].append(have[k])       # not used any more, unless you changed it
        elif not o and k in edited:
            out['yours'].append(have[k])
        elif not o or is_(o):
            out['changed'].append(have[k])
        elif o[2:] == n[2:]:
            out['kept'].append(have[k])                 # you changed it, the update doesn't
        else:
            out['yours'].append(have[k])                # both changed it
    step(len(todo), len(todo))
    return out


# ------------------------------------------------------------------- the question
SHOWN = merging.TEXT + ('.hlsl', '.hlsli', '.glsl', '.fx', '.fxh', '.psc', '.pas', '.lua', '.md', '.csv', '.html', '.css', '.js', '.slot', '.jslot')
RED, BLUE = (200, 50, 50, 105), (50, 120, 230, 125)


def chip(c, text):
    return f'<span style="background:rgb({c[0]},{c[1]},{c[2]})">&nbsp;&nbsp;&nbsp;</span> {text}'


# NOTE: A line is yours if it's different from the file the old version came with. Everything else that's different is the update's.
# More: docs/how-it-was-made/updating.md#seeing-whats-changing
def colors(now, new, old=None):
    """Which lines to color: ({line of now: 'mine' or 'update'}, {line of new: …}, blocks). old = None: nothing is known to be yours."""
    a, c, o = ((x or '').split('\n') for x in (now, new, now if old is None else old))
    mine = {j for t, _i1, _i2, j1, j2 in editor.line_changes(o, a) if t != 'equal' for j in range(j1, j2)}
    theirs = {j for t, _i1, _i2, j1, j2 in editor.line_changes(o, c) if t != 'equal' for j in range(j1, j2)}
    blocks, left, right = editor.line_changes(a, c), {}, {}
    for t, i1, i2, j1, j2 in blocks:
        if t != 'equal':
            left.update((i, 'mine' if i in mine else 'update') for i in range(i1, i2))
            right.update((j, 'update' if j in theirs else 'mine') for j in range(j1, j2))
    return left, right, blocks


class Sides(QWidget):
    """The whole file twice: how you have it now, and how the update has it. They scroll together."""

    def __init__(self, left, right):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        sp, self.ed, self._blocks, self._busy = QSplitter(), [], [], False
        for text in (left, right):
            w = QWidget()
            wl = QVBoxLayout(w)
            wl.setContentsMargins(0, 0, 0, 0)
            wl.addWidget(QLabel(f'<b>{html.escape(text)}</b>'))
            e = editor.CodeEdit()
            e.setReadOnly(True)
            e.setLineWrapMode(e.LineWrapMode.NoWrap)
            wl.addWidget(e, 1)
            self.ed.append(e)
            sp.addWidget(w)
        sp.setSizes([500, 500])
        sp.setChildrenCollapsible(False)
        lay.addWidget(sp, 1)
        row = QHBoxLayout()
        self.key = QLabel()
        self.key.setToolTip(tr('Red: what the update changes. Blue: what you changed yourself, compared with the file the mod came with'))
        row.addWidget(self.key, 1)
        self.b_prev, self.b_next = look.style(QPushButton(tr('Previous')), 'quiet'), look.style(QPushButton(tr('Next change')), 'quiet')
        self.b_prev.setToolTip(tr('Go to the change before this one'))
        self.b_next.setToolTip(tr('Go to the change after this one'))
        self.b_prev.clicked.connect(lambda: self.go(-1))
        self.b_next.clicked.connect(lambda: self.go(1))
        self.key.setMinimumWidth(1)
        for x in (self.b_prev, self.b_next):
            x.setMinimumWidth(x.fontMetrics().horizontalAdvance(x.text()) + 32)
            row.addWidget(x)
        lay.addLayout(row)
        a, b = self.ed
        a.verticalScrollBar().valueChanged.connect(lambda _: self._sync(0))
        b.verticalScrollBar().valueChanged.connect(lambda _: self._sync(1))
        a.horizontalScrollBar().valueChanged.connect(b.horizontalScrollBar().setValue)
        b.horizontalScrollBar().valueChanged.connect(a.horizontalScrollBar().setValue)

    def show_texts(self, now, new, old=None):
        """None: there's no such file on that side."""
        left, right, self._blocks = colors(now, new, old)
        if now is None or new is None:                  # all of it is new, or goes away
            left, right = ({i: 'update' for i in range(len((x or '').split('\n')))} if x else {} for x in (now, new))
        self._busy = True
        for e, text, marks, none in zip(self.ed, (now, new), (left, right), (tr('(you don\'t have this file yet)'), tr('(the new version doesn\'t have this file)'))):
            e.setPlainText(none if text is None else text)
            editor.mark_lines(e, {i: QColor(*(BLUE if k == 'mine' else RED)) for i, k in marks.items()} if text is not None else {})
        self._busy = False
        self.at = -1
        self.stops = [(i1, j1) for t, i1, _i2, j1, _j2 in self._blocks if t != 'equal']
        both = list(left.values()) + list(right.values())
        parts = ([chip(RED, tr('Changed by the update'))] if 'update' in both else []) + ([chip(BLUE, tr('Your changes'))] if 'mine' in both else [])
        self.key.setText(' &nbsp;&nbsp; '.join(parts) or tr('Both are exactly the same.'))
        for b in (self.b_prev, self.b_next):
            b.setEnabled(bool(self.stops) and now is not None and new is not None)
        if self.b_next.isEnabled():
            self.go(1)

    def go(self, step):
        self.at = (self.at + step) % len(self.stops) if self.at >= 0 else 0
        self._busy = True
        for e, line in zip(self.ed, self.stops[self.at]):
            e.verticalScrollBar().setValue(max(0, line - 4))
        self._busy = False

    def _sync(self, k):
        """The same part of the file next to each other."""
        if self._busy:
            return
        mine, other = ((1, 3), (3, 1))[k]
        n = to = self.ed[k].verticalScrollBar().value()
        for b in self._blocks:
            if b[mine] <= n < b[mine + 1]:
                to = b[other] + min(n - b[mine], max(0, b[other + 1] - b[other] - 1))
                break
        self._busy = True
        self.ed[1 - k].verticalScrollBar().setValue(to)
        self._busy = False


class _Marked(QStyledItemDelegate):
    """Paints the color of a file under its name. Themes ignore the color of a row."""

    def paint(self, p, o, ix):
        c = ix.data(Qt.ItemDataRole.UserRole + 1)
        if c:
            p.fillRect(o.rect, QColor(*(BLUE if c == 'mine' else RED)))
        super().paint(p, o, ix)


class FileLists(QWidget):
    """The files you have and the files of the update, next to each other. The same file is on the same line."""
    picked = pyqtSignal(str, str)
    # what happened to a file: (its color on the left, on the right, in words)
    KINDS = (('yours', 'mine', 'update', tr('You changed it, and so does the update')), ('changed', 'update', 'update', tr('Changed by the update')),
             ('added', None, 'update', tr('New in the update')), ('gone', 'update', None, tr('Not used any more: the update doesn\'t have it')),
             ('kept', 'mine', None, tr('You changed it. The update doesn\'t')), ('extra', 'mine', None, tr('Didn\'t come with this mod (yours, or made by a tool)')),
             ('same', None, None, tr('The same')))

    def __init__(self, left, right):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        row, self.two, self._busy = QHBoxLayout(), [], False
        for text in (left, right):
            col = QVBoxLayout()
            col.setSpacing(4)
            col.addWidget(QLabel(f'<b>{html.escape(text)}</b>'))
            w = QListWidget()
            w.setUniformItemSizes(True)
            w.setSelectionMode(w.SelectionMode.NoSelection)
            w.setItemDelegate(_Marked(w))
            w.setCursor(Qt.CursorShape.PointingHandCursor)
            w.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            w.setTextElideMode(Qt.TextElideMode.ElideMiddle)
            w.itemClicked.connect(self._pick)
            w.itemActivated.connect(self._pick)
            col.addWidget(w, 1)
            row.addLayout(col, 1)
            self.two.append(w)
        lay.addLayout(row, 1)
        a, b = self.two
        a.verticalScrollBar().valueChanged.connect(b.verticalScrollBar().setValue)
        b.verticalScrollBar().valueChanged.connect(a.verticalScrollBar().setValue)
        key = QLabel(f'{chip(RED, tr("Changed by the update"))} &nbsp;&nbsp; {chip(BLUE, tr("Your changes"))} &nbsp;&nbsp; <span style="color:#a4a7ad">{tr("Click a file to see what's different in it")}</span>')
        key.setToolTip(tr('Red: what the update changes. Blue: what you changed yourself. An empty line: that side doesn\'t have the file'))
        lay.addWidget(key)

    def fill(self, res, mdir, names):
        """res: what compare() says. names: the files of the update, in lower case."""
        for w in self.two:
            w.clear()
        for kind, left, right, words in self.KINDS:
            for p in sorted(res[kind], key=str.lower):
                here, there = kind != 'added' and (kind != 'kept' or not mdir or os.path.isfile(os.path.join(mdir, *p.split('/')))), kind not in ('gone', 'extra') and p.lower() in names
                deleted = kind == 'kept' and not here
                for w, has, color in ((self.two[0], here, left), (self.two[1], there, 'mine' if deleted else right)):
                    it = QListWidgetItem(p if has else '')
                    it.setData(Qt.ItemDataRole.UserRole, (kind, p))
                    it.setData(Qt.ItemDataRole.UserRole + 1, color if has else None)
                    it.setToolTip(f'{p}\n' + (tr('You deleted it, and it stays deleted') if deleted else words))
                    it.setSizeHint(QSize(10, w.fontMetrics().height() + 8))
                    w.addItem(it)

    def _pick(self, it):
        if not self._busy:                              # a click can count as "activated" too
            self._busy = True
            QTimer.singleShot(0, lambda: setattr(self, '_busy', False))
            self.picked.emit(*it.data(Qt.ItemDataRole.UserRole))

    def go_to(self, kinds):
        w = self.two[0]
        for k in kinds:
            for i in range(w.count()):
                if w.item(i).data(Qt.ItemDataRole.UserRole)[0] == k:
                    return w.scrollToItem(w.item(i), w.ScrollHint.PositionAtTop)


class _Tile(QPushButton):
    """A number with a word under it. A click shows those files."""

    def __init__(self, text, tip):
        super().__init__()
        self.setObjectName('tile')
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(tip)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 6, 12, 6)
        lay.setSpacing(0)
        self.number, t = QLabel('…'), QLabel(text)
        self.number.setStyleSheet('font-size: 16pt; font-weight: bold; border: none; background: transparent')
        t.setStyleSheet('border: none; background: transparent')
        for x in (self.number, t):
            x.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            lay.addWidget(x)


class UpdateDialog(QDialog):
    MERGE, UPDATE, FRESH, BOTH, MO2 = 20, 21, 22, 23, 24

    def __init__(self, parent, info, work, game, peek=None, mdir=None, names=()):
        """peek(paths) -> {path, lower case: (the text now, the update's, the one the mod came with)}, None for a file that isn't there. Slow too.
        work(step) -> (what compare() says, does it fit: 'ok' / 'bad' / '', is the old download known). It runs in the background."""
        super().__init__(parent)
        self.res, self._box, self._step = None, {}, (0, 0)
        e, short = html.escape, lambda v: re.sub(r'(?<=\d\.\d)(?:\.0)+$', '', v or '') or '?'
        mod, a, b = info['mod'], short(info['before']), short(info['version'])
        self.setWindowTitle(tr('Update {mod}', mod=mod))
        self.setStyleSheet(look.sheet(look.accent()) + '#tile { background: transparent; border: 1px solid #6a6a6a; border-radius: 6px; padding: 0px; min-height: 68px; } '
                           f'#tile:hover, #tile:focus {{ border-color: {look.accent()}; }}')
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 16, 20, 14)
        lay.setSpacing(12)
        head = QLabel(f'<span style="font-size:15pt"><b>{e(mod)}: {e(a)} → {e(b)}</b></span>')
        head.setWordWrap(True)
        top = QHBoxLayout()
        top.addWidget(head, 1)
        self.see = look.style(QPushButton(tr('See what\'s changing')), 'quiet')
        self.see.setToolTip(tr('Shows your files next to the ones from the update. Click a file to see what\'s different in it'))
        self.see.setCheckable(True)
        self.see.setEnabled(False)
        self.see.toggled.connect(self._show)
        top.addWidget(self.see, 0, Qt.AlignmentFlag.AlignTop)
        lay.addLayout(top)
        self.fit = QLabel(tr('Going back to an older version.') if info['older'] else '')
        self.fit.setWordWrap(True)
        self.fit.setVisible(info['older'])
        lay.addWidget(self.fit)
        self._game = game
        row, self.num = QHBoxLayout(), {}
        for k, text, tip in (
                ('changed', tr('changed'), tr('Files you already have that are different in the new version. They get replaced.')),
                ('added', tr('new'), tr('Files you don\'t have yet. The new version adds them.')),
                ('gone', tr('not used now'), tr('Files the old version had, but the new one doesn\'t. They\'re taken out, so nothing old is left behind.')),
                ('same', tr('the same'), tr('Files that are exactly the same in both versions, checked by their contents. They aren\'t touched, which is why an update is quick.'))):
            b_ = _Tile(text, tip)
            b_.clicked.connect(lambda _=False, k=k: self._jump(k))
            self.num[k] = b_
            row.addWidget(b_, 1)
        lay.addLayout(row)
        self.bar = QProgressBar()
        self.bar.setFormat(tr('Comparing files…'))
        lay.addWidget(self.bar)
        self.said = QLabel()                            # what you changed
        self.said.setWordWrap(True)
        self.said.hide()
        self.said.linkActivated.connect(lambda _l: self.see.setChecked(True))
        lay.addWidget(self.said)
        grid = QGridLayout()
        grid.setColumnStretch(1, 1)
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(10)
        self.btn, self.txt, self._told, self._tips = {}, {}, {}, {}
        self.keep, self.can_undo = backups.box(), QLabel()
        self.keep.toggled.connect(self._say_backup)
        for i, (code, label, tip) in enumerate((
                (self.MERGE, tr('Update + my changes'), tr('You can check the result in the editor right after')),
                (self.UPDATE, tr('Update'), tr('Only touches the files that are different')),
                (self.FRESH, tr('Replace everything'), tr('Takes out everything in the mod and puts in the new version')),
                (self.BOTH, tr('Keep both'), tr('Leaves the mod alone, and installs this one as a new mod')))):
            b_ = look.style(QPushButton(label), 'main' if code == self.UPDATE else 'quiet')
            b_.setMinimumWidth(190)
            self._tips[b_] = tip, code != self.BOTH
            b_.setEnabled(code == self.BOTH)
            b_.clicked.connect(lambda _=False, c=code: self.done(c))
            t = QLabel()
            t.setWordWrap(True)
            t.setMinimumWidth(420)
            grid.addWidget(b_, i, 0, Qt.AlignmentFlag.AlignTop)
            grid.addWidget(t, i, 1)
            self.btn[code], self.txt[code] = b_, t
        self.btn[self.UPDATE].setDefault(True)
        self._tell(self.UPDATE, tr('Puts in the new version.'))
        self._tell(self.MERGE, tr('Puts in the new version, and your changes back into it. You can check them in the editor after.'), small='<br><span style="color:#a4a7ad">'
                   + tr('Works for settings files (ini, json, toml, yaml, xml, txt). Not for textures, meshes or DLLs: there your own file stays. If the update '
                 'changed the same setting, yours is used. A setting that no longer exists is left out.') + '</span>')
        self._tell(self.FRESH, tr('Clears the mod and installs all files again. Nothing of yours is kept.'))
        self.both = f'{mod} {b}'
        self._tell(self.BOTH, tr('Makes a new mod: "{name}". The old one stays as it is.', name=e(self.both)), False)
        lay.addLayout(grid)
        self.peek, self._texts, self._peeker, self.mdir, self.names = peek, None, None, mdir, names
        self.panel = QWidget()
        pl = QVBoxLayout(self.panel)
        pl.setContentsMargins(0, 0, 0, 0)
        self.pages = QStackedWidget()                   # first the files, and after a click what's in that file
        names_ = tr('Current copy'), tr('Update ({version})', version=b)
        self.lists = FileLists(*names_)
        self.lists.picked.connect(self._open)
        self.pages.addWidget(self.lists)
        self.one = QWidget()
        ol = QVBoxLayout(self.one)
        ol.setContentsMargins(0, 0, 0, 0)
        ol.setSpacing(6)
        up = QHBoxLayout()
        self.back = look.style(QPushButton(tr('← Back to the files')), 'quiet')
        self.back.setToolTip(tr('Shows both lists of files again'))
        self.back.clicked.connect(lambda: self.pages.setCurrentWidget(self.lists))
        up.addWidget(self.back)
        self.name = QLabel()
        up.addWidget(self.name, 1)
        ol.addLayout(up)
        self.note = QLabel()
        self.note.setWordWrap(True)
        self.note.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.note.setContentsMargins(2, 10, 12, 0)
        self.note.setStyleSheet('color: #a4a7ad')
        ol.addWidget(self.note, 1)
        self.sides = Sides(*names_)
        ol.addWidget(self.sides, 1)
        self.pages.addWidget(self.one)
        self.file = None
        pl.addWidget(self.pages, 1)
        self.panel.setMinimumHeight(300)
        self.panel.hide()
        lay.addWidget(self.panel, 1)
        foot = QHBoxLayout()
        for k, b_ in self.num.items():
            self._tips[b_] = self.num[k].toolTip(), k in ('changed', 'gone')
        self._say_backup()
        self.can_undo.setWordWrap(True)
        self.can_undo.setToolTip(tr('For Update + my changes, Update and Replace everything. Keep both doesn\'t touch the old mod, so there you just remove the new one.\n'
                                    'MO2\'s own question makes no backup, so that one can\'t be undone.'))
        left = QVBoxLayout()
        left.setSpacing(4)
        left.addWidget(self.keep)
        left.addWidget(self.can_undo)
        foot.addLayout(left, 1)
        self.mo2 = look.style(QPushButton(tr('Use MO2\'s own question')), 'quiet')
        self.mo2.setToolTip(tr('Merge, Replace or Rename, as MO2 does it. Nothing is backed up then'))
        self.mo2.clicked.connect(lambda _=False: self.done(self.MO2))
        foot.addWidget(self.mo2, 0, Qt.AlignmentFlag.AlignBottom)
        lay.addLayout(foot)
        self.setMinimumWidth(740)
        self.adjustSize()

        def run():
            try:
                self._box['res'] = work(lambda d, t: setattr(self, '_step', (d, t)))
            except Exception as x:
                crashlog.log('Error comparing an update', repr(x))
                self._box['err'] = str(x)
        self._t = threading.Thread(target=run, daemon=True)
        self._t.start()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._poll)
        self._timer.start(150)
        crashcatch.watch(self, tr('the update question'))
        from .installer import wrap_tips
        wrap_tips(self)

    def _say_backup(self, _on=None):
        """Descriptions, tooltips and the line at the bottom, for the box as it is now."""
        on = self.keep.isChecked()
        for code, (text, changes, small) in self._told.items():
            self.txt[code].setText(text + (' ' + backups.tail(on) if changes else '') + small)
        for b, (tip, changes) in self._tips.items():
            more = [backups.tail(on, False)] if changes else []
            b.setToolTip('\n'.join([tip.rstrip('.') + '.'] + more + ([tr('Click to see which ones.')] if b in self.num.values() else [])))
        self.can_undo.setText(tr('↩ <b>You can undo this.</b> "Undo update" on the Updates page puts your old files back.') if on else
                              f'<span style="color:{look.WARN}">{html.escape(backups.cant())}</span>')

    def _off(self, code, why):
        """This choice doesn't apply: it stays where it is, in grey, and says why."""
        self.btn[code].setEnabled(False)
        self._tell(code, f'<span style="color:#8a8a8a">{html.escape(why)}</span>', False)

    def _tell(self, code, text, changes=True, small=''):
        """A button's description. If it changes files, it ends with what happens to the old ones: that depends on the box."""
        self._told[code] = text, changes, small
        self._say_backup()

    def _poll(self):
        if self._t.is_alive():
            d, t = self._step
            self.bar.setRange(0, t)
            self.bar.setValue(d)
            return
        self._timer.stop()
        self.bar.hide()
        if 'err' in self._box:
            self._tell(self.UPDATE, tr('Couldn\'t compare the files: {e}', e=html.escape(self._box['err'])), False)
            return
        self.res, fit, known = self._box['res']
        r = self.res
        if fit:
            self.fit.show()
            self.fit.setText('<br>'.join(x for x in (self.fit.text(), tr('<span style="color:#7ddc8a">✓</span> Fits your game version ({game})', game=self._game) if fit == 'ok' else
                             tr('<span style="color:#ff7b72">✗ None of its DLLs fit your game version ({game}). Better not install this one.</span>', game=self._game)) if x))
        self._known = known
        for b in self.btn.values():
            b.setEnabled(True)
        self._say()
        first = self.MERGE if self.btn[self.MERGE].isEnabled() else self.UPDATE
        for code in (self.MERGE, self.UPDATE):
            look.switch(self.btn[code], 'main' if code == first else 'quiet')
        self.btn[first].setDefault(True)
        self.btn[first].setFocus()
        self.see.setEnabled(True)
        for k, n in (('changed', len(r['changed']) + len(r['yours'])), ('added', len(r['added'])), ('gone', len(r['gone'])), ('same', len(r['same']) + len(r['kept']))):
            self.num[k].number.setText(str(n) if known or k != 'gone' else '?')
        self.lists.fill(r, self.mdir, self.names)
        self.adjustSize()

    def _say(self):
        """What you changed yourself, and what each button does with it."""
        r, y, n = self.res, len(self.res['yours']), len(self.res['yours']) + len(self.res['kept'])
        link = ' <a style="color:#6cb6ff" href="x">' + tr('Show them') + '</a>'
        if n:
            t = tr('<b>You changed {n} file{s}.</b>', n=n, s='s' * (n != 1)) + ' ' + (
                tr('The update changes {n} of them too.', n=y) if y and n > 1 else tr('The update changes it too.') if y else
                tr('The update doesn\'t change them, so they stay as you have them.') if n > 1 else tr('The update doesn\'t change it, so it stays as you have it.')) + link
        elif self._known:
            t = tr('You haven\'t changed any files in this mod.')
        else:
            t = tr('The old download is gone, so it can\'t tell which files you changed yourself. Files that aren\'t used any more stay.')
        self.said.setText(t)
        self.said.show()
        able = [p for p in r['yours'] if merging.can(p)]
        if not self._known:
            self._off(self.MERGE, tr('Needs the old download, to see what you changed. It isn\'t in your downloads folder any more.'))
        elif not n:
            self._off(self.MERGE, tr('You haven\'t changed any files in this mod, so there\'s nothing to put back.'))
        elif not y:
            self._off(self.MERGE, tr('The update doesn\'t change the files you changed, so there\'s nothing to put back. They stay as you have them.'))
        elif not able:
            self._off(self.MERGE, tr('The files you changed aren\'t settings files, so your changes can\'t be put into the new ones.'))
        if not (r['changed'] or r['added'] or r['gone'] or y):
            self._tell(self.UPDATE, tr('Nothing to change: the files are the same. Only the version number is updated.'), False)
        elif y:
            self._tell(self.UPDATE, tr('Puts in the new version. The files you changed stay as they are, so they can miss new settings.') if able else
                                          tr('Puts in the new version. The files you changed stay as they are.'))
        if r['extra']:
            self._tell(self.FRESH, tr('Clears the mod and installs all files again. Nothing of yours is kept, and {n} file{s} the mod didn\'t come with {are} taken out.', n=len(r['extra']),
                                            s='s' * (len(r['extra']) != 1), are=tr('are') if len(r['extra']) != 1 else tr('is')))

    def _jump(self, k):
        """Opens the list at these files."""
        if self.res is None:
            return
        self.see.setChecked(True)
        want = {'changed': ('yours', 'changed'), 'same': ('same', 'kept')}.get(k, (k,))
        self.pages.setCurrentWidget(self.lists)
        self.lists.go_to(want)

    def _open(self, kind, p):
        """A click on a file: the two lists make room for what's in it."""
        self.file = kind, p
        self.pages.setCurrentWidget(self.one)
        self._lines()

    def _show(self, on):
        """The files, and the lines that are different in the selected one."""
        self.panel.setVisible(on)
        self.see.setText(tr('Hide what\'s changing') if on else tr('See what\'s changing'))
        if on:
            self.pages.setCurrentWidget(self.lists)
        if on and self._peeker is None and self.peek is not None:
            rels = [p for k in ('yours', 'kept', 'changed', 'added', 'gone', 'extra') for p in self.res[k] if p.lower().endswith(SHOWN)]
            self._peeker = threading.Thread(target=self._read, args=(rels,), daemon=True)
            self._peeker.start()
            self._wait = QTimer(self)
            self._wait.timeout.connect(self._read_yet)
            self._wait.start(150)
        self._lines()
        if on:
            room = self.screen().availableGeometry()
            self.resize(min(room.width() - 40, max(self.width(), 1240)), min(room.height() - 60, self.sizeHint().height() + 180))
            over = self.frameGeometry().right() - room.right(), self.frameGeometry().bottom() - room.bottom()
            if max(over) > 0:                           # keep it on the screen
                self.move(max(room.left(), self.x() - max(0, over[0])), max(room.top(), self.y() - max(0, over[1])))
        else:
            self.adjustSize()

    def _read(self, rels):
        try:
            self._box['texts'] = self.peek(rels) if rels else {}
        except Exception as x:
            crashlog.log('Error reading the settings files of an update', repr(x))
            self._box['texts'] = {}

    def _read_yet(self):
        if self._peeker.is_alive():
            return
        self._wait.stop()
        self._texts = self._box.get('texts', {})
        self._lines()

    def _lines(self):
        kind, p = self.file or (None, None)
        def say(t):
            self.note.setText(t)
            self.note.show()
            self.sides.hide()
        if p is None:
            return
        self.name.setText(f'<b>{html.escape(p)}</b>')
        k = p.lower()
        if not k.endswith(SHOWN):
            return say({'gone': tr('The new version doesn\'t have this file. It\'s taken out.'), 'same': tr('Exactly the same in the new version.'), 'added': tr('A new file.'),
                        'kept': tr('The update doesn\'t change this file. It stays as you have it.'), 'extra': tr('This file didn\'t come with the mod. Only "Replace everything" takes it out.')}.get(
                            kind, tr('This file is different in the new version. It isn\'t a text file, so it can\'t be shown.')))
        if kind == 'same':
            try:
                now = editor.read_text(os.path.join(self.mdir, *p.split('/')))[0]
            except (OSError, TypeError):
                return say(tr('Exactly the same in the new version.'))
            got = (now, now, now)
        elif self._texts is None:
            return say(tr('⏳ Reading the files…'))
        else:
            got = self._texts.get(k)
        if got is None:
            return say(tr('This file couldn\'t be read, or it\'s too big to show.'))
        self.note.hide()
        self.sides.show()
        self.sides.show_texts(*got)


# ------------------------------------------------------------------- putting your changes back
def put_back(rels, mdir, new, old, archive, oldp, tools):
    """Your changes in these files, put into the new version of each. -> (temp folder, {path, lower case: result}).
    result: what merge() says + 'file' (the finished one), 'theirs' (the new version's text) and 'before' (yours until now), or
    {'why': …} if your file stays as it is."""
    tmp, folders = tempfile.mkdtemp(prefix='pw_merge_'), []
    todo = [p for p in rels if merging.can(p) and p.lower() in new and p.lower() in old]
    out = {p.lower(): {'rel': p, 'why': tr('not a settings file')} for p in rels if p not in todo}
    try:
        ta, a = engine.extract_members(oldp, [old[p.lower()][0] for p in todo], tools, 'to see what you changed') if todo else (None, {})
        tb, b = engine.extract_members(archive, [new[p.lower()][0] for p in todo], tools, 'to put your changes into it') if todo else (None, {})
        folders = [x for x in (ta, tb) if x]
        for p in todo:
            k = p.lower()
            try:
                full = os.path.join(mdir, *p.split('/'))
                before, mine = open_bytes(full), editor.read_text(full)[0]
                was, (theirs, enc, nl) = editor.read_text(a[old[k][0]])[0], editor.read_text(b[new[k][0]])
                got = merging.merge(p, was, mine, theirs)
                if got is None:
                    out[k] = {'rel': p, 'why': tr('the result wouldn\'t be a working file')}
                    continue
                f = os.path.join(tmp, f'{len(out)}{os.path.splitext(p)[1]}')
                try:
                    editor.write_text(f, got['text'], enc, nl)
                except UnicodeError:                    # yours has letters that the new file's encoding doesn't know
                    editor.write_text(f, got['text'], 'utf-8', nl)
                out[k] = dict(got, rel=p, file=f, theirs=theirs, before=before)
            except Exception as e:
                crashlog.log('Error putting changes back into a file', repr(e))
                out[k] = {'rel': p, 'why': tr('it couldn\'t be read')}
    finally:
        for x in folders:
            shutil.rmtree(x, ignore_errors=True)
    return tmp, out


def open_bytes(path):
    with open(path, 'rb') as f:
        return f.read()


# NOTE: Your changes are in, and this lists them, so you can check each file in the editor. Next to it is the file as the
# update brought it.
# More: docs/how-it-was-made/updating.md#putting-your-changes-back
class CheckDialog(QDialog):
    def __init__(self, parent, tool, mod, version, results):
        super().__init__(parent)
        self.tool, self.mod, self.version, self.results = tool, mod, version, results
        self.setWindowTitle(tr('Check your changes: {mod}', mod=mod))
        self.setStyleSheet(look.sheet(look.accent()))
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 16, 20, 14)
        lay.setSpacing(12)
        good = [r for r in results if 'file' in r]
        look_at = any(r.get('both') or r.get('left') or 'why' in r for r in results)
        head = QLabel('<span style="font-size:15pt"><b>' + (tr('Updated. Your changes are back in.') if good else tr('Updated. Your files stayed as they are.')) + '</b></span>')
        lay.addWidget(head)
        t = QLabel(tr('Some of it needs a look.') if look_at else tr('Everything went in. You can still check it in the editor.'))
        t.setWordWrap(True)
        lay.addWidget(t)
        self.list = QTreeWidget()
        self.list.setRootIsDecorated(False)
        self.list.setHeaderLabels([tr('File'), tr('What happened')])
        self.list.setStyleSheet(look.ROWS)
        self.list.setMinimumHeight(170)
        for r in results:
            text, ok, tip = self._line(r)
            it = QTreeWidgetItem([r['rel'], text])
            it.setData(0, Qt.ItemDataRole.UserRole, r)
            it.setForeground(1, QBrush(QColor('#7ddc8a' if ok else look.WARN)))
            it.setToolTip(0, r['rel'])
            it.setToolTip(1, tip or text)
            self.list.addTopLevelItem(it)
        self.list.setColumnWidth(0, 300)
        self.list.header().setStretchLastSection(True)
        self.list.itemDoubleClicked.connect(lambda _i, _c: self.edit())
        self.list.currentItemChanged.connect(lambda _a, _b: self._details())
        lay.addWidget(self.list, 1)
        self.text = QLabel()
        self.text.setWordWrap(True)
        self.text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        lay.addWidget(self.text)
        row = QHBoxLayout()
        self.b_edit = look.style(QPushButton(tr('Check in the editor')), 'main')
        self.b_edit.setToolTip(tr('Opens the selected file, next to the one from the update. What\'s different is marked. A double-click does the same'))
        self.b_edit.clicked.connect(lambda: self.edit())
        self.b_undo = look.style(QPushButton(tr('Undo update')), 'quiet')
        self.b_undo.setToolTip(tr('Puts back the files and the version from before the update'))
        self.b_undo.clicked.connect(self._undo)
        self.b_undo.setVisible(tool.last_update(mod) is not None)
        b_ok = look.style(QPushButton(tr('Done')), 'quiet')
        b_ok.setToolTip(tr('Close this. The files stay as they are now'))
        b_ok.clicked.connect(self.accept)
        row.addWidget(self.b_edit)
        row.addStretch()
        row.addWidget(self.b_undo)
        row.addWidget(b_ok)
        lay.addLayout(row)
        self.resize(780, 440)
        if results:
            bad = [i for i, r in enumerate(results) if not self._line(r)[1]]
            self.list.setCurrentItem(self.list.topLevelItem(bad[0] if bad else 0))
        crashcatch.watch(self, tr('the list of your changes'))
        from .installer import wrap_tips
        wrap_tips(self)
        sweep.everywhere(self)

    @staticmethod
    def _line(r):
        """(text, is it all fine, tooltip)"""
        if 'why' in r:
            return tr('Your own file stayed: {why}', why=r['why']), False, ''
        parts = [tr('{put} of {n} change{s} put back', put=r['put'], n=r['n'], s='s' * (r['n'] != 1))]
        if r['both']:
            parts.append(tr('{n} also changed by the update', n=len(r['both'])))
        if r['left']:
            parts.append(tr('{n} left out', n=len(r['left'])))
        return ', '.join(parts), not (r['both'] or r['left']), ''

    def _cur(self):
        it = self.list.currentItem()
        return it.data(0, Qt.ItemDataRole.UserRole) if it is not None else None

    def _details(self):
        r, e = self._cur(), html.escape
        out = []
        for k, head in (('both', tr('The update changed these too. Yours is used (theirs is in brackets):')), ('left', tr('Left out, because the new file doesn\'t have it, or has it somewhere else:'))):
            if r and r.get(k):
                out.append(f'<b>{e(head)}</b><br>' + '<br>'.join(e(x) for x in r[k][:6]) + (tr('<br>… and {n} more', n=len(r[k]) - 6) if len(r[k]) > 6 else ''))
        self.text.setText('<br>'.join(out))
        self.text.setVisible(bool(out))
        self.b_edit.setEnabled(bool(r) and merging.can(r['rel']))

    def edit(self):
        r = self._cur()
        if not r or not merging.can(r['rel']):
            return
        path = os.path.join(self.tool._org.modsPath(), self.mod, *r['rel'].split('/'))
        if not os.path.isfile(path):
            return
        dlg = editor.EditorDialog(self, path, self.mod, r['rel'], self.tool._data_dir, (), self.tool._history,
                                  base=(r['theirs'], tr('<b>From the update</b> ({version}), without your changes', version=html.escape(self.version or '?'))) if 'theirs' in r else None)
        dlg.exec()
        self.tool.refresh_edited([self.mod])

    def _undo(self):
        c = self.tool.last_update(self.mod)
        if c:
            self.tool.revert_change(self.mod, c)
            if self.tool.last_update(self.mod) is None:
                self.accept()


# ------------------------------------------------------------------- doing it
def ask(plugin, info, files, archive, parent, tool):
    """Ask, and do it. -> 'done', 'cancel', 'mo2', or ('both', name, {target: path in the archive})"""
    tools = engine.find_extractors()
    new = listing(archive, tools)
    pre = root(new) if new else None
    if pre is None:
        return 'mo2'
    new = under(new, pre)
    mdir = os.path.join(tool._org.modsPath(), info['mod'])
    oldp = os.path.join(os.path.dirname(archive), info['old'])
    gv, was = tool._game_version(), {}

    def work(step):
        old = listing(oldp, tools) if os.path.isfile(oldp) else None
        opre = root(old) if old else None
        old = under(old, opre) if opre is not None else None
        was.update(old or {})
        res = compare(mdir, new, old, step, tool._edited_files(info['mod']))
        return res, updates.fits(archive, gv), old is not None
    def peek(rels):
        """The texts, for "See what's changing"."""
        from_new = [new[p.lower()][0] for p in rels if p.lower() in new]
        from_old = [was[p.lower()][0] for p in rels if p.lower() in was and p.lower() in {x.lower() for x in dlg.res['yours'] + dlg.res['kept']}]
        ta, a = engine.extract_members(archive, from_new, tools, 'to show what an update changes') if from_new else (None, {})
        tb, b = engine.extract_members(oldp, from_old, tools, 'to show what you changed') if from_old else (None, {})

        def text(path):
            return editor.read_text(path)[0] if path and os.path.isfile(path) and os.path.getsize(path) < 2_000_000 else None
        out = {}
        try:
            for p in rels:
                k = p.lower()
                full, up = os.path.join(mdir, *p.split('/')), a.get(new[k][0]) if k in new else None
                now, then = text(full), text(up)
                if (now is None and os.path.isfile(full)) or (then is None and k in new):
                    continue                            # too big, or it couldn't be unpacked
                out[k] = (now, then, text(b.get(was[k][0])) if k in was else None)
        finally:
            for x in (ta, tb):
                if x:
                    shutil.rmtree(x, ignore_errors=True)
        return out
    dlg = UpdateDialog(parent, info, work, re.sub(r'^(\d+\.\d+\.\d+)\.0$', r'\1', str(gv)), peek, mdir, set(new))
    dlg.setWindowModality(Qt.WindowModality.ApplicationModal)
    QTimer.singleShot(0, lambda: (dlg.raise_(), dlg.activateWindow()))
    pick = dlg.exec()
    dlg._timer.stop()
    if pick == UpdateDialog.MO2:
        return 'mo2'
    if pick == UpdateDialog.BOTH:
        return 'both', dlg.both, {v[1]: v[0] for v in new.values()}
    if pick not in (UpdateDialog.MERGE, UpdateDialog.UPDATE, UpdateDialog.FRESH) or dlg.res is None:
        return 'cancel'
    r = dlg.res
    if pick == UpdateDialog.FRESH:
        put = [k for k in new if k not in {p.lower() for p in r['same']}]
        out = r['gone'] + r['extra'] + [p for p in r['kept'] if p.lower() not in new]
    else:
        put = [p.lower() for p in r['changed'] + r['added']]
        out = r['gone']
    real = {n.lower(): x for n, x in files.items()}
    tmp, back = put_back(r['yours'], mdir, new, was, archive, oldp, tools) if pick == UpdateDialog.MERGE else (None, {})
    ready = {k: x['file'] for k, x in back.items() if 'file' in x}

    def fetch(srcs):
        mine = {new[k][0]: f for k, f in ready.items()}
        have = [s for s in srcs if s.lower() in real and s not in mine]
        got = plugin._manager().extractFiles([real[s.lower()] for s in have], True) if have else []
        return dict(dict(zip(have, got)), **{s: f for s, f in mine.items() if s in srcs})
    stay = [p for p in r['yours'] if p.lower() not in ready]
    lines = [tr('Put your changes back: {file} ({put} of {n})', file=x['rel'], put=x['put'], n=x['n']) + (tr('. Left out: {lines}', lines=' / '.join(x['left'])) if x['left'] else '')
             for x in back.values() if 'file' in x]
    lines += [tr('Kept your version: {files}', files=', '.join(stay))] if stay and pick != UpdateDialog.FRESH else []
    try:
        put += list(ready)
        ok = tool.update_files(info, {k: (new[k][0], new[k][1]) for k in put}, {p.lower(): p for p in out}, fetch, len(new) - len(put), archive, parent,
                               {UpdateDialog.MERGE: tr('Update + my changes'), UpdateDialog.UPDATE: tr('Update'), UpdateDialog.FRESH: tr('Update (everything)')}[pick], lines, dlg.keep.isChecked())
        if ok and back:
            remember(tool, info, mdir, back, dlg.keep.isChecked())
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    if ok and back:
        QTimer.singleShot(400, lambda: tool.check_changes(info['mod'], info['version'], list(back.values())))
    return 'done' if ok else 'cancel'


def remember(tool, info, mdir, back, keep=True):
    """The editor's history gets your version from before, and the one from the update. So you can compare with both later."""
    for x in back.values():
        if 'file' not in x:
            continue
        try:
            path = os.path.join(mdir, *x['rel'].split('/'))
            bk = editor.Backups(tool._data_dir, info['mod'], x['rel'])
            f = x['file'] + '.before'
            with open(f, 'wb') as h:
                h.write(x['before'])
            if keep:
                bk.add(f, f'yours, before the update to {info["version"]}')
            editor.write_text(f, x['theirs'], 'utf-8', '\n')
            bk.add(f, f'{editor.UPDATE} ({info["version"]}), without your changes')
            bk.set_master(path, info['mod'], x['rel'])
        except Exception as e:
            crashlog.log('Error keeping your version from before an update', repr(e))
