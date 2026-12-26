"""The Preferences page: your mods on the left, what you picked and the files that were replaced in the middle, and what it means on the right."""
import html
import json
import os

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QBrush, QColor, QFont, QKeySequence, QShortcut
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QPushButton, QSplitter, QTextBrowser, QTreeWidgetItem, QVBoxLayout, QWidget

from . import engine, look, tags
from .fomodpage import ui
from .lang import tr

OVER = ('overridden', 'physics_over')


class PrefPage:
    """The part of the main window that is the Preferences page."""

    def _build_prefs(self):
        m = ui()
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(self._intro(tr('The choices you made that <b>aren\'t patches</b>: armor replacers, body, texture size, physics presets… '
                                     '<b>Replaced</b> = a mod later in your list replaces your pick.')))
        row = QHBoxLayout()
        row.addWidget(QLabel(tr('List by:')))
        self.pgroup = m.toggle_row([tr('Mod'), tr('Category')], lambda i: self._fill_prefs(),
                                   tips=(tr('List by the mod the choice belongs to.'), tr('List by kind of choice: armor, body, textures, physics…')))
        row.addLayout(self.pgroup)
        row.addWidget(QLabel(tr('  Show:')))
        self.pshow = m.toggle_row([tr('All'), tr('Replaced only')], lambda i: self._fill_prefs(),
                                  tips=(tr('Show every preference choice.'), tr('Show only choices that a mod lower in your list replaces.')))
        row.addLayout(self.pshow)
        row.addWidget(QLabel(tr('  Search:')))
        self.psearch = self._search(lambda: self._fill_prefs(), tr('mod, group or option…'))
        row.addWidget(self.psearch, 1)
        lay.addLayout(row)

        self.pmods = self._left(['☆', tr('Mod'), tr('Choices'), '⚠'], 'pref_left', mins={0: 26, 2: 60, 3: 40})
        self.prefs = m.make_tree([tr('Page → group'), tr('You picked'), tr('Status')], chip_cols=(2,), stretch=(0, 1), name='pref_picks', mins={2: 145})
        self.pfiles = m.make_tree([tr('File'), tr('Yours (loses)'), tr('Actual (loads in game)')], stretch=(0, 1, 2), name='pref_files')
        self.pfiles.setItemDelegate(m.TallRow(self.pfiles))
        two, self.p_heads = QSplitter(Qt.Orientation.Vertical), []
        for t, tint in ((self.prefs, '#5a4510'), (self.pfiles, '#3a3a3d')):
            t.setRootIsDecorated(False)
            box, head = QWidget(), QLabel()
            bl = QVBoxLayout(box)
            bl.setContentsMargins(0, 0, 0, 0)
            bl.setSpacing(0)
            head.setStyleSheet(f'background: {tint}; color: #eeeeee; font-weight: bold; padding: 4px 8px;')
            bl.addWidget(head)
            bl.addWidget(t, 1)
            two.addWidget(box)
            self.p_heads.append(head)
        two.setSizes([400, 260])
        two.setChildrenCollapsible(False)
        self.p_two = two

        def button(text, tip, do, kind=None):
            b = QPushButton(text)
            if kind:
                look.style(b, kind)
            b.setToolTip(tip)
            b.clicked.connect(lambda: do())
            return b

        def on_file(do):
            return lambda: self._pf() and do(self._pf())
        self.pb_view = button(tr('View yours'), tr('Your copy of the selected file (the one that loses), read-only'), on_file(lambda f: self.view_file(f['mine'], f['w']['mine'])))
        self.pb_edit = button(tr('Edit actual'), tr('Edit the copy that actually loads (backed up first)'), on_file(lambda f: self._edit_path(f['actual'])))
        self.pb_cmp = button(tr('Compare'), tr('Show your copy and the copy that loads side by side, with the differences marked'),
                             on_file(lambda f: self.compare_files(f['mine'], f['actual'], f['w'])))
        self.pb_folder = button(tr('Open folder'), tr('Open the folder of the copy that loads in Explorer'), on_file(lambda f: self._open_path(f['actual'], folder=True)))
        self.pb_body = button(tr('Open BodySlide'), tr('Start BodySlide through MO2; the option name is copied to the clipboard'), self._pref_bodyslide)
        self.pb_cfg = button(tr('Edit config'), tr('Open the physics/config file the game uses'), self._pref_edit_config)
        self.pb_conf = button(tr('Conflicts…'), tr('Every copy of this choice\'s files, which one loads, and ways to resolve it'), self._pref_conflicts, 'main')
        self.pb_set = button(tr('Set my choice'), tr('This isn\'t what you picked? Click the right one in the panel. Only what the plugin remembers changes. No files are touched.'),
                             self._pref_ask)
        self.pb_undo = button(tr('Undo'), tr('Takes back the answer you set here (Ctrl+Z). It goes back to what it was before.'), self._pref_undo)
        self.pb_change = button(tr('Change choices'), tr('Reopen this mod\'s installer with your choices restored'),
                                lambda: self._pref_mod() and self.p.reinstall(self._pref_mod(), prefs=True), 'main')
        self.p_small = (self.pb_view, self.pb_edit, self.pb_cmp, self.pb_folder, self.pb_body, self.pb_cfg)

        side = QWidget()
        sl = QVBoxLayout(side)
        sl.setContentsMargins(0, 0, 0, 0)
        self.p_text = QTextBrowser()
        self.p_text.setOpenLinks(False)
        self.p_text.document().setDefaultStyleSheet('a { color: #e8a04a; }')
        self.p_text.anchorClicked.connect(self._pref_link)
        self._p_ask = self._p_at = None
        sl.addWidget(self.p_text, 1)
        for b in (self.pb_undo, self.pb_conf, self.pb_set, self.pb_change):
            sl.addWidget(b)
        self.p_grid = QGridLayout()
        sl.addLayout(self.p_grid)
        side.setMinimumWidth(250)

        self.pmods.currentItemChanged.connect(lambda c, p_: self._fill_pref_choices())
        self.prefs.currentItemChanged.connect(lambda c, p_: self._fill_pref_files())
        self.pfiles.currentItemChanged.connect(lambda c, p_: self._pref_buttons())
        self.prefs.itemDoubleClicked.connect(lambda it, c: self._pref_conflicts())
        tags.button(self.prefs, 2, m.CHIP_ROLE, lambda _it: self._pref_conflicts(),
                    lambda it: (it.data(0, m.MOD_ROLE) or {}).get('st') in OVER)
        tags.button_menu(self.prefs, (self.pb_undo, self.pb_conf, self.pb_set, self.pb_change, self.pb_body, self.pb_cfg))
        tags.button_menu(self.pfiles, (self.pb_cmp, self.pb_view, self.pb_edit, self.pb_folder))

        sp = QSplitter()
        for x, size, grow in ((self.pmods, 350, 0), (two, 440, 1), (side, 330, 0)):
            sp.addWidget(x)
            sp.setStretchFactor(sp.count() - 1, grow)
        sp.setSizes([350, 440, 330])
        lay.addWidget(sp, 1)
        QShortcut(QKeySequence(QKeySequence.StandardKey.Undo), w, activated=self._pref_undo, context=Qt.ShortcutContext.WidgetWithChildrenShortcut)
        self.p_note = QLabel()
        lay.addWidget(self.p_note)
        return w

    # ---------------------------------------------------------------- middle: what you picked
    def _fill_pref_choices(self):
        m, k = ui(), self._sel(self.pmods)
        items = getattr(self, '_pref_groups', {}).get(k, []) if k else []
        by_cat = self.pgroup.grp.checkedId() == 1
        t, now, at = self.prefs, self._pref_cur(), None
        if now:
            self._p_at = self._pref_key(now)                    # stay on it, also when the list on the left is filled again
        with m.bulk(t):
            t.clear()
            for mod, g, st in sorted(items, key=lambda e: (e[2] not in OVER, e[0].lower(), e[1]['step'].lower(), e[1]['group'].lower())):
                name = f'{g["step"]} → {g["group"]}' if g['step'] and g['step'] != g['group'] else g['group']
                it = QTreeWidgetItem([f'{mod}: {name}' if by_cat else name, ', '.join(g['picked']) or (tr('(none)') if st == 'notchosen' else '?')])
                it.setData(0, m.MOD_ROLE, {'mod': mod, 'g': g, 'st': st})
                if g['how'] in ('files', 'size') and g['picked']:
                    f = QFont(it.font(1))
                    f.setItalic(True)
                    it.setFont(1, f)
                it.setToolTip(0, it.text(0))
                it.setToolTip(1, it.text(1))
                m.set_chip(it, 2, m.PREF_STYLE[st])
                t.addTopLevelItem(it)
                if (mod, g['step'], g['group']) == self._p_at:
                    at = it
            if items:
                t.setCurrentItem(at or t.topLevelItem(0))
        if at is not None:
            t.scrollToItem(at)
        self.p_heads[0].setText(tr('Your choices ({n})', n=len(items)))
        self.p_note.setText(tr('{k}: {n} choice{s}', k=k, n=len(items), s='s' * (len(items) != 1)) if k else '')
        self._fill_pref_files()

    # ---------------------------------------------------------------- middle: the files that were replaced
    def _fill_pref_files(self):
        m, r = ui(), self._pref_cur()
        wins, mods_path, t = (r['g'].get('winners') or []) if r else [], self.p._org.modsPath(), self.pfiles
        with m.bulk(t):
            t.clear()
            for w in wins:
                mine = os.path.join(mods_path, w['mine'], *w['mine_real'].split('/'))
                act = os.path.join(mods_path, w['winner'], *w['real'].split('/'))
                it = QTreeWidgetItem([w['real'], f'{w["mine"]}  ✗', f'{w["winner"]}  ✓' + (tr('  (expected)') if w['expected'] else '')])
                it.setData(0, m.MOD_ROLE, {'mine': mine, 'actual': act, 'w': w, 'used': r['g'].get('used_by')})
                it.setToolTip(0, w['real'])
                it.setToolTip(1, mine)
                it.setToolTip(2, act)
                it.setForeground(1, QBrush(QColor('#e07b1a')))
                it.setForeground(2, QBrush(QColor('#888888' if w['expected'] else '#3c9a4a')))
                t.addTopLevelItem(it)
            if wins and t.currentItem() is None:
                t.setCurrentItem(t.topLevelItem(0))
        self.p_heads[1].setText(tr('Replaced files ({n})', n=len(wins)))
        m.fold_empty(self.p_two, [(self.prefs, self.p_heads[0]), (t, self.p_heads[1])])
        self.p_text.setHtml(self._pref_html(r) if r else '')
        self._pref_buttons()

    def _pf(self):
        it = self.pfiles.currentItem()
        d = it.data(0, ui().MOD_ROLE) if it is not None else None
        return d if isinstance(d, dict) else None

    # ---------------------------------------------------------------- right: what it means
    # NOTE: What used to be in six columns and their tooltips: what you picked, what else there was, who reads it, and what the game loads.
    # More: docs/how-it-was-made/preferences.md#the-page
    def _pref_html(self, r):
        m, e, g, st = ui(), html.escape, r['g'], r['st']
        grey = lambda x: f'<span style="color:#a9a9ad">{x}</span>'
        few = lambda xs, n=12: '<br>'.join('&nbsp;&nbsp;' + e(x) for x in xs[:n]) + (f'<br>&nbsp;&nbsp;{tr("and {n} more", n=len(xs) - n)}' if len(xs) > n else '')
        short = lambda x: e(x[:300].rstrip() + '…' if len(x) > 300 else x)
        about = {c['option']: ' '.join((c.get('desc') or '').split()) for c in g['choices']}
        out = [f'<p><b>{e(g["group"])}</b> {grey("(" + e(engine.GROUP_TYPES.get(g["gtype"], g["gtype"])) + ")")}<br>{grey(e(tr("in {mod}", mod=r["mod"])))}</p>']
        out.append(f'<p>{e(tr("A physics preset (CBPC / SMP).") if st == "physics" else " ".join(m.PREF_STYLE[st][3].split()))}</p>')

        asks = self._pref_asks(r)
        if asks:
            out.append(f'<p><b>{e(tr("Which one did you pick?"))}</b><br>{grey(e(tr("Click it. Only what the plugin remembers changes. No files are touched.")))}</p>')
            out.extend(f'<p>{"✓ " * (c["option"] in g["picked"])}<a href="pick:{i}">{e(c["option"])}</a>' + (f'<br>{grey(short(about[c["option"]]))}' if about.get(c['option']) else '') + '</p>'
                       for i, c in enumerate(g['choices']))
        else:
            out.append(tr('<p><b>You picked:</b><br>') + ('<br>'.join('&nbsp;&nbsp;' + e(o) + (f'<br>{grey(short(about[o]))}' if about.get(o) else '') for o in g['picked'])
                       or '&nbsp;&nbsp;' + (tr('nothing') if st == 'notchosen' else tr('not known yet'))) + '</p>')
        if g['how'] in ('files', 'size') and g['picked']:
            out.append(f'<p>{grey(e(tr("Nothing was saved for this mod, so this was worked out from the sizes of its files.") if g["how"] == "size" else tr("Nothing was saved for this mod, so this was worked out from its files.")))}</p>')
        others = [c['option'] for c in g['choices'] if c['option'] not in g['picked']]
        if asks:
            others = []
        if others:
            out.append(tr('<p><b>Other options:</b><br>') + few(others) + '</p>')

        if st in OVER or st == 'expected':
            by = {}
            for w in g.get('winners') or []:
                by[w['winner']] = by.get(w['winner'], 0) + 1
            if by:
                out.append(tr('<p><b>What the game loads:</b><br>') + '<br>'.join('&nbsp;&nbsp;' + e(tr('{n} file{s} from {m}', n=n, s='s' * (n != 1), m=x)) for x, n in by.items()) + '</p>')

        ub, users = g.get('used_by'), g.get('used_mods') or []
        if ub or users:
            base = m.USED_BY_STYLE.get(ub)
            out.append(tr('<p><b>Used by:</b> ') + (e(base[0]) if base else '') + (f'<br>{grey(e(base[3]))}' if base and base[3] else '') + (f'<br>{few(users, 8)}' if users else '') + '</p>')
            if g.get('used_missing'):
                out.append('<p style="color:#ff6b5e">' + e(tr('Nothing in your load order reads these files. Install {why}.', why=engine.FRAMEWORK_NEEDS.get(ub, ''))) + '</p>')
        out.append(tr('<p><b>Where it is:</b><br>page "{step}", group "{group}"</p>', step=e(g['step']), group=e(g['group'])))
        return ''.join(out)

    # ---------------------------------------------------------------- right: telling it which one you picked
    @staticmethod
    def _pref_key(r):
        return r['mod'], r['g']['step'], r['g']['group']

    def _pref_asks(self, r):
        """The panel asks which one you picked: the files don't show it, or you clicked Set my choice"""
        g = r['g']
        return g['gtype'] in engine.SINGLE and len(g['choices']) > 1 and (not g['picked'] and g['how'] != 'record' or self._p_ask == self._pref_key(r))

    def _pref_ask(self):
        r = self._pref_cur()
        if r:
            self._p_ask = self._pref_key(r)
            self._fill_pref_files()

    def _pref_link(self, url):
        r, (a, _, n) = self._pref_cur(), url.toString().partition(':')
        if r and a == 'pick' and n.isdigit() and int(n) < len(r['g']['choices']):
            self._pref_say(r, r['g']['choices'][int(n)]['option'])

    def _pref_record(self, mod):
        """What's remembered for a mod. If that's nothing, or a guess, everything the page shows now is written down with it.
        Otherwise saving one answer would turn all the others into "not chosen"."""
        p, rec = self.p, ui().SHARED['records'].get(mod)
        if rec is None:
            rec = (engine.read_meta(os.path.join(p._org.modsPath(), mod)).get('choices') or {}).get('rec')
        rec = json.loads(json.dumps(rec)) if rec else None
        if rec and rec.get('source') in engine.TRUSTED_SOURCES:
            return rec
        if not rec:
            arch = (getattr(p._scanner, 'fomods', {}) or {}).get(mod)
            try:
                res = p._scanner.index_archive(arch)
                rec = engine.infer_record(res['xml'], res['names'], p._scanner._files(p._org.modsPath(), mod))[0]
                rec['archive'] = os.path.basename(arch)
            except Exception:                               # the download is gone
                rec = {'v': 1, 'steps': []}
        for g in p._scanner.prefs.get(mod, []):
            x = self._pref_group(rec, g)
            if g['picked']:
                shown = {c['option'].lower() for c in g['choices']}     # patches in the same group aren't on this page
                x['selected'] = g['picked'] + [s for s in x.get('selected') or [] if s.lower() not in shown]
                x.pop('unsure', None)
                if g.get('identical'):
                    x['identical'] = True
            elif g['how'] == 'unknown' or g['gtype'] in engine.SINGLE:
                x['selected'], x['unsure'] = [], True
        rec['source'] = 'resolved'
        return rec

    @staticmethod
    def _pref_group(rec, g):
        """Its place in the record, made if it isn't there"""
        steps = rec.setdefault('steps', [])
        st = next((x for x in steps if (x.get('name') or '').lower() == g['step'].lower()), None)
        if st is None:
            st = {'name': g['step'], 'groups': []}
            steps.append(st)
        x = next((x for x in st.setdefault('groups', []) if (x.get('name') or '').lower() == g['group'].lower()), None)
        if x is None:
            x = {'name': g['group'], 'selected': []}
            st['groups'].append(x)
        return x

    # NOTE: You say which option you picked. Only what the plugin remembers changes, and the page shows it right away.
    # More: docs/how-it-was-made/preferences.md#which-option-did-you-pick
    def _pref_say(self, r, v):
        g, rec = r['g'], self._pref_record(r['mod'])
        x = self._pref_group(rec, g)
        if x.get('selected') == [v] and not x.get('unsure'):        # it already says that
            self._p_ask = None
            return self._fill_pref_files()
        was = dict(x)
        x.clear()
        x.update(name=was.get('name') or g['group'], selected=[v], set_by_user=True, was=was)
        self._pref_keep(r, rec, x, tr('Set a choice by hand'))

    def _pref_undo(self):
        """Back to what it was before your last answer. It's kept with the answer, so this also works tomorrow."""
        r = self._pref_cur()
        if r is None:
            return
        if self._p_ask == self._pref_key(r):                        # you were still choosing
            self._p_ask = None
            return self._fill_pref_files()
        if not r['g'].get('undo'):
            return
        rec = self._pref_record(r['mod'])
        x = self._pref_group(rec, r['g'])
        was = x.get('was')
        if was:
            x.clear()
            x.update(was)
            self._pref_keep(r, rec, x, tr('Took back a choice you set by hand'))

    def _pref_keep(self, r, rec, x, title):
        """Saves it, and shows it at once"""
        mod, g, p = r['mod'], r['g'], self.p
        got = [] if x.get('unsure') else [c['option'] for c in g['choices'] if c['option'] in (x.get('selected') or [])]
        p._save_record(mod, rec)
        p._history.add(title, [tr('{mod}: {step} → {group}: {old} → {v} (record only, no files changed)', mod=mod, step=g['step'], group=g['group'],
                                  old=', '.join(g['picked']) or tr('unknown'), v=', '.join(got) or tr('unknown'))])
        self._p_ask, key = None, self._pref_key(r)
        new = {**g, 'picked': got, 'how': 'unknown' if x.get('unsure') else 'record', 'identical': bool(x.get('identical')), 'undo': bool(x.get('was')),
               'overridden': None, 'expected': None, 'winners': []}
        p._scanner.prefs[mod] = [new if o is g or (o['step'], o['group']) == key[1:] else o for o in p._scanner.prefs.get(mod, [])]
        self._fill_prefs()
        p._rescan_async(changed=[mod])

    def _pref_buttons(self):
        """Only the buttons that can do something, and the one that makes the most sense in orange"""
        r, f = self._pref_cur(), self._pf()
        g, st = (r['g'], r['st']) if r else ({}, None)
        text, ub = bool(f and f['actual'].lower().endswith(engine.CONFIG_EXTS)), g.get('used_by') or ''
        self.pb_conf.setVisible(bool(g.get('picked')))
        self.pb_set.setVisible(bool(r and g['gtype'] in engine.SINGLE and len(g['choices']) > 1 and not self._pref_asks(r)))
        self.pb_undo.setVisible(bool(g.get('undo') or r and self._p_ask == self._pref_key(r)))
        self.pb_change.setVisible(bool(self._pref_mod()))
        first = self.pb_conf if st in OVER else self.pb_change
        for b in (self.pb_undo, self.pb_conf, self.pb_set, self.pb_change):
            look.switch(b, 'main' if b is first else 'quiet')
        want = [b for b, on in zip(self.p_small, (text, text, f, f, ub == 'BodySlide', ub.endswith('physics'))) if on]
        for b in self.p_small:
            self.p_grid.removeWidget(b)
            b.setVisible(b in want)
        for i, b in enumerate(want):
            self.p_grid.addWidget(b, i // 2, i % 2, 1, 2 if i == len(want) - 1 and i % 2 == 0 else 1)
