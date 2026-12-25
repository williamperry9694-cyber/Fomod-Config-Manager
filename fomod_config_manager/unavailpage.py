"""The Unavailable page: what you can't pick yet in your FOMODs, because a file it needs is missing. And which mod that file is from."""
import html
import json
import os
import re
import sys

from PyQt6.QtCore import Qt, QTimer, QUrl
from PyQt6.QtGui import QBrush, QColor, QDesktopServices
from PyQt6.QtWidgets import (QAbstractItemView, QColorDialog, QHBoxLayout, QInputDialog, QLabel, QLineEdit, QMenu, QMessageBox, QPushButton, QSplitter,
                             QTextBrowser, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)

from . import engine, look
from .lang import tr

SEP_ROLE = Qt.ItemDataRole.UserRole + 82                # the name of a separator
COLORS = ('#26402e', '#5a4510', '#4a2f5c', '#23465c', '#5a2a25', '#14494f', '#4a3a2a', '#3a3a3d')
PATCH = re.compile(r'patch|compatib|mod dependant|mods? to support|support for|add-?ons?$', re.I)
MANY = 25                                               # this many options for other mods: it's a collection of patches


def ui():
    """The main module, with the parts all pages share. (It imports this one, so it's asked for when it's needed.)"""
    return sys.modules[__package__]


def missing_of(r):
    return r.get('missing') or r.get('deps') or []


# NOTE: Installers don't say which options are patches, so this goes by their words. It can be wrong: right-click moves an option to
# the other side, and that's remembered.
# More: docs/how-it-was-made/unavailable.md#option-or-patch
def is_patch(r, many=False):
    if many:
        return True
    words = [r.get('step') or '', r.get('group') or '', r['option'], (r.get('desc') or '').split('.')[0]]
    return any(PATCH.search(x) for x in words) or any('patch' in d.lower() for d in r.get('dests') or () if d.lower().endswith(engine.PLUGIN_EXTS))


# NOTE: Your own separators, like the ones in MO2, but only for this list. MO2's list and the order of your mods don't change.
# More: docs/how-it-was-made/unavailable.md#separators
class Separators:
    """<data>/unavailable - <instance>.json: {'seps': [{'name', 'color', 'open', 'mods'}], 'side': {option key: 'option' | 'patch'}}"""

    def __init__(self, data, inst):
        self.path = os.path.join(data, f'unavailable - {inst}.json')
        self.seps, self.side = [], {}
        try:
            with open(self.path, encoding='utf-8') as f:
                d = json.load(f)
            self.seps = [{'name': str(s['name']), 'color': str(s.get('color') or COLORS[0]), 'open': bool(s.get('open', True)), 'mods': [str(m) for m in s.get('mods', [])]}
                         for s in d.get('seps', []) if s.get('name')]
            self.side = {str(k): str(v) for k, v in d.get('side', {}).items()}
        except (OSError, ValueError, AttributeError, TypeError, KeyError):
            pass

    def save(self, what='Your separators'):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path + '.tmp', 'w', encoding='utf-8') as f:
            json.dump({'seps': self.seps, 'side': self.side}, f, ensure_ascii=False, indent=1)
        os.replace(self.path + '.tmp', self.path)
        engine.act('write', self.path, what)

    def get(self, name):
        return next((s for s in self.seps if s['name'].lower() == (name or '').lower()), None)

    def add(self, name, at=None, mods=()):
        s = {'name': name, 'color': COLORS[len(self.seps) % len(COLORS)], 'open': True, 'mods': []}
        self.seps.insert(len(self.seps) if at is None else at, s)
        self.move(mods, name)
        return s

    def move(self, mods, name, before=None):
        """Puts mods under a separator ('' is none), in front of another mod or at the end."""
        for s in self.seps:
            s['mods'] = [m for m in s['mods'] if m not in mods]
        s = self.get(name)
        if s is not None:
            i = s['mods'].index(before) if before in s['mods'] else len(s['mods'])
            s['mods'][i:i] = list(mods)

    def shift(self, name, before):
        """Moves a separator in front of another one, or to the end."""
        s = self.get(name)
        if s is None or name == before:
            return
        self.seps.remove(s)
        b = self.get(before)
        self.seps.insert(self.seps.index(b) if b else len(self.seps), s)


