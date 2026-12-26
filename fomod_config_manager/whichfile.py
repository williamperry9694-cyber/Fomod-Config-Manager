"""Which mod's copy of a settings file the game uses, and picking another one: the list on the left of the Config files page."""
import json
import os
import sys

from PyQt6.QtCore import QRectF, QSize, Qt, QTimer
from PyQt6.QtGui import QBrush, QColor, QFont, QFontMetrics, QPainter
from PyQt6.QtWidgets import QAbstractButton, QAbstractItemView, QMenu, QMessageBox, QTreeWidget, QTreeWidgetItem

from . import engine, look, tags
from .lang import tr
from .tags import TAGS_ROLE, TagDelegate

HIDDEN = '.mohidden'                                    # MO2's own ending for a file it leaves out


def ui():
    return sys.modules[__package__]


def key(r):
    return engine.norm(r['rel'])


def shared(rows, hidden):
    """{file: [its copies, the one that wins last]} of the files that more than one mod has. A hidden copy never wins."""
    out = {}
    for r in list(rows) + list(hidden):
        out.setdefault(key(r), []).append(r)
    return {k: sorted(v, key=lambda r: r.get('at', 0)) for k, v in out.items() if len(v) > 1}


def winner(copies):
    return next((r for r in reversed(copies) if not r.get('hidden')), None)


def settle(copies):
    """Works out again who wins, after one was hidden or shown. Gives new rows, the old ones may be being written down right now."""
    copies = [dict(r) for r in copies]
    win, seen = winner(copies), [r for r in copies if not r.get('hidden')]
    for r in copies:
        others = [x for x in seen if x is not r]
        r['conflict'] = None if not others or r.get('hidden') else {'wins': True, 'over': [(x['mod'], x['path']) for x in others]} if r is win else {'wins': False, 'to': (win['mod'], win['path'])}
        r['wins'], r['overridden_by'] = r is win, None if r is win or win is None else win['mod']
    return copies


# NOTE: Only the copies above the one you want are hidden, and only as long as that's needed: the ones this list hid before come back
# as soon as they're not in the way any more. What you hid yourself in MO2 stays hidden, unless you pick it.
# More: docs/how-it-was-made/config-files.md#which-file-is-used
def plan(copies, want, mine):
    """want: the row to use. mine: the mods whose copy was hidden by this list. -> ([rows to show], [rows to hide])"""
    at = next(i for i, r in enumerate(copies) if r is want)
    return ([r for i, r in enumerate(copies) if r.get('hidden') and (i == at or i < at and r['mod'] in mine)],
            [r for r in copies[at + 1:] if not r.get('hidden')])


def rename(show, hide):
    """All of it, or nothing: if one fails, the others go back."""
    done = []
    try:
        for r, a, b in [(r, r['path'] + HIDDEN, r['path']) for r in show] + [(r, r['path'], r['path'] + HIDDEN) for r in hide]:
            if os.path.exists(b):
                if r in show:
                    raise OSError(tr('This file is already there: {path}', path=b))
                n = 1                                   # an update brought the file back, and the old one is still hidden: keep both
                while os.path.exists(f'{r["path"]}.old{n}{HIDDEN}'):
                    n += 1
                os.rename(b, f'{r["path"]}.old{n}{HIDDEN}')
                done.append((b, f'{r["path"]}.old{n}{HIDDEN}'))
            os.rename(a, b)
            done.append((a, b))
    except OSError:
        for a, b in reversed(done):
            try:
                os.rename(b, a)
            except OSError:
                pass
        raise
    for a, b in done:
        engine.act('rename', a, f'→ {os.path.basename(b)} (which copy of a settings file the game uses)')


