"""The Mods page: your whole mod list, with the plugin's tags and MO2's categories next to each mod."""
import html
import os
import sys

from PyQt6.QtCore import QItemSelectionModel, QSize, Qt, QTimer
from PyQt6.QtGui import QBrush, QColor, QPainter, QPen
from PyQt6.QtWidgets import (QAbstractItemView, QHBoxLayout, QLabel, QMenu, QMessageBox, QPushButton, QSplitter, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)

from . import askpage, engine, loadorder, tags, updates
from .lang import tr
from .tags import TAGS_ROLE, TagDelegate

GO_ROLE = Qt.ItemDataRole.UserRole + 81                 # where a double-click on a plugin or config file goes


# number of the category on Nexus (Skyrim Special Edition) -> name in MO2's own list. Only the numbers that were checked with real mods.
FROM_NEXUS = {'24': 'Gameplay', '26': 'Body, Face, & Hair', '28': 'Miscellaneous', '29': 'Models & Textures', '33': 'NPCs', '35': 'Quests', '39': 'Utilities',
              '42': 'UI', '51': 'Animations', '53': 'Cities', '54': 'Armour', '55': 'Weapons', '60': 'Clothing', '62': 'Visuals', '74': 'Environment', '77': 'Combat',
              '78': 'Immersion', '79': 'Overhauls', '82': 'Modders resources', '84': 'Patches', '88': 'Locations', '89': 'Locations', '95': 'Bugfixes',
              '96': 'Companions', '110': 'Audio'}


def ui():
    """The main module, with the parts all pages share. (It imports this one, so it's asked for when it's needed.)"""
    return sys.modules[__package__]


SEP_NAME = Qt.ItemDataRole.UserRole + 83                # a heading: the separator's full name in MO2 (also in modmanage.py)
MOST = 3                                                # categories for one mod


# NOTE: MO2 has categories, but hides them in a column. Here they work like tags. They stay MO2's: this reads its list, and asks
# MO2 to give them to a mod or take them away, so both always show the same.
# More: docs/how-it-was-made/mods-page.md#categories
class Categories:
    """MO2's own list, from categories.dat: [(id, name, parent id)]"""

    def __init__(self):
        self.list, self.at = [], None

    def read(self, base):
        path = os.path.join(base, 'categories.dat')
        try:
            at = path, os.path.getmtime(path)
        except OSError:
            self.list, self.at = [], None
            return self.list
        if at != self.at:
            got = {}
            with open(path, encoding='utf-8', errors='replace') as f:
                for line in f:
                    c = line.rstrip('\r\n').split('|')
                    try:                                # id|name|parent, or id|name|nexus ids|parent
                        if len(c) in (3, 4) and c[1].strip():
                            got.pop(int(c[0]), None)    # MO2 has a few numbers twice: it uses the last one
                            got[int(c[0])] = (c[1].strip(), int(c[-1]))
                    except ValueError:
                        continue
            self.list, self.at = [(i, n, up if up in got and up != i else 0) for i, (n, up) in got.items()], at
        return self.list

    def tree(self):
        """[(name, [names under it, at any depth])], by name"""
        kids = {}
        for i, n, up in self.list:
            kids.setdefault(up, []).append((i, n))

        def under(i, seen):
            return [x for k, n in sorted(kids.get(i, []), key=lambda x: x[1].lower()) if k not in seen for x in [n] + under(k, seen | {k})]
        return [(n, under(i, {i})) for i, n in sorted(kids.get(0, []), key=lambda x: x[1].lower())]


# NOTE: MO2 lists a plugin once, under the mod whose copy is used. This finds the other copies, so that a mod doesn't seem empty.
# More: docs/how-it-was-made/mods-page.md#the-list
def plugins_in(base, mods):
    """{mod: [plugin files in its folder]} (background thread)"""
    out = {}
    for n in mods:
        try:
            with os.scandir(os.path.join(base, n)) as d:
                got = sorted(e.name for e in d if e.name.lower().endswith(engine.PLUGIN_EXTS))
        except OSError:
            continue
        if got:
            out[n] = got
    return out


class BoxTree(QTreeWidget):
    """A list where everything that opens has a small [+] or [-] box in front."""

    def drawBranches(self, p, rect, index):
        if not self.model().hasChildren(index) and not (self.itemFromIndex(index) is not None and self.itemFromIndex(index).childIndicatorPolicy()
                                                        == QTreeWidgetItem.ChildIndicatorPolicy.ShowIndicator):
            return
        n = 11
        x, y = rect.right() - self.indentation() + (self.indentation() - n) // 2 + 1, rect.y() + (rect.height() - n) // 2
        c = self.palette().color(self.palette().ColorRole.Text)
        p.save()
        p.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        p.setPen(QPen(QColor(150, 150, 155), 1))
        p.setBrush(QColor(0, 0, 0, 60))
        p.drawRect(x, y, n - 1, n - 1)
        p.setPen(QPen(c, 1))
        m = n // 2
        p.drawLine(x + 2, y + m, x + n - 3, y + m)
        if not self.isExpanded(index):
            p.drawLine(x + m, y + 2, x + m, y + n - 3)
        p.restore()


