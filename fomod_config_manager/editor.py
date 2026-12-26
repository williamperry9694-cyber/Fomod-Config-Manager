"""Fomod & Config Manager - config file editor with automatic backups and version history."""
import datetime
import difflib
import filecmp
import html
import json
import os
import re
import shutil

from PyQt6.QtCore import QRect, QSize, Qt, QTimer
from PyQt6.QtGui import QColor, QFontDatabase, QKeySequence, QPainter, QShortcut, QSyntaxHighlighter, QTextCharFormat, QTextCursor, QTextDocument, QTextFormat
from PyQt6.QtWidgets import (QDialog, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMessageBox, QPlainTextEdit, QPushButton,
                             QSplitter, QStyle, QTextBrowser, QTextEdit, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)

from . import backups, crashcatch, engine, sweep
from .detect import ORIGINAL, decode
from .lang import tr


# --------------------------------------------------------------------------- text helpers
def read_text(path):
    """-> (text, encoding, newline)"""
    with open(path, 'rb') as f:
        return decode(f.read())


# NOTE: Writes the file with the same encoding and line endings it had. Some mods need that.
# More: docs/how-it-was-made/config-editor.md#saving-safely
def write_text(path, text, enc, nl):
    data = text.replace('\n', nl)
    tmp = path + '.fmtmp'
    with open(tmp, 'w', encoding=enc, newline='') as f:
        f.write(data)
    os.replace(tmp, path)


# NOTE: Checks JSON and TOML before saving. One missing comma can make a mod ignore the whole file.
# More: docs/how-it-was-made/config-editor.md#saving-safely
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
    """Bring the history over from the folder's old name. Returns (old, new) if there was anything to move.
    File by file, because Windows won't rename a folder that's open in a window. What can't move now is tried again at
    the next start."""
    old, new = os.path.join(data_dir, OLD_FOLDER), os.path.join(data_dir, FOLDER)
    if not os.path.isdir(old):
        return None
    if not os.path.exists(new):
        try:
            os.rename(old, new)
            return old, new
        except OSError:
            pass
    moved = False
    for mod in os.listdir(old):
        for f in os.listdir(os.path.join(old, mod)) if os.path.isdir(os.path.join(old, mod)) else []:
            src, dst = os.path.join(old, mod, f), os.path.join(new, mod, f)
            if os.path.isdir(src):
                moved |= _merge_history(src, dst)
    for folder, _, _ in os.walk(old, topdown=False):
        try:
            os.rmdir(folder)                            # only goes if it's empty
        except OSError:
            pass
    return (old, new) if moved else None


def saved_note(note):
    """Why a version was saved, in your language. In the files it's always English."""
    if note.startswith('before restoring '):
        return tr('before restoring {time}', time=note[17:])
    m = re.match(r'(yours, before|from) the update(?: to)? \(?([^()]*)\)?', note)
    if m:
        return tr('yours, before the update to {version}', version=m[2]) if m[1] != 'from' else tr('from the update ({version}), without your changes', version=m[2])
    return tr(note)


