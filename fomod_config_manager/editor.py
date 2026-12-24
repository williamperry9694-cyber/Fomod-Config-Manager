"""Fomod & Config Manager - config file editor with automatic backups and version history."""
import datetime
import difflib
import filecmp
import html
import json
import os
import re
import shutil

from PyQt6.QtCore import QRect, QSize, Qt
from PyQt6.QtGui import QColor, QFont, QFontDatabase, QKeySequence, QPainter, QShortcut, QTextCursor, QTextDocument
from PyQt6.QtWidgets import (QDialog, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMessageBox, QPlainTextEdit, QPushButton,
                             QSplitter, QStyle, QTextBrowser, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)

from . import engine


# --------------------------------------------------------------------------- text helpers
def read_text(path):
    """-> (text, encoding, newline)"""
    with open(path, 'rb') as f:
        raw = f.read()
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


def write_text(path, text, enc, nl):
    data = text.replace('\n', nl)
    tmp = path + '.fmtmp'
    with open(tmp, 'w', encoding=enc, newline='') as f:
        f.write(data)
    os.replace(tmp, path)


def validate(path, text):
    """-> None if fine, else a message."""
    p = path.lower()
    try:
        if p.endswith('.json'):
            json.loads(text)
        elif p.endswith('.toml'):
            try:
                import tomllib
            except ImportError:
                return None
            tomllib.loads(text)
    except Exception as e:
        return f'{e}'
    return None


# --------------------------------------------------------------------------- backups
def safe(x):
    return re.sub(r'[<>:"|?*]', '_', x)


INSTANCE = ['']          # set by the plugin: each MO2 instance keeps its own "your copy"


FOLDER = 'Config Changes'
OLD_FOLDER = 'backups'   # its name before 2.2


def move_old_folder(data_dir):
    """Bring the history over from the folder's old name. Returns (old, new) if there was anything to move."""
    old, new = os.path.join(data_dir, OLD_FOLDER), os.path.join(data_dir, FOLDER)
    if not os.path.isdir(old):
        return None
    if not os.path.exists(new):
        os.rename(old, new)
        return old, new
    moved = False
    for mod in os.listdir(old):                         # both there: only add what the new one doesn't have
        for f in os.listdir(os.path.join(old, mod)) if os.path.isdir(os.path.join(old, mod)) else []:
            to = os.path.join(new, mod, f)
            if not os.path.exists(to):
                os.makedirs(os.path.dirname(to), exist_ok=True)
                os.rename(os.path.join(old, mod, f), to)
                moved = True
    return (old, new) if moved else None


