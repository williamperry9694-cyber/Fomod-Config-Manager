"""The Mods page: your whole mod list, with the plugin's tags and MO2's categories next to each mod."""
import html
import os
import sys

from PyQt6.QtCore import QRectF, QSize, Qt, QTimer
from PyQt6.QtGui import QBrush, QColor, QFont, QFontMetrics, QPainter, QPen
from PyQt6.QtWidgets import (QAbstractItemView, QHBoxLayout, QLabel, QMenu, QMessageBox, QSplitter, QStyledItemDelegate, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)

from . import engine, loadorder, look, updates
from .lang import tr

TAGS_ROLE = Qt.ItemDataRole.UserRole + 80               # [(text, background, text color, round)]
GO_ROLE = Qt.ItemDataRole.UserRole + 81                 # where a double-click on a plugin or config file goes
COLORS = [('#1d3f66', '#a9d1ff'), ('#5a3a12', '#ffd08a'), ('#4a1f5c', '#e3b5f5'), ('#5c1f2b', '#ffb3bf'), ('#1f4d3a', '#a4ebc6'),
          ('#14494f', '#9be3ea'), ('#4f4a14', '#ece58f'), ('#45454a', '#dedee2')]


def ui():
    """The main module, with the parts all pages share. (It imports this one, so it's asked for when it's needed.)"""
    return sys.modules[__package__]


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


def color_of(name):
    """Always the same color for the same category."""
    return COLORS[sum(ord(c) * (i + 3) for i, c in enumerate(name.lower())) % len(COLORS)]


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


