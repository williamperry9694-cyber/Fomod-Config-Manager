"""The FOMODs page: your mods on the left, the patches of the selected one in the middle, and what they mean on the right."""
import html
import sys

from PyQt6.QtCore import QPoint, QRect, QSize, Qt, QTimer, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (QAbstractItemView, QFrame, QHBoxLayout, QLabel, QLayout, QPushButton, QSplitter, QTextBrowser, QTreeWidgetItem,
                             QVBoxLayout, QWidget)

from . import engine, look
from .lang import tr

HOW = 'https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/main/docs/how-it-was-made/fomods-tab.md#what-counts-as-a-patch'
LOOK_AT = (engine.STATUS_TODO, engine.STATUS_INFO, engine.STATUS_UNNEEDED)
FINE = (engine.STATUS_DONE, engine.STATUS_WAIT, engine.STATUS_ALT, engine.STATUS_SETTING, 'covered', engine.STATUS_IGNORED)
GROUPS = (engine.STATUS_TODO, engine.STATUS_UNNEEDED, engine.STATUS_INFO, engine.STATUS_DONE, 'covered', engine.STATUS_ALT, engine.STATUS_SETTING,
          engine.STATUS_WAIT, engine.STATUS_IGNORED)
TINT = {engine.STATUS_TODO: '#60d4a017', engine.STATUS_UNNEEDED: '#6a8e6bbf', engine.STATUS_INFO: '#5ac2185b', engine.STATUS_DONE: '#305fd47a',
        'covered': '#307a8b2f', engine.STATUS_ALT: '#406a7f94', engine.STATUS_SETTING: '#3026a69a', engine.STATUS_WAIT: '#508a8a8a',
        engine.STATUS_IGNORED: '#408a7f72'}
MAX_FILES = 200


def ui():
    """The main module, with the parts all pages share. (It imports this one, so it's asked for when it's needed.)"""
    return sys.modules[__package__]


class Flow(QLayout):
    """Puts widgets next to each other, and goes on in the next line when there's no room."""

    def __init__(self, gap=5):
        super().__init__()
        self.items, self.gap = [], gap
        self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, it):
        self.items.append(it)

    def count(self):
        return len(self.items)

    def itemAt(self, i):
        return self.items[i] if 0 <= i < len(self.items) else None

    def takeAt(self, i):
        return self.items.pop(i) if 0 <= i < len(self.items) else None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, w):
        return self._place(QRect(0, 0, w, 0), False)

    def setGeometry(self, r):
        super().setGeometry(r)
        self._place(r, True)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        return QSize(max((i.sizeHint().width() for i in self.items), default=0), max((i.sizeHint().height() for i in self.items), default=0))

    def _place(self, r, move):
        x, y, line = r.x(), r.y(), 0
        for it in self.items:
            s = it.sizeHint()
            if x > r.x() and x + s.width() > r.right() + 1:
                x, y, line = r.x(), y + line + self.gap, 0
            if move:
                it.setGeometry(QRect(QPoint(x, y), s))
            x, line = x + s.width() + self.gap, max(line, s.height())
        return y + line - r.y()


# NOTE: What the tags mean, always in view. Few people report wrong tags, so everyone should be able to see what a tag says and
# whether it fits. A click shows only the options with that tag.
# More: docs/how-it-was-made/fomods-tab.md#the-tags
class TagBox(QFrame):
    def __init__(self, picked):
        super().__init__()
        self.setObjectName('tagbox')
        self.setStyleSheet('QFrame#tagbox { border: 1px solid rgba(128, 128, 128, 90); }')
        self.now, self.picked, self.buttons = None, picked, {}
        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 7, 10, 9)
        lay.setSpacing(4)
        top = QHBoxLayout()
        top.addWidget(QLabel(tr('<b>What the tags mean</b>')))
        top.addStretch(1)
        self.hint = QLabel()
        self.hint.setStyleSheet('color: #9b9b9b;')
        top.addWidget(self.hint)
        lay.addLayout(top)
        for title, keys in ((tr('Look at these'), LOOK_AT), (tr('Nothing to do'), FINE)):
            lay.addWidget(QLabel(title))
            flow = Flow()
            for k in keys:
                b = QPushButton()
                b.setCursor(Qt.CursorShape.PointingHandCursor)
                b.setToolTip(ui().STATUS_STYLE[k][3] + '\n\n' + tr('Click to show only these. Click again to show everything.'))
                b.clicked.connect(lambda _=False, k=k: self.pick(None if self.now == k else k))
                flow.addWidget(b)
                self.buttons[k] = b
            w = QWidget()
            w.setLayout(flow)
            p = w.sizePolicy()
            p.setHeightForWidth(True)
            w.setSizePolicy(p)
            lay.addWidget(w)
        self.fill({})

    def pick(self, k):
        self.now = k
        self.picked()

    def fill(self, counts):
        for k, b in self.buttons.items():
            label, bg, fg, _tip = ui().STATUS_STYLE[k]
            b.setText(f'{label}  {counts.get(k, 0)}')
            edge = look.EDGES.get(bg, bg)
            b.setStyleSheet(f'QPushButton {{ background: {bg}; color: {fg}; border: {"2px solid #ffffff" if k == self.now else "1px solid " + edge}; '
                            f'border-radius: 4px; padding: {"1px 6px" if k == self.now else "2px 7px"}; font-weight: bold; min-width: 0px; min-height: 16px; }}')
        self.hint.setText(tr('Click one to show only those') if self.now is None else tr('Showing only these'))