class SepList(QTreeWidget):
    """The list with separators. What you drag is told to the page, which changes its own list and fills this again."""

    def __init__(self, dropped):
        super().__init__()
        self.dropped = dropped
        self.setDragEnabled(True)
        self.setAcceptDrops(True)
        self.setDropIndicatorShown(True)
        self.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)

    def dropEvent(self, ev):
        at, where = self.itemAt(ev.position().toPoint()), self.dropIndicatorPosition()
        ev.setDropAction(Qt.DropAction.IgnoreAction)            # Qt would move the rows itself
        ev.accept()
        picked = self.selectedItems()
        QTimer.singleShot(0, lambda: self.dropped(picked, at, where))


class UnavailablePage:
    """The part of the main window that is the Unavailable page."""

    def _build_unavailable(self):
        m = ui()
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(self._intro(tr('What you <b>can\'t pick yet</b> in your FOMODs, because a file it needs is missing. Click one to see which mod that file is from.')))
        row = QHBoxLayout()
        row.addWidget(QLabel(tr('List by:')))
        self.nby = m.toggle_row([tr('FOMOD'), tr('Missing mod')], lambda i: self._fill_unavailable(),
                                tips=(tr('Your FOMODs, with your own separators'), tr('The files you\'re missing. The ones that unlock the most are on top')))
        row.addLayout(self.nby)
        row.addWidget(QLabel(tr('  Search:')))
        self.nsearch = self._search(lambda: self._fill_unavailable(), tr('FOMOD, option or missing file…'))
        row.addWidget(self.nsearch, 1)
        lay.addLayout(row)

        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(0, 0, 0, 0)
        self.nmods = m.make_tree([tr('Your FOMOD'), tr('Options'), tr('Patches')], stretch=(0,), name='un_mods', mins={1: 62, 2: 66}, tree=SepList(self._un_dropped))
        self.nmods.setItemDelegate(m.TallRow(self.nmods))
        self.nmods.setIndentation(14)
        self.nmods.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.nmods.customContextMenuRequested.connect(self._un_mod_menu)
        self.nmods.currentItemChanged.connect(lambda c, p_: self._fill_un_opts())
        self.nmods.itemExpanded.connect(lambda it: self._un_opened(it, True))
        self.nmods.itemCollapsed.connect(lambda it: self._un_opened(it, False))
        ll.addWidget(self.nmods, 1)
        self.n_add = QPushButton(tr('+ Separator'))
        self.n_add.setToolTip(tr('Your own headings for this list, like the separators in MO2.\nDrag mods onto them. MO2\'s own list doesn\'t change.'))
        self.n_add.clicked.connect(lambda: self._sep_new())
        row = QHBoxLayout()
        row.addWidget(self.n_add)
        row.addStretch(1)
        ll.addLayout(row)

        two = QSplitter(Qt.Orientation.Vertical)                # options on top, patches below
        self.nopts, self.nheads = [], []
        for title, tint in ((tr('Options'), '#5a4510'), (tr('Patches'), '#3a3a3d')):
            box = QWidget()
            bl = QVBoxLayout(box)
            bl.setContentsMargins(0, 0, 0, 0)
            bl.setSpacing(0)
            head = QLabel()
            head.setStyleSheet(f'background: {tint}; color: #eeeeee; font-weight: bold; padding: 4px 8px;')
            t = m.make_tree([tr('Option') if not self.nopts else tr('Patch for'), tr('Missing file')], stretch=(0, 1), name=f'un_{"opt" if not self.nopts else "patch"}')
            t.setItemDelegate(m.TallRow(t))
            t.setRootIsDecorated(False)
            t.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            t.customContextMenuRequested.connect(lambda pos, t=t: self._un_opt_menu(t, pos))
            t.currentItemChanged.connect(lambda c, p_, t=t: self._un_picked(t, c))
            bl.addWidget(head)
            bl.addWidget(t, 1)
            two.addWidget(box)
            self.nopts.append(t)
            self.nheads.append((head, title))
        two.setSizes([300, 400])
        two.setChildrenCollapsible(False)
        self.n_two = two

        found = QWidget()
        fl = QVBoxLayout(found)
        fl.setContentsMargins(0, 0, 0, 0)
        fl.addWidget(QLabel(tr('<b>Mod search</b>')))
        self.n_what = QLineEdit()
        self.n_what.setClearButtonEnabled(True)
        self.n_what.setPlaceholderText(tr('the name of a file, like Cloaks.esp'))
        self.n_what.textEdited.connect(lambda _t: self._un_type.start())
        self._un_type = QTimer(self)
        self._un_type.setSingleShot(True)
        self._un_type.setInterval(250)
        self._un_type.timeout.connect(self._un_find)
        fl.addWidget(self.n_what)
        self.n_text = QTextBrowser()
        self.n_text.setOpenLinks(False)
        fl.addWidget(self.n_text, 1)
        self.n_go = look.style(QPushButton(tr('Open its page')), 'main')
        self.n_go.clicked.connect(self._un_go)
        self.n_web = QPushButton(tr('Search the web'))
        self.n_web.setToolTip(tr('Look for this file on the web'))
        self.n_web.clicked.connect(self._un_web)
        fl.addWidget(self.n_go)
        fl.addWidget(self.n_web)
        found.setMinimumWidth(250)
        sp = QSplitter()
        for x, size, grow in ((left, 390, 0), (two, 440, 1), (found, 330, 0)):
            sp.addWidget(x)
            sp.setStretchFactor(sp.count() - 1, grow)
        sp.setSizes([390, 440, 330])
        lay.addWidget(sp, 1)
        self.n_note = QLabel()
        lay.addWidget(self.n_note)
        self._un_filling, self._un_seps, self._un_rows = False, None, {}
        return w

    # ---------------------------------------------------------------- what's listed
    def _seps(self):
        data, _hist, inst = self.p._paths()
        if self._un_seps is None or self._un_seps.path != os.path.join(data, f'unavailable - {inst}.json'):
            self._un_seps = Separators(data, inst)
        return self._un_seps

    @staticmethod
    def _un_key(r):
        return '|'.join((r['installer'], r['group'], r['option']))

    def _un_split(self):
        """[(row, is it a patch)], for everything you can't pick yet"""
        rows, side, n = [r for r in self._patch_rows() if r['status'] == engine.STATUS_WAIT], self._seps().side, {}
        for r in rows:
            n[r['installer']] = n.get(r['installer'], 0) + 1
        return [(r, {'option': False, 'patch': True}.get(side.get(self._un_key(r)), is_patch(r, n[r['installer']] >= MANY))) for r in rows]

    def _fill_unavailable(self):
        m, q, by_mod, seps = ui(), self.nsearch.text().strip().lower(), self.nby.grp.checkedId() == 0, self._seps()
        got, total, files, mods = {}, [0, 0], {}, set()
        for r, patch in self._un_split():
            total[patch] += 1
            mods.add(r['installer'])
            for d in missing_of(r):
                files.setdefault(d.lower(), []).append((r, patch))
            if q and not any(q in x.lower() for x in [r['installer'], r['option']] + missing_of(r)):
                continue
            for k in [r['installer']] if by_mod else dict.fromkeys(missing_of(r)):
                got.setdefault(k if by_mod else k.lower(), [k, [], []])[1 + patch].append(r)
        self._un_files, self._un_rows = files, got
        t = self.nmods
        cur = t.currentItem()
        keep = cur.data(0, m.MOD_ROLE) if cur is not None else None
        t.headerItem().setText(0, tr('Your FOMOD') if by_mod else tr('Missing file'))
        self.n_add.setVisible(by_mod)
        t.setDragEnabled(by_mod and not q)
        self._un_filling = True
        items, pick = {}, None
        with m.bulk(t, keep_current=False):
            t.clear()
            order = sorted(got, key=lambda k: (not got[k][1], -len(got[k][1]), -len(got[k][2]), k.lower())) if by_mod else \
                sorted(got, key=lambda k: (-len(got[k][1]) - len(got[k][2]), k))
            for k in order:
                name, opts, patches = got[k]
                it = QTreeWidgetItem([name, str(len(opts)) if opts else '–', str(len(patches)) if patches else '–'])
                it.setData(0, m.MOD_ROLE, k)
                it.setToolTip(0, name)
                it.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsDragEnabled)
                for c, some in ((1, opts), (2, patches)):
                    it.setTextAlignment(c, Qt.AlignmentFlag.AlignCenter)
                    if not some or c == 2:
                        it.setForeground(c, QBrush(QColor('#8a8a8e' if some else '#5f5f64')))
                items[k] = it
                if k == keep:
                    pick = it
            tops = []
            if by_mod and seps.seps:
                left = dict(items)
                groups = [(s, [left.pop(x) for x in s['mods'] if x in left]) for s in seps.seps]
                groups.append(({'name': '', 'color': '#3a3a3d', 'open': self._open.get(('un', 'rest'), True)}, list(left.values())))
                for s, kids in groups:
                    if (q or not s['name']) and not kids:
                        continue
                    g = m.header_item((s['name'] or tr('No separator')) + f' ({len(kids)})', s['color'], cols=3)
                    g.setData(0, SEP_ROLE, s['name'])
                    g.setData(0, m.GROUP_ROLE, ('un', s['name'] or 'rest'))
                    for c in range(3):
                        g.setForeground(c, QBrush(QColor('#eeeeee')))
                    g.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsDragEnabled | Qt.ItemFlag.ItemIsDropEnabled if s['name'] else
                               Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsDropEnabled)
                    g.addChildren(kids)
                    tops.append((g, s['open']))
            else:
                tops = [(it, None) for it in items.values()]
            t.setRootIsDecorated(by_mod and bool(seps.seps))
            t.addTopLevelItems([x[0] for x in tops])
            for g, opened in tops:
                if opened is not None:
                    g.setFirstColumnSpanned(True)
                    g.setExpanded(bool(q) or opened)
            pick = pick or next((items[k] for k in order if items[k].parent() is None or items[k].parent().isExpanded()), None)
            if pick is not None:
                t.setCurrentItem(pick)
        self._un_filling = False
        self._fill_un_opts()
        self.n_note.setText(tr('{n} options and {p} patches in {m} FOMODs', n=f'{total[0]:,}', p=f'{total[1]:,}', m=len(mods)) if mods else tr('Nothing here: you can pick everything.'))

    def _fill_un_opts(self):
        if self._un_filling:
            return
        m, it = ui(), self.nmods.currentItem()
        k = it.data(0, m.MOD_ROLE) if it is not None else None
        got, by_mod = self._un_rows.get(k, [k, [], []]), self.nby.grp.checkedId() == 0
        want = self.nmods.currentItem() is not None and getattr(self, '_un_at', None)
        self._un_filling, pick = True, None
        for t, (head, title), rows in zip(self.nopts, self.nheads, got[1:]):
            head.setText(f'{title} ({len(rows)})')
            t.headerItem().setText(1, tr('Missing file') if by_mod else tr('In'))
            with m.bulk(t, keep_current=False):
                t.clear()
                out = []
                for r in sorted(rows, key=lambda r: (r['option'].lower(), r['installer'].lower())):
                    miss = missing_of(r)
                    x = QTreeWidgetItem([r['option'], (miss[0] + (tr(' and {n} more', n=len(miss) - 1) if len(miss) > 1 else '') if miss else '—') if by_mod else r['installer']])
                    x.setData(0, m.MOD_ROLE, r)
                    x.setForeground(1, QBrush(QColor('#a9a9ad')))
                    x.setToolTip(0, r['option'] + (f'\n\n{r["desc"]}' if r.get('desc') else ''))
                    x.setToolTip(1, '\n'.join(miss) if by_mod else r['installer'])
                    out.append(x)
                    if want == self._un_key(r):
                        pick = (t, x)
                t.addTopLevelItems(out)
        m.fold_empty(self.n_two, [(t, head) for t, (head, _t) in zip(self.nopts, self.nheads)])
        if pick is None:
            pick = next(((t, t.topLevelItem(0)) for t in self.nopts if t.topLevelItemCount()), None)
        for t in self.nopts:
            t.setCurrentItem(pick[1] if pick and pick[0] is t else None)
        self._un_filling = False
        if pick:
            self._un_picked(*pick)
        else:
            self.n_what.clear()
            self._un_find()

    def _un_picked(self, t, it):
        if self._un_filling or it is None:
            return
        r = it.data(0, ui().MOD_ROLE)
        self._un_at = self._un_key(r)
        self._un_filling = True
        for o in self.nopts:                                        # one at a time over both lists
            if o is not t:
                o.setCurrentItem(None)
                o.clearSelection()
        self._un_filling = False
        cur = self.nmods.currentItem()
        k = cur.data(0, ui().MOD_ROLE) if cur is not None else ''
        miss = missing_of(r)
        self.n_what.setText(next((d for d in miss if d.lower() == k), miss[0] if miss else ''))
        self._un_find()

    # ---------------------------------------------------------------- the mod search
    # NOTE: The same search the installer uses: your mods, your downloads, LOOT's list, names in other installers, and then the web.
    # More: docs/how-it-was-made/missing-mod.md#the-search-in-order
    def _un_find(self):
        what, e = self.n_what.text().strip(), html.escape
        self.n_web.setVisible(bool(what))
        self.n_go.setVisible(False)
        if not what:
            self.n_text.setHtml(tr('Type the name of a file, or click something on the left.'))
            return
        f = self.p.finder()
        r = f.find(what) if f is not None else None
        out = []
        if r is None:
            out.append(tr('No idea which mod this is from. A web search for the file name may help.'))
        else:
            said = r['text'] or (tr('not in your mods, not in your downloads') if r['kind'] == 'loot' else '')
            if r['kind'] == 'loot':
                said += tr(' · named by LOOT\'s list')
            out.append(f'<b style="font-size:large">{"" if r["sure"] else e(tr("Probably "))}{e(r["name"])}</b>' + (f'<br><span style="color:#a9a9ad">{e(said)}</span>' if said else ''))
            if r['url']:
                self.n_go.setText(tr('Open its page'))
                self.n_go.setVisible(True)
            elif r['kind'] == 'off' and self._mod_is_off(r['name']):
                self.n_go.setText(tr('Turn it on'))
                self.n_go.setVisible(True)
        need = self._un_files.get(os.path.basename(what.replace('\\', '/')).lower(), [])
        if need:
            o, p = sum(not x for _r, x in need), sum(x for _r, x in need)
            parts = ([tr('{n} options', n=o) if o != 1 else tr('1 option')] if o else []) + ([tr('{n} patches', n=p) if p != 1 else tr('1 patch')] if p else [])
            mods = list(dict.fromkeys(r['installer'] for r, _p in need))
            out.append(tr('Needed by <b>{what}</b> in {n} of your FOMODs:', what=tr(' and ').join(parts), n=len(mods)))
            for x in mods[:12]:
                names = [r['option'] for r, _p in need if r['installer'] == x]
                out.append(f'<b>{e(x)}</b><br><span style="color:#a9a9ad">' + '<br>'.join('&nbsp;&nbsp;' + e(n) for n in names[:8])
                           + (f'<br>&nbsp;&nbsp;{tr("and {n} more", n=len(names) - 8)}' if len(names) > 8 else '') + '</span>')
            if len(mods) > 12:
                out.append(tr('and {n} more', n=len(mods) - 12))
            more = sum(len(missing_of(r)) > 1 for r, _p in need)
            if more:
                out.append('<span style="color:#a9a9ad">' + (tr('{n} of them also need something else.', n=more) if more != 1 else tr('One of them also needs something else.')) + '</span>')
        self.n_text.setHtml(''.join(f'<p>{x}</p>' for x in out))

    def _mod_is_off(self, mod):
        import mobase
        try:
            return not self.p._org.modList().state(mod) & mobase.ModState.ACTIVE
        except Exception:
            return False

    def _un_go(self):
        r = self.p.finder().find(self.n_what.text().strip())
        if r and r['url']:
            QDesktopServices.openUrl(QUrl(r['url']))
        elif r and r['kind'] == 'off' and self.mod_switch(r['name'], True):
            self._un_find()

    def _un_web(self):
        from urllib.parse import quote_plus
        QDesktopServices.openUrl(QUrl('https://www.google.com/search?q=' + quote_plus(f'"{self.n_what.text().strip()}" Skyrim Special Edition nexusmods')))

    # ---------------------------------------------------------------- separators
    def _sep_done(self):
        try:
            self._seps().save()
        except OSError as e:
            QMessageBox.warning(self, tr('Separators'), tr('It couldn\'t be saved: {e}', e=e))
        self._fill_unavailable()

    def _sep_name(self, title, text=''):
        """A name that isn't taken yet, or None."""
        while True:
            name, ok = QInputDialog.getText(self, title, tr('Name:'), text=text)
            name = name.strip()
            if not ok or not name:
                return None
            other = self._seps().get(name)
            if other is None or other['name'] == text:
                return name
            QMessageBox.information(self, title, tr('There\'s already a separator called "{name}".', name=other['name']))
            text = name if text == '' else text

    def _sep_new(self, at=None, mods=()):
        name = self._sep_name(tr('New separator'))
        if name:
            self._seps().add(name, at, mods)
            self._sep_done()

    def _un_opened(self, it, opened):
        name = it.data(0, SEP_ROLE)
        if self._un_filling or name is None or self.nsearch.text().strip():
            return
        s = self._seps().get(name)
        if s is None:
            self._open['un', 'rest'] = opened
        elif s['open'] != opened:
            s['open'] = opened
            try:
                self._seps().save()
            except OSError:
                pass

    def _un_dropped(self, picked, at, where):
        m, S = ui(), self._seps()
        P = QAbstractItemView.DropIndicatorPosition
        try:
            seps = [x.data(0, SEP_ROLE) for x in picked if x.data(0, SEP_ROLE)]
            mods = [x.data(0, m.MOD_ROLE) for x in picked if x.data(0, m.MOD_ROLE)]
            over = at.data(0, SEP_ROLE) if at is not None else None
            home = at.parent().data(0, SEP_ROLE) if at is not None and at.parent() is not None else over
            on = at.data(0, m.MOD_ROLE) if at is not None else None
        except RuntimeError:                                        # the list was filled again in the meantime
            return
        if seps and not mods:
            order = [s['name'] for s in S.seps]
            before = home
            if home in order and (where == P.BelowItem or over is None):
                i = order.index(home) + 1
                before = order[i] if i < len(order) else None
            for name in seps:
                if name != before:
                    S.shift(name, before)
        elif mods and S.seps:
            if over is not None and where == P.AboveItem:           # above a separator: the end of the one before it
                i = next((i for i, s in enumerate(S.seps) if s['name'] == over), len(S.seps))
                home, on = S.seps[i - 1]['name'] if i else over, None
            s = S.get(home)
            if s is not None and on in s['mods'] and where != P.AboveItem:
                rest = [x for x in s['mods'][s['mods'].index(on) + 1:] if x not in mods]
                on = rest[0] if rest else None
            S.move(mods, home or '', None if on in mods else on)
        else:
            return
        self._sep_done()

    # ---------------------------------------------------------------- right-click
    def _un_mod_menu(self, pos):
        m, S, at = ui(), self._seps(), self.nmods.itemAt(pos)
        if self.nby.grp.checkedId() != 0:
            if at is not None:
                self._un_file_menu(at.data(0, m.MOD_ROLE), self.nmods.viewport().mapToGlobal(pos))
            return
        menu, acts = QMenu(self), {}

        def add(text, do, to=None):
            a = (to or menu).addAction(text.replace('&', '&&'))
            acts[a] = do
            return a

        def all_open(on, but=None):
            for s in S.seps:
                if s['name'] != but:
                    s['open'] = on
            self._open['un', 'rest'] = on
            self._sep_done()
        sep = at.data(0, SEP_ROLE) if at is not None else None
        mods = [x.data(0, m.MOD_ROLE) for x in self.nmods.selectedItems() if x.data(0, m.MOD_ROLE)]
        if at is not None and sep is None:
            mods = mods or [at.data(0, m.MOD_ROLE)]
            if len(mods) == 1:
                add(tr('Show on the FOMODs page'), lambda: (self.tabs.setCurrentIndex(self.TAB_FOMODS), self.pick_fomod(mods[0])))
                add(tr('Run its installer again…'), lambda: self.p.reinstall(mods[0]))
                add(tr('Open its folder'), lambda: self._open_path(os.path.join(self.p._org.modsPath(), mods[0]), folder=True))
                url = self.mod_url(mods[0])
                if url:
                    add(tr('Open its Nexus page'), lambda: QDesktopServices.openUrl(QUrl(url)))
                menu.addSeparator()
            if S.seps:
                sub = menu.addMenu(tr('Move to separator') if len(mods) == 1 else tr('Move {n} to separator', n=len(mods)))
                for s in S.seps:
                    a = add(s['name'], lambda n=s['name']: (S.move(mods, n), self._sep_done()), sub)
                    a.setCheckable(True)
                    a.setChecked(all(x in s['mods'] for x in mods))
                sub.addSeparator()
                add(tr('No separator'), lambda: (S.move(mods, ''), self._sep_done()), sub)
            add(tr('New separator from this…') if len(mods) == 1 else tr('New separator from these…'), lambda: self._sep_new(mods=mods))
        elif sep:
            s = S.get(sep)

            def rename():
                name = self._sep_name(tr('Rename'), sep)
                if name:
                    s['name'] = name
                    self._sep_done()

            def color():
                c = QColorDialog.getColor(QColor(s['color']), self, tr('Color'))
                if c.isValid():
                    s['color'] = c.name()
                    self._sep_done()
            add(tr('Rename…'), rename)
            add(tr('Color…'), color)
            menu.addSeparator()
            add(tr('Close') if s['open'] else tr('Open'), lambda: (s.update(open=not s['open']), self._sep_done()))
            add(tr('Close all others'), lambda: all_open(False, sep))
            menu.addSeparator()
            add(tr('Remove separator'), lambda: (S.seps.remove(s), self._sep_done())).setToolTip(tr('Its mods stay'))
        else:
            add(tr('Add separator…'), lambda: self._sep_new())
            if S.seps:
                menu.addSeparator()
                add(tr('Open all'), lambda: all_open(True))
                add(tr('Close all'), lambda: all_open(False))
        got = menu.exec(self.nmods.viewport().mapToGlobal(pos))
        if got in acts:
            acts[got]()

    def _un_file_menu(self, name, at):
        from . import installer as ins
        menu = QMenu(self)
        finds = ins.add_find_actions(menu, [name])
        got = menu.exec(at)
        if got in finds:
            ins.open_find(finds[got])

    def _un_opt_menu(self, t, pos):
        m, it = ui(), t.itemAt(pos)
        r = it.data(0, m.MOD_ROLE) if it is not None else None
        if r is None:
            return
        rows = [x.data(0, m.MOD_ROLE) for x in t.selectedItems()] or [r]
        if r not in rows:
            rows = [r]
        patch = t is self.nopts[1]
        menu, acts = QMenu(self), {}

        def add(text, do):
            acts[menu.addAction(text.replace('&', '&&'))] = do

        def side():
            S = self._seps()
            for x in rows:
                S.side[self._un_key(x)] = 'option' if patch else 'patch'
            self._sep_done()
        if len(rows) == 1:
            from . import installer as ins
            finds = ins.add_find_actions(menu, missing_of(r))
            acts.update({a: (lambda d=d: ins.open_find(d)) for a, d in finds.items()})
            add(tr('Show it on the FOMODs page'), lambda: self.show_fomod_option(r))
            menu.addSeparator()
        add((tr('It\'s not a patch') if len(rows) == 1 else tr('These aren\'t patches')) if patch else tr('It\'s a patch') if len(rows) == 1 else tr('These are patches'), side)
        add(tr('Ignore it…') if len(rows) == 1 else tr('Ignore these {n}…', n=len(rows)), lambda: self._ignore_keys({(x['installer'], x['group'], x['option']) for x in rows}))
        got = menu.exec(t.viewport().mapToGlobal(pos))
        if got in acts:
            acts[got]()
