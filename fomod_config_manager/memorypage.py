"""The Memory and Backups page: on the left what the plugin remembers, on the right everything you can go back to."""
import html
import os

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QBrush, QColor, QFont
from PyQt6.QtWidgets import (QDialog, QFrame, QHBoxLayout, QInputDialog, QLabel, QMenu, QMessageBox, QPlainTextEdit, QPushButton, QSplitter,
                             QTreeWidgetItem, QVBoxLayout, QWidget)

from . import editor, forms, look, memory, release
from .lang import tr

ROLE = Qt.ItemDataRole.UserRole + 2         # the same as MOD_ROLE
GREEN, GREY = '#7ddc8a', '#8a8a8a'
# the groups on the right, in this order
TYPES = {'changes': tr('Mods'), 'updates': tr('Updates'), 'copies': tr('Config files'), 'orders': tr('Load orders'), 'forms': tr('Converted plugins')}
# why something can't be undone: (a word or two, the sentence)
WHY = {'done': (tr('Already undone'), tr('You undid this already. Nothing needs this backup any more.')),
       'none': (tr('No backup'), tr('This was done without a backup, so it can\'t be undone.')),
       'gone': (tr('Backup is gone'), tr('The files of this backup aren\'t there any more, so it can\'t be undone.')),
       'full': (tr('Can\'t undo'), tr('The mod was fully reinstalled after this, which rewrote its files. So this can\'t be undone any more.')),
       'blocked': (tr('Can\'t undo'), tr('A later change to this mod was made without a backup, so this one can\'t be undone any more.')),
       'other': (tr('Not here'), tr('This mod isn\'t in this MO2 instance. The backup is from another one.')),
       'profile': (tr('Other profile'), tr('This order is from another profile. Switch to that profile in MO2 to go back to it.'))}


