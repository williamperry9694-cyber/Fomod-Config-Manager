"""The Config files page: every mod's settings files with their tags, your own labels, and an editor right next to them."""
import html
import json
import os
import sys

from PyQt6.QtCore import QRectF, QSize, Qt, QTimer
from PyQt6.QtGui import QBrush, QColor, QFont, QPainter, QPixmap
from PyQt6.QtWidgets import (QAbstractItemView, QColorDialog, QDialog, QDialogButtonBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QMenu, QMessageBox, QPushButton,
                             QSplitter, QTabBar, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)

from . import editor, engine, look, tags
from .lang import tr
from .modspage import BoxTree
from .tags import TAGS_ROLE, TagDelegate

COLORS = ('#8ec5ff', '#ffc46b', '#ff9aa8', '#a5e09a', '#d3b0ff', '#7fe0d6', '#fff08a', '#d6d6da')
BIG = 12                                                # a mod with more files than this starts closed


def ui():
    """The main module, with the parts all pages share. (It imports this one, so it's asked for when it's needed.)"""
    return sys.modules[__package__]


# NOTE: Labels are yours: any name, any color, and only for config files. They look like paper labels, so they're never mixed up with
# the plugin's own tags or MO2's categories.
# More: docs/how-it-was-made/tags.md#labels
class Labels:
    """<data>/config labels - <instance>.json: {'labels': [{'name', 'color'}], 'files': {'mod|file': [names]}}"""

    def __init__(self, data, inst):
        self.path = os.path.join(data, f'config labels - {inst}.json')
        self.list, self.files = [], {}
        try:
            with open(self.path, encoding='utf-8') as f:
                d = json.load(f)
            self.list = [{'name': str(x['name']), 'color': str(x['color'])} for x in d.get('labels', []) if x.get('name')]
            self.files = {str(k): [str(n) for n in v] for k, v in d.get('files', {}).items()}
        except FileNotFoundError:                               # three to start with
            self.list = [{'name': n, 'color': c} for n, c in ((tr('My settings'), COLORS[0]), (tr('Testing'), COLORS[1]), (tr('Don\'t touch'), COLORS[2]))]
        except (OSError, ValueError, AttributeError, TypeError, KeyError):
            pass

    @staticmethod
    def key(r):
        return f'{r["mod"]}|{r["rel"]}'.lower()

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path + '.tmp', 'w', encoding='utf-8') as f:
            json.dump({'labels': self.list, 'files': {k: v for k, v in self.files.items() if v}}, f, ensure_ascii=False, indent=1)
        os.replace(self.path + '.tmp', self.path)
        engine.act('write', self.path, 'Your labels for config files')

    def get(self, name):
        return next((x for x in self.list if x['name'].lower() == name.strip().lower()), None)

    def of(self, r):
        have = self.files.get(self.key(r), ())
        return [x for x in self.list if x['name'] in have]

    def put(self, rows, name, on):
        for r in rows:
            k = self.key(r)
            left = [n for n in self.files.get(k, []) if n != name]
            self.files[k] = left + [name] if on else left

    def change(self, old, name, color):
        x = self.get(old)
        x.update(name=name, color=color)
        for k, v in self.files.items():
            self.files[k] = [name if n == old else n for n in v]

    def remove(self, name):
        self.list = [x for x in self.list if x['name'] != name]
        for k, v in self.files.items():
            self.files[k] = [n for n in v if n != name]


class LabelDialog(QDialog):
    """A name and a color, and how it's going to look."""

    def __init__(self, parent, labels, old=None):
        super().__init__(parent)
        self.labels, self.old = labels, old
        self.color = old['color'] if old else next((c for c in COLORS if all(x['color'] != c for x in labels.list)), COLORS[0])
        self.setWindowTitle(tr('Change label') if old else tr('New label'))
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel(tr('Name:')))
        self.name = QLineEdit(old['name'] if old else '')
        self.name.setMaxLength(24)
        self.name.setMinimumWidth(300)
        self.name.textChanged.connect(self._show)
        lay.addWidget(self.name)
        row = QHBoxLayout()
        self.dots = []
        for c in COLORS:
            b = QPushButton()
            b.setFixedSize(24, 24)
            b.setToolTip(c)
            b.clicked.connect(lambda _=False, c=c: self._pick(c))
            row.addWidget(b)
            self.dots.append((b, c))
        more = QPushButton(tr('Other…'))
        more.clicked.connect(self._other)
        row.addWidget(more)
        row.addStretch(1)
        lay.addLayout(row)
        self.pic = QLabel()
        self.pic.setMinimumHeight(30)
        lay.addWidget(self.pic)
        self.said = QLabel()
        self.said.setStyleSheet('color: #ff8a80;')
        lay.addWidget(self.said)
        self.box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.box.accepted.connect(self.accept)
        self.box.rejected.connect(self.reject)
        lay.addWidget(self.box)
        self._show()

    def _other(self):
        c = QColorDialog.getColor(QColor(self.color), self, tr('Color'))
        if c.isValid():
            self._pick(c.name())

    def _pick(self, c):
        self.color = c
        self._show()

    def text(self):
        return ' '.join(self.name.text().split())

    def _show(self):
        name = self.text()
        other = self.labels.get(name)
        taken = (other is not None and other is not self.old) or name.lower() in {tags.name(k).lower() for k in tags._T}
        self.said.setText(tr('There\'s already a tag with this name.') if name and taken else '')
        self.box.button(QDialogButtonBox.StandardButton.Ok).setEnabled(bool(name) and not taken)
        for b, c in self.dots:
            b.setStyleSheet(f'QPushButton {{ background: {c}; border: {"3px solid #ffffff" if c == self.color else "1px solid #555555"}; border-radius: 12px; min-width: 0px; min-height: 0px; padding: 0px; }}')
        px = QPixmap(300, 28)
        px.fill(Qt.GlobalColor.transparent)
        p = QPainter(px)
        f = QFont(self.font())
        f.setBold(True)
        p.setFont(f)
        t = tags.label(name or tr('Label'), self.color)
        tags.draw(p, QRectF(2, 4, tags.width(p.fontMetrics(), t[0], t[3]), p.fontMetrics().height() + 2), *t[:4])
        p.end()
        self.pic.setPixmap(px)