class TagDelegate(QStyledItemDelegate):
    """Paints tags in a cell: categories are round, the plugin's own tags are square."""

    def paint(self, p, option, index):
        super().paint(p, option, index)
        tags = index.data(TAGS_ROLE)
        if not tags:
            return
        f = QFont(option.font)
        f.setBold(True)
        fm, r = QFontMetrics(f), option.rect
        h = min(r.height() - 2, fm.height() + 2)
        x, y, end = r.x() + 4, r.y() + (r.height() - h) / 2, r.right() - 2
        p.save()
        p.setClipRect(r)
        p.setFont(f)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        for i, (text, bg, fg, is_round) in enumerate(tags):
            w = fm.horizontalAdvance(text) + 14
            if x + w > end and i:                       # no room: say how many more there are
                p.setPen(option.palette.color(option.palette.ColorRole.Text))
                p.drawText(QRectF(x, y, 40, h), Qt.AlignmentFlag.AlignVCenter, f'+{len(tags) - i}')
                break
            edge = look.EDGES.get(bg)
            box = QRectF(x, y, w, h).adjusted(.5, .5, -.5, -.5)
            p.setPen(QColor(edge) if edge else Qt.PenStyle.NoPen)
            p.setBrush(QColor(bg))
            p.drawRoundedRect(box, h / 2 if is_round else 3, h / 2 if is_round else 3)
            p.setPen(QColor(fg))
            p.drawText(box, Qt.AlignmentFlag.AlignCenter, text)
            x += w + 4
        p.restore()

    def sizeHint(self, option, index):
        s = super().sizeHint(option, index)
        return QSize(s.width(), max(s.height(), 20))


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
        lay.addWidget(self._intro(tr('Your whole mod list. Click a tag to show only those mods. <b>Right-click</b> mods to give them an MO2 category. '
                                     '<b>[+]</b> shows a mod\'s plugins and config files.')))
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
        self.mtags.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)     # a click picks one, another click lets it go
        self.mtags.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.mtags.setItemDelegateForColumn(0, TagDelegate(self.mtags))
        self.mtags.header().setStretchLastSection(False)
        self.mtags.header().setSectionResizeMode(0, m.QHeaderView.ResizeMode.Stretch)
        self.mtags.header().setSectionResizeMode(1, m.QHeaderView.ResizeMode.ResizeToContents)
        self.mtags.itemSelectionChanged.connect(self._mods_filter)
        sl.addWidget(self.mtags, 1)

        self.modlist = m.make_tree([tr('Mod'), tr('Tags')], stretch=(0, 1), name='mods', tree=BoxTree())
        self.modlist.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.modlist.setItemDelegateForColumn(1, TagDelegate(self.modlist))
        self.modlist.setIndentation(18)
        self.modlist.setExpandsOnDoubleClick(False)
        self.modlist.itemExpanded.connect(self._mod_opened)
        self.modlist.itemCollapsed.connect(lambda it: self._mod_section(it, False))
        self.modlist.itemDoubleClicked.connect(self._mod_go)
        self.modlist.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.modlist.customContextMenuRequested.connect(self._mods_menu)
        sp = QSplitter()
        sp.addWidget(side)
        sp.addWidget(self.modlist)
        sp.setStretchFactor(0, 0)
        sp.setStretchFactor(1, 1)
        sp.setSizes([210, 900])
        lay.addWidget(sp, 1)
        self.m_note = QLabel()
        self.m_note.linkActivated.connect(lambda _u: self._cat_help())
        lay.addWidget(self.m_note)
        self._mfilter, self._mfill, self._cats = set(), False, Categories()
        return w

    # ---------------------------------------------------------------- what the plugin knows
    def _auto_tags(self):
        """[(key, (text, background, text color, False), what it means)], and {mod: {keys}}"""
        S = ui().STATUS_STYLE
        quiet = ('#38383b', '#c4c4c8')
        kinds = [('update', (tr('Update'), '#2f7fc4', '#ffffff', False), tr('There\'s something to look at on the Updates page')),
                 ('todo', (tr('Needs patch'), *S[engine.STATUS_TODO][1:3], False), S[engine.STATUS_TODO][3]),
                 ('info', (S[engine.STATUS_INFO][0], *S[engine.STATUS_INFO][1:3], False), tr('One of its options looks like a patch, but the installer doesn\'t say which mod it\'s for')),
                 ('unneeded', (tr('Not needed'), *S[engine.STATUS_UNNEEDED][1:3], False), tr('It has a patch for a mod you don\'t use any more')),
                 ('load', (tr('Load order'), '#c0392b', '#ffffff', False), tr('One of its plugins loads in the wrong place, or misses something it needs')),
                 ('check', (tr('Mod check'), '#c0392b', '#ffffff', False), tr('A mod check found a problem')),
                 ('edited', (tr('Edited'), *quiet, False), tr('You edited one of its config files')),
                 ('off', (tr('Turned off'), *quiet, False), tr('The mod is turned off in MO2'))]
        has = {}
        put = lambda mod, k: has.setdefault(mod, set()).add(k)
        for r in getattr(self, '_upd_rows', None) or []:
            if r.get('shown') in updates.TO_LOOK_AT:
                put(r['mod'], 'update')
        for r in self.p._rows:
            if r['status'] in (engine.STATUS_TODO, engine.STATUS_INFO, engine.STATUS_UNNEEDED):
                put(r['installer'], r['status'])
        for r in loadorder.problems(getattr(self, '_load_rows', None) or []):
            put(r['mod'], 'load')
        for r in self.p._check_rows:
            if not r['ok']:
                put(r['mod'], 'check')
        for mod in getattr(self, '_mods_edited', ()):
            put(mod, 'edited')
        return kinds, has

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

    def _mods_changed(self):
        """Something the tags come from was read again."""
        if self.tabs.currentIndex() == self.TAB_MODS:
            self._fill_mods()
        else:
            self._stale.add(self.TAB_MODS)

    def _fill_mods(self):
        m, q = ui(), self.msearch.text().strip().lower()
        kinds, has = self._auto_tags()
        style = {k: s for k, s, _tip in kinds}
        order = {k: i for i, (k, _s, _t) in enumerate(kinds)}
        try:
            groups = self._mod_groups = self._mod_list()
        except Exception as e:
            self.m_note.setText(tr('MO2 didn\'t give its mod list: {e}', e=e))
            return
        for _sep, mods in groups:
            for n, on in mods:
                if not on:
                    has.setdefault(n, set()).add('off')
        try:
            self._cats.read(self.p._org.basePath())
        except OSError:
            pass
        mine = self._mod_cats = {n: self._cats_of(n) for _s, mods in groups for n, _on in mods}
        counts = {}
        for n, ts in mine.items():
            for k in [('cat', t) for t in ts] + [('auto', k) for k in has.get(n, ())]:
                counts[k] = counts.get(k, 0) + 1
        self._mfilter &= {('cat', t) for ts in mine.values() for t in ts} | {('auto', k) for k in style}
        self._fill_tag_list(kinds, counts)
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
                    tags = [style[k] for k in sorted(has.get(n, ()), key=order.get)] + [(x, *color_of(x), True) for x in mine[n]]
                    if q and q not in n.lower() and not any(q in x[0].lower() for x in tags):
                        continue
                    it = QTreeWidgetItem([n, ''])
                    it.setData(0, m.MOD_ROLE, n)
                    it.setData(1, TAGS_ROLE, tags)
                    it.setToolTip(0, n)
                    if tags:
                        it.setToolTip(1, '\n'.join(x[0] for x in tags))
                    if not on:
                        it.setForeground(0, QBrush(QColor('#8a8a8a')))
                    if not on or n in self._mod_plugins or n in self._mod_configs or n in getattr(self, '_mod_tops', {}):
                        it.setChildIndicatorPolicy(QTreeWidgetItem.ChildIndicatorPolicy.ShowIndicator)
                    items.append((n, on, it))
                if not items and (self._mfilter or q):
                    continue
                shown += len(items)
                if sep:
                    g = m.header_item(f'{sep} ({len(items)})', '#508a8a8a', cols=2)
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
            if now is not None:
                t.setCurrentItem(now)
            for it, _path in m._walk_items(t):
                if it.data(0, m.MOD_ROLE) in picked and it.data(0, m.MOD_ROLE):
                    it.setSelected(True)
        self._mfill = False
        bare = sum(not x for x in mine.values())
        self.tabs.setTabText(self.TAB_MODS, tr('Mods ({n})', n=total))
        self.m_note.setText((tr('{n} of {total} mods', n=shown, total=total) if shown != total else tr('{n} mods', n=total)) + tr(' · {n} on', n=on_)
                            + (tr(' · {n} without a category', n=bare) if bare else '') + (' · <a style="color:#e8a04a" href="help">' + tr('Let MO2 fill them in…') + '</a>' if bare > total // 2 else ''))

    def _fill_tag_list(self, kinds, counts):
        m, t = ui(), self.mtags
        t.blockSignals(True)
        t.clear()
        used = sorted((k[1] for k in counts if k[0] == 'cat'), key=str.lower)
        rows = [(tr('Standard tags'), [(('auto', k), s, tip) for k, s, tip in kinds]),
                (tr('MO2 categories'), [(('cat', x), (x, *color_of(x), True), tr('A category from MO2')) for x in used])]
        for title, tags in rows:
            h = m.header_item(title, cols=2)
            h.setSizeHint(0, QSize(0, 26))
            t.addTopLevelItem(h)
            if not tags:
                x = QTreeWidgetItem([tr('Right-click a mod to give it one')])
                x.setFlags(Qt.ItemFlag.ItemIsEnabled)
                x.setForeground(0, QBrush(QColor('#8a8a8a')))
                t.addTopLevelItem(x)
            for k, s, tip in tags:
                it = QTreeWidgetItem(['', f'{counts.get(k, 0)}  '])
                it.setData(0, m.KEY_ROLE, k)
                it.setData(0, TAGS_ROLE, [s])
                it.setSizeHint(0, QSize(0, 24))
                it.setTextAlignment(1, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                it.setToolTip(0, tip + '\n\n' + tr('Click to show only these mods. Click more to combine them.'))
                t.addTopLevelItem(it)
                it.setSelected(k in self._mfilter)
        t.blockSignals(False)

    def _mods_filter(self):
        k = ui().KEY_ROLE
        self._mfilter = {tuple(it.data(0, k)) for it in self.mtags.selectedItems() if it.data(0, k)}
        QTimer.singleShot(0, self._fill_mods)                       # not from inside the click: it fills this list again too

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
        if n in {x for _s, mods in self._mod_groups for x, on in mods if not on}:       # MO2 doesn't know its files, so look in its folder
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
        if not rows:
            rows = [(tr('No plugins or config files'), '', None, '')]
        out = []
        for a, b, go, tip in rows:
            x = QTreeWidgetItem([a, b])
            x.setFlags(Qt.ItemFlag.ItemIsEnabled)
            for c in (0, 1):
                x.setForeground(c, QBrush(QColor('#b9b9bd' if c == 0 else '#8f8f94')))
                x.setToolTip(c, tip)
            x.setData(0, GO_ROLE, go)
            out.append(x)
        it.addChildren(out)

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
        if go[0] == 'plugin':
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

    def _mods_menu(self, pos):
        m = ui()
        at = self.modlist.itemAt(pos)
        if at is None or not isinstance(at.data(0, m.MOD_ROLE), str):
            return
        mods = [n for n in (it.data(0, m.MOD_ROLE) for it in self.modlist.selectedItems()) if isinstance(n, str)] or [at.data(0, m.MOD_ROLE)]
        have = [set(self._mod_cats.get(n, ())) for n in mods]
        menu, acts = QMenu(self), {}

        def add(to, name):
            a = to.addAction(name.replace('&', '&&'))
            a.setCheckable(True)
            a.setChecked(all(name in h for h in have))
            acts[a] = name
        used = {}
        for ts in self._mod_cats.values():
            for t in ts:
                used[t] = used.get(t, 0) + 1
        for name in sorted(sorted(used, key=lambda x: -used[x])[:12], key=str.lower):       # the ones you use most are one click away
            add(menu, name)
        if used:
            menu.addSeparator()
        every = menu.addMenu(tr('All categories')) if used else menu
        for name, under in self._cats.tree():
            if under:
                sub = every.addMenu(name.replace('&', '&&'))
                add(sub, name)
                sub.addSeparator()
                for x in under:
                    add(sub, x)
            else:
                add(every, name)
        menu.addSeparator()
        a_dir = menu.addAction(tr('Open mod folder')) if len(mods) == 1 else None
        had = {a: a.isChecked() for a in acts}
        a = menu.exec(self.modlist.viewport().mapToGlobal(pos))
        if a is None:
            return
        if a is a_dir:
            self._open_path(os.path.join(self.p._org.modsPath(), mods[0]))
        elif a in acts:
            self._cat_set(mods, acts[a], not had[a])

    def _cat_set(self, mods, name, on):
        ml, done, bad = self.p._org.modList(), [], ''
        for n in mods:
            if (name in self._mod_cats.get(n, ())) == on:
                continue
            try:
                mod = ml.getMod(n)
                mod.addCategory(name) if on else mod.removeCategory(name)
                done.append(n)
            except Exception as e:
                bad = str(e)
        if done:
            self.p._history.add(tr('Gave {n} mod{s} the category {name}', n=len(done), s='s' * (len(done) != 1), name=name) if on else
                                tr('Took the category {name} from {n} mod{s}', n=len(done), s='s' * (len(done) != 1), name=name), done)
        if bad:
            QMessageBox.warning(self, tr('Categories'), tr('MO2 didn\'t change it: {e}', e=html.escape(bad)))
        self._fill_mods()

    def _cat_help(self):
        QMessageBox.information(self, tr('Let MO2 fill in the categories'), tr(
            'Nexus has a category for every mod, and MO2 can use those. You only have to do this once:\n\n'
            '1. In MO2, open the filters next to your mod list and press "Edit..." there.\n'
            '2. Press "Refresh from Nexus", then "Import Nexus Cats", and choose to merge. Press OK.\n'
            '3. Press the button with the arrow above your mod list, and choose "Auto assign categories".\n\n'
            'MO2 warns you that it replaces the categories a mod already has. When it\'s done, open this page again.'))
