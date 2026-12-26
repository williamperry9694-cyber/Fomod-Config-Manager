"""The FOMODs page: your mods on the left, the patches of the selected one in the middle, and what they mean on the right."""
import html
import os
import sys

from PyQt6.QtCore import QPoint, Qt, QTimer, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (QAbstractItemView, QHBoxLayout, QLabel, QMessageBox, QPushButton, QSplitter, QTextBrowser, QTreeWidgetItem,
                             QVBoxLayout, QWidget)

from . import engine, look, tags
from .lang import tr

HOW = 'https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/main/docs/how-it-was-made/fomods-tab.md#what-counts-as-a-patch'
GROUPS = (engine.STATUS_TODO, engine.STATUS_UNNEEDED, engine.STATUS_INFO, engine.STATUS_DONE, engine.STATUS_ALT, engine.STATUS_SETTING,
          engine.STATUS_WAIT, engine.STATUS_IGNORED)
TINT = {engine.STATUS_TODO: '#60e02b20', engine.STATUS_UNNEEDED: '#508e63c0', engine.STATUS_INFO: '#5aab49a6', engine.STATUS_DONE: '#305fd47a',
        engine.STATUS_ALT: '#308e63c0', engine.STATUS_SETTING: '#408a8a8a', engine.STATUS_WAIT: '#508a8a8a', engine.STATUS_IGNORED: '#408a8a8a'}
TIPS = {engine.STATUS_TODO: tags.rich('todo'), engine.STATUS_INFO: tags.rich('info'),
        engine.STATUS_UNNEEDED: tags.rich('unneeded'), engine.STATUS_DONE: tags.rich('done'), engine.STATUS_WAIT: tags.rich('wait'),
        engine.STATUS_IGNORED: tags.rich('ignored')}
MAX_FILES = 200


def ui():
    """The main module, with the parts all pages share. (It imports this one, so it's asked for when it's needed.)"""
    return sys.modules[__package__]