class Picks:
    """<data>/config picks - <instance>.json: {file: {'mod': the one you picked, 'hid': [mods whose copy was hidden for that]}}"""

    def __init__(self, data, inst):
        self.path = os.path.join(data, f'config picks - {inst}.json')
        self.of = {}
        try:
            with open(self.path, encoding='utf-8') as f:
                self.of = {str(k): {'mod': str(v['mod']), 'hid': [str(x) for x in v.get('hid', [])]} for k, v in json.load(f).items()}
        except (OSError, ValueError, AttributeError, TypeError, KeyError):
            pass

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path + '.tmp', 'w', encoding='utf-8') as f:
            json.dump(self.of, f, ensure_ascii=False, indent=1)
        os.replace(self.path + '.tmp', self.path)
        engine.act('write', self.path, 'Which copy of a settings file you picked')


class Chip(QAbstractButton):
    """One tag of the row above the lists, with how many files have it. Click it to show only those."""

    def __init__(self, parent, k, shape):
        super().__init__(parent)
        self.key, self.shape, self.n = k, shape, 0
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        f = QFont(self.font())
        f.setBold(True)
        self.setFont(f)
        self.setAccessibleName(shape[0])

    def count(self, n):
        if n != self.n:
            self.n = n
            self.updateGeometry()
            self.update()

    def text_(self):
        return f'{self.shape[0]}  {self.n}'

    def sizeHint(self):
        fm = QFontMetrics(self.font())
        return QSize(round(tags.width(fm, self.text_(), self.shape[3])) + 14, fm.height() + 14)

    minimumSizeHint = sizeHint

    def viewport(self):
        return self

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setFont(self.font())
        r = QRectF(self.rect())
        if self.isChecked() or self.underMouse() or self.hasFocus():
            c = QColor(look.accent())
            c.setAlpha(255 if self.isChecked() else 90)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(c)
            p.drawRoundedRect(r, 5, 5)
        tags.draw(p, r.adjusted(7, 6, -7, -6), self.text_(), *self.shape[1:4], self)
        p.end()


