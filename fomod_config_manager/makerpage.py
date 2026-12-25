"""The FOMOD maker page: pick the mod you want to make an installer for. The editor itself is in creator.py."""
import datetime
import html
import os

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QSplitter, QTextBrowser, QTreeWidgetItem, QVBoxLayout, QWidget

from . import engine, look, tags
from .fomodpage import ui
from .lang import tr


class MakerPage:
    """The part of the main window that is the FOMOD maker page."""

    def _build_maker(self):
        m = ui()
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(self._intro(tr('Make your own FOMOD installer. <b>Pick the mod</b> it\'s for. Your installed mod isn\'t changed.')))
        row = QHBoxLayout()
        row.addWidget(QLabel(tr('Search:')))
        self.mk_search = self._search(lambda: self._fill_maker(), tr('mod…'))
        row.addWidget(self.mk_search, 1)
        lay.addLayout(row)

        self.maker = m.make_tree([tr('Mod'), tr('Last saved')], stretch=(0,), name='maker', mins={1: 130})
        self.maker.setItemDelegate(m.TallRow(self.maker))
        side = QWidget()
        sl = QVBoxLayout(side)
        sl.setContentsMargins(0, 0, 0, 0)
        self.mk_text = QTextBrowser()
        sl.addWidget(self.mk_text, 1)
        self.mk_go = look.style(QPushButton(tr('Make a FOMOD')), 'main')
        self.mk_go.clicked.connect(lambda: self._mk_mod() and self.make_fomod(self._mk_mod()))
        sl.addWidget(self.mk_go)
        self.mk_dir = QPushButton(tr('Open mod folder'))
        self.mk_dir.clicked.connect(lambda: self._mk_mod() and self._open_path(os.path.join(self.p._org.modsPath(), self._mk_mod())))
        sl.addWidget(self.mk_dir)
        side.setMinimumWidth(250)
        sp = QSplitter()
        for x, grow in ((self.maker, 1), (side, 0)):
            sp.addWidget(x)
            sp.setStretchFactor(sp.count() - 1, grow)
        sp.setSizes([700, 330])
        lay.addWidget(sp, 1)
        self.maker.currentItemChanged.connect(lambda c, p_: self._mk_show())
        self.maker.itemDoubleClicked.connect(lambda it, c: self._mk_mod() and self.make_fomod(self._mk_mod()))
        tags.button_menu(self.maker, (self.mk_go, self.mk_dir))
        return w

    def _mk_mod(self):
        it = self.maker.currentItem()
        x = it.data(0, ui().MOD_ROLE) if it is not None else None
        return x if isinstance(x, str) else None

    def _mk_saved(self, mod):
        """When its project was saved, or None"""
        from .creator import project_path
        try:
            return os.path.getmtime(project_path(self.p, mod))
        except OSError:
            return None

    def _fill_maker(self):
        """The ones you're working on first, then all the others"""
        m, base, t = ui(), self.p._org.modsPath(), self.maker
        was, want = self._mk_mod(), self.mk_search.text().strip().lower()
        try:
            names = list(self.p._org.modList().allModsByProfilePriority())
        except Exception:
            names = os.listdir(base)
        names = sorted((n for n in names if not n.endswith('_separator') and want in n.lower() and os.path.isdir(os.path.join(base, n))), key=str.lower)
        when = {n: self._mk_saved(n) for n in names}
        with m.bulk(t):
            t.clear()
            pick = None
            for key, text, mods in (('mine', tr('Your projects'), sorted((n for n in names if when[n]), key=lambda n: -when[n])),
                                    ('rest', tr('Your mods'), [n for n in names if not when[n]])):
                if not mods:
                    continue
                g = m.header_item(f'{text} ({len(mods)})', '#5a4510' if key == 'mine' else '#3a3a3d', cols=2)
                g.setData(0, m.GROUP_ROLE, ('maker', key))
                t.addTopLevelItem(g)
                g.setExpanded(True)
                for n in mods:
                    it = QTreeWidgetItem([n, datetime.datetime.fromtimestamp(when[n]).strftime('%Y-%m-%d %H:%M') if when[n] else ''])
                    it.setData(0, m.MOD_ROLE, n)
                    it.setToolTip(0, n)
                    g.addChild(it)
                    if n == was or pick is None:                        # the one you had, or the first
                        pick = it
            if pick is not None:
                t.setCurrentItem(pick)
        QTimer.singleShot(0, lambda: t.currentItem() is not None and t.scrollToItem(t.currentItem()))       # after the list put its old place back
        self._mk_show()

    def _mk_show(self):
        mod, e = self._mk_mod(), html.escape
        for b in (self.mk_go, self.mk_dir):
            b.setEnabled(bool(mod))
        if not mod:
            self.mk_text.setHtml('')
            return
        saved = self._mk_saved(mod)
        self.mk_go.setText(tr('Continue with your FOMOD') if saved else tr('Make a FOMOD'))
        out = [f'<p><b>{e(mod)}</b></p>']
        if saved:
            out.append(f'<p>{e(tr("You have a saved project for this mod. It opens where you left off."))}</p>')
        elif mod in (getattr(self.p._scanner, 'fomods', None) or {}):
            out.append(f'<p>{e(tr("This mod came with an installer. The new one starts from the files you have installed, so options you did not pick are not in it."))}</p>')
        out.append(tr('<p><b>How it works:</b><br>1. All files start as "Always installed".<br>2. Drag files onto options to make them a choice.<br>'
                      '3. Try it with the preview.<br>4. Pack it. The zip goes to your downloads.</p>'))
        page = engine.read_meta(os.path.join(self.p._org.modsPath(), mod))['general'].get('modid')
        if str(page or '0') not in ('0', '-1'):
            out.append(f'<p style="color:#a9a9ad">{e(tr("This mod is from Nexus. Only share your own work, or share it with permission."))}</p>')
        self.mk_text.setHtml(''.join(out))
