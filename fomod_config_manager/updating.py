"""Installing a newer version of a mod you already have: only what changed, everything, or as a separate mod.

For mods without a FOMOD installer. The ones with an installer have Swap for this (installer.py).
"""
import html
import os
import re
import threading
import zipfile
import zlib

import mobase
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (QCheckBox, QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QProgressBar, QPushButton, QTreeWidget,
                             QTreeWidgetItem, QVBoxLayout)

from . import crashcatch, crashlog, engine, updates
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
class UpdateDialog(QDialog):
    CHANGED, ALL, BOTH, MO2 = 21, 22, 23, 24

    def __init__(self, parent, info, work, game):
        """work(step) -> (what compare() says, does it fit: 'ok' / 'bad' / ''). It runs in the background."""
        super().__init__(parent)
        self.res, self._box, self._step = None, {}, (0, 0)
        e, short = html.escape, lambda v: re.sub(r'(?<=\d\.\d)(?:\.0)+$', '', v or '') or '?'
        mod, a, b = info['mod'], short(info['before']), short(info['version'])
        self.setWindowTitle(tr('Update {mod}', mod=mod))
        lay = QVBoxLayout(self)
        lay.setSpacing(8)
        head = QLabel(f'<span style="font-size:large"><b>{e(mod)}: {e(a)} → {e(b)}</b></span>')
        head.setWordWrap(True)
        lay.addWidget(head)
        self.fit = QLabel(tr('Going back to an older version.') if info['older'] else '')
        self.fit.setWordWrap(True)
        self.fit.setVisible(info['older'])
        lay.addWidget(self.fit)
        self._game = game
        row = QHBoxLayout()
        self.num = {}
        for k, text, tip in (('changed', tr('changed'), tr('Files that are different in the new version')), ('added', tr('new'), tr('Files the new version adds')),
                             ('gone', tr('not used now'), tr('Files the old version had and the new one doesn\'t')),
                             ('same', tr('the same'), tr('Files that are exactly the same: they aren\'t touched'))):
            f = QFrame()
            f.setObjectName('tile')
            f.setStyleSheet('#tile { border: 1px solid #6a6a6a; border-radius: 4px; }')
            f.setToolTip(tip)
            fl = QVBoxLayout(f)
            fl.setContentsMargins(10, 6, 10, 6)
            n = QLabel('…')
            n.setStyleSheet('font-size: 16pt; font-weight: bold; border: none')
            fl.addWidget(n)
            t = QLabel(text)
            t.setStyleSheet('border: none')
            fl.addWidget(t)
            self.num[k] = n
            row.addWidget(f, 1)
        lay.addLayout(row)
        self.bar = QProgressBar()
        self.bar.setFormat(tr('Comparing files…'))
        lay.addWidget(self.bar)
        self.keep = QCheckBox()
        self.keep.setChecked(True)
        self.keep.hide()
        lay.addWidget(self.keep)
        lay.addWidget(QLabel(tr('<b>Do you only want what changed?</b>')))
        grid = QGridLayout()
        grid.setColumnStretch(1, 1)
        grid.setHorizontalSpacing(12)
        self.btn, self.txt = {}, {}
        for i, (code, label) in enumerate(((self.CHANGED, tr('Only what changed')), (self.ALL, tr('Replace everything')), (self.BOTH, tr('Keep both')))):
            b_ = QPushButton(label)
            b_.setMinimumWidth(150)
            b_.setEnabled(code == self.BOTH)
            b_.clicked.connect(lambda _=False, c=code: self.done(c))
            t = QLabel()
            t.setWordWrap(True)
            t.setMinimumWidth(400)
            grid.addWidget(b_, i, 0)
            grid.addWidget(t, i, 1)
            self.btn[code], self.txt[code] = b_, t
        self.btn[self.CHANGED].setDefault(True)
        self.btn[self.CHANGED].setToolTip(tr('Change only the files that are different. They\'re backed up first'))
        self.btn[self.ALL].setToolTip(tr('Take out everything in the mod and put in the new version. The old files are backed up first'))
        self.btn[self.BOTH].setToolTip(tr('Leave the mod alone, and install this one as a new mod'))
        self.txt[self.CHANGED].setText(tr('Comparing files…'))
        self.txt[self.ALL].setText(tr('Clears the mod and installs all files again.'))
        self.both = f'{mod} {b}'
        self.txt[self.BOTH].setText(tr('Installs it as a separate mod: "{name}".', name=e(self.both)))
        lay.addLayout(grid)
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setMinimumHeight(190)
        self.tree.hide()
        lay.addWidget(self.tree, 1)
        foot = QHBoxLayout()
        self.show_files = QPushButton(tr('Show the files'))
        self.show_files.setToolTip(tr('Lists every file, by what happens to it'))
        self.show_files.setCheckable(True)
        self.show_files.setEnabled(False)
        self.show_files.toggled.connect(self._show)
        foot.addWidget(self.show_files)
        foot.addStretch()
        mo2 = QPushButton(tr('Use MO2\'s own question'))
        mo2.setToolTip(tr('Merge, Replace or Rename, as MO2 does it. Nothing is backed up then'))
        mo2.clicked.connect(lambda: self.done(self.MO2))
        foot.addWidget(mo2)
        lay.addLayout(foot)
        self.setMinimumWidth(620)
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

    def _poll(self):
        if self._t.is_alive():
            d, t = self._step
            self.bar.setRange(0, t)
            self.bar.setValue(d)
            return
        self._timer.stop()
        self.bar.hide()
        if 'err' in self._box:
            self.txt[self.CHANGED].setText(tr('Couldn\'t compare the files: {e}', e=html.escape(self._box['err'])))
            return
        self.res, fit, known = self._box['res']
        r = self.res
        for k, x in self.num.items():
            x.setText(str(len(r[k]) + (len(r['yours']) if k == 'changed' else len(r['kept']) if k == 'same' else 0)))
        if not known:
            self.num['gone'].setText('?')
        if fit:
            self.fit.show()
            self.fit.setText('<br>'.join(x for x in (self.fit.text(), tr('<span style="color:#7ddc8a">✓</span> Fits your game version ({game})', game=self._game) if fit == 'ok' else
                             tr('<span style="color:#ff7b72">✗ None of its DLLs fit your game version ({game}). Better not install this one.</span>', game=self._game)) if x))
        self._known = known
        total = sum(len(r[k]) for k in ('same', 'changed', 'yours', 'added')) + len(r['kept'])
        self.txt[self.ALL].setText(tr('Clears the mod and installs all {n} files again.', n=total)
                                   + (' ' + tr('Also takes out {n} file{s} the mod didn\'t come with (yours, or made by a tool).', n=len(r['extra']), s='s' * (len(r['extra']) != 1)) if r['extra'] else '')
                                   + ' ' + tr('Can be undone.'))
        if r['yours']:
            self.keep.setText(tr('Keep my version of {n} file{s} I changed myself (the update changes them too)', n=len(r['yours']), s='s' * (len(r['yours']) != 1)))
            self.keep.setToolTip('\n'.join(r['yours'][:20]))
            self.keep.show()
        self.keep.toggled.connect(self._say)
        self._say()
        for b in self.btn.values():
            b.setEnabled(True)
        self.btn[self.CHANGED].setFocus()
        self.show_files.setEnabled(True)
        for k, text in (('changed', tr('Changed')), ('yours', tr('You changed these, and so does the update')), ('added', tr('New')), ('gone', tr('Not used now')),
                        ('kept', tr('You changed or deleted these. The update doesn\'t, so they stay as you have them')), ('extra', tr('Not from this mod\'s download: stay')), ('same', tr('The same'))):
            if r[k]:
                top = QTreeWidgetItem([f'{text} ({len(r[k])})'])
                top.addChildren([QTreeWidgetItem([p]) for p in sorted(r[k], key=str.lower)])
                self.tree.addTopLevelItem(top)
        self.adjustSize()

    def _say(self, _on=None):
        """What "Only what changed" will do, in words."""
        r = self.res
        n, g = len(r['changed']) + len(r['added']) + (0 if self.keep.isChecked() else len(r['yours'])), len(r['gone'])
        if n or g:
            t = (tr('Puts in {n} file{s}', n=n, s='s' * (n != 1)) + (tr(' and takes out {n} old one{s}', n=g, s='s' * (g != 1)) if g else '')
                 + tr('. The rest isn\'t touched. Can be undone.'))
        else:
            t = tr('Nothing to change: the files are the same. Only the version number is updated.')
        if not self._known:
            t += ' ' + tr('The old download is gone, so it can\'t tell which files you changed yourself, and files that aren\'t used any more stay.')
        self.txt[self.CHANGED].setText(t)

    def _show(self, on):
        self.tree.setVisible(on)
        self.show_files.setText(tr('Hide the files') if on else tr('Show the files'))
        self.adjustSize()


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
    gv = tool._game_version()

    def work(step):
        old = listing(oldp, tools) if os.path.isfile(oldp) else None
        opre = root(old) if old else None
        old = under(old, opre) if opre is not None else None
        res = compare(mdir, new, old, step, tool._edited_files(info['mod']))
        return res, updates.fits(archive, gv), old is not None
    dlg = UpdateDialog(parent, info, work, re.sub(r'^(\d+\.\d+\.\d+)\.0$', r'\1', str(gv)))
    dlg.setWindowModality(Qt.WindowModality.ApplicationModal)
    QTimer.singleShot(0, lambda: (dlg.raise_(), dlg.activateWindow()))
    pick = dlg.exec()
    dlg._timer.stop()
    if pick == UpdateDialog.MO2:
        return 'mo2'
    if pick == UpdateDialog.BOTH:
        return 'both', dlg.both, {v[1]: v[0] for v in new.values()}
    if pick not in (UpdateDialog.CHANGED, UpdateDialog.ALL) or dlg.res is None:
        return 'cancel'
    r = dlg.res
    if pick == UpdateDialog.ALL:
        put = [k for k in new if k not in {p.lower() for p in r['same']}]
        out = r['gone'] + r['extra'] + [p for p in r['kept'] if p.lower() not in new]
    else:
        put = [p.lower() for p in r['changed'] + r['added'] + ([] if dlg.keep.isChecked() else r['yours'])]
        out = r['gone']
    real = {n.lower(): x for n, x in files.items()}

    def fetch(srcs):
        have = [s for s in srcs if s.lower() in real]
        got = plugin._manager().extractFiles([real[s.lower()] for s in have], True) if have else []
        return dict(zip(have, got))
    ok = tool.update_files(info, {k: (new[k][0], new[k][1]) for k in put}, {p.lower(): p for p in out}, fetch, len(new) - len(put), archive, parent,
                           tr('Update') if pick == UpdateDialog.CHANGED else tr('Update (everything)'),
                           [tr('Kept your version: {files}', files=', '.join(r['yours'][:10]))] if r['yours'] and pick == UpdateDialog.CHANGED and dlg.keep.isChecked() else [])
    return 'done' if ok else 'cancel'