class WhichFile:
    """The part of the Config files page that says which copy is used."""

    def _build_which(self):
        t = self.cuse = QTreeWidget()
        t.setColumnCount(2)
        t.setHeaderLabels([tr('Which file is used'), ''])
        t.setRootIsDecorated(False)
        t.setIndentation(16)
        t.setItemsExpandable(False)
        t.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        t.setTextElideMode(Qt.TextElideMode.ElideRight)
        t.setItemDelegate(ui().TallRow(t))
        t.setItemDelegateForColumn(1, TagDelegate(t))
        t.header().setStretchLastSection(False)
        t.header().setMinimumSectionSize(0)
        t.header().setSectionResizeMode(0, ui().QHeaderView.ResizeMode.Stretch)
        t.header().setSectionResizeMode(1, ui().QHeaderView.ResizeMode.Fixed)
        t.header().setSectionsClickable(False)
        t.header().setToolTip(tags.small(tr('Files that more than one mod has. The game reads only one of them. Click a mod to use its copy. Your mod order stays the same.')))
        t.itemClicked.connect(lambda it, _c: self._use_clicked(it))
        t.itemActivated.connect(lambda it, _c: self._use_clicked(it))
        t.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        t.customContextMenuRequested.connect(self._use_menu)
        self._uses, self._picks, self._use_shown = {}, None, None
        return t

    def _use_picks(self):
        data, _hist, inst = self.p._paths()
        if self._picks is None or self._picks.path != os.path.join(data, f'config picks - {inst}.json'):
            self._picks = Picks(data, inst)
        return self._picks

    def _use_find(self):
        """The files more than one mod has, before the page is filled"""
        self._uses = shared(self.p._config_rows, self.p._config_hidden)

    def _use_over(self, r):
        """The hidden copies that would win over this one, or that it was picked over"""
        c = self._uses.get(key(r)) or ()
        return [x for x in c if x.get('hidden')] if c and winner(c) is not None and winner(c)['path'] == r['path'] else []

    def _use_fill(self):
        t, L, other = self.cuse, self._use_picks().of, ('auto', 'other') in self._cpick
        files = sorted(((k, c) for k, c in self._uses.items() if other or any(r.get('section') != 'Other' for r in c)), key=lambda x: (x[1][-1]['name'].lower(), x[0]))
        new = [(k, [(r['mod'], bool(r.get('hidden'))) for r in c], L.get(k)) for k, c in files]
        t.headerItem().setText(0, tr('Which file is used ({n})', n=len(files)))
        if new == self._use_shown:
            return self._use_follow()
        f = QFont(t.font())
        f.setBold(True)
        t.header().resizeSection(1, round(max(tags.width(QFontMetrics(f), x, False) for x in [tags.name('used')] + [tr('Your pick')] * bool(L))) + 20)
        self._use_shown, at, names = new, t.verticalScrollBar().value(), [c[-1]['name'].lower() for _k, c in files]
        t.clear()
        if not files:
            it = QTreeWidgetItem([tr('No two mods have the same file.')])
            it.setFlags(Qt.ItemFlag.ItemIsEnabled)
            t.addTopLevelItem(it)
        for k, copies in files:
            r = copies[-1]
            g = ui().header_item(r['name'] if names.count(r['name'].lower()) < 2 else '/'.join(r['rel'].split('/')[-2:]), '#508a8a8a', cols=2)
            g.setData(0, ui().KEY_ROLE, k)
            g.setToolTip(0, r['rel'])
            t.addTopLevelItem(g)
            win, lost = winner(copies), L.get(k)
            for r in reversed(copies):                  # the strongest one first
                it = QTreeWidgetItem([r['mod'], ''])
                it.setData(0, ui().KEY_ROLE, k)
                it.setData(0, ui().MOD_ROLE, r)
                if r is win:
                    it.setData(1, TAGS_ROLE, [tags.tag('used')])
                    it.setToolTip(0, tags.small(tr('The game uses the copy from {mod}.', mod=r['mod'])))
                else:
                    it.setForeground(0, QBrush(QColor('#9a9a9a')))
                    it.setToolTip(0, tags.small(tr('Click to use the copy from {mod}.', mod=r['mod'])))
                    if lost and lost['mod'] == r['mod']:    # an update brought another copy back
                        it.setData(1, TAGS_ROLE, [(tr('Your pick'), *tags.tag('replaced')[1:4], 'mine')])
                        it.setToolTip(0, tags.small(tr('You picked this one, but the game uses another copy now. An update can do that. Click to use it again.')))
                g.addChild(it)
            g.setExpanded(True)
        t.verticalScrollBar().setValue(at)
        self._use_follow()

    def _use_follow(self):
        """Marks the file you have open on the right, if it's in here"""
        t, r = self.cuse, self._cfg_current()
        for i in range(t.topLevelItemCount()):
            g = t.topLevelItem(i)
            if r is not None and g.data(0, ui().KEY_ROLE) == key(r):
                it = next((g.child(j) for j in range(g.childCount()) if g.child(j).data(0, ui().MOD_ROLE)['mod'] == r['mod']), None)
                if it is not None:
                    if t.currentItem() is not it:
                        t.setCurrentItem(it)
                        t.scrollToItem(it, QAbstractItemView.ScrollHint.EnsureVisible)
                    return
        t.setCurrentItem(None)

    def _use_clicked(self, it):
        r = it.data(0, ui().MOD_ROLE)
        c = self._uses.get(it.data(0, ui().KEY_ROLE)) or ()
        if isinstance(r, dict) and winner(c) is not None and winner(c)['path'] != r['path']:
            return self._use_pick(r)
        r = winner(c)
        if r is not None and r['path'] != (self._cfg_current() or {}).get('path'):
            self._use_show(r)

    def _use_show(self, r):
        """Opens it in the list in the middle"""
        if not self._cfg_leave():
            return self._use_follow()
        self._cpick = {('auto', 'other')} if r.get('section') == 'Other' and ('auto', 'other') in self._cpick else set()
        self.csearch.blockSignals(True)
        self.csearch.clear()
        self.csearch.blockSignals(False)
        self._cfg_want, self._cfg_select_file = r['mod'], r['path']
        self._fill_configs()

    # NOTE: The window shows the new state at once. MO2 and the other pages follow a moment later, in the background.
    # More: docs/how-it-was-made/config-files.md#which-file-is-used
    def _use_pick(self, r, back=False):
        """The game uses this copy from now on. back: the one your mod order says, and nothing is hidden for it any more."""
        k = key(r)
        copies, L = self._uses.get(k) or (), self._use_picks()
        want = next((x for x in copies if x['path'] == r['path']), None)
        if want is None or not self._cfg_leave():
            return self._use_follow()
        mine = set((L.of.get(k) or {}).get('hid', []))
        show, hide = plan(copies, want, mine)
        if back:
            show, hide = [x for x in copies if x.get('hidden') and x['mod'] in mine], []
        try:
            rename(show, hide)
        except OSError as e:
            QMessageBox.warning(self, tr('Config files'), tr('It couldn\'t be changed. Nothing is different.\n\n{e}', e=e))
            return self._use_follow()
        shown = {x['path'] for x in show}
        new = settle([{**x, 'hidden': x['path'] not in shown and (bool(x.get('hidden')) or x in hide)} for x in copies])
        win = winner(new)
        hid = [x['mod'] for x in new if x['hidden'] and (x['mod'] in mine or any(x['path'] == y['path'] for y in hide))]
        if hid:
            L.of[k] = {'mod': win['mod'], 'hid': hid}
        else:
            L.of.pop(k, None)
        try:
            L.save()
        except OSError as e:
            QMessageBox.warning(self, tr('Config files'), tr('It couldn\'t be saved: {e}', e=e))
        self.p.config_moved(k, new, {x['mod'] for x in show + hide})
        self.p._history.add(tr('Picked which settings file is used'), [tr('{file}: the copy from {mod}', file=win['name'], mod=win['mod'])]
                            + [tr('Hidden: the copy from {mod}', mod=x['mod']) for x in hide] + [tr('Back: the copy from {mod}', mod=x['mod']) for x in show])
        self._use_show(win)
        QTimer.singleShot(0, self._use_tell)

    def _use_tell(self):
        try:
            self.p._org.refresh(True)                   # MO2's own conflict marks
        except Exception:
            pass
        self.p.look_again()

    def _use_compare(self, r):
        """Next to the one the game uses"""
        win = winner(self._uses.get(key(r)) or ())
        if win is not None and win['path'] != r['path']:
            self.compare_files(r['path'] + HIDDEN * bool(r.get('hidden')), win['path'], {'real': r['rel'], 'mine': r['mod'], 'winner': win['mod']})

    def _use_menu(self, pos):
        it = self.cuse.itemAt(pos)
        r = it.data(0, ui().MOD_ROLE) if it is not None else None
        c = self._uses.get(it.data(0, ui().KEY_ROLE)) if it is not None else None
        if not c:
            return
        menu, acts, r = QMenu(self), {}, r if isinstance(r, dict) else winner(c) or c[-1]
        if winner(c) is None or winner(c)['path'] != r['path']:
            acts[menu.addAction(tr('Use this copy'))] = lambda: self._use_pick(r)
            acts[menu.addAction(tr('Compare with the one in use'))] = lambda: self._use_compare(r)
        else:
            acts[menu.addAction(tr('Go to the file'))] = lambda: self._use_show(r)
        acts[menu.addAction(tr('Open folder'))] = lambda: self._open_path(r['path'] + HIDDEN * bool(r.get('hidden')), folder=True)
        if key(r) in self._use_picks().of:
            menu.addSeparator()
            acts[menu.addAction(tr('Go by the mod order again'))] = lambda: self._use_pick(c[-1], back=True)
        got = menu.exec(self.cuse.viewport().mapToGlobal(pos))
        if got in acts:
            acts[got]()