class Backups:
    """Versions of one file, kept in <data>/Config Changes/<mod>/<path with __>/. The files in that folder are the
    history; index.json only adds what each one is."""

    def __init__(self, data_dir, mod, rel):
        self.dir = os.path.join(data_dir, FOLDER, safe(mod), safe(rel.replace('\\', '/').replace('/', '__')))
        self.index_path = os.path.join(self.dir, 'index.json')
        self.ext = os.path.splitext(rel)[1] or '.txt'

    def index(self):
        """Every version in the folder, oldest first. Deleted by hand: gone from here too. Put back: listed again."""
        try:
            with open(self.index_path, encoding='utf-8') as f:
                idx = json.load(f)
        except Exception:
            idx = []
        try:
            files = set(os.listdir(self.dir))
        except OSError:
            return []
        known = {e.get('file') for e in idx}
        idx = [e for e in idx if e.get('file') in files]
        for n in files - known:
            m = re.match(r'(\d{4}-\d\d-\d\d) (\d\d)-(\d\d)-(\d\d)', n)
            if m and n.lower().endswith(self.ext.lower()):
                idx.append({'time': f'{m[1]} {m[2]}:{m[3]}:{m[4]}', 'file': n, 'note': 'Found in the folder',
                            'added': 0, 'removed': 0})
        return sorted(idx, key=lambda e: e.get('time', ''))

    def remove(self, name):
        """Take one version out of the history. The file goes to the recycle bin."""
        from .memory import trash
        trash(os.path.join(self.dir, name))
        self._save_index([e for e in self.index() if e['file'] != name])

    def _save_index(self, idx):
        os.makedirs(self.dir, exist_ok=True)
        with open(self.index_path, 'w', encoding='utf-8') as f:
            json.dump(idx, f, indent=1)

    def add(self, src_path, note, added=0, removed=0):
        """Copy the file as it is now into the backups. Returns the backup path."""
        os.makedirs(self.dir, exist_ok=True)
        stamp = datetime.datetime.now().strftime('%Y-%m-%d %H-%M-%S')
        dest = os.path.join(self.dir, stamp + self.ext)
        n = 1
        while os.path.exists(dest):
            dest = os.path.join(self.dir, f'{stamp} ({n}){self.ext}')
            n += 1
        idx = self.index()                              # before the copy, or the folder would list it twice
        shutil.copy2(src_path, dest)
        idx.append({'time': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'file': os.path.basename(dest), 'note': note, 'added': added, 'removed': removed,
                    'inst': INSTANCE[0]})
        self._save_index(idx)
        engine.act('backup', dest, f'{note} (copy of {src_path})')
        return dest

    def mine(self):
        """The versions saved from this MO2 instance (older ones don't say, so they count)."""
        return [e for e in self.index() if e.get('inst', INSTANCE[0]) == INSTANCE[0]]

    # ---- your copy (the master file): your version of the file, kept here whatever happens in the mod folder
    @property
    def master_path(self):
        return os.path.join(self.dir, f'your copy - {safe(INSTANCE[0])}{self.ext}')

    @property
    def _master_info(self):
        return os.path.join(self.dir, f'your copy - {safe(INSTANCE[0])}.info')

    def master(self):
        """{'time', 'mod', 'rel', 'external'} of your copy, or None if there isn't one."""
        if not os.path.isfile(self.master_path):
            return None
        try:
            with open(self._master_info, encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {'time': datetime.datetime.fromtimestamp(os.path.getmtime(self.master_path)).strftime(
                '%Y-%m-%d %H:%M:%S')}

    @classmethod
    def at(cls, folder):
        """The one that lives in this folder, when only the folder is known."""
        b = cls.__new__(cls)
        b.dir, b.index_path = folder, os.path.join(folder, 'index.json')
        names = os.listdir(folder)
        b.ext = next((os.path.splitext(n)[1] for n in names if n not in ('index.json',) and not n.endswith('.info')), '.txt')
        return b

    def _save_info(self, m):
        with open(self._master_info, 'w', encoding='utf-8') as f:
            json.dump(m, f, indent=1)

    def set_master(self, path, mod, rel, when=None, external=None):
        """Make the file as it is now your copy. A copy it replaces goes to the history first if it isn't there yet."""
        os.makedirs(self.dir, exist_ok=True)
        if os.path.isfile(self.master_path) and not filecmp.cmp(self.master_path, path, shallow=False):
            kept = [os.path.join(self.dir, e['file']) for e in self.index()]
            if not any(os.path.isfile(p) and filecmp.cmp(p, self.master_path, shallow=False) for p in kept):
                self.add(self.master_path, 'your copy until now')
        tmp = self.master_path + '.tmp'
        shutil.copyfile(path, tmp)
        os.replace(tmp, self.master_path)
        self._save_info({'time': when or datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'mod': mod, 'rel': rel,
                         'external': external})
        engine.act('write', self.master_path, f'Kept your copy of {mod}: {rel}')

    def master_state(self, path):
        """'none' (no copy kept) | 'same' (your copy is in place) | 'changed' | 'missing'"""
        m = self.master()
        if m is None:
            return 'none'
        if not os.path.isfile(path):
            return 'missing'
        if filecmp.cmp(self.master_path, path, shallow=False):
            return 'same'
        ext = m.get('external')             # you opened it in another program: a save within a day is your edit
        if ext and ext <= os.path.getmtime(path) <= ext + 86400:
            self.set_master(path, m.get('mod', ''), m.get('rel', ''), external=ext)
            return 'same'
        return 'changed'

    def put_back(self, path):
        """Replace the file with your copy. The replaced file is backed up; your copy stays where it is."""
        if os.path.isfile(path):
            self.add(path, 'before putting your copy back')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + '.fmtmp'
        shutil.copyfile(self.master_path, tmp)
        os.replace(tmp, path)
        engine.act('restore', path, f'Put your copy back ({self.master_path} is kept)')

    def note_save(self, added, removed):
        idx = self.index()
        if idx:
            idx[-1]['next_change'] = f'+{added} −{removed}'
            self._save_index(idx)


def diff_counts(a, b):
    added = removed = 0
    for l in difflib.ndiff(a.splitlines(), b.splitlines()):
        if l.startswith('+ '):
            added += 1
        elif l.startswith('- '):
            removed += 1
    return added, removed


def diff_html(old, new, old_name, new_name):
    rows = []
    for l in difflib.unified_diff(old.splitlines(), new.splitlines(), old_name, new_name, lineterm='', n=3):
        e = html.escape(l)
        if l.startswith('+') and not l.startswith('+++'):
            rows.append(f'<div style="background:#1f4d2a;color:#d6ffd6">{e}</div>')
        elif l.startswith('-') and not l.startswith('---'):
            rows.append(f'<div style="background:#5a1f1f;color:#ffd6d6">{e}</div>')
        elif l.startswith('@@'):
            rows.append(f'<div style="color:#8ab4f8">{e}</div>')
        else:
            rows.append(f'<div>{e}</div>')
    body = ''.join(rows) or '<i>No differences.</i>'
    return f'<pre style="font-family:Consolas,monospace">{body}</pre>'


# --------------------------------------------------------------------------- code editor with line numbers
class _Gutter(QWidget):
    def __init__(self, ed):
        super().__init__(ed)
        self.ed = ed

    def sizeHint(self):
        return QSize(self.ed.gutter_width(), 0)

    def paintEvent(self, ev):
        self.ed.paint_gutter(ev)


class CodeEdit(QPlainTextEdit):
    def __init__(self):
        super().__init__()
        f = QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont)
        f.setPointSize(10)
        self.setFont(f)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.gutter = _Gutter(self)
        self.blockCountChanged.connect(lambda _: self.setViewportMargins(self.gutter_width(), 0, 0, 0))
        self.updateRequest.connect(self._upd)
        self.setViewportMargins(self.gutter_width(), 0, 0, 0)

    def gutter_width(self):
        return 12 + self.fontMetrics().horizontalAdvance('9') * max(3, len(str(self.blockCount())))

    def _upd(self, rect, dy):
        if dy:
            self.gutter.scroll(0, dy)
        else:
            self.gutter.update(0, rect.y(), self.gutter.width(), rect.height())

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        cr = self.contentsRect()
        self.gutter.setGeometry(QRect(cr.left(), cr.top(), self.gutter_width(), cr.height()))

    def paint_gutter(self, ev):
        p = QPainter(self.gutter)
        p.fillRect(ev.rect(), QColor(128, 128, 128, 40))
        block = self.firstVisibleBlock()
        n = block.blockNumber()
        top = round(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + round(self.blockBoundingRect(block).height())
        p.setPen(QColor(140, 140, 140))
        while block.isValid() and top <= ev.rect().bottom():
            if block.isVisible() and bottom >= ev.rect().top():
                p.drawText(0, top, self.gutter.width() - 6, self.fontMetrics().height(),
                           Qt.AlignmentFlag.AlignRight, str(n + 1))
            block = block.next()
            top = bottom
            bottom = top + round(self.blockBoundingRect(block).height())
            n += 1


# --------------------------------------------------------------------------- editor window
class EditorDialog(QDialog):
    def __init__(self, parent, path, mod, rel, data_dir, affects=(), history=None, read_only=False):
        super().__init__(parent)
        self.path, self.mod, self.rel = path, mod, rel
        self.read_only = read_only
        self.history = history
        self.bk = Backups(data_dir, mod, rel)
        self.setWindowTitle(f'Edit — {rel}  (mod: {mod})')
        self.resize(1150, 720)
        lay = QVBoxLayout(self)

        aff = ', '.join(a for a, w in affects) if affects else ''
        info = QLabel(f'<b>{html.escape(rel)}</b> · in: <b>{html.escape(mod)}</b>'
                      + (f' · affects: <b>{html.escape(aff)}</b>' if aff else '')
                      + f'<br><span style="color:gray">{html.escape(path)}</span>')
        info.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        top = QHBoxLayout()
        top.addWidget(info, 1)
        b = QPushButton('Open folder')
        b.setToolTip('Open this file\'s folder in Explorer')
        b.clicked.connect(lambda: os.startfile(os.path.dirname(path)) if hasattr(os, 'startfile') else None)
        top.addWidget(b)
        lay.addLayout(top)

        split = QSplitter(Qt.Orientation.Horizontal)
        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(0, 0, 0, 0)
        self.ed = CodeEdit()
        ll.addWidget(self.ed, 1)
        fr = QHBoxLayout()
        fr.addWidget(QLabel('Find:'))
        self.find = QLineEdit()
        self.find.returnPressed.connect(lambda: self._find(True))
        fr.addWidget(self.find, 1)
        b = QPushButton('Next')
        b.setToolTip('Find the next match (Enter)')
        b.clicked.connect(lambda: self._find(True))
        fr.addWidget(b)
        b = QPushButton('Previous')
        b.setToolTip('Find the previous match')
        b.clicked.connect(lambda: self._find(False))
        fr.addWidget(b)
        self.pos = QLabel()
        fr.addWidget(self.pos)
        ll.addLayout(fr)
        split.addWidget(left)

        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.addWidget(QLabel('<b>History</b> — every saved version'))
        self.hist = QTreeWidget()
        self.hist.setHeaderLabels(['When', 'What', 'Changes after', ''])
        for i, tip in enumerate(['When this version was saved', 'Original backup, a save, or a restore',
                                 'Lines added / removed compared with the version before',
                                 'Click a trash can to take that version out of the history']):
            self.hist.headerItem().setToolTip(i, tip)
        self.hist.setRootIsDecorated(False)
        self.hist.currentItemChanged.connect(lambda c, p: self._show_version(c))
        self.hist.itemClicked.connect(lambda it, c: self._delete_version(it) if c == 3 else None)
        QShortcut(QKeySequence.StandardKey.Delete, self.hist, context=Qt.ShortcutContext.WidgetShortcut,
                  activated=lambda: self._delete_version(self.hist.currentItem()))
        rl.addWidget(self.hist, 2)
        hb = QHBoxLayout()
        self.b_cmp = QPushButton('Compare with current')
        self.b_cmp.setToolTip('Show what changed between the selected backup and the file as it is now')
        self.b_cmp.clicked.connect(lambda: self._show_version(self.hist.currentItem()))
        self.b_restore = QPushButton('Restore this version')
        self.b_restore.setToolTip('Put the selected backup back (the current file is backed up first)')
        self.b_restore.clicked.connect(self._restore)
        hb.addWidget(self.b_cmp)
        hb.addWidget(self.b_restore)
        rl.addLayout(hb)
        self.diff = QTextBrowser()
        rl.addWidget(self.diff, 3)
        b = QPushButton('Open Config Changes folder')
        b.setToolTip('Open this file\'s own folder inside "Config Changes". The files in it are the history above.')
        b.clicked.connect(lambda: (os.makedirs(self.bk.dir, exist_ok=True),
                                   os.startfile(self.bk.dir) if hasattr(os, 'startfile') else None))
        rl.addWidget(b)
        split.addWidget(right)
        split.setSizes([700, 450])
        lay.addWidget(split, 1)

        bb = QHBoxLayout()
        self.state = QLabel()
        bb.addWidget(self.state, 1)
        b = QPushButton('Report an issue…')
        b.setToolTip('Open a GitHub issue about this editor, with the mod and file name filled in (you need a free '
                     'GitHub account).\nThe file\'s contents are not included, and nothing is sent until you submit '
                     'it there.')
        b.clicked.connect(self._report)
        bb.addWidget(b)
        self.b_revert = QPushButton('Revert')
        self.b_revert.setToolTip('Throw away unsaved changes (reload the file).')
        self.b_revert.clicked.connect(self._revert)
        self.b_save = QPushButton('Save')
        self.b_save.setToolTip('Save your changes (Ctrl+S). The old version is backed up first')
        self.b_save.setDefault(True)
        self.b_save.clicked.connect(self.save)
        b_close = QPushButton('Close')
        b_close.setToolTip('Close the editor (asks first if there are unsaved changes)')
        b_close.clicked.connect(self.close)
        for b in (self.b_revert, self.b_save, b_close):
            bb.addWidget(b)
        lay.addLayout(bb)

        QShortcut(QKeySequence.StandardKey.Save, self, activated=self.save)
        QShortcut(QKeySequence.StandardKey.Find, self, activated=lambda: (self.find.setFocus(), self.find.selectAll()))
        from .engine import fill_missing_tips
        fill_missing_tips(self)
        self.ed.textChanged.connect(self._changed)
        self.ed.cursorPositionChanged.connect(self._cursor)
        self._load()
        if read_only:
            self.setWindowTitle(f'View (read-only) — {rel}  (mod: {mod})')
            self.ed.setReadOnly(True)
            for b in (self.b_save, self.b_revert, self.b_restore):
                b.setVisible(False)

    # ---------------------------------------------------------------- file
    def _load(self):
        self.text, self.enc, self.nl = read_text(self.path)
        engine.act('read', self.path, 'Opened in the config editor')
        self.ed.blockSignals(True)
        self.ed.setPlainText(self.text)
        self.ed.blockSignals(False)
        self.ed.document().setModified(False)
        self._fill_history()
        self._changed()

    def _changed(self):
        dirty = self.ed.document().isModified()
        self.b_save.setEnabled(dirty)
        self.b_revert.setEnabled(dirty)
        err = validate(self.path, self.ed.toPlainText()) if self.path.lower().endswith(('.json', '.toml')) else None
        kind = os.path.splitext(self.path)[1][1:].upper() or 'TEXT'
        msg = f'{kind} ' + ('<b style="color:#e06c6c">✘ ' + html.escape(err[:120]) + '</b>' if err else '✓')
        if dirty:
            msg = '<b style="color:#d4a017">● Unsaved changes</b>   ' + msg
        idx = self.bk.index()
        if idx:
            msg += f'   ·   {len(idx)} backup{"s" * (len(idx) != 1)}'
        self.state.setText(msg)

    def _cursor(self):
        c = self.ed.textCursor()
        self.pos.setText(f'Line {c.blockNumber() + 1}, col {c.positionInBlock() + 1}')

    def _report(self, _=False):
        """A GitHub issue about the editor: file name only, never its contents."""
        from . import report
        from .installer import SHARED
        dirty = self.ed.document().isModified()
        err = validate(self.path, self.ed.toPlainText()) if self.path.lower().endswith(('.json', '.toml')) else None
        if err:
            kind = 'Syntax check (' + os.path.splitext(self.path)[1][1:].upper() + ')'
        elif self.hist.hasFocus() or self.diff.hasFocus():
            kind = 'Backups and history'
        elif self.read_only:
            kind = 'Viewing a file'
        elif dirty:
            kind = 'Editing a file'
        else:
            kind = 'Opening or saving a file'
        kind = report.open_issue(getattr(SHARED.get('tool'), '_org', None), 'Config editor', kind,
                                 os.path.basename(self.rel), [
            ('Mod', self.mod), ('File', self.rel),
            ('Line', f'{self.ed.textCursor().blockNumber() + 1} of {self.ed.blockCount()}'),
            ('Unsaved changes', 'yes' if dirty else 'no'), ('Syntax error shown', err)])
        self._changed()
        self.state.setText(self.state.text() + f'   ·   Issue opened on GitHub as "{html.escape(kind)}"')

    def _find(self, forward):
        t = self.find.text()
        if not t:
            return
        flags = QTextDocument.FindFlag(0) if forward else QTextDocument.FindFlag.FindBackward
        if not self.ed.find(t, flags):
            self.ed.moveCursor(QTextCursor.MoveOperation.Start if forward else QTextCursor.MoveOperation.End)
            self.ed.find(t, flags)

    def save(self):
        if self.read_only or not self.ed.document().isModified():
            return True
        new = self.ed.toPlainText()
        err = validate(self.path, new)
        if err and QMessageBox.warning(
                self, 'Config editor', f'This file has a syntax error:\n\n{err}\n\nThe mod may fail to read it. '
                'Save anyway?', QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Cancel
        ) != QMessageBox.StandardButton.Save:
            return False
        try:
            current, _, _ = read_text(self.path)
        except Exception:
            current = self.text
        if current != self.text and QMessageBox.question(
                self, 'Config editor', 'This file was changed by something else since you opened it.\n'
                'Save anyway? (Its current version is backed up first either way.)') != QMessageBox.StandardButton.Yes:
            return False
        first = not self.bk.index()
        added, removed = diff_counts(current, new)
        self.bk.add(self.path, 'original (first backup)' if first else 'before your edit', added, removed)
        write_text(self.path, new, self.enc, self.nl)
        self.bk.set_master(self.path, self.mod, self.rel)
        engine.act('save', self.path, f'Saved in the config editor (+{added} −{removed} lines)')
        if self.history:
            self.history.add(f'Edited config: {self.mod} · {self.rel}',
                             [f'+{added} −{removed} lines', f'Backup of the previous version: {self.bk.dir}'])
        self.text = new
        self.ed.document().setModified(False)
        self._fill_history()
        self._changed()
        return True

    def _revert(self):
        if QMessageBox.question(self, 'Config editor', 'Throw away your unsaved changes?') \
                == QMessageBox.StandardButton.Yes:
            self._load()

    # ---------------------------------------------------------------- history
    def _fill_history(self):
        self.hist.clear()
        idx = self.bk.index()
        bin_ = self.style().standardIcon(QStyle.StandardPixmap.SP_TrashIcon)
        for e in reversed(idx):
            it = QTreeWidgetItem([e.get('time', ''), e.get('note', ''),
                                  f'+{e.get("added", 0)} −{e.get("removed", 0)}'])
            it.setData(0, Qt.ItemDataRole.UserRole, os.path.join(self.bk.dir, e['file']))
            it.setToolTip(0, os.path.join(self.bk.dir, e['file']))
            it.setToolTip(1, e.get('note', ''))
            if not self.read_only:
                it.setIcon(3, bin_)
                it.setToolTip(3, 'Delete this version from the history (it goes to the recycle bin)')
            self.hist.addTopLevelItem(it)
        h = self.hist.header()
        h.setStretchLastSection(False)
        h.setMinimumSectionSize(24)
        for c in (0, 2):
            self.hist.resizeColumnToContents(c)
        h.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        h.resizeSection(3, 30)
        has = bool(idx)
        self.b_cmp.setEnabled(has)
        self.b_restore.setEnabled(has)
        self.diff.setHtml('<i>Pick a version above to see what changed since.</i>' if has else
                          '<i>No versions yet. The first time you save, the original file is kept here '
                          'automatically.</i>')

    def _delete_version(self, item):
        if item is None or self.read_only:
            return
        p, row = item.data(0, Qt.ItemDataRole.UserRole), self.hist.indexOfTopLevelItem(item)
        last = row == self.hist.topLevelItemCount() - 1
        if last and QMessageBox.question(
                self, 'Config editor', f'This is the oldest version ({item.text(0)}): usually the file as the mod shipped '
                                       'it.\n\nDelete it from the history?') != QMessageBox.StandardButton.Yes:
            return
        try:
            self.bk.remove(os.path.basename(p))
        except OSError as e:
            QMessageBox.warning(self, 'Config editor', f'Couldn\'t delete it, so it\'s still there:\n{e}')
            return
        if self.history:
            self.history.add(f'Deleted a config version: {self.mod} · {self.rel}', [f'Version from {item.text(0)}'])
        self.diff.clear()
        self._fill_history()
        n = self.hist.topLevelItemCount()
        if n:
            self.hist.setCurrentItem(self.hist.topLevelItem(min(row, n - 1)))

    def _show_version(self, item):
        if item is None:
            return
        p = item.data(0, Qt.ItemDataRole.UserRole)
        try:
            old, _, _ = read_text(p)
        except Exception as e:
            self.diff.setPlainText(str(e))
            return
        self.diff.setHtml(f'<b>{html.escape(item.text(0))}</b> ({html.escape(item.text(1))}) → what\'s in the editor '
                          f'now:<br>' + diff_html(old, self.ed.toPlainText(), 'backup', 'current'))

    def _restore(self):
        item = self.hist.currentItem()
        if item is None:
            return
        if QMessageBox.question(self, 'Config editor', f'Restore the version from {item.text(0)}?\n\n'
                                'The current file is backed up first, so you can undo this.') \
                != QMessageBox.StandardButton.Yes:
            return
        p = item.data(0, Qt.ItemDataRole.UserRole)
        old, _, _ = read_text(p)
        current, _, _ = read_text(self.path)
        added, removed = diff_counts(current, old)
        self.bk.add(self.path, f'before restoring {item.text(0)}', added, removed)
        write_text(self.path, old, self.enc, self.nl)
        self.bk.set_master(self.path, self.mod, self.rel)
        engine.act('restore', self.path, f'Restored the version from {item.text(0)} ({p})')
        if self.history:
            self.history.add(f'Restored config: {self.mod} · {self.rel}', [f'Version from {item.text(0)}'])
        self._load()

    def closeEvent(self, ev):
        if self.ed.document().isModified():
            r = QMessageBox.question(self, 'Config editor', 'Save your changes before closing?',
                                     QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard
                                     | QMessageBox.StandardButton.Cancel)
            if r == QMessageBox.StandardButton.Cancel or (r == QMessageBox.StandardButton.Save and not self.save()):
                ev.ignore()
                return
        ev.accept()