def _merge_history(src, dst):
    """Move one file's saved versions into dst, which may already have newer ones. True if anything moved."""
    def load(folder):
        try:
            with open(os.path.join(folder, 'index.json'), encoding='utf-8') as f:
                return json.load(f)
        except (OSError, ValueError):
            return []
    os.makedirs(dst, exist_ok=True)
    idx, moved = load(dst), False
    have = {e.get('file') for e in idx}
    idx += [e for e in load(src) if e.get('file') not in have]
    idx.sort(key=lambda e: e.get('time', ''))
    for e in idx[1:]:                                   # only the oldest is the original
        if e.get('note') == 'original (first backup)':
            e['note'] = 'before your edit'
    with open(os.path.join(dst, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump(idx, f, indent=1)
    failed = False
    for n in os.listdir(src):
        p, to = os.path.join(src, n), os.path.join(dst, n)
        if n == 'index.json':
            continue
        try:
            if n.startswith('your copy - ') and os.path.exists(to):
                if n.endswith('.info'):
                    os.remove(p)                        # the newer copy counts; this one's details aren't needed
                    continue
                if any(v != n and os.path.isfile(os.path.join(dst, v))
                       and filecmp.cmp(p, os.path.join(dst, v), shallow=False) for v in os.listdir(dst)):
                    os.remove(p)                        # the very same version is in the history already
                    continue
                stamp = datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime('%Y-%m-%d %H-%M-%S')
                to = os.path.join(dst, f'{stamp} (older copy){os.path.splitext(n)[1]}')
            if os.path.exists(to):
                continue
            os.rename(p, to)
            moved = True
        except OSError:
            failed = True
    if not failed:
        try:
            os.remove(os.path.join(src, 'index.json'))
        except OSError:
            pass
    return moved


# NOTE: The history of one file: ordinary files with a date as their name. The folder is the history.
# More: docs/how-it-was-made/config-editor.md#every-version-is-an-ordinary-file
UPDATE = 'from the update'                              # how the note of such a version starts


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

    def add_original(self, raw, note, when, added, removed):
        """The file as the mod shipped it, read from its download. Only for a history that's still empty."""
        os.makedirs(self.dir, exist_ok=True)
        t = datetime.datetime.fromtimestamp(when)
        dest = os.path.join(self.dir, t.strftime('%Y-%m-%d %H-%M-%S') + self.ext)
        with open(dest, 'wb') as f:
            f.write(raw)
        self._save_index([{'time': t.strftime('%Y-%m-%d %H:%M:%S'), 'file': os.path.basename(dest), 'note': note,
                           'added': added, 'removed': removed, 'inst': INSTANCE[0]}])
        engine.act('backup', dest, f'{note}')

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
        """{'time', 'mod', 'rel', 'external', 'found'} of your copy, or None if there isn't one."""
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

    def undone(self, path, mod, rel):
        """The update this file came from was undone: what's there now is your copy again."""
        idx = self.index()
        for e in idx:
            if e.get('note', '').startswith(UPDATE):
                e['note'] = 'from an update that was undone'
        self._save_index(idx)
        self.set_master(path, mod, rel)

    def _save_info(self, m):
        with open(self._master_info, 'w', encoding='utf-8') as f:
            json.dump(m, f, indent=1)

    # NOTE: Keeps your version outside the mod, so an update can't take it away.
    # More: docs/how-it-was-made/config-files.md#the-page
    def set_master(self, path, mod, rel, when=None, external=None, found=None):
        """Make the file as it is now your copy. A copy it replaces goes to the history first if it isn't there yet.
        found: the download it was compared with, when the scan found the edit."""
        os.makedirs(self.dir, exist_ok=True)
        if os.path.isfile(self.master_path) and not filecmp.cmp(self.master_path, path, shallow=False):
            kept = [os.path.join(self.dir, e['file']) for e in self.index()]
            if not any(os.path.isfile(p) and filecmp.cmp(p, self.master_path, shallow=False) for p in kept):
                self.add(self.master_path, 'your copy until now')
        tmp = self.master_path + '.tmp'
        shutil.copyfile(path, tmp)
        os.replace(tmp, self.master_path)
        self._save_info({'time': when or datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'mod': mod, 'rel': rel,
                         'external': external, 'found': found})
        engine.act('write', self.master_path, f'Kept your copy of {mod}: {rel}')

    @staticmethod
    def there(path):
        """Where the file is now. MO2 adds .mohidden to a copy it leaves out."""
        return path + '.mohidden' if not os.path.isfile(path) and os.path.isfile(path + '.mohidden') else path

    def master_state(self, path):
        """'none' (no copy kept) | 'same' (your copy is in place) | 'changed' | 'missing'"""
        m = self.master()
        if m is None:
            return 'none'
        path = self.there(path)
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
        path = self.there(path)
        if os.path.isfile(path):
            self.add(path, 'before putting your copy back')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + '.fmtmp'
        shutil.copyfile(self.master_path, tmp)
        os.replace(tmp, path)
        engine.act('restore', path, f'Put your copy back ({self.master_path} is kept)')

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
    body = ''.join(rows) or tr('<i>No differences.</i>')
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


# NOTE: Finds which lines differ. Equal parts at the top and bottom are skipped, so typing stays quick.
# More: docs/how-it-was-made/config-editor.md#show-original
def line_changes(old, new):
    """[(tag, i1, i2, j1, j2)] between two lists of lines, like difflib. The same lines at the start and end are skipped
    first, so typing in a long file stays quick."""
    a, n = 0, min(len(old), len(new))
    while a < n and old[a] == new[a]:
        a += 1
    b = 0
    while b < n - a and old[-1 - b] == new[-1 - b]:
        b += 1
    mid = difflib.SequenceMatcher(None, old[a:len(old) - b], new[a:len(new) - b], autojunk=len(old) > 3000)
    out = [('equal', 0, a, 0, a)] if a else []
    out += [(t, i1 + a, i2 + a, j1 + a, j2 + a) for t, i1, i2, j1, j2 in mid.get_opcodes()]
    if b:
        out.append(('equal', len(old) - b, len(old), len(new) - b, len(new)))
    return out


def mark_lines(ed, marks):
    """Colour whole lines: {line number: colour}."""
    out = []
    for n, colour in marks.items():
        block = ed.document().findBlockByNumber(n)
        if block.isValid():
            x = QTextEdit.ExtraSelection()
            x.cursor = QTextCursor(block)
            x.format.setBackground(QColor(colour))
            x.format.setProperty(QTextFormat.Property.FullWidthSelection, True)
            out.append(x)
    ed.setExtraSelections(out)


# NOTE: The original, with your new value written behind each line you changed.
# More: docs/how-it-was-made/config-editor.md#show-original
class OriginalView(CodeEdit):
    """The original file, read-only. What you change in the editor is written behind the line it replaces."""

    def __init__(self):
        super().__init__()
        self.setReadOnly(True)
        self.notes = {}                                 # line number: (text, colour)

    def paintEvent(self, ev):
        super().paintEvent(ev)
        p = QPainter(self.viewport())
        p.setFont(self.font())
        fm, off = self.fontMetrics(), self.contentOffset()
        block = self.firstVisibleBlock()
        while block.isValid():
            r = self.blockBoundingGeometry(block).translated(off)
            if r.top() > ev.rect().bottom():
                break
            note = self.notes.get(block.blockNumber())
            if note:
                line = block.layout().lineAt(0)
                x = r.left() + (line.x() + line.naturalTextWidth() if line.isValid() else 0) + 22
                p.setPen(QColor(note[1]))
                p.drawText(int(x), int(r.top()) + fm.ascent(), note[0])
            block = block.next()
        p.end()


def original_of(bk, opened):
    """(text, what it is). The oldest version kept; before the first save, the file as it was opened."""
    idx = bk.index()
    up = next((e for e in reversed(idx) if e.get('note', '').startswith(UPDATE)), None)
    if up:                                          # after an update, the original is the new version's file
        try:
            return read_text(os.path.join(bk.dir, up['file']))[0], tr('<b>From the update</b> ({time}), without your changes', time=up['time'][:16])
        except OSError:
            pass
    if idx:
        try:
            text = read_text(os.path.join(bk.dir, idx[0]['file']))[0]
            if idx[0].get('note') == ORIGINAL:
                return text, tr('<b>Original</b> — from the mod\'s download')
            first = idx[0].get('note', '').startswith(('original', 'Before opening'))
            return text, (tr('<b>Original</b> — saved before your first edit ({time})', time=idx[0]["time"][:16]) if first else
                          tr("<b>Oldest version kept</b> ({time}). The original isn't in the history", time=idx[0]["time"][:16]))
        except OSError:
            pass
    return opened, tr('<b>Original</b> — the file as you opened it')


# NOTE: Keeps the version from before, then saves.
# More: docs/how-it-was-made/config-editor.md#saving-safely
def save_file(parent, path, mod, rel, bk, opened, new, enc, nl, history=None):
    """Both editors save through this. False: you changed your mind."""
    err = validate(path, new)
    if err and QMessageBox.warning(
            parent, tr('Config editor'), tr('This file has a syntax error:\n\n{err}\n\nThe mod may fail to read it. Save anyway?', err=err), QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Cancel
    ) != QMessageBox.StandardButton.Save:
        return False
    try:
        current, _, _ = read_text(path)
    except Exception:
        current = opened
    keep = True
    if current != opened:
        yes, keep = backups.question(parent, tr('Config editor'), tr('This file was changed by something else since you opened it.\nSave anyway?'),
                                     tr('↩ You can undo this. The version that\'s there now is backed up first.'))
        if not yes:
            return False
    first = not bk.index() and bk.master() is None
    added, removed = diff_counts(current, new)
    if keep:
        bk.add(path, 'original (first backup)' if first else 'before your edit', added, removed)
    write_text(path, new, enc, nl)
    bk.set_master(path, mod, rel)
    engine.act('save', path, f'Saved in the config editor (+{added} −{removed} lines)')
    if history:
        history.add(tr('Edited config: {mod} · {rel}', mod=mod, rel=rel),
                    [tr('+{added} −{removed} lines', added=added, removed=removed),
                     tr('Backup of the previous version: {dir}', dir=bk.dir) if keep else tr('No backup, as you chose')])
    return True


class Colors(QSyntaxHighlighter):
    """Headings, comments and values each in their own color. Enough for ini, toml, yaml and json."""

    def __init__(self, ed):
        super().__init__(ed.document())
        self.ed, self.dark, self.f = ed, None, {}

    def _formats(self):
        """For a light or a dark theme. Only known once the window has its theme."""
        dark = self.ed.palette().text().color().lightness() > 128
        if dark == self.dark:
            return
        self.dark = dark
        for k, c, bold in (('head', '#7db8ff' if dark else '#1a56a8', True), ('note', '#6fae62' if dark else '#3a7a2c', False), ('value', '#e8b85a' if dark else '#8a5a00', False)):
            f = self.f[k] = QTextCharFormat()
            f.setForeground(QColor(c))
            if bold:
                f.setFontWeight(700)

    def highlightBlock(self, text):
        t = text.strip()
        if not t or len(text) > 2000:
            return
        self._formats()
        if t[0] in ';#' or t.startswith('//'):
            self.setFormat(0, len(text), self.f['note'])
        elif t[0] == '[' and t.rstrip(',').endswith(']') and '=' not in t:
            self.setFormat(0, len(text), self.f['head'])
        else:
            m = re.search(r'[=:]\s*', text)
            if m:
                end = re.search(r'\s[;#].*$', text[m.end():])
                n = m.end() + end.start() if end else len(text)
                self.setFormat(m.end(), n - m.end(), self.f['value'])
                if end:
                    self.setFormat(n, len(text) - n, self.f['note'])


# --------------------------------------------------------------------------- editor window
class EditorDialog(QDialog):
    def __init__(self, parent, path, mod, rel, data_dir, affects=(), history=None, read_only=False, base=None):
        """base: (text, what it is) to compare with, instead of the oldest version kept"""
        super().__init__(parent)
        self.base = base
        self.path, self.mod, self.rel = path, mod, rel
        self.read_only = read_only
        self.history = history
        self.bk = Backups(data_dir, mod, rel)
        self.setWindowTitle(tr('Edit — {rel}  (mod: {mod})', rel=rel, mod=mod))
        self.resize(1150, 720)
        lay = QVBoxLayout(self)

        aff = ', '.join(a for a, w in affects) if affects else ''
        info = QLabel(f'<b>{html.escape(rel)}</b> · in: <b>{html.escape(mod)}</b>'
                      + (tr(' · affects: <b>{aff}</b>', aff=html.escape(aff)) if aff else '')
                      + f'<br><span style="color:gray">{html.escape(path)}</span>')
        info.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        top = QHBoxLayout()
        top.addWidget(info, 1)
        self.b_orig = QPushButton(tr('Show original'))
        self.b_orig.setCheckable(True)
        self.b_orig.setToolTip(tr('Open the original file next to yours. Every change you make shows up in it as you type.'))
        self.b_orig.toggled.connect(self._toggle_original)
        top.addWidget(self.b_orig)
        b = QPushButton(tr('Open folder'))
        b.setToolTip(tr('Open this file\'s folder in Explorer'))
        b.clicked.connect(lambda: os.startfile(os.path.dirname(path)) if hasattr(os, 'startfile') else None)
        top.addWidget(b)
        lay.addLayout(top)

        split = QSplitter(Qt.Orientation.Horizontal)
        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(0, 0, 0, 0)
        self.ed_name = QLabel(tr('<b>Yours</b> — what you\'re editing'))
        self.ed_name.hide()                             # only next to the original, so the lines are level
        ll.addWidget(self.ed_name)
        self.ed = CodeEdit()
        self.colors = Colors(self.ed)
        ll.addWidget(self.ed, 1)
        fr = QHBoxLayout()
        fr.addWidget(QLabel(tr('Find:')))
        self.find = QLineEdit()
        self.find.returnPressed.connect(lambda: self._find(True))
        fr.addWidget(self.find, 1)
        b = QPushButton(tr('Next'))
        b.setToolTip(tr('Find the next match (Enter)'))
        b.clicked.connect(lambda: self._find(True))
        fr.addWidget(b)
        b = QPushButton(tr('Previous'))
        b.setToolTip(tr('Find the previous match'))
        b.clicked.connect(lambda: self._find(False))
        fr.addWidget(b)
        self.pos = QLabel()
        fr.addWidget(self.pos)
        ll.addLayout(fr)
        split.addWidget(left)

        self.orig_box = QWidget()
        ol = QVBoxLayout(self.orig_box)
        ol.setContentsMargins(0, 0, 0, 0)
        self.orig_name = QLabel()
        ol.addWidget(self.orig_name)
        self.orig = OriginalView()
        ol.addWidget(self.orig, 1)
        self.orig_note = QLabel()
        ol.addWidget(self.orig_note)
        self.orig_box.hide()
        split.insertWidget(0, self.orig_box)            # original, yours in the middle, history
        self.split, self._blocks, self._syncing, self._grew = split, [], False, 0
        self.ed.verticalScrollBar().valueChanged.connect(lambda _: self._sync(self.ed, self.orig, 3, 1))
        self.orig.verticalScrollBar().valueChanged.connect(lambda _: self._sync(self.orig, self.ed, 1, 3))
        self._live = QTimer(self)                       # a moment after the last key press
        self._live.setSingleShot(True)
        self._live.setInterval(40)
        self._live.timeout.connect(self._show_changes)

        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.addWidget(QLabel(tr('<b>History</b> — every saved version')))
        self.hist = QTreeWidget()
        self.hist.setHeaderLabels([tr('When'), tr('What'), tr('Changes after'), ''])
        for i, tip in enumerate([tr('When this version was saved'), tr('Original backup, a save, or a restore'),
                                 tr('Lines added / removed compared with the version before'),
                                 tr('Click a trash can to take that version out of the history')]):
            self.hist.headerItem().setToolTip(i, tip)
        self.hist.setRootIsDecorated(False)
        self.hist.currentItemChanged.connect(lambda c, p: self._show_version(c))
        self.hist.itemClicked.connect(lambda it, c: self._delete_version(it) if c == 3 else None)
        QShortcut(QKeySequence.StandardKey.Delete, self.hist, context=Qt.ShortcutContext.WidgetShortcut,
                  activated=lambda: self._delete_version(self.hist.currentItem()))
        rl.addWidget(self.hist, 2)
        hb = QHBoxLayout()
        self.b_cmp = QPushButton(tr('Compare with current'))
        self.b_cmp.setToolTip(tr('Show what changed between the selected version and what\'s in the editor. It follows along '
                                 'as you type.'))
        self.b_cmp.clicked.connect(lambda: self._show_version(self.hist.currentItem()))
        self.b_restore = QPushButton(tr('Restore this version'))
        self.b_restore.setToolTip(tr('Put the selected backup back (the current file is backed up first)'))
        self.b_restore.clicked.connect(self._restore)
        hb.addWidget(self.b_cmp)
        hb.addWidget(self.b_restore)
        rl.addLayout(hb)
        self.diff = QTextBrowser()
        rl.addWidget(self.diff, 3)
        b = QPushButton(tr('Open Config Changes folder'))
        b.setToolTip(tr('Open this file\'s own folder inside "Config Changes". The files in it are the history above.'))
        b.clicked.connect(lambda: (os.makedirs(self.bk.dir, exist_ok=True),
                                   os.startfile(self.bk.dir) if hasattr(os, 'startfile') else None))
        rl.addWidget(b)
        split.addWidget(right)
        split.setSizes([0, 700, 450])
        lay.addWidget(split, 1)

        bb = QHBoxLayout()
        self.state = QLabel()
        bb.addWidget(self.state, 1)
        b = QPushButton(tr('Report an issue…'))
        b.setToolTip(tr('Open a GitHub issue about this editor, with the mod and file name filled in (you need a free '
                        'GitHub account).\nThe file\'s contents are not included, and nothing is sent until you submit '
                        'it there.'))
        b.clicked.connect(self._report)
        bb.addWidget(b)
        self.b_revert = QPushButton(tr('Revert'))
        self.b_revert.setToolTip(tr('Throw away unsaved changes (reload the file).'))
        self.b_revert.clicked.connect(self._revert)
        self.b_save = QPushButton(tr('Save'))
        self.b_save.setToolTip(tr('Save your changes (Ctrl+S). The old version is backed up first'))
        self.b_save.setDefault(True)
        self.b_save.clicked.connect(self.save)
        b_close = QPushButton(tr('Close'))
        b_close.setToolTip(tr('Close the editor (asks first if there are unsaved changes)'))
        b_close.clicked.connect(self.close)
        for b in (self.b_revert, self.b_save, b_close):
            bb.addWidget(b)
        lay.addLayout(bb)

        QShortcut(QKeySequence.StandardKey.Save, self, activated=self.save)
        QShortcut(QKeySequence.StandardKey.Find, self, activated=lambda: (self.find.setFocus(), self.find.selectAll()))
        from .engine import fill_missing_tips
        fill_missing_tips(self)
        self.ed.textChanged.connect(self._changed)
        self.ed.textChanged.connect(lambda: self._live.start())
        self.ed.cursorPositionChanged.connect(self._cursor)
        self._load()
        if base:
            QTimer.singleShot(0, lambda: self.b_orig.setChecked(True))     # side by side from the start
        if read_only:
            self.setWindowTitle(tr('View (read-only) — {rel}  (mod: {mod})', rel=rel, mod=mod))
            self.ed.setReadOnly(True)
            for b in (self.b_save, self.b_revert, self.b_restore):
                b.setVisible(False)
        crashcatch.watch(self, tr('the config editor'))
        from .installer import wrap_tips
        wrap_tips(self)
        sweep.everywhere(self)

    # ---------------------------------------------------------------- the original, and changes as you type
    def _original(self):
        return self.base or original_of(self.bk, self.text)

    def _toggle_original(self, on):
        """The window grows by the pane's width (as far as the screen allows), and shrinks back."""
        self.b_orig.setText(tr('Hide original') if on else tr('Show original'))
        sizes = self.split.sizes()
        free = not self.isMaximized() and not self.isFullScreen()
        screen = self.screen().availableGeometry()
        if on:
            want = max(420, min(sizes[1], 700))
            self._grew = max(0, min(want, screen.width() - self.frameGeometry().width())) if free else 0
            self.orig_box.show()
            self.ed_name.show()
            if self._grew:
                self.resize(self.width() + self._grew, self.height())
                over = self.frameGeometry().right() - screen.right()
                if over > 0:                            # keep it on the screen
                    self.move(max(screen.left(), self.x() - over), self.y())
            room = sizes[1] + self._grew                # the history keeps its width
            want = min(want, room // 2)                 # not enough screen: half each
            self.split.setSizes([want, room - want, sizes[2]])
            self._show_changes()
            self._sync(self.ed, self.orig, 3, 1)
        else:
            self.orig_box.hide()
            self.ed_name.hide()
            mark_lines(self.ed, {})
            if self._grew and free:
                self.resize(self.width() - self._grew, self.height())
            self._grew = 0

    def _show_changes(self):
        """What you changed, in the other panes, as you type."""
        item = self.hist.currentItem()
        if item is not None:
            self._show_version(item)
        elif self.hist.topLevelItemCount() or self.ed.document().isModified():
            self._set_diff(tr('<b>What you changed</b>, compared with the original:<br>')
                           + diff_html(self._original()[0], self.ed.toPlainText(), 'original', 'editor'))
        if self.orig_box.isHidden():
            return
        text, name = self._original()
        self.orig_name.setText(name)
        if self.orig.toPlainText() != text:
            self.orig.setPlainText(text)
        old, new = text.split('\n'), self.ed.toPlainText().split('\n')
        self._blocks = line_changes(old, new)
        here, there, notes = {}, {}, {}
        dark = self.ed.palette().text().color().lightness() > 128
        amber, red, green = QColor(212, 160, 23, 90), QColor(200, 50, 50, 95), QColor(60, 154, 74, 95)
        t_amber, t_red, t_green = ('#ffd479', '#ff9a9a', '#9be59b') if dark else ('#7a5200', '#a01818', '#1d6b2c')
        n_changed = n_added = n_removed = 0
        for tag, i1, i2, j1, j2 in self._blocks:
            if tag == 'equal':
                continue
            both = min(i2 - i1, j2 - j1)
            for k in range(both):                       # line by line as far as both have one
                there[i1 + k] = here[j1 + k] = amber
                notes[i1 + k] = ('→  ' + (new[j1 + k].strip() or tr('(empty line)')), t_amber)
            for i in range(i1 + both, i2):
                there[i] = red
                notes[i] = (tr('✕ removed'), t_red)
            added = [x.strip() for x in new[j1 + both:j2]]
            for j in range(j1 + both, j2):
                here[j] = green
            if added:
                at = max(0, i1 + both - 1)              # shown behind the line it comes after
                note = '+  ' + next((x for x in added if x), tr('(empty line)')) \
                    + (tr('  (+{n} more)', n=len(added) - 1) if len(added) > 1 else '')
                before = notes.get(at)
                notes[at] = (before[0] + '   ' + note, before[1]) if before else (note, t_green)
            n_changed, n_added, n_removed = n_changed + both, n_added + len(added), n_removed + (i2 - i1 - both)
        self.orig.notes = notes
        mark_lines(self.orig, there)
        mark_lines(self.ed, here)
        self.orig.viewport().update()
        got = [tr('{n} line{s} {w}', n=n, s="s" * (n != 1), w=w) for n, w in ((n_changed, 'changed'), (n_added, 'added'),
                                                              (n_removed, 'removed')) if n]
        self.orig_note.setText(' · '.join(got) or tr('No changes: yours is the same as the original'))

    def _set_diff(self, page):
        """Refill the compare pane without losing your place in it."""
        bar = self.diff.verticalScrollBar()
        at = bar.value()
        self.diff.setHtml(page)
        bar.setValue(at)

    def _sync(self, a, b, mine, other):
        """Scroll b along with a, so the same part of the file is next to each other. mine/other: where each one's line
        numbers are in a change block."""
        if self._syncing or self.orig_box.isHidden():
            return
        n = to = a.verticalScrollBar().value()
        for block in self._blocks:
            if block[mine] <= n < block[mine + 1]:
                to = block[other] + min(n - block[mine], max(0, block[other + 1] - block[other] - 1))
                break
        self._syncing = True
        b.verticalScrollBar().setValue(to)
        self._syncing = False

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
        self._show_changes()

    def _changed(self):
        dirty = self.ed.document().isModified()
        self.b_save.setEnabled(dirty)
        self.b_revert.setEnabled(dirty)
        err = validate(self.path, self.ed.toPlainText()) if self.path.lower().endswith(('.json', '.toml')) else None
        kind = os.path.splitext(self.path)[1][1:].upper() or 'TEXT'
        msg = f'{kind} ' + ('<b style="color:#e06c6c">✘ ' + html.escape(err[:120]) + '</b>' if err else '✓')
        if dirty:
            msg = tr('<b style="color:#d4a017">● Unsaved changes</b>   ') + msg
        idx = self.bk.index()
        if idx:
            msg += tr('   ·   {n} saved version{s}', n=len(idx), s="s" * (len(idx) != 1))
        self.state.setText(msg)

    def _cursor(self):
        c = self.ed.textCursor()
        self.pos.setText(tr('Line {blocknumber}, col {positioninblock}', blocknumber=c.blockNumber() + 1, positioninblock=c.positionInBlock() + 1))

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
        if not save_file(self, self.path, self.mod, self.rel, self.bk, self.text, new, self.enc, self.nl, self.history):
            return False
        self.text = new
        self.ed.document().setModified(False)
        self._fill_history()
        self._changed()
        self._show_changes()
        return True

    def _revert(self):
        if QMessageBox.question(self, tr('Config editor'), tr('Throw away your unsaved changes?')) \
                == QMessageBox.StandardButton.Yes:
            self._load()

    # ---------------------------------------------------------------- history
    def _fill_history(self):
        self.hist.clear()
        idx = self.bk.index()
        bin_ = self.style().standardIcon(QStyle.StandardPixmap.SP_TrashIcon)
        for e in reversed(idx):
            it = QTreeWidgetItem([e.get('time', ''), saved_note(e.get('note', '')),
                                  f'+{e.get("added", 0)} −{e.get("removed", 0)}'])
            it.setData(0, Qt.ItemDataRole.UserRole, os.path.join(self.bk.dir, e['file']))
            it.setToolTip(0, os.path.join(self.bk.dir, e['file']))
            it.setToolTip(1, saved_note(e.get('note', '')))
            if not self.read_only:
                it.setIcon(3, bin_)
                it.setToolTip(3, tr('Delete this version from the history (it goes to the recycle bin)'))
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
        self.diff.setHtml(tr('<i>Pick a version above to see what changed since.</i>') if has else
                          tr('<i>No versions yet. The first time you save, the original file is kept here '
                             'automatically.</i>'))

    def _delete_version(self, item):
        if item is None or self.read_only:
            return
        p, row = item.data(0, Qt.ItemDataRole.UserRole), self.hist.indexOfTopLevelItem(item)
        last = row == self.hist.topLevelItemCount() - 1
        if last and QMessageBox.question(
                self, tr('Config editor'), tr('This is the oldest version ({item}): usually the file as the mod shipped it.\n\nDelete it from the '
                                          'history?', item=item.text(0))) != QMessageBox.StandardButton.Yes:
            return
        try:
            self.bk.remove(os.path.basename(p))
        except OSError as e:
            QMessageBox.warning(self, tr('Config editor'), tr("Couldn't delete it, so it's still there:\n{e}", e=e))
            return
        if self.history:
            self.history.add(tr('Deleted a config version: {mod} · {rel}', mod=self.mod, rel=self.rel), [tr('Version from {item}', item=item.text(0))])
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
        self._set_diff(tr("<b>{item}</b> ({item2}) → what's in the editor now:<br>", item=html.escape(item.text(0)), item2=html.escape(item.text(1))) + diff_html(old, self.ed.toPlainText(), 'then', 'now'))

    # NOTE: Going back to an old version is a save too, so you can undo that as well.
    # More: docs/how-it-was-made/config-editor.md#saving-safely
    def _restore(self):
        item = self.hist.currentItem()
        if item is None:
            return
        yes, keep = backups.question(self, tr('Config editor'), tr('Restore the version from {item}?', item=item.text(0)),
                                     tr('↩ You can undo this. The current file is backed up first.'))
        if not yes:
            return
        p = item.data(0, Qt.ItemDataRole.UserRole)
        old, _, _ = read_text(p)
        current, _, _ = read_text(self.path)
        added, removed = diff_counts(current, old)
        if keep:
            self.bk.add(self.path, f'before restoring {item.text(0)}', added, removed)
        write_text(self.path, old, self.enc, self.nl)
        self.bk.set_master(self.path, self.mod, self.rel)
        engine.act('restore', self.path, f'Restored the version from {item.text(0)} ({p})')
        if self.history:
            self.history.add(tr('Restored config: {mod} · {rel}', mod=self.mod, rel=self.rel), [tr('Version from {item}', item=item.text(0))])
        self._load()

    def closeEvent(self, ev):
        if self.ed.document().isModified():
            r = QMessageBox.question(self, tr('Config editor'), tr('Save your changes before closing?'),
                                     QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard
                                     | QMessageBox.StandardButton.Cancel)
            if r == QMessageBox.StandardButton.Cancel or (r == QMessageBox.StandardButton.Save and not self.save()):
                ev.ignore()
                return
        ev.accept()