class ConfigPage:
    """The part of the main window that is the Config files page."""

    def _build_configs(self):
        m = ui()
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(self._intro(tr('The settings files of your mods. Click one to read or change it. The original is <b>always backed up</b>.')))
        row = QHBoxLayout()
        row.addWidget(QLabel(tr('Search:')))
        self.csearch = self._search(lambda: self._fill_configs(), tr('file, mod or tag…'))
        row.addWidget(self.csearch, 1)
        lay.addLayout(row)

        side = QWidget()
        sl = QVBoxLayout(side)
        sl.setContentsMargins(0, 0, 0, 0)
        self.ctags = QTreeWidget()
        self.ctags.setColumnCount(2)
        self.ctags.setHeaderHidden(True)
        self.ctags.setRootIsDecorated(False)
        self.ctags.setIndentation(0)
        self.ctags.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
        self.ctags.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.ctags.setItemDelegateForColumn(0, TagDelegate(self.ctags, say=self._cfg_tag_tip))
        self.ctags.header().setStretchLastSection(False)
        self.ctags.header().setSectionResizeMode(0, m.QHeaderView.ResizeMode.Stretch)
        self.ctags.header().setSectionResizeMode(1, m.QHeaderView.ResizeMode.ResizeToContents)
        self.ctags.itemSelectionChanged.connect(self._cfg_filter)
        self.ctags.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.ctags.customContextMenuRequested.connect(self._cfg_label_menu)
        sl.addWidget(self.ctags, 1)
        b = QPushButton(tr('+ New label'))
        b.setToolTip(tr('Your own label for config files, like "Testing"'))
        b.clicked.connect(lambda: self._label_new())
        sl.addWidget(b)

        self.configs = m.make_tree([tr('File'), tr('Tags')], stretch=(0, 1), name='cfg_tree', tree=BoxTree())
        self.configs.setItemDelegate(m.TallRow(self.configs))
        self.configs.setItemDelegateForColumn(1, TagDelegate(self.configs, self._cfg_tag, self._cfg_tag_tip))
        self.configs.setIndentation(18)
        self.configs.setExpandsOnDoubleClick(False)
        self.configs.itemExpanded.connect(lambda it: self._cfg_opened(it, True))
        self.configs.itemCollapsed.connect(lambda it: self._cfg_opened(it, False))
        self.configs.currentItemChanged.connect(self._cfg_changed)
        self.configs.itemDoubleClicked.connect(lambda it, c: self._edit_item(it))
        self.configs.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.configs.customContextMenuRequested.connect(self._cfg_menu)

        right = self.cf_panel = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(0, 0, 0, 0)
        box = QFrame()
        box.setObjectName('tagbox')
        box.setStyleSheet('QFrame#tagbox { border: 1px solid rgba(128, 128, 128, 90); }')
        bl = QVBoxLayout(box)
        self.cf_text = QLabel()
        self.cf_text.setWordWrap(True)
        self.cf_text.linkActivated.connect(self._cfg_link)
        bl.addWidget(self.cf_text)
        rl.addWidget(box)
        self.cf_tabs = QTabBar()
        self.cf_tabs.setExpanding(False)
        self.cf_tabs.setDrawBase(False)
        self.cf_tabs.setUsesScrollButtons(False)
        self.cf_tabs.setElideMode(Qt.TextElideMode.ElideRight)
        self.cf_tabs.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.cf_tabs.addTab('')
        self.cf_tabs.addTab('')
        self.cf_tabs.currentChanged.connect(self._cfg_side)
        self._cfg_seen = None                           # the file the tabs are about
        rl.addWidget(self.cf_tabs)
        self.cf_ed = editor.CodeEdit()
        self.cf_ed._colors = editor.Colors(self.cf_ed)
        self.cf_ed.textChanged.connect(self._cfg_typed)
        self._cfg_mark = QTimer(self)
        self._cfg_mark.setSingleShot(True)
        self._cfg_mark.setInterval(40)
        self._cfg_mark.timeout.connect(self._cfg_lines)
        rl.addWidget(self.cf_ed, 1)
        self.cf_state = QLabel()
        rl.addWidget(self.cf_state)
        self.cf_save = look.style(QPushButton(tr('Save')), 'main')
        self.cf_save.setShortcut('Ctrl+S')
        self.cf_save.setToolTip(tr('Saves the file (Ctrl+S). The version from before is kept'))
        self.cf_save.clicked.connect(self._cfg_save)
        rl.addWidget(self.cf_save)
        row = QHBoxLayout()
        self.cf_big = QPushButton(tr('Open in the big editor'))
        self.cf_big.setToolTip(tr('With every version of the file, and the original next to yours'))
        self.cf_big.clicked.connect(self._cfg_big)
        self.cf_open = QPushButton(tr('Open folder'))
        self.cf_open.setToolTip(tr('Open the selected file\'s folder in Explorer'))
        self.cf_open.clicked.connect(lambda: self._cfg_shown() and self._open_path(self._cfg_shown()['path'], folder=True))
        row.addWidget(self.cf_big, 1)
        row.addWidget(self.cf_open, 1)
        rl.addLayout(row)
        sp = QSplitter()
        for x, size, grow in ((side, 200, 0), (self.configs, 560, 1), (right, 420, 1)):
            sp.addWidget(x)
            sp.setStretchFactor(sp.count() - 1, grow)
        sp.setSizes([200, 560, 420])
        lay.addWidget(sp, 1)
        self.cf_note = QLabel()
        lay.addWidget(self.cf_note)
        self._cpick, self._cfill, self._clabels, self._cfile = set(), False, None, None
        return w

    # ---------------------------------------------------------------- what's listed
    def _labels(self):
        data, _hist, inst = self.p._paths()
        if self._clabels is None or self._clabels.path != os.path.join(data, f'config labels - {inst}.json'):
            self._clabels = Labels(data, inst)
        return self._clabels

    def _cfg_states(self, rows):
        """{path: 'same' | 'found' | 'changed' | 'missing' | 'none'} of the files you edited"""
        out = {}
        for r in rows:
            bk = editor.Backups(self.p._data_dir, r['mod'], r['rel'])
            try:
                if bk.master() is None and os.path.isfile(r['path']) and bk.mine():     # edited before the plugin kept copies
                    bk.set_master(r['path'], r['mod'], r['rel'], when=bk.mine()[-1]['time'])
                st = bk.master_state(r['path'])
                out[os.path.normcase(r['path'])] = 'found' if st == 'same' and (bk.master() or {}).get('found') else st
            except OSError:
                out[os.path.normcase(r['path'])] = 'none'
        return out

    def _cfg_tags(self, r):
        """The keys of the standard tags a file has"""
        st, c, out = self._cfg_state.get(os.path.normcase(r['path'])), r.get('conflict'), []
        if (c and not c['wins']) or st in ('changed', 'missing'):
            out.append('replaced')
        if c and c['wins'] and st != 'missing':
            out.append('used')
        if st:
            out.append('edited')
        s = r.get('section', 'Other')
        return out + (['rules'] if s == 'Distributor rules' else ['other'] if s == 'Other' else [])

    def _fill_configs(self, build=False):
        m = ui()
        if build and not getattr(self, '_cfg_built', False) and not getattr(self, '_cfg_running', False) and not self.p.configs_ready():
            self._cfg_running = True

            def done():
                self._cfg_running = False
                self._cfg_built = True
                self._cfg_gen = getattr(self.p, '_gen', 0)
                self._fill_configs()
            self.p.build_configs(done)
        mine = self._cfg_projects(search=False)
        self._cfg_state = self._cfg_states(mine)
        known = {os.path.normcase(r['path']) for r in self.p._config_rows}
        rows = list(self.p._config_rows) + [r for r in mine if os.path.normcase(r['path']) not in known]
        L, q, counts, groups = self._labels(), self.csearch.text().strip().lower(), {}, {}
        self._cpick &= {('auto', k) for k in tags.in_set('configs') + ['replaced']} | {('label', x['name']) for x in L.list}
        shown = 0
        for r in rows:
            has, own = self._cfg_tags(r), L.of(r)
            keys = {('auto', k) for k in has} | {('label', x['name']) for x in own}
            quiet = 'other' in has and 'edited' not in has and not own      # these only show when you ask for them
            for k in {('auto', 'other')} if quiet else keys:
                counts[k] = counts.get(k, 0) + 1
            if not self._cpick <= keys or (quiet and ('auto', 'other') not in self._cpick):
                continue
            if q and not any(q in x.lower() for x in [r['rel'], r['mod']] + [a for a, _w in r['affects']] + [x['name'] for x in own] + [tags.name(k) for k in has]):
                continue
            shown += 1
            groups.setdefault(r['mod'], []).append((r, [tags.tag(k) for k in has] + [(*tags.label(x['name'], x['color'])[:4], 'label:' + x['name']) for x in own]))
        self._cfg_tag_list(counts)
        t, cur = self.configs, self._cfg_current()
        want, only = getattr(self, '_cfg_select_file', None), getattr(self, '_cfg_want', None)
        if not want and not only and cur:
            only, want = cur['mod'], cur['rel']
        pick, self._cfill = None, True
        with m.bulk(t, keep_current=False):
            t.clear()
            tops = []
            for mod in sorted(groups, key=str.lower):
                files = groups[mod]
                g = m.header_item(mod, '#508a8a8a', cols=2)
                g.setData(0, m.GROUP_ROLE, ('cfg', mod))
                g.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
                g.setText(1, str(len(files)))
                g.setTextAlignment(1, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                g.setToolTip(0, mod)
                kids, names = [], [(r.get('name') or r['rel'].split('/')[-1]).lower() for r, _t in files]
                for r, ts in sorted(files, key=lambda x: (x[0].get('section') != 'Settings', x[0]['rel'].lower())):
                    name = r.get('name') or r['rel'].split('/')[-1]
                    if names.count(name.lower()) > 1:               # a few with the same name: say which folder
                        name = '/'.join(r['rel'].split('/')[-2:])
                    it = QTreeWidgetItem([name, ''])
                    it.setData(0, m.MOD_ROLE, r)
                    it.setData(1, TAGS_ROLE, ts)
                    it.setToolTip(0, r['path'])
                    if self._cfg_state.get(os.path.normcase(r['path'])) == 'missing':
                        it.setForeground(0, QBrush(QColor('#8a8a8a')))
                    kids.append(it)
                    if (only is None or r['mod'] == only) and want and os.path.normcase(want) in (os.path.normcase(r['rel']), os.path.normcase(r['path'])):
                        pick = it
                g.addChildren(kids)
                if pick is None and only == mod and not want:
                    pick = kids[0]
                tops.append(g)
            t.addTopLevelItems(tops)
            for g in tops:
                mod = g.data(0, m.GROUP_ROLE)[1]
                g.setExpanded(bool(q or self._cpick) or self._open.get(('cfg', mod), g.childCount() <= BIG) or (pick is not None and pick.parent() is g))
            if pick is None and tops:
                pick = next((g.child(0) for g in tops if g.isExpanded()), None)
            if pick is not None:
                t.setCurrentItem(pick)
        self._cfill = False
        if pick is not None:
            if want or only:
                t.scrollToItem(pick)
            if not getattr(self, '_cfg_running', False):            # until the list has been read, keep looking for it
                self._cfg_want = self._cfg_select_file = None
        self._cfg_show()
        n_main = sum(r.get('section') != 'Other' for r in self.p._config_rows)
        self.tabs.setTabText(self.TAB_CONFIGS, tr('Config files ({n_main})', n_main=n_main) if self.p._config_rows else tr('Config files'))
        lost = sum(x in ('changed', 'missing') for x in self._cfg_state.values())
        self.cf_note.setText(tr('⏳ Indexing config files in the background…') if getattr(self, '_cfg_running', False) else
                             tr('{n} files in {m} mods', n=shown, m=len(groups)) + (tr(' · <b style="color:#f0dc00">{lost} of your edits replaced or missing</b>', lost=lost) if lost else ''))

    def _cfg_tag_list(self, counts):
        m, t = ui(), self.ctags
        t.blockSignals(True)
        t.clear()
        for title, found in ((tr('Standard tags'), [(('auto', k), tags.tag(k)) for k in ['replaced'] + tags.in_set('configs')]),
                             (tr('Labels'), [(('label', x['name']), (*tags.label(x['name'], x['color'])[:4], 'label:' + x['name'])) for x in self._labels().list])):
            h = m.header_item(title, cols=2)
            h.setSizeHint(0, QSize(0, 26))
            t.addTopLevelItem(h)
            for k, s in found:
                it = QTreeWidgetItem(['', f'{counts.get(k, 0)}  '])
                it.setData(0, m.KEY_ROLE, k)
                it.setData(0, TAGS_ROLE, [s])
                it.setSizeHint(0, QSize(0, 24))
                it.setTextAlignment(1, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                t.addTopLevelItem(it)
                it.setSelected(k in self._cpick)
        t.blockSignals(False)

    def _cfg_filter(self):
        k = ui().KEY_ROLE
        self._cpick = {tuple(it.data(0, k)) for it in self.ctags.selectedItems() if it.data(0, k)}
        QTimer.singleShot(0, self._fill_configs)

    def _cfg_opened(self, it, opened):
        k = it.data(0, ui().GROUP_ROLE)
        if k and not self._cfill and not self._cpick and not self.csearch.text().strip():
            self._open[tuple(k)] = opened

    def _cfg_current(self):
        it = self.configs.currentItem()
        r = it.data(0, ui().MOD_ROLE) if it is not None else None
        return r if isinstance(r, dict) else None

    def _cfg_selected(self):
        got = [it.data(0, ui().MOD_ROLE) for it in self.configs.selectedItems()]
        return [r for r in got if isinstance(r, dict)]

    # ---------------------------------------------------------------- the file on the right
    def _cfg_dirty(self):
        return self._cfile is not None and self.cf_ed.document().isModified()

    # NOTE: Going to another file with unsaved changes asks first. Nothing you typed gets lost by a click.
    # More: docs/how-it-was-made/config-files.md#the-small-editor
    def _cfg_leave(self):
        """True: you can go on. False: stay with this file."""
        if not self._cfg_dirty():
            return True
        name = self._cfile['r']['rel'].split('/')[-1]
        box = QMessageBox(QMessageBox.Icon.Question, tr('Config files'), tr('You changed {name}, but didn\'t save it.', name=name), parent=self)
        yes = box.addButton(tr('Save'), QMessageBox.ButtonRole.AcceptRole)
        no = box.addButton(tr('Don\'t save'), QMessageBox.ButtonRole.DestructiveRole)
        box.addButton(QMessageBox.StandardButton.Cancel)
        box.setDefaultButton(yes)
        box.exec()
        if box.clickedButton() is yes:
            return self._cfg_save(refill=False)
        if box.clickedButton() is no:
            self.cf_ed.document().setModified(False)
            return True
        return False

    def _cfg_changed(self, cur, prev):
        if self._cfill:
            return
        if self._cfg_dirty() and not self._cfg_leave():
            was = self._cfile['of']

            def back():
                for it, _p in ui()._walk_items(self.configs):
                    r = it.data(0, ui().MOD_ROLE)
                    if isinstance(r, dict) and r['path'] == was:
                        self._cfill = True
                        self.configs.setCurrentItem(it)
                        self._cfill = False
            QTimer.singleShot(0, back)
            return
        self._cfg_show()

    # ---- this mod's file, or the one the game uses
    def _cfg_used(self, r):
        """The file the game uses instead of this one. None: it uses this one."""
        c = (r or {}).get('conflict')
        if not c or c['wins']:
            return None
        mod, path = c['to']
        same = os.path.normcase(path)
        return next((x for x in self.p._config_rows if os.path.normcase(x['path']) == same), None) or {**r, 'mod': mod, 'path': path, 'conflict': None}

    def _cfg_shown(self):
        """The file you see the text of"""
        r = self._cfg_current()
        return (self._cfg_used(r) if self.cf_tabs.currentIndex() == 1 else None) or r

    def _cfg_big(self):
        r = self._cfg_shown()
        if r and os.path.isfile(r['path']):
            self.open_editor(r['path'], r['mod'], r['rel'], r['affects'])

    # NOTE: Two tabs above the text: the file of this mod, and the one the game really uses. You can change either one. The place in the
    # text stays the same, so that you see what's different when you go back and forth.
    # More: docs/how-it-was-made/config-files.md#the-two-tabs
    def _cfg_tabs(self):
        r, b = self._cfg_current(), self.cf_tabs
        used = self._cfg_used(r)
        b.setVisible(r is not None)
        b.blockSignals(True)
        if r is None or r['path'] != self._cfg_seen:        # another file: begin with its own text
            b.setCurrentIndex(0)
        self._cfg_seen = r['path'] if r else None
        if r is not None:
            b.setTabText(0, tr('This mod').replace('&', '&&'))
            b.setTabToolTip(0, tags.small(tr('The file from {mod}', mod=r['mod'])))
            b.setTabEnabled(1, used is not None)
            if used is None:
                b.setCurrentIndex(0)
            b.setTabText(1, (tr('✓ In use: {mod}', mod=used['mod']) if used else tr('✓ In use: this one')).replace('&', '&&'))
            b.setTabToolTip(1, tags.small(tr('The game uses the copy from {mod}. This is the one to change.', mod=used['mod']) if used else tr('The game uses the file of this mod.')))
            b.setTabTextColor(1, QColor('#6fd083') if b.currentIndex() == 0 else QColor())      # green can't be read on the colour of the open tab
        b.blockSignals(False)

    def _cfg_side(self, i):
        if self._cfg_dirty() and not self._cfg_leave():
            self.cf_tabs.blockSignals(True)
            self.cf_tabs.setCurrentIndex(1 - i)
            self.cf_tabs.blockSignals(False)
            return
        bars = self.cf_ed.verticalScrollBar(), self.cf_ed.horizontalScrollBar()
        at = [x.value() for x in bars]
        self._cfg_show()
        for x, v in zip(bars, at):
            x.setValue(v)

    def _cfg_show(self):
        """The selected file: what it is, and its text. One you're typing in stays as it is."""
        now = self._cfg_current()
        if self._cfg_dirty() and (now is None or now['path'] != self._cfile['of']):
            return
        self._cfg_tabs()
        r = self._cfg_shown()
        if self._cfg_dirty():
            if r['path'] != self._cfile['r']['path']:       # what the game uses has changed meanwhile
                return
        elif r is None or not os.path.isfile(r['path']):
            self._cfile = None
            self.cf_ed.setPlainText('')
            self.cf_ed.setReadOnly(True)
        else:
            bk = editor.Backups(self.p._data_dir, r['mod'], r['rel'])
            try:
                if os.path.getsize(r['path']) > 1_500_000:
                    raise ValueError(tr('This file is big. Open it in the big editor.'))
                text, enc, nl = editor.read_text(r['path'])
            except (OSError, ValueError) as e:
                self._cfile, text = None, str(e)
            else:
                self._cfile = {'r': r, 'of': now['path'], 'text': text, 'enc': enc, 'nl': nl, 'bk': bk, 'orig': editor.original_of(bk, text)[0]}
            if self.cf_ed.toPlainText() != text:
                self.cf_ed.setPlainText(text)
            self.cf_ed.document().setModified(False)
            self.cf_ed.setReadOnly(self._cfile is None)
        self.cf_big.setEnabled(bool(r) and os.path.isfile(r['path']))
        self.cf_open.setEnabled(bool(r))
        self._cfg_say()
        self._cfg_lines()

    def _cfg_say(self):
        r, e = self._cfg_current(), html.escape
        if r is None:
            self.cf_text.setText(tr('Click a file to read it.'))
            return
        link = lambda a, x: f'<a style="color:#e8a04a" href="{a}">{x}</a>'
        c, st = r.get('conflict'), self._cfg_state.get(os.path.normcase(r['path']))
        t = [f'<b style="font-size:large">{e(r.get("name") or r["rel"])}</b><br><span style="color:#a9a9ad">{tr("in {mod}", mod=e(r["mod"]))} · {e(r.get("location", ""))}</span>']
        own = self._labels().of(r)
        t.append(' '.join(f'<span style="background-color:{x["color"]}; color:#16130c">&nbsp;<b>{e(x["name"])}</b>&nbsp;</span>' for x in own) + (' &nbsp;' if own else '') + link('label', tr('+ Label')))
        if st == 'missing':
            t.append(tr('<b style="color:#f0dc00">This file is gone from the mod.</b> Your copy is kept.') + ' ' + link('back', tr('Put my copy back')))
        elif st == 'changed':
            t.append(tr('<b style="color:#f0dc00">This isn\'t your version any more.</b> An update or another program changed it. Yours is kept.') + '<br>'
                     + ' · '.join((link('back', tr('Put my copy back')), link('take', tr('Keep it like this')), link('mine', tr('Compare with my copy')))))
        elif c and not c['wins']:
            t.append(tr('<b style="color:#f0dc00">The game uses the copy from {mod}</b>, so changes in this one do nothing.', mod=e(c['to'][0])) + '<br>' + link('jump', tr('Go to that one')) + ' · ' + link('cmp', tr('Compare')))
        else:
            t.append(tr('<span style="color:#6fd083">✓ The game uses this copy.</span>') + (tr(' It wins over {mods}.', mods=e(', '.join(o for o, _p in c['over']))) + ' ' + link('cmp', tr('Compare')) if c else ''))
        if st == 'found':
            t.append(tr('Edited in another program.') + ' ' + link('notme', tr('Not my edit')))
        if r['affects']:
            t.append(tr('Changes: {mods}', mods='<b>' + e(', '.join(a for a, _w in r['affects'][:4])) + '</b>') + (tr(' and {n} more', n=len(r['affects']) - 4) if len(r['affects']) > 4 else ''))
        if st and self._cfile and self._cfile['r']['path'] == r['path']:
            n = len(self._cfile['bk'].index())
            t.append(tr('{n} versions kept.', n=n) + ' ' + link('big', tr('See them')) if n != 1 else tr('1 version kept.') + ' ' + link('big', tr('See it')))
        self.cf_text.setText('<br>'.join(t))

    def _cfg_typed(self):
        self._cfg_mark.start()

    def _cfg_lines(self):
        """Lines that differ from the original are blue."""
        f = self._cfile
        dirty = self._cfg_dirty()
        self.cf_save.setEnabled(dirty)
        if f is None:
            editor.mark_lines(self.cf_ed, {})
            self.cf_state.setText('')
            return
        new, blue, n = self.cf_ed.toPlainText().split('\n'), QColor(58, 134, 224, 75), 0
        marks = {}
        for tag, i1, i2, j1, j2 in editor.line_changes(f['orig'].split('\n'), new):
            if tag != 'equal':
                n += max(i2 - i1, j2 - j1)
                for j in range(j1, j2):
                    marks[j] = blue
        editor.mark_lines(self.cf_ed, marks if len(marks) < 2000 else {})
        err = editor.validate(f['r']['path'], '\n'.join(new)) if f['r']['path'].lower().endswith(('.json', '.toml')) else None
        self.cf_state.setText((tr('<b style="color:#d4a017">● Not saved yet</b>') + ' · ' if dirty else '')
                              + (tr('Same as the original') if not n else tr('1 line differs from the original') if n == 1 else tr('{n} lines differ from the original', n=n))
                              + (' · <b style="color:#e06c6c">' + html.escape(err[:90]) + '</b>' if err else ''))

    def _cfg_save(self, refill=True):
        f = self._cfile
        if f is None or not self._cfg_dirty():
            return True
        r, new = f['r'], self.cf_ed.toPlainText()
        try:
            if not editor.save_file(self, r['path'], r['mod'], r['rel'], f['bk'], f['text'], new, f['enc'], f['nl'], self.p._history):
                return False
        except (OSError, UnicodeError) as e:
            QMessageBox.warning(self, tr('Config files'), tr('It couldn\'t be saved: {e}', e=e))
            return False
        self.cf_ed.document().setModified(False)
        self.p.refresh_edited([r['mod']])
        self._stale.add(self.TAB_MODS)
        if refill is not False:                                     # the button sends False too, for "not ticked"
            self._fill_configs()
        else:
            QTimer.singleShot(0, self._fill_configs)
        if self.tabs.currentIndex() == self.TAB_MODS:               # from the panel over there: its Edited tag shows right away
            QTimer.singleShot(0, self.mods_scan)
        self.status.setText(tr('Saved {name}. The version from before is kept.', name=r['rel'].split('/')[-1]))
        return True

    def open_config(self, mod, rel):
        """This page, at one file"""
        self._cfg_select_file = rel
        self.show_configs_for(mod)

    # ---------------------------------------------------------------- what you can do with a file
    def _cfg_link(self, a):
        r = self._cfg_current()
        if r is None:
            return
        if a == 'label':
            from PyQt6.QtGui import QCursor
            menu, acts = QMenu(self), {}
            self._label_menu(menu, acts, [r])
            got = menu.exec(QCursor.pos())
            if got in acts:
                acts[got]()
        elif a == 'back':
            self._cfg_put_back([r])
        elif a == 'take':
            self._cfg_take([r])
        elif a == 'notme':
            self._cfg_not_mine([r])
        elif a == 'mine':
            self._cfg_compare_mine()
        elif a == 'cmp':
            self._cfg_compare()
        elif a == 'big':
            self._edit_item(self.configs.currentItem())
        elif a == 'jump':
            self._cfg_jump(r)

    def _cfg_jump(self, r):
        """To the copy the game uses, or the first one that loses to this."""
        c = r.get('conflict')
        if c:
            self._cpick = set()
            self.csearch.blockSignals(True)
            self.csearch.clear()
            self.csearch.blockSignals(False)
            self._cfg_want, self._cfg_select_file = c['over'][0][0] if c['wins'] else c['to'][0], r['rel']
            if self._cfg_leave():
                self._fill_configs()

    def _cfg_tag(self, r, k):
        """A click on a tag"""
        if not isinstance(r, dict) or not k:
            return
        if k in ('replaced', 'used'):
            if k == 'used':
                self._cfg_compare()
            elif (r.get('conflict') or {}).get('wins') is False:
                self._cfg_jump(r)
            else:
                self._cfg_compare_mine()
        elif k == 'edited' and os.path.isfile(r['path']):
            self.open_editor(r['path'], r['mod'], r['rel'], r['affects'])
        else:                                                       # show only the files with this tag, or everything again
            key = ('label', k[6:]) if k.startswith('label:') else ('auto', k)
            self._cfg_only(key)

    def _cfg_tag_tip(self, r, t):
        k = t[4]
        if k.startswith('label:'):
            return tags.small(tr('Your own label.'))
        if not isinstance(r, dict):
            return tags.rich(k)
        said = ''
        if k == 'used' and r.get('conflict'):
            said = tr('The game uses this one, not the copy from {mods}.', mods=', '.join(o for o, _p in r['conflict']['over']))
        if k == 'replaced':
            c = r.get('conflict')
            said = tr('The game uses the copy from {mod} instead.', mod=c['to'][0]) if c and not c['wins'] else tr('Your version was replaced, but the plugin still has it.')
        return tags.rich(k, said)

    # ---------------------------------------------------------------- labels
    def _labels_done(self):
        try:
            self._labels().save()
        except OSError as e:
            QMessageBox.warning(self, tr('Labels'), tr('It couldn\'t be saved: {e}', e=e))
        self._fill_configs()
        self._y_count()

    def _label_new(self, rows=()):
        L, d = self._labels(), LabelDialog(self, self._labels())
        if d.exec() == QDialog.DialogCode.Accepted:
            L.list.append({'name': d.text(), 'color': d.color})
            L.put(rows, d.text(), True)
            self._labels_done()

    def _label_menu(self, menu, acts, rows):
        L = self._labels()
        for x in L.list:
            a = menu.addAction(x['name'].replace('&', '&&'))
            a.setCheckable(True)
            on = all(x in L.of(r) for r in rows)
            a.setChecked(on)
            acts[a] = lambda n=x['name'], on=on: (L.put(rows, n, not on), self._labels_done())
        menu.addSeparator()
        acts[menu.addAction(tr('New label…'))] = lambda: self._label_new(rows)

    def _label_edit(self, x):
        L = self._labels()
        d = LabelDialog(self, L, x)
        if d.exec() == QDialog.DialogCode.Accepted:
            L.change(x['name'], d.text(), d.color)
            self._labels_done()

    def _cfg_tag_menu(self, r, t, pos):
        """Right-click on a tag of a file: only what that tag is about"""
        menu, k, L, c = tags.Menu(self), t[4], self._labels(), r.get('conflict')
        only = ('label', k[6:]) if k.startswith('label:') else ('auto', k)
        st = self._cfg_state.get(os.path.normcase(r['path']))
        if only[0] == 'label':
            menu.add(tr('Take the label off'), lambda: (L.put([r], only[1], False), self._labels_done()))
            menu.add(tr('Name and color…'), lambda: self._label_edit(L.get(only[1])))
        elif k == 'replaced' and c and not c['wins']:
            menu.add(tr('Go to the copy that\'s used'), lambda: self._cfg_jump(r))
            menu.add(tr('Compare the two'), self._cfg_compare)
        elif k == 'used' and c:
            menu.add(tr('Compare with the one from {mod}', mod=c['over'][0][0].replace('&', '&&')), self._cfg_compare)
        elif k in ('edited', 'replaced'):
            if st in ('changed', 'missing'):
                menu.add(tr('Put my copy back'), lambda: self._cfg_put_back([r]))
            if st == 'changed':
                menu.add(tr('Keep it like this'), lambda: self._cfg_take([r]))
                menu.add(tr('Compare with my copy'), self._cfg_compare_mine)
            if st == 'found':
                menu.add(tr('Not my edit'), lambda: self._cfg_not_mine([r]))
            if k == 'edited' and os.path.isfile(r['path']):
                menu.add(tr('See the older versions'), lambda: self._edit_item(self.configs.currentItem()))
        if not menu.isEmpty():
            menu.addSeparator()
        menu.add(tr('Show all files again') if self._cpick == {only} else tr('Show only files with this tag'), lambda: self._cfg_only(only))
        menu.show_at(self.configs, pos)

    def _cfg_only(self, key):
        self._cpick = set() if self._cpick == {key} else {key}
        self._fill_configs()

    def _cfg_label_menu(self, pos):
        it = self.ctags.itemAt(pos)
        k = it.data(0, ui().KEY_ROLE) if it is not None else None
        menu, acts, L = QMenu(self), {}, self._labels()
        if k and k[0] == 'label':
            x = L.get(k[1])

            def remove():
                n = sum(x['name'] in v for v in L.files.values())
                if not n or QMessageBox.question(self, tr('Labels'), tr('{n} files have the label "{name}". Remove it from them, and from the list?\n\nThe files themselves don\'t change.', n=n, name=x['name'])) \
                        == QMessageBox.StandardButton.Yes:
                    L.remove(x['name'])
                    self._labels_done()
            acts[menu.addAction(tr('Name and color…'))] = lambda: self._label_edit(x)
            menu.addSeparator()
            acts[menu.addAction(tr('Remove label'))] = remove
        else:
            acts[menu.addAction(tr('New label…'))] = self._label_new
        got = menu.exec(self.ctags.viewport().mapToGlobal(pos))
        if got in acts:
            acts[got]()

    # ---------------------------------------------------------------- right-click
    def _cfg_menu(self, pos):
        m, it = ui(), self.configs.itemAt(pos)
        line, t = tags.tag_at(self.configs, pos)
        if t is not None and isinstance(line.data(0, m.MOD_ROLE), dict) and len(self.configs.selectedItems()) < 2:
            self.configs.setCurrentItem(line)
            return self._cfg_tag_menu(line.data(0, m.MOD_ROLE), t, pos)
        menu, acts = QMenu(self), {}

        def add(text, do):
            acts[menu.addAction(text.replace('&', '&&'))] = do
        r = it.data(0, m.MOD_ROLE) if it is not None else None
        rows = self._cfg_selected()
        if isinstance(r, dict):
            rows = rows if r in rows else [r]
            st, c = self._cfg_state.get(os.path.normcase(r['path'])), r.get('conflict')
            if len(rows) == 1:
                if os.path.isfile(r['path']):
                    add(tr('Open in the big editor'), lambda: self._edit_item(it))
                add(tr('Open folder'), lambda: self._open_path(r['path'], folder=True))
                if c:
                    add(tr('Go to the copy that\'s used') if not c['wins'] else tr('Go to the other copy'), lambda: self._cfg_jump(r))
                    add(tr('Compare the two'), self._cfg_compare)
            self._label_menu(menu.addMenu(tr('Labels') if len(rows) == 1 else tr('Labels for {n} files', n=len(rows))), acts, rows)
            states = {self._cfg_state.get(os.path.normcase(x['path'])) for x in rows}
            if states & {'changed', 'missing', 'found'}:
                menu.addSeparator()
            if states & {'changed', 'missing'}:
                add(tr('Put my copy back'), lambda: self._cfg_put_back(rows))
            if 'changed' in states:
                add(tr('Keep it like this'), lambda: self._cfg_take(rows))
                if st == 'changed' and len(rows) == 1:
                    add(tr('Compare with my copy'), self._cfg_compare_mine)
            if 'found' in states:
                add(tr('Not my edit'), lambda: self._cfg_not_mine(rows))
        elif it is not None:
            mod = it.data(0, m.GROUP_ROLE)[1]
            files = [it.child(i).data(0, m.MOD_ROLE) for i in range(it.childCount())]
            add(tr('Close') if it.isExpanded() else tr('Open'), lambda: it.setExpanded(not it.isExpanded()))
            add(tr('Open mod folder'), lambda: self._open_path(os.path.join(self.p._org.modsPath(), mod), folder=True))
            add(tr('Show in the Mods page'), lambda: self.show_in_mods(mod))
            menu.addSeparator()
            self._label_menu(menu.addMenu(tr('Labels for all its files')), acts, files)
        else:
            def every(on):
                for i in range(self.configs.topLevelItemCount()):
                    self.configs.topLevelItem(i).setExpanded(on)
            add(tr('Open all'), lambda: every(True))
            add(tr('Close all'), lambda: every(False))
            menu.addSeparator()
            add(tr('New label…'), self._label_new)
        got = menu.exec(self.configs.viewport().mapToGlobal(pos))
        if got in acts:
            acts[got]()