class FomodsPage:
    """The part of the main window that is the FOMODs page."""

    def _build_fomods(self):
        m = ui()
        fw = QWidget()
        fl = QVBoxLayout(fw)
        fl.addWidget(self._intro(tr('Every mod you installed with a FOMOD. The ones that <b>need something</b> are on top. <b>Double-click</b> one to open its installer.')))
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
        act = (engine.STATUS_TODO, engine.STATUS_INFO, engine.STATUS_UNNEEDED)
        tags.button(self.fopts, 2, m.CHIP_ROLE, self._fom_click, lambda it: (it.data(0, m.MOD_ROLE) or {}).get('status') in act)
        self.fmods.itemDoubleClicked.connect(self._fom_open)
        tags.button(self.fmods, 2, m.CHIP_ROLE, lambda it: self._fom_do(it.data(0, m.MOD_ROLE)))
        self.fopts.itemExpanded.connect(lambda it: self._fom_group(it, True))
        self.fopts.itemCollapsed.connect(lambda it: self._fom_group(it, False))

        side = QWidget()
        sl = QVBoxLayout(side)
        sl.setContentsMargins(0, 0, 0, 0)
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
        m, q = ui(), self.fsearch.text().strip().lower()
        by_mod = {}
        for r in self._patch_rows():
            by_mod.setdefault(r['installer'], []).append(r)
        mods = set(getattr(self.p._scanner, 'fomods', {}) or {}) | set(by_mod)
        entries, n_need = [], 0
        for mod in mods:
            rows = by_mod.get(mod, [])
            n = {k: 0 for k in GROUPS}
            for r in rows:
                n[r['status']] = n.get(r['status'], 0) + 1
            todo, extra = n[engine.STATUS_TODO], n[engine.STATUS_UNNEEDED]
            n_need += bool(todo or extra)
            if (q and q not in mod.lower() and not any(self._fom_hit(r, q) for r in rows)):
                continue
            e = {'key': mod, 'cols': [mod, ''], 'tip': mod}
            if todo or extra:
                lab, bg, fg, tip = m.STATUS_STYLE[engine.STATUS_TODO if todo else engine.STATUS_UNNEEDED]
                text = tr('{n} needed', n=todo) if todo else tr('{n} not needed', n=extra)
                e.update(section='need' if todo else 'extra', chips={2: (text, bg, fg, TIPS[engine.STATUS_TODO if todo else engine.STATUS_UNNEEDED])})
                pf = sorted({x for r in rows if r['status'] == engine.STATUS_TODO for x in r['triggers']})
                if pf:
                    e['tip'] += tr('\n\nNeeded patches are for:\n') + '\n'.join(f'• {x}' for x in pf)
            elif rows:
                e['section'] = 'rest'
                done, unclear = n[engine.STATUS_DONE], n[engine.STATUS_INFO]
                e['cols'][1] = (str(done) if done else tr('none')) + (tr(' · {n} to define', n=unclear) if unclear else '')
                e['tips'] = {2: tr('{n} patches installed', n=done) + (tr(', and {n} the plugin isn\'t sure about', n=unclear) if unclear else '')}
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
            it.setExpanded(bool(q) or self._open.get(it.data(0, m.GROUP_ROLE), True) or (cur is not None and cur.parent() is it))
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
        if k and not self._fom_filling and not self.fsearch.text().strip():
            self._open[k] = opened

    @staticmethod
    def _fom_hit(r, q):
        return q in r['option'].lower() or any(q in x.lower() for x in r['triggers'])

    def pick_fomod(self, mod):
        """Select a mod in the FOMODs list. If the first scan isn't done yet, it's picked when the list fills."""
        m = ui()
        self._want_mod = None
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

    def show_fomod_option(self, r):
        """The FOMODs page, at this option."""
        m = ui()
        self.tabs.setCurrentIndex(self.TAB_FOMODS)
        self._fopen[r['status']] = True
        if not self.pick_fomod(r['installer']):
            return
        self._fill_fom_opts()
        for it, _path in m._walk_items(self.fopts):
            if it.data(0, m.KEY_ROLE) == (r['installer'], r['group'], r['option']):
                self.fopts.setCurrentItem(it)
                self.fopts.scrollToItem(it, QAbstractItemView.ScrollHint.PositionAtCenter)

    # ---------------------------------------------------------------- middle: its options
    def _fom_group(self, it, opened):
        k = it.data(0, ui().GROUP_ROLE)
        if k and not self.fsearch.text().strip():
            self._fopen[k[1]] = opened

    # NOTE: The options in groups, by tag, with what needs you on top. A patch hub can have hundreds of patches for mods you don't
    # have. Those are in a closed group at the bottom, so you see the ones that matter.
    # More: docs/how-it-was-made/fomods-tab.md#the-page
    def _fill_fom_opts(self):
        m, mod, q = ui(), self._sel(self.fmods), self.fsearch.text().strip().lower()
        rows = [r for r in self._patch_rows() if r['installer'] == mod] if mod else []
        if q and mod and q not in mod.lower():
            rows = [r for r in rows if self._fom_hit(r, q)]
        by = {}
        for r in rows:
            by.setdefault(r['status'], []).append(r)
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
                    if k != engine.STATUS_SETTING:              # a choice, not a patch: it has no tag
                        m.set_chip(it, 2, m.STATUS_STYLE[m.shown_status(r)], TIPS.get(k))
                    it.setToolTip(0, r['option'])
                    if r['triggers']:
                        it.setToolTip(1, tr('Patch for:\n') + '\n'.join(f'• {x}' for x in r['triggers']))
                    items.append(it)
                    if key == keep:
                        pick = it
                g.addChildren(items)
                t.addTopLevelItem(g)
                g.setFirstColumnSpanned(True)
                g.setExpanded(bool(q) or self._fopen.get(k, True))
                if first is None and g.isExpanded():
                    first = items[0]
            if pick is not None and not pick.parent().isExpanded():
                pick = None
            if pick is not None or first is not None:
                t.setCurrentItem(pick or first)
        self._fom_details()

    DEFINE = (('need', tr('I need it')), ('skip', tr('I don\'t need it')), ('setting', tr('It\'s not a patch')))

    def _fom_open(self, it, col):
        """A double click on a mod opens its installer, like Reinstall. Not on the star or on a tag: those have a click of their own."""
        mod = it.data(0, ui().MOD_ROLE)
        if isinstance(mod, str) and col != 0 and not (col == 2 and it.data(2, ui().CHIP_ROLE)):
            QTimer.singleShot(0, lambda: self.p.reinstall(mod))         # after the click: the installer waits for you

    def _fom_do(self, mod):
        """The tag of a mod: install what it needs, or take out what's left over. Both ask first."""
        mine = {r['status'] for r in self.p._rows if r['installer'] == mod}
        if engine.STATUS_TODO in mine:
            self.p.install_needed(mod)
        elif engine.STATUS_UNNEEDED in mine:
            self.p.remove_unneeded(mod)

    def _fom_click(self, it):
        """A click on a tag: "Please Define" asks right there, the others do what they say."""
        r = it.data(0, ui().MOD_ROLE)
        if r['status'] != engine.STATUS_INFO:
            return self._fom_do(r['installer'])
        menu = tags.Menu(self)
        self._define_part(menu, r)
        menu.show_at(self.fopts, self.fopts.visualItemRect(it).bottomLeft() + QPoint(self.fopts.columnViewportPosition(2), 0))

    def _define_part(self, menu, r):
        menu.addAction(tr('Do you need this one?')).setEnabled(False)
        for v, x in self.DEFINE:
            menu.add(x, lambda v=v: self.define(r, v))

    WRONG = {engine.STATUS_TODO: (('patch', tr('I already have it')), ('setting', tr('It\'s not a patch'))),
             engine.STATUS_UNNEEDED: (('patch', tr('I still need it')), ('setting', tr('It\'s not a patch'))),
             engine.STATUS_WAIT: (('need', tr('I have this mod')), ('setting', tr('It\'s not a patch'))),
             engine.STATUS_DONE: (('unneeded', tr('I don\'t need it any more')), ('setting', tr('It\'s not a patch')))}

    # NOTE: A right-click on a tag is about that tag: do what it asks for, or say that it's wrong. The answers that fit are on top.
    # The list of all tags is one step further, because few people need it. Next to the tag, the menu is about the option.
    # More: docs/how-it-was-made/window.md#right-click
    def _opt_row_menu(self, tree, pos, item=None):
        """item: only its "The tag is wrong" part, for the link in the panel"""
        from . import installer as ins
        m = ui()
        it = item or tree.itemAt(pos)
        r = it.data(0, m.MOD_ROLE) if it is not None else None
        if not isinstance(r, dict):
            return
        menu, mod, st = tags.Menu(self), r['installer'], r['status']
        many = [x for x in (y.data(0, m.MOD_ROLE) for y in tree.selectedItems()) if isinstance(x, dict)]
        if item is None and len(many) > 1 and r in many:
            self._many_part(menu, many)
            return menu.show_at(tree, pos)
        if item is not None:
            self._wrong_part(menu, menu, r)
            return menu.show_at(tree, pos)
        on_tag = tags.chip_at(tree, pos, 2, m.CHIP_ROLE) is not None
        if st == engine.STATUS_INFO and on_tag:
            self._define_part(menu, r)
        self._do_part(menu, mod, st)
        if st == engine.STATUS_WAIT:
            menu.acts.update({a: (lambda p=p: ins.open_find(p)) for a, p in ins.add_find_actions(menu, r.get('missing') or []).items()})
        if st == engine.STATUS_IGNORED:
            menu.add(tr('Stop ignoring it'), lambda: self._unignore([r]))
        elif st == engine.STATUS_TODO or st == engine.STATUS_INFO and not on_tag:
            menu.add(tr('Ignore it'), lambda: self._ignore_keys({it.data(0, m.KEY_ROLE)}))
        if not menu.isEmpty():
            menu.addSeparator()
        if on_tag or not it.data(2, m.CHIP_ROLE):
            sub = menu.addMenu(tr('All tags') if st == engine.STATUS_INFO else tr('The tag is wrong') if on_tag else tr('Give it a tag'))
            self._wrong_part(menu, sub, r)
        if on_tag:
            menu.add(tr('How tags are picked'), lambda: QDesktopServices.openUrl(QUrl(HOW)))
        else:
            menu.add(tr('Run its installer again…'), lambda: self.p.reinstall(mod))
            url = self.mod_url(mod)
            if url:
                menu.add(tr('Open its Nexus page'), lambda: QDesktopServices.openUrl(QUrl(url)))
        menu.show_at(tree, pos)

    def _many_part(self, menu, rows):
        """Several selected options"""
        from . import installer as ins

        def give(v):
            for r in rows:
                self.give_tag(r, v, scan=False)
            self.p._rescan_async(changed=list(dict.fromkeys(r['installer'] for r in rows)))
        off = [r for r in rows if r['status'] == engine.STATUS_IGNORED]
        on = [r for r in rows if r['status'] != engine.STATUS_IGNORED]
        if on:
            menu.add(tr('Ignore {n} options', n=len(on)), lambda: self._ignore_keys({(r['installer'], r['group'], r['option']) for r in on}))
        if off:
            menu.add(tr('Stop ignoring {n} options', n=len(off)), lambda: self._unignore(off))
        sub = menu.addMenu(tr('Give {n} options a tag', n=len(rows)))
        menu.acts.update({a: (lambda v=v: give(v)) for a, v in ins.fill_tag_menu(sub, None).items()})
        sub.addSeparator()
        menu.add(tr('Let the plugin decide again'), lambda: give(None), sub)

    def _do_part(self, menu, mod, st):
        """What the tag asks for: put the patches in, or take them out"""
        n = sum(r['installer'] == mod and r['status'] == st for r in self.p._rows)
        if st == engine.STATUS_TODO:
            menu.add(tr('Install the needed patch') if n == 1 else tr('Install {n} needed patches', n=n), lambda: self.p.install_needed(mod))
        elif st == engine.STATUS_UNNEEDED:
            menu.add(tr('Remove the unneeded patch') if n == 1 else tr('Remove {n} unneeded patches', n=n), lambda: self.p.remove_unneeded(mod))

    def _wrong_part(self, menu, to, r):
        """What it should be instead: the likely answers, all the tags, and back to the plugin's own pick"""
        from . import community, installer as ins
        m, key, st = ui(), (r['installer'], r['group'], r['option']), r['status']
        page = community.page_of(engine.read_meta(os.path.join(self.p._org.modsPath(), key[0]))['general'])
        got, by = self.p._store.community.get(*key, page)
        mine = got if by == 'you' else None
        first = r.get('auto_status', st)
        auto = self.p._store.community.community(page, *key[1:]) or ('covered' if first == engine.STATUS_ALT and r.get('covered_by') else m.STATUS_TAG.get(first, 'notpatch'))
        cur = got or auto
        if cur == 'patch' and st == engine.STATUS_TODO:
            cur = 'need'

        def give(v):
            if v != cur and (mine or v != auto):
                self.give_tag(r, v, auto, page)
        likely = self.WRONG.get(st, ())
        for v, x in likely:
            menu.add(x, lambda v=v: give(v), to)
        every = to
        if likely:
            to.addSeparator()
            every = to.addMenu(tr('All tags'))
        menu.acts.update({a: (lambda v=v: give(v)) for a, v in ins.fill_tag_menu(every, cur, auto, bool(mine)).items()})
        if mine:
            to.addSeparator()
            menu.add(tr('Let the plugin decide again'), lambda: self.give_tag(r, None, auto, page), to)

    def _unignore(self, rows):
        for r in rows:
            if self.p._store.remove_ignore(r['installer'], r['option']):
                self.p._history.add(tr('Not ignored any more'), [f'{r["installer"]} · "{r["option"]}"'])
            else:                                               # ignored with a tag, not with the list
                self.give_tag(r, None, scan=False)
        self.refresh(rescan=True)

    def _fom_mod_menu(self, mod, pos):
        """Right-click on "1 needed" next to a mod"""
        menu, have = tags.Menu(self), {r['status'] for r in self.p._rows if r['installer'] == mod}
        for st in (engine.STATUS_TODO, engine.STATUS_UNNEEDED):
            if st in have:
                self._do_part(menu, mod, st)
        menu.show_at(self.fmods, pos)

    def _define_html(self, r):
        """In the panel: the answers to pick from. The buttons under them only work once you picked one."""
        key = (r['installer'], r['group'], r['option'])
        got = self._define_pick[1] if getattr(self, '_define_pick', (None, None))[0] == key else None
        answers = ' &nbsp; '.join(f'<a href="define:{v}" style="text-decoration:none; color:{"#ffffff" if v == got else "#e8a04a"}">{"●" if v == got else "○"}&nbsp;<b>{x.replace(" ", "&nbsp;")}</b></a>'
                                  for v, x in self.DEFINE)

        def button(href, text, color):
            text = '&nbsp;' * 4 + text.replace(' ', '&nbsp;') + '&nbsp;' * 4
            return f'<td bgcolor="{color if got else "#3c3c40"}" style="padding:6px 0px">' + (
                f'<a href="{href}" style="text-decoration:none; color:#ffffff"><b>{text}</b></a>' if got else f'<span style="color:#8a8a8f"><b>{text}</b></span>') + '</td>'
        return (f'<p>{answers}</p><table cellspacing="0" cellpadding="0" style="margin-top:8px; margin-bottom:4px"><tr>' + button('set', tr('Set'), look.accent()) + '<td>&nbsp;&nbsp;</td>'
                + button('setreport', tr('Set and report'), tags.style('info')[1]) + '</tr></table>'
                + '<p style="color:#9b9b9b">' + (tr('Reporting opens a page on GitHub that\'s filled in. It helps the plugin get this right for everyone.') if got else tr('Pick an answer first.')) + '</p>')

    def _define_set(self, r, report):
        key = (r['installer'], r['group'], r['option'])
        pick, self._define_pick = getattr(self, '_define_pick', (None, None)), (None, None)
        if pick[0] != key:
            return
        self.give_tag(r, pick[1])
        if report:
            from .installer import report_tags
            k = engine.override_key(*key)
            report_tags(self, [x for x in self.p._store.pending_reports() if engine.override_key(x['mod'], x['group'], x['option']) == k])

    # NOTE: You say what an unclear option is. It's remembered right away, and then you can report it with one click, so the plugin
    # gets it right for everyone. In the panel it's one step: "Set", or "Set and report". Only this option is reported then.
    # More: docs/how-it-was-made/tags.md#please-define
    def define(self, r, what):
        self.give_tag(r, what)
        box = QMessageBox(QMessageBox.Icon.Question, tr('Please Define'), tr('Saved. It won\'t ask about this one again.\n\nReport it too? Then the plugin gets it right for everyone. '
                          'It opens a page on GitHub with everything filled in, and you decide if you send it.'), parent=self)
        yes = box.addButton(tr('Report it'), QMessageBox.ButtonRole.AcceptRole)
        box.addButton(tr('Not now'), QMessageBox.ButtonRole.RejectRole)
        box.exec()
        if box.clickedButton() is yes:
            from .installer import report_tags
            report_tags(self)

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
        head = {engine.STATUS_TODO: ('#ff7b72', tr('You need this patch.')), engine.STATUS_UNNEEDED: ('#b48be0', tr('You don\'t need this patch any more.')),
                engine.STATUS_INFO: ('#e58be0', tr('The plugin isn\'t sure about this one. What is it?')), engine.STATUS_DONE: ('#6fd083', tr('Installed.')),
                engine.STATUS_WAIT: ('#c4c4c8', tr('You don\'t need this yet.')), 'covered': ('#c3d47a', tr('Already covered.')),
                engine.STATUS_ALT: ('#a9bed2', tr('You picked another option here.')), engine.STATUS_SETTING: ('#b3c0cd', tr('Your own choice, not a patch.')),
                engine.STATUS_IGNORED: ('#cbbfb1', tr('You told the plugin to ignore this one.'))}[k]
        t = [f'<p><b>{e(r["option"])}</b><br>' + grey.format(tr('in {mod}', mod=e(r['installer']))) + '</p>',
             f'<p><b style="color:{head[0]}">{head[1]}</b><br>{e(m.why_text(r))}</p>']
        if k == engine.STATUS_INFO:
            t.append(self._define_html(r))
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
        links = [('tag', tr('Change the tag')), ('report', tr('Report it'))] + ([('skip', tr('Ignore it'))] if k != engine.STATUS_IGNORED else []) + [('how', tr('How tags are picked'))]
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
        elif a.startswith('define:') and r:
            self._define_pick = ((r['installer'], r['group'], r['option']), a[7:])
            self._fom_details()
        elif a in ('set', 'setreport') and r:
            self._define_set(r, a == 'setreport')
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