class ModsPage:
    """The part of the main window that is the Mods page."""

    def _build_mods(self):
        m = ui()
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(self._intro(tr('Your whole mod list. Click a tag on the left to show only those mods. <b>Right-click</b> anything for more. '
                                     '<b>[+]</b> shows a mod\'s plugins and config files. <b>Drag</b> mods and separators to move them.')))
        row = QHBoxLayout()
        row.addWidget(QLabel(tr('Search:')))
        self.msearch = self._search(lambda: self._fill_mods(), tr('mod, tag or category…'))
        row.addWidget(self.msearch, 1)
        lay.addLayout(row)

        side = QWidget()
        sl = QVBoxLayout(side)
        sl.setContentsMargins(0, 0, 0, 0)
        self.mtags = QTreeWidget()
        self.mtags.setColumnCount(2)
        self.mtags.setHeaderHidden(True)
        self.mtags.setRootIsDecorated(False)
        self.mtags.setIndentation(0)
        self.mtags.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)     # a click picks one, Ctrl or Shift adds one: sweep.py
        self.mtags.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.mtags.setItemDelegateForColumn(0, TagDelegate(self.mtags, say=lambda _k, t: tags.rich(t[4]) if t[4] else
                                                      tags.small(tr('A category from MO2.'))))
        self.mtags.header().setStretchLastSection(False)
        self.mtags.header().setSectionResizeMode(0, m.QHeaderView.ResizeMode.Stretch)
        self.mtags.header().setSectionResizeMode(1, m.QHeaderView.ResizeMode.ResizeToContents)
        self.mtags.itemSelectionChanged.connect(self._mods_filter)
        sl.addWidget(self.mtags, 1)

        from .modmanage import ModTree
        self.modlist = m.make_tree([tr('Mod'), tr('Tags'), tr('Conflicts')], stretch=(0, 1), name='mod_list', mins={2: 185}, tree=ModTree(self))
        self.modlist.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.modlist.setItemDelegateForColumn(1, TagDelegate(self.modlist, self._mod_tag, self._mod_tag_tip))
        self.modlist.setItemDelegateForColumn(2, TagDelegate(self.modlist, self._mm_fight_open, self._mm_fight_tip))
        self.modlist.setIndentation(18)
        self.modlist.setExpandsOnDoubleClick(False)
        self.modlist.itemExpanded.connect(self._mod_opened)
        self.modlist.itemCollapsed.connect(lambda it: self._mod_section(it, False))
        self.modlist.itemDoubleClicked.connect(self._mod_go)
        self.modlist.itemClicked.connect(lambda it, c: (it.data(0, GO_ROLE) or ('',))[0] == 'ask' and self._mod_go(it, c))
        self.modlist.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.modlist.customContextMenuRequested.connect(self._mods_menu)
        sp = QSplitter()
        sp.addWidget(side)
        sp.addWidget(self.modlist)
        self.asker = askpage.AskPanel(self)
        sp.addWidget(self.asker)
        sp.setStretchFactor(0, 0)
        sp.setStretchFactor(1, 1)
        sp.setSizes([210, 900])
        sp.splitterMoved.connect(self.asker.sized)
        self.modlist.itemExpanded.connect(lambda _it: self._mm_light())
        self.modlist.itemCollapsed.connect(lambda _it: self._mm_light())
        lay.addWidget(sp, 1)
        self.m_note = QLabel()
        self.m_note.linkActivated.connect(self._cat_link)
        row = QHBoxLayout()
        row.addWidget(self.m_note, 1)
        self.m_new = QPushButton(tr('+ New separator'))
        self.m_new.setToolTip(tr('A new separator in MO2, above the selected mod. With nothing selected, it goes to the end'))
        self.m_new.clicked.connect(lambda: self._mm_new(next((self.modlist.key(x) for x in self.modlist.selectedItems()), None)))
        row.addWidget(self.m_new)
        lay.addLayout(row)
        self._mfilter, self._mfill, self._cats = set(), False, Categories()
        return w

    # ---------------------------------------------------------------- what the plugin knows
    KINDS = ('todo', 'master', 'update', 'load', 'replaced', 'check', 'info', 'unneeded', 'edited', 'on', 'off')

    def _auto_tags(self):
        """{mod: {tags}}"""
        has = {}
        put = lambda mod, k: has.setdefault(mod, set()).add(k)
        for r in getattr(self, '_upd_rows', None) or []:
            if r.get('shown') in updates.TO_LOOK_AT:
                put(r['mod'], 'update')
        of = {engine.STATUS_TODO: 'todo', engine.STATUS_INFO: 'info', engine.STATUS_UNNEEDED: 'unneeded'}
        for r in self.p._rows:
            if r['status'] in of:
                put(r['installer'], of[r['status']])
        for r in loadorder.problems(getattr(self, '_load_rows', None) or []):
            put(r['mod'], 'master' if r['state'] == 'missing' else 'load')
        for r in self.p._check_rows:
            if not r['ok']:
                put(r['mod'], 'master' if r['kind'] == 'master' else 'check')
        for r in self.p._config_rows:
            if (r.get('conflict') or {}).get('wins') is False and r.get('section') != 'Other':
                put(r['mod'], 'replaced')
        for mod in getattr(self, '_mods_edited', ()):
            put(mod, 'edited')
        return has

    def _mod_list(self):
        """[(separator, [(mod, is it on)])], in MO2's order. (UI thread: it asks MO2)"""
        import mobase
        ml, out = self.p._org.modList(), [('', [])]
        for n in ml.allModsByProfilePriority():
            if n.endswith('_separator'):
                out.append((n[:-len('_separator')], []))
            elif n.lower() != 'overwrite':
                out[-1][1].append((n, bool(ml.state(n) & mobase.ModState.ACTIVE)))
        return [x for x in out if x[0] or x[1]]

    # ---------------------------------------------------------------- the list
    def mods_scan(self):
        """What the tags need: updates are only read when someone asks for them."""
        if getattr(self, '_upd_rows', None) is None and not getattr(self, '_upd_running', False):
            self.updates_scan()
        self._mods_edited = {r['mod'] for r in self._cfg_projects(search=False)}
        self._fill_mods()
        if getattr(self, '_tops_running', False):
            return
        self._tops_running = True
        base, names = self.p._org.modsPath(), [n for _s, mods in getattr(self, '_mod_groups', []) for n, _on in mods]

        def done(got):
            self._tops_running = False
            if got is not None and got != getattr(self, '_mod_tops', None):
                self._mod_tops = got
                self._fill_mods()
        self.p.run_bg(lambda: plugins_in(base, names), done)

    _mod_from = None

    def _mods_from(self):
        """Everything the tags and the lines under a mod come from"""
        load, configs = getattr(self, '_load_rows', None) or [], self.p._config_rows
        return self._auto_tags(), id(load) if load else 0, len(load), id(configs), len(configs), getattr(self, '_mm_shares', None) is None

    def _mods_shown(self):
        """Is what this page shows still how it is in MO2? Then it's there right away."""
        try:
            if getattr(self, '_mod_groups', None) != self._mod_list() or self._mod_from != self._mods_from():
                return False
        except Exception:
            return False

        def categories():                               # given one in MO2
            was = self._mod_cats
            if self._read_cats(self._mod_groups) != was:
                self._fill_mods()
            self._mm_look()                             # nothing, if no mod got other files
        QTimer.singleShot(0, categories)
        if not self.asker.isHidden():                   # a panel it borrows went back to its own page when you left
            self.asker.fill()
        return True

    def _mods_changed(self):
        """Something the tags come from was read again."""
        if self.tabs.currentIndex() == self.TAB_MODS:
            self._fill_mods()
        else:
            self._stale.add(self.TAB_MODS)

    def _fill_mods(self):
        if self._mdrag is not None:                     # not while you drag: it's filled again when you let go
            return
        m, q = ui(), self.msearch.text().strip().lower()
        self._mod_from = self._mods_from()
        has, order = {k: set(v) for k, v in self._mod_from[0].items()}, {k: i for i, k in enumerate(('on', 'off') + self.KINDS[:-2])}
        try:
            groups = self._mod_groups = self._mod_list()
        except Exception as e:
            self.m_note.setText(tr('MO2 didn\'t give its mod list: {e}', e=e))
            return
        for _sep, mods in groups:
            for n, on in mods:
                if on:
                    has.setdefault(n, set()).add('on')
                else:                                               # its warnings don't matter until you turn it on
                    has[n] = {'off'} | (has.get(n, set()) & {'edited', 'update'})
        mine = self._read_cats(groups)
        counts = {}
        for n, ts in mine.items():
            for k in [('cat', t) for t in ts] + [('auto', k) for k in has.get(n, ())]:
                counts[k] = counts.get(k, 0) + 1
        self._mfilter &= {('cat', t) for ts in mine.values() for t in ts} | {('auto', k) for k in self.KINDS}
        self._fill_tag_list(counts)
        self._mod_plugins = {}
        for r in getattr(self, '_load_rows', None) or []:
            self._mod_plugins.setdefault(r['mod'], []).append(r)
        self._mod_configs = {}
        for r in self.p._config_rows:
            self._mod_configs.setdefault(r['mod'], []).append(r)
        t, lines, total, on_, shown, opened = self.modlist, [], 0, 0, 0, getattr(self, '_mods_open', set())
        picked = {it.data(0, m.MOD_ROLE) for it in t.selectedItems()}
        cur = t.currentItem()
        keep, now = cur.data(0, m.MOD_ROLE) if cur is not None else None, None
        self._mfill = True
        with m.bulk(t, keep_current=False):
            t.clear()
            for sep, mods in groups:
                items = []
                for n, on in mods:
                    total, on_ = total + 1, on_ + on
                    keys = {('cat', x) for x in mine[n]} | {('auto', k) for k in has.get(n, ())}
                    if not self._mfilter <= keys:
                        continue
                    mine_ = [tags.tag(k) for k in sorted(has.get(n, ()), key=order.get)] + [tags.category(x) for x in mine[n]]
                    if q and q not in n.lower() and not any(q in x[0].lower() for x in mine_):
                        continue
                    it = QTreeWidgetItem([n, ''])
                    it.setData(0, m.MOD_ROLE, n)
                    it.setData(1, TAGS_ROLE, mine_)
                    it.setToolTip(0, n)
                    if not on:
                        it.setForeground(0, QBrush(QColor('#8a8a8a')))
                    if not on or has.get(n, set()) - {'on', 'off'} or n in self._mod_plugins or n in self._mod_configs or n in getattr(self, '_mod_tops', {}):
                        it.setChildIndicatorPolicy(QTreeWidgetItem.ChildIndicatorPolicy.ShowIndicator)
                    items.append((n, on, it))
                if not items and (self._mfilter or q):
                    continue
                shown += len(items)
                if sep:
                    g = m.header_item(f'{sep} ({len(items)})', '#508a8a8a', cols=3)
                    g.setData(0, SEP_NAME, sep + '_separator')
                    g.setData(0, m.GROUP_ROLE, ('mods', sep))
                    g.addChildren([x[2] for x in items])
                    lines.append(g)
                else:
                    lines += [x[2] for x in items]
            t.addTopLevelItems(lines)
            for g in lines:
                k = g.data(0, m.GROUP_ROLE)
                if k:
                    g.setFirstColumnSpanned(True)
                    g.setExpanded(bool(self._mfilter or q) or self._open.get(tuple(k), True))
            for it, _path in list(m._walk_items(t)):
                n = it.data(0, m.MOD_ROLE)
                if n in opened:
                    it.setExpanded(True)
                if n and n == keep:
                    now = it
            if now is not None:                         # only the line you're on: what's selected is put back below, and nothing else
                t.setCurrentItem(now, 0, QItemSelectionModel.SelectionFlag.NoUpdate)
            for it, _path in m._walk_items(t):
                if it.data(0, m.MOD_ROLE) in picked and it.data(0, m.MOD_ROLE):
                    it.setSelected(True)
        self._mfill = False
        self._mm_alive = [it for it, _path in m._walk_items(t)]        # so that a row stays the same object while you drag
        self._mm_fights()
        self._mm_look()
        self.asker.fill()
        bare = sum(not x for x in mine.values())
        self.tabs.setTabText(self.TAB_MODS, tr('Mods ({n})', n=total))
        self.m_note.setText((tr('{n} of {total} mods', n=shown, total=total) if shown != total else tr('{n} mods', n=total)) + tr(' · {n} on', n=on_)
                            + (tr(' · {n} without a category', n=bare) if bare else '') + (' · <a style="color:#e8a04a" href="fill">' + tr('Fill them in…') + '</a>' if bare else '')
                            + (' · <a style="color:#e8a04a" href="undo">' + tr('Undo') + '</a>' if self._cat_given else '')
                            + (' · <a style="color:#e8a04a" href="back">' + tr('Undo: {what}', what=html.escape(self._mm_undos[-1][0])) + '</a>' if getattr(self, '_mm_undos', None) else ''))

    def _fill_tag_list(self, counts):
        m, t = ui(), self.mtags
        t.blockSignals(True)
        t.clear()
        used = sorted((k[1] for k in counts if k[0] == 'cat'), key=str.lower)
        rows = [(title, [(('auto', k), tags.tag(k), tags.tip(k)) for k in tags.in_set(s) if k in self.KINDS]) for s, title in tags.SETS]
        rows.append((tr('MO2 categories'), [(('cat', x), tags.category(x), tr('A category from MO2')) for x in used]))
        for title, found in rows:
            h = m.header_item(title, cols=2)
            h.setSizeHint(0, QSize(0, 26))
            t.addTopLevelItem(h)
            if not found:
                x = QTreeWidgetItem([tr('Right-click a mod to give it one')])
                x.setFlags(Qt.ItemFlag.ItemIsEnabled)
                x.setForeground(0, QBrush(QColor('#8a8a8a')))
                t.addTopLevelItem(x)
            for k, s, tip in found:
                it = QTreeWidgetItem(['', f'{counts.get(k, 0)}  '])
                it.setData(0, m.KEY_ROLE, k)
                it.setData(0, TAGS_ROLE, [s])
                it.setSizeHint(0, QSize(0, 24))
                it.setTextAlignment(1, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                it.setToolTip(0, tip)
                t.addTopLevelItem(it)
                it.setSelected(k in self._mfilter)
        t.blockSignals(False)

    def _mods_filter(self):
        k = ui().KEY_ROLE
        self._mfilter = {tuple(it.data(0, k)) for it in self.mtags.selectedItems() if it.data(0, k)}
        QTimer.singleShot(0, self._fill_mods)                       # not from inside the click: it fills this list again too

    # ---------------------------------------------------------------- clicking a tag
    def _mod_tag(self, mod, k):
        """A click on a tag opens what it's about, next to the list."""
        if not isinstance(mod, str):
            return                                              # an option under a mod: a click on its line does it
        if k in ('on', 'off'):
            self.mod_switch(mod, k == 'off')
        elif k:
            self.ask_about(mod, kind=k)

    def _tag_page(self, mod, k):
        """The page a tag comes from, at this mod"""
        if k == 'info':
            self._show_fomod(mod)
        elif k in ('todo', 'unneeded'):
            self.tabs.setCurrentIndex(self.TAB_FOMODS)
            self.pick_fomod(mod)
        elif k in ('master', 'load'):
            bad = next((r['name'] for r in loadorder.problems(getattr(self, '_load_rows', None) or []) if r['mod'] == mod), None)
            if bad:
                self.show_plugin(bad)
            else:
                self._show_check(mod)
        elif k == 'check':
            self._show_check(mod)
        elif k in ('replaced', 'edited'):
            self.show_configs_for(mod)
        elif k == 'update':
            self.tabs.setCurrentIndex(self.TAB_UPDATES)
            for i in range(self.upd.topLevelItemCount()):
                if self.upd.topLevelItem(i).text(0) == mod:
                    self.upd.setCurrentItem(self.upd.topLevelItem(i))

    def ask_about(self, mod, key=None, kind='info'):
        """What this tag is about, in a panel next to the list, so you stay on this page"""
        m = ui()
        it = next((it for it, _path in m._walk_items(self.modlist) if it.data(0, m.MOD_ROLE) == mod), None)
        if it is not None:
            self.modlist.setCurrentItem(it)
        self.asker.ask(mod, key, kind)
        if it is not None:
            self.modlist.scrollToItem(it)

    def _show_fomod(self, mod):
        self.tabs.setCurrentIndex(self.TAB_FOMODS)
        self.pick_fomod(mod)

    def _mod_tag_tip(self, mod, t):
        """A tooltip that says it for this mod, where there's more to say than what the tag means."""
        k = t[4]
        if not isinstance(mod, str):
            return tags.rich(k)
        if k is None:
            return tags.small(tr('A category from MO2.'))
        n = sum(r['installer'] == mod and r['status'] == {'todo': engine.STATUS_TODO, 'info': engine.STATUS_INFO, 'unneeded': engine.STATUS_UNNEEDED}.get(k) for r in self.p._rows)
        said = {'todo': tr('{n} patches for mods you have aren\'t installed.', n=n), 'info': tr('The plugin isn\'t sure about {n} options in here.', n=n),
                'unneeded': tr('{n} patches in here are left over: the mods they were for are gone.', n=n)}.get(k) if n > 1 else ''
        if k in ('load', 'master'):
            r = next((r for r in loadorder.problems(getattr(self, '_load_rows', None) or []) if r['mod'] == mod and (r['state'] == 'missing') == (k == 'master')), None)
            said = f'{r["name"]}: {self._load_short(r)}.' if r else ''
        return tags.rich(k, said)

    def _show_check(self, mod):
        m = ui()
        self.tabs.setCurrentIndex(self.TAB_CHECKS)
        for it, _path in m._walk_items(self.kmods):
            if it.data(0, m.MOD_ROLE) == mod:
                self.kmods.setCurrentItem(it)
                return

    # NOTE: The ON/OFF button. Mod Organizer does the switching, so its own list shows the same. Other mods that need this one are
    # named first.
    # More: docs/how-it-was-made/tags.md#on-and-off
    def mod_switch(self, mod, on, ask=True):
        rows = getattr(self, '_load_rows', None) or []
        if not on and ask:
            mine = [r['name'] for r in rows if r['mod'] == mod and r['state'] != 'off']
            need = {}
            for n in loadorder.needed_by(rows, mine) if mine else ():
                r = next(r for r in rows if r['name'] == n)
                if r['mod'] != mod:
                    need.setdefault(r['mod'], []).append(n)
            if need:
                names = '\n'.join(f'  • {x}' for x in list(need)[:12]) + (tr('\n  … and {n} more', n=len(need) - 12) if len(need) > 12 else '')
                if QMessageBox.warning(self, tr('Turn off'), tr('{mod} is needed by:\n{list}\n\nThey stay on, and the game can crash when it starts. Turn {mod} off anyway?', mod=mod, list=names),
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No) != QMessageBox.StandardButton.Yes:
                    return False
        try:
            done = self.p._org.modList().setActive(mod, on)
        except Exception as e:
            done, why = False, str(e)
        else:
            why = tr('it can\'t be switched')
        if done is False:
            QMessageBox.warning(self, tr('Mods'), tr('MO2 didn\'t change {mod}: {e}', mod=mod, e=why))
            return False
        self.p._history.add(tr('Turned on {mod}', mod=mod) if on else tr('Turned off {mod}', mod=mod), [mod])
        self.status.setText(tr('Turned on {mod}. Click again to undo.', mod=mod) if on else tr('Turned off {mod}. Click again to undo.', mod=mod))
        self._fill_mods()
        return True

    # ---------------------------------------------------------------- [+] and [-]
    def _mod_section(self, it, opened):
        m = ui()
        k, n = it.data(0, m.GROUP_ROLE), it.data(0, m.MOD_ROLE)
        if self._mfill:
            return
        if k and not self._mfilter and not self.msearch.text().strip():
            self._open[tuple(k)] = opened
        elif isinstance(n, str):
            self._mods_open = getattr(self, '_mods_open', set()) | {n} if opened else getattr(self, '_mods_open', set()) - {n}

    # NOTE: A mod's plugins and config files are only looked up when you open it, so a long list stays quick.
    # More: docs/how-it-was-made/mods-page.md#the-list
    def _mod_opened(self, it):
        m = ui()
        self._mod_section(it, True)
        n = it.data(0, m.MOD_ROLE)
        if not isinstance(n, str) or it.childCount():
            return
        rows = []
        plugins, configs = self._mod_plugins.get(n, []), self._mod_configs.get(n)
        off = n in {x for _s, mods in self._mod_groups for x, on in mods if not on}
        if off:                                                 # MO2 doesn't know its files, so look in its folder
            plugins, configs = self._mod_files(n)
        else:
            have = {r['name'].lower() for r in plugins}
            plugins = plugins + [{'name': x, 'used': used} for x in getattr(self, '_mod_tops', {}).get(n, []) if x.lower() not in have
                                 for used in [next((r['mod'] for r in getattr(self, '_load_rows', None) or [] if r['name'].lower() == x.lower()), '')]]
        said = {'ok': tr('OK'), 'off': tr('turned off'), 'missing': tr('needs something you don\'t have'), 'early': tr('loads too early'),
                'loot': tr('against LOOT\'s list')}
        for r in sorted(plugins or [], key=lambda r: r.get('at', 0)):
            rows.append((r['name'], tr('Plugin') + (tr(' · place {n} · {state}', n=r['at'], state=said.get(r['state'], '')) if 'at' in r else
                                                    tr(' · the game uses the one from {mod}', mod=r['used']) if r.get('used') else ''), ('plugin', r['name']) if 'at' in r or r.get('used') else None,
                         tr('Double-click to see it on the Load order page') if 'at' in r or r.get('used') else ''))
        for r in sorted(configs or [], key=lambda r: r['rel'].lower()):
            rows.append((r['name'], tr('Config file') + (' · ' + r['location'] if r.get('location') else ''), ('config', n, r['rel'], r['path'], [a_ for a_, _w in r.get('affects', [])]) if 'path' in r else None,
                         r['rel'] + ('\n' + tr('Double-click to open it in the editor. It\'s backed up before any change') if 'path' in r else '')))
        out, shown = self._mod_tagged(n, off)
        rows = [x for x in rows if not (x[2] and (x[2][1] if x[2][0] == 'plugin' else os.path.normcase(x[2][3])) in shown)]
        if off and shown:
            rows = [x for x in rows if x[3].split('\n')[0] not in shown]
        if not rows and not out:
            rows = [(tr('No plugins or config files'), '', None, '')]
        for a, b, go, tip in rows:
            x = QTreeWidgetItem([a, b])
            x.setFlags(Qt.ItemFlag.ItemIsEnabled)
            for c in (0, 1):
                x.setForeground(c, QBrush(QColor('#b9b9bd' if c == 0 else '#8f8f94')))
                x.setToolTip(c, tip)
            x.setData(0, GO_ROLE, go)
            out.append(x)
        it.addChildren(out)

    # NOTE: What a mod's tags are about is on top when you open it: the option, the plugin or the file itself, with the tag. A click
    # opens it in the panel next to the list. The rest of its files come after that.
    # More: docs/how-it-was-made/mods-page.md#the-list
    def _mod_tagged(self, mod, off):
        """([lines], {what they're about, so it isn't listed a second time})"""
        m, w, out, shown = ui(), self.asker, [], set()

        def line(k, r, text, about, tip, under=None, also=()):
            x = QTreeWidgetItem([text + (' · ' + about if about else ''), ''])
            x.setFlags(Qt.ItemFlag.ItemIsEnabled)
            x.setData(0, m.MOD_ROLE, ('ask', w.key(r)))
            x.setData(1, TAGS_ROLE, [tags.tag(k)] + [tags.tag(a) for a in also])
            x.setToolTip(0, '\n'.join(tip))
            x.setData(0, GO_ROLE, ('ask', w.key(r), k, mod, under))
            out.append(x)
        for k in ('update',) if off else ('todo', 'master', 'update', 'load', 'check', 'info', 'unneeded'):
            for r in w.waiting(mod, k):
                if k in askpage.STATUS:
                    files = [f for f in r.get('dests', []) if os.path.splitext(f)[1]]          # some installers only name a folder
                    line(k, r, r['option'], (os.path.basename(files[0]) if len(files) == 1 else tr('{n} files', n=len(files))) if files else '',
                         [r['option']] + files[:12] + ([tr('… and {n} more', n=len(files) - 12)] if len(files) > 12 else []) + [tr('Click to say what it is') if k == 'info' else tr('Click to see it')])
                elif k == 'update':
                    line(k, r, r.get('name') or mod, self._update_change(r) if r.get('fid') else '', [tr('Click to see it')])
                elif 'state' in r:
                    shown.add(r['name'])
                    line(k, r, r['name'], self._load_short(r), [r['name'], tr('Click to see it')], ('plugin', r['name']))
                else:
                    f = os.path.basename(str(r.get('data') or ''))
                    plugin = f.lower().endswith(engine.PLUGIN_EXTS)
                    if f:
                        shown.add(f if plugin else os.path.normcase(str(r['data'])))
                    line(k, r, f or engine.CHECK_INFO[r['kind']][0], '' if f and f in r['detail'] and k == 'master' else r['detail'].replace(f, '', 1).strip() if f else r['detail'], [r['detail'], tr('Click to see it')],
                         ('plugin', f) if plugin else None)
        edited = {w.key(r): r for r in w.waiting(mod, 'edited')}
        replaced = {} if off else {w.key(r): r for r in w.waiting(mod, 'replaced')}
        for key, r in {**replaced, **edited}.items():
            k = 'replaced' if key in replaced else 'edited'
            shown |= {key[1], r['rel']}
            line(k, r, r.get('name') or r['rel'], tr('the game uses the one from {mod}', mod=r['conflict']['to'][0]) if k == 'replaced' else '', [r['rel'], tr('Click to see it')],
                 ('config', mod, r['rel'], r['path'], [a for a, _w in r.get('affects', [])]), ('edited',) if k == 'replaced' and key in edited else ())
        return out, shown

    def _mod_files(self, mod):
        base, plugins, configs = os.path.join(self.p._org.modsPath(), mod), [], []
        try:
            for where, _folders, names in engine.walk(base):
                for name in names:
                    if not where and name.lower().endswith(engine.PLUGIN_EXTS):
                        plugins.append({'name': name})
                    elif name.lower().endswith(engine.SETTINGS_EXTS) and name.lower() not in engine.SKIP_NAMES:
                        configs.append({'name': name, 'rel': where + name, 'location': where})
        except OSError:
            pass
        return plugins, configs

    def _mod_go(self, it, _col):
        go = it.data(0, GO_ROLE)
        if not go:
            return
        if go[0] == 'ask':
            self.ask_about(go[3], go[1], go[2])
        elif go[0] == 'plugin':
            self.show_plugin(go[1])
        else:
            self.open_editor(go[3], go[1], go[2], go[4])

    def show_plugin(self, name):
        self.lsearch.clear()
        self.tabs.setCurrentIndex(self.TAB_LOAD)
        it = self._load_items.get(name) if hasattr(self, '_load_items') else None
        if it is not None:
            self.load.setCurrentItem(it)
            self.load.scrollToItem(it, QAbstractItemView.ScrollHint.PositionAtCenter)

    # ---------------------------------------------------------------- MO2's categories
    def _cats_of(self, mod):
        try:
            return sorted({str(c) for c in self.p._org.modList().getMod(mod).categories()
                           if c and str(c).lower() != 'none'}, key=str.lower)
        except Exception:                               # one that MO2 has no categories for, like the game's own files
            return []

    def _read_cats(self, groups=None):
        """{mod: [its categories]}, asked from MO2 again"""
        try:
            self._cats.read(self.p._org.basePath())
        except OSError:
            pass
        if groups is None:
            groups = self._mod_groups = self._mod_list()
        self._mod_cats = {n: self._cats_of(n) for _s, mods in groups for n, _on in mods}
        return self._mod_cats

    def show_in_mods(self, mod):
        m = ui()
        self.msearch.clear()
        self._mfilter = set()
        self.tabs.setCurrentIndex(self.TAB_MODS)
        self._fill_mods()
        for it, _path in m._walk_items(self.modlist):
            if it.data(0, m.MOD_ROLE) == mod:
                if it.parent() is not None:
                    it.parent().setExpanded(True)
                self.modlist.setCurrentItem(it)
                self.modlist.scrollToItem(it, QAbstractItemView.ScrollHint.PositionAtCenter)

    # NOTE: What you get depends on what you clicked: a mod, a plugin, a config file, a separator, or nothing. What can't be done
    # isn't in the menu.
    # More: docs/how-it-was-made/window.md#right-click
    def _mods_menu(self, pos):
        m, at = ui(), self.modlist.itemAt(pos)
        line, t = tags.tag_at(self.modlist, pos)
        if t is not None and isinstance(line.data(0, m.MOD_ROLE), str) and len(self.modlist.selectedItems()) < 2:
            return self._mod_tag_menu(line.data(0, m.MOD_ROLE), t, pos)
        menu, acts = QMenu(self), {}

        def add(text, do, to=None):
            a = (to or menu).addAction(text.replace('&', '&&'))
            acts[a] = do
            return a

        def every(on):
            for i in range(self.modlist.topLevelItemCount()):
                g = self.modlist.topLevelItem(i)
                if g.data(0, m.GROUP_ROLE):
                    g.setExpanded(on)
        go = at.data(0, GO_ROLE) if at is not None else None
        mod = at.data(0, m.MOD_ROLE) if at is not None else None
        if go and go[0] == 'ask':
            add(tr('Define it here') if go[2] == 'info' else tr('Show it here'), lambda go=go: self.ask_about(go[3], go[1], go[2]))
            if go[2] in askpage.STATUS:
                add(tr('Show on the FOMODs page'), lambda go=go: self._show_fomod(go[3]))
            elif not go[4]:
                add(tr('Show on the Updates page') if go[2] == 'update' else tr('Show on the Mod checks page'), lambda go=go: self._tag_page(go[3], go[2]))
            go = go[4]                                          # and what you can do with the file itself
        if go and go[0] == 'plugin':
            add(tr('Show in the load order'), lambda: self.show_plugin(go[1]))
            r = next((r for r in getattr(self, '_load_rows', None) or [] if r['name'] == go[1]), None)
            if r and not loadorder.fixed(go[1]):
                off = r['state'] == 'off'

                def switch():
                    want = self._load_ask_on([go[1]]) if off else self._load_ask_off([go[1]])
                    if want:
                        self._load_change(None, **{'on' if off else 'off': want})
                add(tr('Turn on') if off else tr('Turn off'), switch)
        elif go:
            add(tr('Open in the editor'), lambda: self.open_editor(go[3], go[1], go[2], go[4]))
            add(tr('Show on the Config files page'), lambda: self.open_config(go[1], go[2]))
            add(tr('Open folder'), lambda: self._open_path(go[3], folder=True))
        elif acts:
            pass
        elif isinstance(mod, str):
            self._mod_actions(menu, add, mod)
        elif at is not None and at.data(0, m.GROUP_ROLE):
            self._mm_sep_menu(add, at)
            menu.addSeparator()
            add(tr('Close') if at.isExpanded() else tr('Open'), lambda: at.setExpanded(not at.isExpanded()))
            add(tr('Close all others'), lambda: (every(False), at.setExpanded(True)))
            menu.addSeparator()
            add(tr('Open all'), lambda: every(True))
        else:
            add(tr('New separator…'), lambda: self._mm_new())
            add(tr('Open all'), lambda: every(True))
            add(tr('Close all'), lambda: every(False))
            if self._mfilter:
                add(tr('Show all mods again'), lambda: self.mtags.clearSelection())
        if not acts:
            return
        got = menu.exec(self.modlist.viewport().mapToGlobal(pos))
        if got in acts:
            acts[got]()

    def _mod_tag_menu(self, mod, t, pos):
        """Right-click on a tag: only what that tag is about"""
        menu, k = tags.Menu(self), t[4]
        if k is None:                                           # one of MO2's categories
            menu.add(tr('Remove from {name}', name=t[0]), lambda: self._cat_set([mod], t[0], False))
            self._cat_menu(menu.addMenu(tr('Category')), menu.add, [mod])
        elif k in ('on', 'off'):
            menu.add(tr('Turn off') if k == 'on' else tr('Turn on'), lambda: self.mod_switch(mod, k == 'off'))
        else:
            if k in ('todo', 'unneeded'):
                self._do_part(menu, mod, engine.STATUS_TODO if k == 'todo' else engine.STATUS_UNNEEDED)
            elif k == 'load':
                menu.add(tr('Sort with LOOT…'), self._load_sort)
            elif k == 'info':
                menu.add(tr('Define it here'), lambda: self.ask_about(mod))
            menu.add({'todo': tr('Show on the FOMODs page'), 'unneeded': tr('Show on the FOMODs page'), 'info': tr('Show on the FOMODs page'), 'update': tr('Show on the Updates page'),
                      'edited': tr('Show its config files'), 'replaced': tr('Show its config files'), 'load': tr('Show in the load order'), 'master': tr('Show in the load order')}.get(k, tr('Show on the Mod checks page')),
                     lambda: self._tag_page(mod, k))
            url = self.mod_url(mod) if k == 'update' else ''
            if url:
                from PyQt6.QtCore import QUrl
                from PyQt6.QtGui import QDesktopServices
                menu.add(tr('Open its Nexus page'), lambda: QDesktopServices.openUrl(QUrl(url)))
        menu.show_at(self.modlist, pos)

    def _mod_actions(self, menu, add, mod):
        """The menu of a mod, or of all the selected ones"""
        from PyQt6.QtCore import QUrl
        from PyQt6.QtGui import QDesktopServices
        m = ui()
        mods = [n for n in (it.data(0, m.MOD_ROLE) for it in self.modlist.selectedItems()) if isinstance(n, str)]
        mods = mods if mod in mods else [mod]
        on = {n: x for _s, ms in self._mod_groups for n, x in ms}
        if len(mods) == 1:
            add(tr('Turn off') if on.get(mod) else tr('Turn on'), lambda: self.mod_switch(mod, not on.get(mod)))
            fomod = mod in (getattr(self.p._scanner, 'fomods', {}) or {})
            if fomod:
                add(tr('Show on the FOMODs page'), lambda: (self.tabs.setCurrentIndex(self.TAB_FOMODS), self.pick_fomod(mod)))
                add(tr('Run its installer again…'), lambda: self.p.reinstall(mod))
            if mod in self._mod_configs:
                add(tr('Show its config files'), lambda: self.show_configs_for(mod))
            add(tr('Open mod folder'), lambda: self._open_path(os.path.join(self.p._org.modsPath(), mod), folder=True))
            url = self.mod_url(mod)
            if url:
                add(tr('Open its Nexus page'), lambda: QDesktopServices.openUrl(QUrl(url)))
        else:
            for want, text in ((True, tr('Turn on {n} mods')), (False, tr('Turn off {n} mods'))):
                some = [n for n in mods if bool(on.get(n)) != want]
                if some:
                    add(text.format(n=len(some)), lambda some=some, want=want: [self.mod_switch(n, want) for n in some])
        menu.addSeparator()
        self._mm_mod_menu(menu, add, mods)
        self._cat_menu(menu.addMenu(tr('Category')), add, mods)

    def _cat_menu(self, cats, add, mods):
        have = [set(self._mod_cats.get(n, ())) for n in mods]
        full = [h for h in have if len(h) >= MOST]
        if full:
            cats.addAction(tr('{n} is the most. Take one off first', n=MOST) if len(full) == len(have) else
                           tr('{n} of these mods already have {most}', n=len(full), most=MOST)).setEnabled(False)
            cats.addSeparator()

        def cat(to, name):
            has = all(name in h for h in have)
            a = add(name, lambda: self._cat_set(mods, name, not has), to)
            a.setCheckable(True)
            a.setChecked(has)
            a.setEnabled(has or any(name not in h and len(h) < MOST for h in have))
        used = {}
        for ts in self._mod_cats.values():
            for t in ts:
                used[t] = used.get(t, 0) + 1
        for name in sorted(sorted(used, key=lambda x: -used[x])[:12], key=str.lower):       # the ones you use most are close by
            cat(cats, name)
        if used:
            cats.addSeparator()
        every = cats.addMenu(tr('All categories')) if used else cats
        for name, under in self._cats.tree():
            if under:
                sub = every.addMenu(name.replace('&', '&&'))
                cat(sub, name)
                sub.addSeparator()
                for x in under:
                    cat(sub, x)
            else:
                cat(every, name)

    # NOTE: A mod can have up to three categories. With more, they don't say anything about it any more, and they don't fit next to its
    # name. A mod that already had more in MO2 keeps them.
    # More: docs/how-it-was-made/categories.md#up-to-three
    def _cat_set(self, mods, name, on):
        ml, done, bad, before, full = self.p._org.modList(), [], '', {}, []
        for n in mods:
            was = self._mod_cats.get(n, [])
            if (name in was) == on:
                continue
            if on and len(was) >= MOST:
                full.append(n)
                continue
            try:
                mod = ml.getMod(n)
                mod.addCategory(name) if on else mod.removeCategory(name)
                done.append(n)
                before[n] = was
            except Exception as e:
                bad = str(e)
        if done:
            self.p._history.add(tr('Gave {n} mod{s} the category {name}', n=len(done), s='s' * (len(done) != 1), name=name) if on else
                                tr('Took the category {name} from {n} mod{s}', n=len(done), s='s' * (len(done) != 1), name=name), done)
        if bad:
            QMessageBox.warning(self, tr('Categories'), tr('MO2 didn\'t change it: {e}', e=html.escape(bad)))
        self._c_noted(before)
        self._cats_changed()
        if full:
            self.status.setText(tr('Not changed, they already have {most} categories: {mods}', most=MOST, mods=', '.join(full[:3]) + (' …' if len(full) > 3 else '')))

    # NOTE: MO2 saves the number of a mod's Nexus category with every mod, but doesn't use it by itself. Its own way to do that can
    # end with an empty list, without saying so. This goes by the saved numbers: nothing is asked online.
    # More: docs/how-it-was-made/mods-page.md#filling-in-categories
    @staticmethod
    def _cat_says(g):
        """g: what meta.ini says about the mod. Its category on Nexus, by the name MO2 has for it, or ''"""
        return FROM_NEXUS.get(g.get('nexuscategory'), '') if (g.get('gamename') or '').lower() in ('skyrimse', 'enderalse', 'skyrimvr') else ''

    def _cat_guess(self):
        """({category: [mods]}, [mods it can't tell]) for the mods without a category"""
        have, got, no = {n for _i, n, _up in self._cats.list}, {}, []
        for mod in [n for n, x in self._mod_cats.items() if not x]:
            g = updates.ini(os.path.join(self.p._org.modsPath(), mod, 'meta.ini')).get('general', {})
            name = self._cat_says(g)
            if name in have:
                got.setdefault(name, []).append(mod)
            else:
                no.append(mod)
        return got, no

    def _cat_link(self, what):
        if what == 'back':
            return self._mm_undo()
        if what == 'undo':
            return self._cat_give(self._cat_given, False)
        got, no = self._cat_guess()
        n = sum(map(len, got.values()))
        if not n:
            return QMessageBox.information(self, tr('Fill in the categories'), tr('MO2 doesn\'t know the Nexus category of these mods. You can give them one with a right-click.'))
        text = tr('{n} mods get the category they have on Nexus:', n=n) + '\n\n' + ', '.join(f'{k} ({len(v)})' for k, v in sorted(got.items(), key=lambda x: -len(x[1])))
        if no:
            text += '\n\n' + tr('{n} others don\'t have one that MO2 knows. You can give them one with a right-click.', n=len(no))
        text += '\n\n' + tr('Mods that already have a category stay as they are. You can undo this until you close MO2.')
        yes = QMessageBox.StandardButton.Yes
        if QMessageBox.question(self, tr('Fill in the categories'), text, yes | QMessageBox.StandardButton.No, yes) == yes:
            self._cat_give(got, True)

    _cat_given = {}

    def _cat_give(self, by, on):
        """All of them at once, in one entry of the history"""
        ml, done, bad = self.p._org.modList(), {}, ''
        for name, mods in by.items():
            for n in mods:
                if (name in self._cats_of(n)) == on:
                    continue
                try:
                    mod = ml.getMod(n)
                    mod.addCategory(name) if on else mod.removeCategory(name)
                    done.setdefault(name, []).append(n)
                except Exception as e:
                    bad = str(e)
        if done:
            n = sum(map(len, done.values()))
            self.p._history.add(tr('Filled in the category of {n} mods', n=n) if on else tr('Took the filled in categories away again, from {n} mods', n=n),
                                [f'{k}: {", ".join(v)}' for k, v in sorted(done.items())])
        if bad:
            QMessageBox.warning(self, tr('Categories'), tr('MO2 didn\'t change it: {e}', e=html.escape(bad)))
        self._cat_given = done if on else {}            # what Undo takes away again
        self._cats_changed()