def size_text(n):
    return '—' if n is None else tr('{n:.1f} MB', n=n / 1048576) if n >= 1048576 else tr('{n} KB', n=max(1, n // 1024)) if n else '—'


class Panel(QFrame):
    """One half: a title, a list you can tick, what you'd lose, and the buttons."""

    def __init__(self, page, title, note, headers, stretch, name, mins):
        from . import make_tree
        super().__init__()
        self.setObjectName('panel')
        self.page = page
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 12)
        lay.setSpacing(8)
        top = QHBoxLayout()
        t = QLabel(f'<span style="font-size:12pt"><b>{title}</b></span>')
        t.setToolTip(note)
        top.addWidget(t)
        n = QLabel(note)
        n.setStyleSheet(f'color: {GREY}')
        n.setWordWrap(True)
        top.addWidget(n, 1)
        self.size = QLabel()
        self.size.setStyleSheet(f'color: {GREY}')
        top.addWidget(self.size)
        lay.addLayout(top)
        self.list = make_tree(headers, stretch=stretch, name=name, mins=mins)
        self.list.setStyleSheet(look.ROWS)
        self._later = QTimer(self)                      # ticking a group: count once, not for every line in it
        self._later.setSingleShot(True)
        self._later.timeout.connect(self.ticked)
        self.list.itemChanged.connect(lambda _i, _c: self._later.start(0))
        lay.addWidget(self.list, 1)
        self.about = QLabel()                           # what the selected line is
        self.about.setWordWrap(True)
        self.about.setTextFormat(Qt.TextFormat.RichText)
        self.about.hide()
        lay.addWidget(self.about)
        self.effect = QLabel()
        self.effect.setWordWrap(True)
        self.effect.setStyleSheet('QLabel { background: #5a3a10; color: #ffd9a0; padding: 6px; border-radius: 3px; }')
        self.effect.hide()
        lay.addWidget(self.effect)
        self.foot = QHBoxLayout()
        self.note = QLabel()
        self.note.setWordWrap(True)
        self.foot.addWidget(self.note, 1)
        self.b_open = look.style(QPushButton(tr('Open folder')), 'quiet')
        self.b_open.setToolTip(tr('Open the folder where the selected line is kept'))
        self.b_open.clicked.connect(self._open)
        self.foot.addWidget(self.b_open)
        self.b_clear = look.style(QPushButton(tr('Clear ticked…')), 'quiet')
        self.b_clear.setToolTip(tr('Clear what you ticked. It shows what you\'d lose and asks first.'))
        self.b_clear.clicked.connect(lambda: page.clear(self))
        self.foot.addWidget(self.b_clear)
        lay.addLayout(self.foot)

    def all(self):
        """Every line of the list, fold-outs included."""
        out, todo = [], [self.list.topLevelItem(i) for i in range(self.list.topLevelItemCount())]
        while todo:
            it = todo.pop(0)
            out.append(it)
            todo[:0] = [it.child(k) for k in range(it.childCount())]
        return out

    def picked(self):
        return [it.data(0, ROLE) for it in self.all() if isinstance(it.data(0, ROLE), dict) and it.checkState(0) == Qt.CheckState.Checked]

    def current(self):
        it = self.list.currentItem()
        x = it.data(0, ROLE) if it is not None else None
        return x if isinstance(x, dict) else None

    def ticked(self):
        got = self.picked()
        n, kinds = len(got), {x['kind'] for x in got}
        self.b_clear.setEnabled(n > 0)
        self.b_clear.setText(tr('Clear {n} ticked…', n=n) if n else tr('Clear ticked…'))
        self.effect.setText(tr('<b>If you clear what you ticked:</b><br>') + '<br>'.join(
            f'• <b>{t}:</b> {effect}' for k, (t, effect, _own) in memory.KINDS.items() if k in kinds))
        self.effect.setVisible(n > 0)

    def _open(self):
        x = self.current()
        if x and x['path']:
            self.page.win._open_path(x['path'], folder=True)

    def group(self, text, key, size):
        it = QTreeWidgetItem([text + (f'  ·  {size_text(size)}' if size else '')])
        it.setFlags(it.flags() | Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsAutoTristate)
        it.setData(0, ROLE, key)
        f = QFont(it.font(0))
        f.setBold(True)
        it.setFont(0, f)
        return it


# NOTE: Two lists, two jobs. What's on the right can be used right here, with the same undo as on the other pages.
# More: docs/how-it-was-made/storage.md#two-panels
class MemoryPage(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self.p, self._scan, self._total, self._big = win, win.p, None, 0, {}
        lay = QVBoxLayout(self)
        lay.setSpacing(10)
        self.setStyleSheet('QFrame#panel { border: 1px solid #55585d; border-radius: 6px; }')
        title = look.style(QLabel(tr('Memory and Backups')), 'title')
        title.setToolTip(tr('This is everything the plugin has saved.\n\nRelease space makes it smaller without clearing it.\n\nTo clear something, tick a line, or a group to pick '
                            'everything in it, and press Clear ticked. You see what you\'d lose, and it asks before it does anything.\n\nYour mods and downloads are never '
                            'deleted. Cleared files go to the recycle bin, so you can get them back. Single entries (choices, tags, ignored options, favourites) are removed for good.'))
        lay.addWidget(title)
        self._typing = QTimer(self)
        self._typing.setSingleShot(True)
        self._typing.timeout.connect(self.fill)
        self.search = win._search(lambda: self._typing.start(200), tr('mod, file or option…'))
        self.search.setFixedWidth(230)
        self.search.setToolTip(tr('Only shows lines with this in them, in both lists'))
        self.b_release = look.style(QPushButton(tr('Release space…')), 'main')
        self.b_release.setToolTip(tr('Packs what can be packed, and lets go of the oldest if you want. You see how much it frees first'))
        self.b_release.clicked.connect(self.release)
        self.total = QLabel()
        self.total.setCursor(Qt.CursorShape.PointingHandCursor)
        self.total.mouseReleaseEvent = lambda _e: self.set_limit()
        self.free = QLabel()
        self.free.setToolTip(tr('About this much can be released without losing anything'))
        self.left = Panel(self, tr('Memory'), tr('What the plugin remembers'),
                          [tr('What'), tr('Last changed'), tr('Size')], (0,), 'mem_left', {1: 130, 2: 65})
        self.right = Panel(self, tr('Backups'), tr('Everything you can go back to'),
                           [tr('What'), tr('What happened'), tr('When'), tr('Size'), tr('You can')], (0, 1), 'bk_list', {2: 130, 3: 65, 4: 115})
        r = self.right
        r.list.currentItemChanged.connect(lambda _a, _b: self._about())
        r.list.itemDoubleClicked.connect(lambda _i, _c: self.b_use.isEnabled() and self.use())
        r.about.linkActivated.connect(lambda _l: self.show_files())
        r.about.show()
        self.b_use = look.style(QPushButton(tr('Undo')), 'main')
        self.b_use.clicked.connect(self.use)
        self.b_versions = look.style(QPushButton(tr('Pick a version…')), 'quiet')
        self.b_versions.setToolTip(tr('Opens the file in the editor, with every version that\'s kept in the list on the left'))
        self.b_versions.clicked.connect(self.versions)
        r.foot.insertWidget(0, self.b_use)
        r.foot.insertWidget(1, self.b_versions)
        self.split = QSplitter(Qt.Orientation.Horizontal)
        self.split.setChildrenCollapsible(False)
        self.split.setHandleWidth(12)
        self.split.addWidget(self._half(self.left, self.total, self.free, None, self.b_release))
        self.split.addWidget(self._half(self.right, None, self.search))
        self.split.setStretchFactor(0, 1)
        self.split.setStretchFactor(1, 2)
        self.split.setSizes([390, 630])
        lay.addWidget(self.split, 1)

    @staticmethod
    def _half(panel, *above):
        """A panel with a row above it that's as wide as the panel. None = room in between."""
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)
        row = QHBoxLayout()
        row.setSpacing(10)
        for x in above:
            row.addWidget(x) if x is not None else row.addStretch(1)
        top = QWidget()
        top.setFixedHeight(36)                          # the same on both sides, so the panels line up
        row.setContentsMargins(0, 0, 0, 0)
        top.setLayout(row)
        lay.addWidget(top)
        lay.addWidget(panel, 1)
        return w

    # ---- filling both lists
    def opened(self):
        """The page is opened: measure again."""
        self._scan = None
        self.b_release.setMinimumWidth(self.b_release.sizeHint().width())        # never narrower than its text
        self.fill()

    def fill(self):
        from . import UI_SAVE, UI_STATE, bulk
        q = self.search.text().strip().lower()
        got = memory.items(self.p, UI_STATE, UI_SAVE)
        self._total, self._big = sum(x['size'] or 0 for x in got), {}
        for x in got:
            self._big[x['kind']] = self._big.get(x['kind'], 0) + (x['size'] or 0)
        for panel, fill in ((self.left, self._fill_left), (self.right, self._fill_right)):
            t = panel.list
            if not getattr(self, '_q', ''):             # not the ones a search opened
                panel.opened = {it.data(0, ROLE) for it in panel.all() if it.isExpanded() and isinstance(it.data(0, ROLE), str)}
            keep = panel.opened
            cur = panel.current()
            self._open = []
            t.blockSignals(True)
            with bulk(t):
                t.clear()
                fill([x for x in got if (x['kind'] in TYPES) == (panel is self.right)], q, keep if t.property('filled') else None)
                t.setProperty('filled', True)
            pick = next((it for it in panel.all() if isinstance(it.data(0, ROLE), dict) and cur and it.data(0, ROLE)['id'] == cur['id']), None)
            for it, on in self._open:
                it.setExpanded(on)
                it.setFirstColumnSpanned(True)          # a long name has the whole line
            if pick is not None:
                t.setCurrentItem(pick)
            t.blockSignals(False)
            panel.ticked()
        self._q = q
        self.left.size.setText(size_text(sum(n for k, n in self._big.items() if k not in TYPES)))
        self.right.size.setText(size_text(sum(n for k, n in self._big.items() if k in TYPES)))
        self._about()
        self._say_free()
        if self._scan is None:                          # how small it could get is measured beside MO2
            self._scan = {}
            tool = self.p

            def then(s):
                self._scan = s or {}
                self._say_free()
            tool.run_bg(lambda: release.scan(tool), then)

    @staticmethod
    def _match(q, title, x):
        return not q or q in ' '.join((title, *x['under'], x['name'], x['detail'])).lower()

    def _fill_left(self, got, q, keep):
        t = self.left.list
        for kind, (title, effect, _own) in memory.KINDS.items():
            mine = [x for x in got if x['kind'] == kind and self._match(q, title, x)]
            if not mine:
                continue
            top = self.left.group(f'{title} ({len(mine)})', kind, sum(x['size'] or 0 for x in mine))
            about = memory.MEANS.get(kind, '')
            top.setToolTip(0, tr('If you clear it: {effect}{effect2}', effect=effect[0].lower(), effect2=effect[1:]) + (tr('\n\nWhat it is: {about}', about=about) if about else ''))
            folds, count = {}, {}
            for x in mine:
                for k in range(len(x['under'])):
                    count[x['under'][:k + 1]] = count.get(x['under'][:k + 1], 0) + 1
            for x in mine:
                home = top
                for k in range(len(x['under'])):        # fold-outs inside the group: mod, then its group
                    key = x['under'][:k + 1]
                    if key not in folds:
                        fo = folds[key] = QTreeWidgetItem([f'{key[-1]} ({count[key]})'])
                        fo.setFlags(fo.flags() | Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsAutoTristate)
                        fo.setData(0, ROLE, '|'.join((kind,) + key))
                        what = (tr('The mod whose installer these options are in'), tr('The group in the installer'))[min(k, 1)]
                        fo.setToolTip(0, f'{key[-1]}\n' + tr('{what}. Tick it to pick everything under it.', what=what))
                        home.addChild(fo)
                    home = folds[key]
                it = QTreeWidgetItem([x['name'], x['when'], size_text(x['size'])])
                it.setFlags(it.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                it.setCheckState(0, Qt.CheckState.Unchecked)
                it.setData(0, ROLE, x)
                it.setToolTip(0, '\n\n'.join(s for s in ('\n'.join(s for s in (x['name'], x['detail']) if s), memory.meaning(x), x['path']) if s))
                home.addChild(it)
            t.addTopLevelItem(top)
            self._open.append((top, bool(q) or bool(keep) and kind in keep))
            self._open += [(fo, bool(q) or bool(keep) and fo.data(0, ROLE) in keep) for fo in folds.values()]

    def _fill_right(self, got, q, keep):
        t = self.right.list
        for kind, title in TYPES.items():
            mine = [x for x in got if x['kind'] == kind and self._match(q, title, x)]
            if kind != 'orders':                        # those are newest first already
                mine.reverse()
            mine.sort(key=lambda x: x['when'], reverse=True)
            if not mine:
                continue
            top = self.right.group(f'{title} ({len(mine)})', kind, sum(x['size'] or 0 for x in mine))
            effect = memory.KINDS[kind][1]
            top.setToolTip(0, tr('If you clear it: {effect}{effect2}', effect=effect[0].lower(), effect2=effect[1:]))
            for x in mine:
                word, ok = self.can(x)
                it = QTreeWidgetItem([x['name'], x['detail'], x['when'][:16], size_text(x['size']), word])
                it.setFlags(it.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                it.setCheckState(0, Qt.CheckState.Unchecked)
                it.setData(0, ROLE, x)
                it.setForeground(4, QBrush(QColor(GREEN if ok else GREY)))
                it.setToolTip(0, x['name'])
                it.setToolTip(1, x['detail'] + (f'\n{x["rel"]}' if 'rel' in x else ''))
                it.setToolTip(4, WHY[x['cant']][1] if x.get('cant') else tr('Select it and press the button below, or double-click it. It asks first'))
                top.addChild(it)
            t.addTopLevelItem(top)
            self._open.append((top, keep is None or bool(q) or kind in keep))

    # ---- using a backup
    def can(self, x):
        """(what the last column says, is there something to do)"""
        if x.get('cant'):
            return WHY[x['cant']][0], False
        return {'orders': tr('Go back'), 'forms': tr('Put back'), 'copies': tr('Put back') if x.get('state') in ('changed', 'missing') else tr('Pick a version')}.get(x['kind'], tr('Undo')), True

    def _about(self):
        x, e = self.right.current(), html.escape
        self.b_use.setVisible(x is not None)
        self.b_versions.setVisible(bool(x and x['kind'] == 'copies' and x.get('state') in ('changed', 'missing')))
        self.right.note.setText('')
        if x is None:
            self.right.about.setText(f'<span style="color:{GREY}">' + tr('Select a line to see what it can bring back.') + '</span>')
            return
        _word, ok = self.can(x)
        self.b_use.setEnabled(ok)
        k, text = x['kind'], ''
        if k in ('changes', 'updates'):
            c = x['change']
            parts = [t for n, t in ((len(c.get('replaced') or []), tr('{n} replaced', n=len(c.get('replaced') or []))), (len(c.get('added') or []), tr('{n} added', n=len(c.get('added') or []))),
                                    (len(c.get('removed') or []), tr('{n} removed', n=len(c.get('removed') or [])))) if n]
            text = tr('Files: {parts}.', parts=', '.join(parts)) + ' '
            text += WHY[x['cant']][1] if x.get('cant') else tr('Undoing puts the mod back to how it was before this.')
            if x.get('newer') and not x.get('cant'):
                text += ' ' + tr('Newer changes to this mod are undone first, and it asks.')
            self.b_use.setText(tr('Undo this update') if k == 'updates' else tr('Undo this change'))
            self.b_use.setToolTip(tr('Puts the old files back, and takes out the ones that were added. It asks first'))
        elif k == 'orders':
            text = WHY[x['cant']][1] if x.get('cant') else tr('Your load order from then. The one you have now is saved first.')
            self.b_use.setText(tr('Go back to this order'))
            self.b_use.setToolTip(tr('Shows how many plugins would move, and asks first'))
        elif k == 'forms':
            text = WHY[x['cant']][1] if x.get('cant') else tr('The plugin from before it was converted. Putting it back replaces the converted one.')
            self.b_use.setText(tr('Put the original back'))
            self.b_use.setToolTip(tr('Replaces the converted plugin with the exact file you had before. It asks first'))
        else:
            text = {'same': tr('Your copy is in use. The older versions are here if you want to go back.'), 'changed': tr('Something else changed this file. Putting your copy back replaces it, and that file is kept too.'),
                    'missing': tr('This file isn\'t in the mod any more. You can put your copy back.')}.get(x.get('state'), tr('Older versions of this file.'))
            put = x.get('state') in ('changed', 'missing')
            self.b_use.setText(tr('Put my copy back') if put else tr('Pick a version…'))
            self.b_use.setToolTip(tr('Puts your copy of this file into the mod. The file that\'s there now is backed up first') if put else self.b_versions.toolTip())
        more = f' <a style="color:#6cb6ff" href="files">{tr("Show the files")}</a>' if k in ('changes', 'updates') else ''
        self.right.about.setText(f'<b>{e(x["name"])}</b>: {e(text)}{more}')

    def use(self):
        x = self.right.current()
        if not x or not self.can(x)[1]:
            return
        k = x['kind']
        if k in ('changes', 'updates'):
            self.p.revert_change(x['mod'], x['change'])
        elif k == 'orders':
            self.win._load_back(x['order'])
        elif k == 'forms':
            self.win._form_back({'item': x['item'], 'path': x['file'], 'name': x['item']['name'], 'mod': x['item']['mod'], 'state': forms.state(x['file'], x['item'])})
        elif x.get('state') in ('changed', 'missing'):
            return self._put_copy(x)
        else:
            return self.versions()
        self.opened()

    def _put_copy(self, x):
        if QMessageBox.question(self, tr('Put my copy back'), tr('Put your copy of {file} back into {mod}?\n\nThe file that\'s there now is backed up first.', file=x['rel'], mod=x['mod'])) != QMessageBox.StandardButton.Yes:
            return
        try:
            editor.Backups.at(x['path']).put_back(x['file'])
        except OSError as e:
            QMessageBox.warning(self, tr('Put my copy back'), tr('Couldn\'t replace:\n\n') + f'{x["rel"]} ({e.strerror or e})')
            return
        self.p._history.add(tr('Put your copy of a config file back'), [f'{x["mod"]}: {x["rel"]}'])
        self.p.refresh_edited([x['mod']])
        self.opened()

    def versions(self):
        x = self.right.current()
        if x and x['kind'] == 'copies':
            if not os.path.isfile(x['file']):
                QMessageBox.information(self, tr('Pick a version'), tr('This file isn\'t in the mod any more, so the editor can\'t open it. Put your copy back first.'))
                return
            self.win.open_editor(x['file'], x['mod'], x['rel'])
            self.opened()

    def show_files(self):
        x = self.right.current()
        if not x or 'change' not in x:
            return
        d = QDialog(self)
        d.setWindowTitle(tr('Files: {mod}', mod=x['mod']))
        lay = QVBoxLayout(d)
        lay.addWidget(QLabel(f'<b>{html.escape(x["mod"])}</b> · {html.escape(x["detail"])} · {x["when"]}'))
        t = QPlainTextEdit()
        t.setReadOnly(True)
        t.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        out = []
        for k, head in (('replaced', tr('Replaced')), ('added', tr('Added')), ('removed', tr('Removed'))):
            files = sorted((f.replace('\\', '/') for f in x['change'].get(k) or []), key=str.lower)
            if files:
                out.append(f'{head} ({len(files)})\n' + '\n'.join('  ' + f for f in files))
        t.setPlainText('\n\n'.join(out))
        lay.addWidget(t, 1)
        row = QHBoxLayout()
        row.addStretch(1)
        b = QPushButton(tr('Close'))
        b.setToolTip(tr('Close this list'))
        b.clicked.connect(d.accept)
        row.addWidget(b)
        lay.addLayout(row)
        d.resize(720, 460)
        d.exec()

    # ---- clearing
    def clear(self, panel):
        got = panel.picked()
        if not got:
            return
        if self.p.scanning():
            QMessageBox.information(self, tr('Clear'), tr('A scan is still running. Try again when it\'s done.'))
            return
        lines, own = [], False
        for kind, (title, effect, mine) in memory.KINDS.items():
            n = sum(1 for x in got if x['kind'] == kind)
            if n:
                lines.append(f'<li><b>{title}: {n}</b><br>{effect}</li>')
                own = own or mine
        box = QMessageBox(self)
        box.setWindowTitle(tr('Clear'))
        box.setIcon(QMessageBox.Icon.Warning if own else QMessageBox.Icon.Question)
        box.setText(tr('<b>Clear these?</b><ul>') + ''.join(lines) + tr('</ul>Your mods and downloads are not deleted. '
                       'Cleared files go to the recycle bin. Single entries (choices, tags, ignored options, favourites) are '
                       'removed for good.'))
        yes = box.addButton(tr('Clear {n}', n=len(got)), QMessageBox.ButtonRole.DestructiveRole)
        no = box.addButton(tr('Cancel'), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(no)
        box.exec()
        if box.clickedButton() is not yes:
            return
        bad, done = [], {}
        for x in got:
            try:
                x['remove']()
                done[x['kind']] = done.get(x['kind'], 0) + 1
            except Exception as e:
                bad.append(f'{x["name"]}: {e}')
        if done:
            self.p._history.add(tr('You cleared things the plugin remembered'), [f'{memory.KINDS[k][0]}: {n}' for k, n in done.items()])
        w = self.win
        w._stale |= {w.TAB_FOMODS, w.TAB_ALL, w.TAB_PREFS, w.TAB_CONFIGS, w.TAB_UPDATES}
        self.opened()
        if 'copies' in done:
            c = getattr(self.p, '_content', None)
            self.p.refresh_edited(sorted(c._edited) if c is not None else [])
        panel.note.setText(tr('Done: cleared {n}.', n=sum(done.values())))
        if {'tags', 'ignored', 'choices', 'index'} & set(done):
            w._overrides_done = False
            self.p._rescan_async(lambda todo: setattr(self.p, '_known_todo', todo), full='index' in done)
        if bad:
            QMessageBox.warning(self, tr('Clear'), tr('Couldn\'t clear these, so they\'re still there:\n\n') + '\n'.join(bad[:15]))

    # ---- the line on top
    def _say_free(self):
        s = self._scan or {}
        n = sum(x['size'] - x['after'] for x in s.get('changes', []) if not x['packed'])
        self._say_total()
        self.free.setText(tr('<span style="color:#7ddc8a">≈ {size} can go</span>', size=size_text(n)) if n >= 1024 else '')

    # NOTE: The total turns red over the size you picked. The tooltip says why, and what takes the most space.
    # More: docs/how-it-was-made/storage.md#total-memory
    def _say_total(self):
        from . import UI_STATE
        at, size = UI_STATE.get('warn_at', release.WARN_AT), self._total
        over = bool(at) and size > at * release.MB
        self.total.setText(tr('Total memory:') + (f' <b style="color:#ff6b6b">⚠ {size_text(size)}</b>' if over else f' <b>{size_text(size)}</b>'))
        big = [tr('{what}: {size}', what=memory.KINDS[k][0], size=size_text(n)) for k, n in sorted(self._big.items(), key=lambda x: -x[1])[:3] if n]
        out = [tr('You have exceeded {limit} of memory. This can run the chance of pages loading slower.', limit=release.limit_text(at)) if over else
               tr('Everything the plugin has saved on your disk.')]
        if big:
            out.append(tr('What takes the most space:') + '\n' + '\n'.join('• ' + x for x in big))
        out.append(tr('Click to set the limit.'))
        self.total.setToolTip('\n\n'.join(out))

    def set_limit(self):
        """A click on the total: over which size it turns red."""
        from . import UI_SAVE, UI_STATE
        at, m = UI_STATE.get('warn_at', release.WARN_AT), QMenu(self)
        head = m.addAction(tr('Turn red over:'))
        head.setEnabled(False)
        acts = {}
        for n in sorted(set(release.WARN) | {at}, key=lambda n: n or 10 ** 9):
            a = m.addAction(release.limit_text(n))
            a.setCheckable(True)
            a.setChecked(n == at)
            acts[a] = n
        m.addSeparator()
        other = m.addAction(tr('Another size…'))
        a = m.exec(self.total.mapToGlobal(self.total.rect().bottomLeft()))
        if a is None or a is not other and a not in acts:
            return
        if a is other:
            n, ok = QInputDialog.getInt(self, tr('Total memory'), tr('Turn red over how many MB?'), at or release.WARN_AT, 1, 1000000)
            if not ok:
                return
        else:
            n = acts[a]
        UI_STATE['warn_at'] = n
        if UI_SAVE[0]:
            UI_SAVE[0]()
        self._say_total()

    def release(self):
        from . import UI_SAVE, UI_STATE

        def save():
            if UI_SAVE[0]:
                UI_SAVE[0]()
        dlg = release.ReleaseDialog(self, self.p, UI_STATE, save)
        if dlg.exec():
            before, after, bad = dlg.result
            self.win._stale |= {self.win.TAB_FOMODS, self.win.TAB_UPDATES}
            self.opened()
            self.left.note.setText(tr('✓ Released: {before} → {after}', before=release.size_text(before), after=release.size_text(after)))
            if bad:
                QMessageBox.warning(self, tr('Release space'), tr('Couldn\'t release these, so they\'re still as they were:\n\n') + '\n'.join(bad[:15]))