class FomodsPage:
    """The part of the main window that is the FOMODs page."""

    def _build_fomods(self):
        m = ui()
        fw = QWidget()
        fl = QVBoxLayout(fw)
        fl.addWidget(self._intro(tr('Every mod you installed with a FOMOD. The ones that <b>need something</b> are on top.')))
        row = QHBoxLayout()
        row.addWidget(QLabel(tr('Search:')))
        self.fsearch = self._search(lambda: self._fill_fomods(), tr('mod, patch or option…'))
        row.addWidget(self.fsearch, 1)
        fl.addLayout(row)
        self._open.setdefault(('sec', 'fom_mods', 'none'), False)
        self._fopen = {engine.STATUS_WAIT: False, engine.STATUS_IGNORED: False}      # {tag: its group is open}; long and nothing to do: closed
        self._fom_filling = False
        self._ffiles = set()                                                        # changes whose files are shown
        self.fmods = self._left(['☆', tr('Mod'), tr('Patches')], 'fom_mods', chip_cols=(2,), mins={0: 42, 2: 120})
        self.fmods.setIndentation(14)
        self.fmods.itemExpanded.connect(lambda it: self._fom_section(it, True))
        self.fmods.itemCollapsed.connect(lambda it: self._fom_section(it, False))
        self.fopts = m.make_tree([tr('Option'), tr('Patch for'), tr('Status')], chip_cols=(2,), stretch=(0, 1), name='fom_opts', mins={2: 130})
        self.fopts.setIndentation(14)
        self.fopts.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.fopts.customContextMenuRequested.connect(lambda pos: self._opt_row_menu(self.fopts, pos))
        self.fmods.currentItemChanged.connect(lambda c, p_: self._fill_fom_opts())
        self.fopts.currentItemChanged.connect(lambda c, p_: self._fom_details())
        self.fopts.itemDoubleClicked.connect(lambda it, c: self._show_option(it.data(0, m.MOD_ROLE)))
        self.fopts.itemExpanded.connect(lambda it: self._fom_group(it, True))
        self.fopts.itemCollapsed.connect(lambda it: self._fom_group(it, False))

        side = QWidget()
        sl = QVBoxLayout(side)
        sl.setContentsMargins(0, 0, 0, 0)
        self.f_tags = TagBox(lambda: self._fill_fomods())
        sl.addWidget(self.f_tags)
        self.f_text = QTextBrowser()
        self.f_text.setOpenLinks(False)
        self.f_text.document().setDefaultStyleSheet('a { color: #e8a04a; }')
        self.f_text.anchorClicked.connect(self._fom_link)
        sl.addWidget(self.f_text, 1)
        self.f_patch = look.style(QPushButton(), 'main')
        self.f_patch.setToolTip(tr('Add only the needed patches to this mod: no reinstall, no Merge/Replace question.\n'
                                   'Anything it overwrites is backed up, and you can undo it.'))
        self.f_patch.clicked.connect(lambda: self._sel(self.fmods) and self.p.install_needed(self._sel(self.fmods)))
        self.f_unpatch = look.style(QPushButton(), 'main')
        self.f_unpatch.setToolTip(tr('Take out only the patches tagged "Not needed" (their mod isn\'t active): no reinstall.\n'
                                     'Removed files are backed up, and you can undo it.'))
        self.f_unpatch.clicked.connect(lambda: self._sel(self.fmods) and self.p.remove_unneeded(self._sel(self.fmods)))
        self.f_reinstall = QPushButton(tr('Reinstall…'))
        self.f_reinstall.setToolTip(tr('Open this mod\'s installer with your previous choices restored.'))
        self.f_reinstall.clicked.connect(lambda: self._sel(self.fmods) and self.p.reinstall(self._sel(self.fmods)))
        self.f_cfg = QPushButton(tr('Config files'))
        self.f_cfg.setToolTip(tr('Show this mod\'s config files in the Config files tab.'))
        self.f_cfg.clicked.connect(lambda: self._sel(self.fmods) and self.show_configs_for(self._sel(self.fmods)))
        sl.addWidget(self.f_patch)
        sl.addWidget(self.f_unpatch)
        row = QHBoxLayout()
        row.addWidget(self.f_reinstall, 1)
        row.addWidget(self.f_cfg, 1)
        sl.addLayout(row)

        sp = QSplitter()
        for w, size, grow in ((self.fmods, 350, 1), (self.fopts, 430, 1), (side, 330, 0)):
            sp.addWidget(w)
            sp.setStretchFactor(sp.count() - 1, grow)
        sp.setSizes([350, 430, 330])
        side.setMinimumWidth(270)
        fl.addWidget(sp, 1)
        return fw

    # ---------------------------------------------------------------- left: the mods
    def _fill_fomods(self):
        m, q, only = ui(), self.fsearch.text().strip().lower(), self.f_tags.now
        by_mod, counts = {}, {}
        for r in self._patch_rows():
            by_mod.setdefault(r['installer'], []).append(r)
            k = m.shown_status(r)
            counts[k] = counts.get(k, 0) + 1
        self.f_tags.fill(counts)
        mods = set(getattr(self.p._scanner, 'fomods', {}) or {}) | set(by_mod)
        entries, n_need = [], 0
        for mod in mods:
            rows = by_mod.get(mod, [])
            n = {k: 0 for k in GROUPS}
            for r in rows:
                n[m.shown_status(r)] = n.get(m.shown_status(r), 0) + 1
            todo, extra = n[engine.STATUS_TODO], n[engine.STATUS_UNNEEDED]
            n_need += bool(todo or extra)
            if (only and not n.get(only)) or (q and q not in mod.lower() and not any(self._fom_hit(r, q) for r in rows)):
                continue
            e = {'key': mod, 'cols': [mod, ''], 'tip': mod}
            if todo or extra:
                lab, bg, fg, tip = m.STATUS_STYLE[engine.STATUS_TODO if todo else engine.STATUS_UNNEEDED]
                text = tr('{n} needed', n=todo) if todo else tr('{n} not needed', n=extra)
                e.update(section='need' if todo else 'extra', chips={2: (text, bg, fg, tip)})
                pf = sorted({x for r in rows if r['status'] == engine.STATUS_TODO for x in r['triggers']})
                if pf:
                    e['tip'] += tr('\n\nNeeded patches are for:\n') + '\n'.join(f'• {x}' for x in pf)
            elif rows:
                e['section'] = 'rest'
                done, unclear = n[engine.STATUS_DONE] + n['covered'], n[engine.STATUS_INFO]
                e['cols'][1] = (str(done) if done else tr('none')) + (tr(' · {n} unclear', n=unclear) if unclear else '')
                e['tips'] = {2: tr('{n} patches installed', n=done) + (tr(', and {n} you may want to look at yourself', n=unclear) if unclear else '')}
            else:
                e['section'] = 'none'
            entries.append(e)
        entries.sort(key=lambda e: e['key'].lower())
        self._fom_filling = True                                    # what opens while filling isn't your choice
        self._fill_left(self.fmods, entries, [('need', tr('Needs a patch'), TINT[engine.STATUS_TODO]), ('extra', tr('Not needed any more'), TINT[engine.STATUS_UNNEEDED]),
                                              ('rest', tr('Up to date'), TINT[engine.STATUS_DONE]), ('none', tr('No patches to choose'), TINT[engine.STATUS_WAIT])])
        cur = self.fmods.currentItem()
        self.fmods.blockSignals(True)
        for i in range(self.fmods.topLevelItemCount()):             # what you search for shouldn't hide in a closed group
            it = self.fmods.topLevelItem(i)
            it.setExpanded(bool(q or only) or self._open.get(it.data(0, m.GROUP_ROLE), True) or (cur is not None and cur.parent() is it))
        self.fmods.blockSignals(False)
        self._fom_filling = False
        self._fill_fom_opts()
        self.tabs.setTabText(self.TAB_FOMODS, tr('FOMODs ({n})', n=len(mods)) + (tr(' · {n_need} need patch', n_need=n_need) if n_need else ''))
        want = getattr(self, '_want_mod', None)
        if want and want in mods and not q:
            QTimer.singleShot(0, lambda: self.pick_fomod(want))
        return len(mods), n_need

    def _fom_section(self, it, opened):
        k = it.data(0, ui().GROUP_ROLE)
        if k and not self._fom_filling and not self.fsearch.text().strip() and self.f_tags.now is None:
            self._open[k] = opened

    @staticmethod
    def _fom_hit(r, q):
        return q in r['option'].lower() or any(q in x.lower() for x in r['triggers'])

    def pick_fomod(self, mod):
        """Select a mod in the FOMODs list. If the first scan isn't done yet, it's picked when the list fills."""
        m = ui()
        self._want_mod = None
        if self.f_tags.now is not None:
            self.f_tags.pick(None)
        if self.fsearch.text():
            self.fsearch.clear()
        for it, _path in m._walk_items(self.fmods):
            if it.data(0, m.MOD_ROLE) == mod:
                if it.parent() is not None:
                    it.parent().setExpanded(True)
                self.fmods.setCurrentItem(it)
                self.fmods.scrollToItem(it, QAbstractItemView.ScrollHint.PositionAtCenter)
                return True
        self._want_mod = mod
        self.status.setText(tr('Looking for {mod}…', mod=mod) if self.p.scanning() else
                            tr("{mod} isn't in the list yet: press Full rescan to look again.", mod=mod))
        return False

    # ---------------------------------------------------------------- middle: its options
    def _fom_group(self, it, opened):
        k = it.data(0, ui().GROUP_ROLE)
        if k and not self.fsearch.text().strip() and self.f_tags.now is None:
            self._fopen[k[1]] = opened

    # NOTE: The options in groups, by tag, with what needs you on top. A patch hub can have hundreds of patches for mods you don't
    # have. Those are in a closed group at the bottom, so you see the ones that matter.
    # More: docs/how-it-was-made/fomods-tab.md#the-page
    def _fill_fom_opts(self):
        m, mod, q, only = ui(), self._sel(self.fmods), self.fsearch.text().strip().lower(), self.f_tags.now
        rows = [r for r in self._patch_rows() if r['installer'] == mod] if mod else []
        if q and mod and q not in mod.lower():
            rows = [r for r in rows if self._fom_hit(r, q)]
        by = {}
        for r in rows:
            k = m.shown_status(r)
            if only is None or k == only:
                by.setdefault(k, []).append(r)
        t, pick, first = self.fopts, None, None
        cur = t.currentItem()
        keep = cur.data(0, m.KEY_ROLE) if cur is not None else None
        with m.bulk(t, keep_current=False):
            t.clear()
            for k in GROUPS:
                rs = sorted(by.get(k, ()), key=lambda r: r['option'].lower())
                if not rs:
                    continue
                g = m.header_item(f'{m.STATUS_STYLE[k][0]} ({len(rs)})' + (tr('  ·  for mods you don\'t have') if k == engine.STATUS_WAIT else ''), TINT[k], cols=t.columnCount())
                g.setData(0, m.GROUP_ROLE, ('tag', k))
                g.setToolTip(0, m.STATUS_STYLE[k][3])
                items = []
                for r in rs:
                    it = QTreeWidgetItem([r['option'], ', '.join(r['triggers']) or '—', ''])
                    key = (r['installer'], r['group'], r['option'])
                    it.setData(0, m.KEY_ROLE, key)
                    it.setData(0, m.MOD_ROLE, r)
                    m.set_chip(it, 2, m.STATUS_STYLE[k])
                    it.setToolTip(0, r['option'])
                    if r['triggers']:
                        it.setToolTip(1, tr('Patch for:\n') + '\n'.join(f'• {x}' for x in r['triggers']))
                    items.append(it)
                    if key == keep:
                        pick = it
                g.addChildren(items)
                t.addTopLevelItem(g)
                g.setFirstColumnSpanned(True)
                g.setExpanded(bool(q or only) or self._fopen.get(k, True))
                if first is None and g.isExpanded():
                    first = items[0]
            if pick is not None and not pick.parent().isExpanded():
                pick = None
            if pick is not None or first is not None:
                t.setCurrentItem(pick or first)
        self._fom_details()

    # ---------------------------------------------------------------- right: what it means
    def _fom_row(self):
        it = self.fopts.currentItem()
        r = it.data(0, ui().MOD_ROLE) if it is not None else None
        return r if isinstance(r, dict) else None

    def _fom_details(self):
        mod, r, e = self._sel(self.fmods), self._fom_row(), html.escape
        mine = [x['status'] for x in self.p._rows if x['installer'] == mod] if mod else []
        for b, n, one, many in ((self.f_patch, mine.count(engine.STATUS_TODO), tr('Install the needed patch'), tr('Install {n} needed patches')),
                                (self.f_unpatch, mine.count(engine.STATUS_UNNEEDED), tr('Remove the unneeded patch'), tr('Remove {n} unneeded patches'))):
            b.setVisible(n > 0)
            b.setEnabled(n > 0)
            b.setText(one if n == 1 else many.format(n=n))
        look.switch(self.f_unpatch, 'quiet' if engine.STATUS_TODO in mine else 'main')
        self.f_reinstall.setEnabled(bool(mod))
        self.f_cfg.setEnabled(bool(mod))
        if not mod:
            self.f_text.setHtml('')
            return
        t = []
        if r is not None:
            t += self._fom_option_html(r)
        else:
            t.append(f'<p><b>{e(mod)}</b></p>')
            if not any(s != engine.STATUS_CHOICE for s in mine):
                t.append(tr('<p>This one only has choices, like looks and sizes. There\'s nothing to patch.</p><p><a href="prefs">See what you picked, in Preferences</a></p>'))
            else:
                t.append(tr('<p>Open a group in the list to see its patches.</p>'))
        t += self._fom_changes_html(mod)
        bar = self.f_text.verticalScrollBar()
        at = bar.value() if getattr(self, '_fom_shown', None) == (mod, r and r['option']) else 0
        self._fom_shown = (mod, r and r['option'])
        self.f_text.setHtml(''.join(t))
        bar.setValue(at)

    def _fom_option_html(self, r):
        m, e = ui(), html.escape
        k = m.shown_status(r)
        grey = '<span style="color:#9b9b9b">{}</span>'
        head = {engine.STATUS_TODO: ('#e8b84a', tr('You need this patch.')), engine.STATUS_UNNEEDED: ('#b48be0', tr('You don\'t need this patch any more.')),
                engine.STATUS_INFO: ('#f06a9b', tr('This one is unclear. Check it yourself.')), engine.STATUS_DONE: ('#6fd083', tr('Installed.')),
                engine.STATUS_WAIT: ('#c4c4c8', tr('You don\'t need this yet.')), 'covered': ('#c3d47a', tr('Already covered.')),
                engine.STATUS_ALT: ('#a9bed2', tr('You picked another option here.')), engine.STATUS_SETTING: ('#7fd6cd', tr('A setting of the mod.')),
                engine.STATUS_IGNORED: ('#cbbfb1', tr('You skipped this one.'))}[k]
        t = [f'<p><b>{e(r["option"])}</b><br>' + grey.format(tr('in {mod}', mod=e(r['installer']))) + '</p>',
             f'<p><b style="color:{head[0]}">{head[1]}</b><br>{e(m.why_text(r))}</p>']
        if k == engine.STATUS_WAIT:
            links = [x for x in (self.p.finder().html(d) for d in (r.get('missing') or [])[:6]) if x]
            if links:
                t.append('<p>' + '<br>'.join(links) + '</p>')
        if k == engine.STATUS_TODO and r.get('reason'):
            t.append(tr('<p><b>Why this tag:</b> {why}</p>', why=e(r['reason'])))
        if r.get('desc'):
            t.append(tr('<p><b>The author says:</b><br>{text}</p>', text=e(r['desc'])))
        pick = engine.GROUP_TYPES.get(r.get('gtype', ''), '')
        page = tr('page "{page}", ', page=e(r['step'])) if r['step'] and r['step'] != r['group'] else ''
        t.append(tr('<p><b>Where it is:</b><br>{page}group "{group}"{pick}</p>', page=page, group=e(r['group']), pick=f' ({pick})' if pick else ''))
        ctx = getattr(self.p._scanner, '_ctx', None)
        if r['deps']:
            t.append(tr('<p><b>What it needs:</b><br>') + '<br>'.join(
                (('✔ ' if ctx.is_active(d) else '✘ ') if ctx else '') + e(d) for d in r['deps'][:12])
                + (tr('<br>… and {n} more', n=len(r['deps']) - 12) if len(r['deps']) > 12 else '') + '</p>')
        files = [f for f in r.get('dests', []) if f]
        if files:
            t.append(tr('<p><b>What it adds:</b><br>') + '<br>'.join(e(f) for f in files[:8]) + (tr('<br>… and {n} more', n=len(files) - 8) if len(files) > 8 else '') + '</p>')
        links = [('tag', tr('Change the tag')), ('report', tr('Report it'))] + ([('skip', tr('Skip it'))] if k != engine.STATUS_IGNORED else []) + [('how', tr('How tags are picked'))]
        t.append(tr('<p><b>Is the tag wrong?</b><br>') + ' · '.join(f'<a href="{a}">{x}</a>' for a, x in links) + '</p>')
        return t

    # NOTE: The changes to this mod, newest first, each with its own Undo. They had a table of their own that was empty for most
    # mods. The files are still there, one click away.
    # More: docs/how-it-was-made/fomods-tab.md#the-page
    def _fom_changes_html(self, mod):
        e, cs = html.escape, list(reversed(self.p._changes.list(mod)))
        if not cs:
            return []
        t = ['<table width="100%" cellspacing="0"><tr><td style="background-color:#55555a; font-size:1px; line-height:1px"> </td></tr></table>' + tr('<p><b>Changes to this mod</b></p>')]
        for c in cs:
            i, n = str(c.get('id')), sum(len(c.get(k) or []) for k in ('added', 'replaced', 'removed', 'moved'))
            if c.get('kind') == 'full':
                end = tr('a full reinstall can\'t be undone')
            elif c.get('reverted'):
                end = tr('undone')
            elif c.get('kind') == 'move':
                end = tr('nothing to undo')
            elif c.get('released'):
                end = tr('its backup was released')
            elif c.get('nobackup'):
                end = tr('no backup')
            else:
                end = f'<a href="undo:{e(i)}">{tr("Undo")}</a>'
            grey = c.get('reverted')
            t.append(f'<p{" style=" + chr(34) + "color:#8a8a8a" + chr(34) if grey else ""}>{e(c.get("time", ""))}<br>{e(c.get("label", ""))}<br>'
                     + (f'<a href="files:{e(i)}">' + (tr('Hide the files') if i in self._ffiles else tr('{n} file{s}', n=n, s='s' * (n != 1))) + '</a> · ' if n else '')
                     + f'{end}</p>')
            if i in self._ffiles:
                rows = [(s, x if k != 'moved' else f'{x[0]} → {x[1]}', col) for k, s, col in (('moved', '→', '#4a90d9'), ('replaced', '↺', '#d4a017'),
                        ('removed', '−', '#ff7b72'), ('added', '+', '#5fd47a')) for x in sorted(c.get(k) or [], key=str)]
                t.append('<p>' + '<br>'.join(f'<span style="color:{col}">{s}</span> {e(str(x))}' for s, x, col in rows[:MAX_FILES])
                         + (tr('<br>… and {n} more', n=len(rows) - MAX_FILES) if len(rows) > MAX_FILES else '') + '</p>')
        return t

    def _fom_link(self, url):
        a, mod, r = url.toString(), self._sel(self.fmods), self._fom_row()
        if a.startswith('files:'):
            self._ffiles ^= {a[6:]}
            self._fom_details()
        elif a.startswith('undo:') and mod:
            c = next((c for c in self.p._changes.list(mod) if str(c.get('id')) == a[5:]), None)
            if c is not None:
                self.p.revert_change(mod, c)
        elif a == 'tag' and r:
            self._opt_row_menu(self.fopts, self.fopts.visualItemRect(self.fopts.currentItem()).bottomLeft() + QPoint(20, 0), self.fopts.currentItem())
        elif a == 'report':
            self._report_issue()
        elif a == 'skip':
            self._skip_from(self.fopts)
        elif a == 'how':
            QDesktopServices.openUrl(QUrl(HOW))
        elif a == 'prefs':
            self.show_prefs_for(mod)
        elif a.startswith('http'):
            QDesktopServices.openUrl(url)
