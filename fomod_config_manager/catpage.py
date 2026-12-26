"""The page "Categories": which category each mod has in MO2, what you changed yourself, and a report with only those changes."""
import html
import json
import os
import time

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QSplitter, QTextBrowser, QTreeWidgetItem, QVBoxLayout, QWidget

from . import engine, look, tags, updates
from .fomodpage import ui
from .lang import tr
from .yourtags import ASK

TINTS = {'mine': '#4a2f5c', 'none': '#5a4510', 'rest': '#3a3a3d'}


# NOTE: MO2 doesn't say who gave a mod its category. So the plugin writes down what a mod had before you changed it here. That's what
# "Put it back" and the report need. What you change in MO2's own window isn't in here.
# More: docs/how-it-was-made/categories.md#what-you-changed
class Changes:
    """<data>/category changes - <instance>.json: {mod (lower): {'mod', 'was': [names], 'time', 'sent': [names] or None}}"""

    def __init__(self, data, inst):
        self.path, self.items = os.path.join(data, f'category changes - {inst}.json'), {}
        try:
            with open(self.path, encoding='utf-8') as f:
                self.items = {str(k): {'mod': str(v['mod']), 'was': [str(x) for x in v['was']], 'time': str(v.get('time', '')), 'sent': v.get('sent')} for k, v in json.load(f).items()}
        except (OSError, ValueError, AttributeError, TypeError, KeyError):
            pass

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path + '.tmp', 'w', encoding='utf-8') as f:
            json.dump(self.items, f, ensure_ascii=False, indent=1)
        os.replace(self.path + '.tmp', self.path)
        engine.act('write', self.path, 'The categories you changed')

    def note(self, mod, was, now):
        """You changed it from was to now"""
        x = self.items.setdefault(mod.lower(), {'mod': mod, 'was': sorted(was), 'time': '', 'sent': None})
        x['time'] = time.strftime('%Y-%m-%d %H:%M')
        if sorted(now) == sorted(x['was']):             # back to how it was
            self.items.pop(mod.lower())


class CategoryPage:
    """The part of the main window that is the "Categories" page."""

    def _build_cats(self):
        m = ui()
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(self._intro(tr('The <b>MO2 category</b> of every mod. Right-click a mod to change it, or several at once. A mod can have <b>up to 3</b>. MO2 always shows the same.')))
        row = QHBoxLayout()
        row.addWidget(QLabel(tr('Search:')))
        self.c_search = self._search(lambda: self._fill_cats(), tr('mod or category…'))
        row.addWidget(self.c_search, 1)
        lay.addLayout(row)
        self.cats = m.make_tree([tr('Mod'), tr('On Nexus'), tr('Category')], stretch=(0,), name='cats', mins={1: 150, 2: 320})
        self.cats.setItemDelegateForColumn(2, tags.TagDelegate(self.cats))
        side = QWidget()
        sl = QVBoxLayout(side)
        sl.setContentsMargins(0, 0, 0, 0)
        self.c_text = QTextBrowser()
        sl.addWidget(self.c_text, 1)
        box = QFrame()
        box.setObjectName('ask')
        box.setStyleSheet(f'QFrame#ask {{ border: 1px solid {ASK}; border-radius: 6px; }} QFrame#ask QLabel {{ border: none; background: transparent; }}')
        bl = QVBoxLayout(box)
        self.c_ask = QLabel()
        self.c_ask.setWordWrap(True)
        self.c_ask.linkActivated.connect(lambda _u: self._c_report(again=True))
        bl.addWidget(self.c_ask)
        sl.addWidget(box)
        self.c_report = QPushButton()
        self.c_report.setStyleSheet(self.y_report.styleSheet())
        self.c_report.clicked.connect(lambda: self._c_report())
        sl.addWidget(self.c_report)
        self.c_pick = look.style(QPushButton(tr('Change the category…')), 'main')
        self.c_pick.clicked.connect(self._c_choose)
        self.c_back = QPushButton()
        self.c_back.clicked.connect(self._c_other)
        self.c_show = QPushButton(tr('Show it on the Mods page'))
        self.c_show.clicked.connect(lambda: self._c_cur() and self.show_in_mods(self._c_cur()['mod']))
        for b in (self.c_pick, self.c_back, self.c_show):
            sl.addWidget(b)
        side.setMinimumWidth(250)
        sp = QSplitter()
        for x, grow in ((self.cats, 1), (side, 0)):
            sp.addWidget(x)
            sp.setStretchFactor(sp.count() - 1, grow)
        sp.setSizes([700, 330])
        lay.addWidget(sp, 1)
        self.c_note = QLabel()
        self.c_note.linkActivated.connect(self._cat_link)
        lay.addWidget(self.c_note)
        self.cats.currentItemChanged.connect(lambda c, p_: self._c_details())
        self.cats.itemSelectionChanged.connect(self._c_buttons)
        self.cats.itemDoubleClicked.connect(lambda it, c: self._c_cur() and self._c_choose())
        self.cats.setContextMenuPolicy(ui().Qt.ContextMenuPolicy.CustomContextMenu)
        self.cats.customContextMenuRequested.connect(self._c_menu)
        self._c_done = None
        return w

    def _c_changes(self):
        data, _hist, inst = self.p._paths()
        if self._c_done is None or self._c_done.path != os.path.join(data, f'category changes - {inst}.json'):
            self._c_done = Changes(data, inst)
        return self._c_done

    def _c_noted(self, before):
        """You changed these: {mod: what it had}. MO2 says what they have now."""
        if not before:
            return
        ch = self._c_changes()
        for mod, was in before.items():
            ch.note(mod, was, self._cats_of(mod))
        try:
            ch.save()
        except OSError as e:
            self.status.setText(tr('It couldn\'t be saved: {e}', e=e))
        self._c_count()

    def _c_rows(self):
        self._read_cats()
        ch, out = self._c_changes().items, []
        have = {n for _i, n, _up in self._cats.list}
        for mod, now in self._mod_cats.items():
            g = updates.ini(os.path.join(self.p._org.modsPath(), mod, 'meta.ini')).get('general', {})
            c = ch.get(mod.lower())
            if c and sorted(c['was']) == sorted(now):   # put back in MO2 itself
                c = None
            says = self._cat_says(g)
            out.append({'mod': mod, 'now': now, 'change': c, 'says': says if says in have else '', 'nexus': g.get('nexuscategory', ''), 'page': g.get('modid', ''),
                        'kind': 'mine' if c else 'rest' if now else 'none'})
        return out

    def _fill_cats(self):
        m, t, q = ui(), self.cats, self.c_search.text().strip().lower()
        every = self._c_list = self._c_rows()
        rows = [x for x in every if not q or any(q in s.lower() for s in (x['mod'], x['says'], *x['now']))]
        cur = self._c_cur()
        was, picked = cur and cur['mod'], {it.text(0) for it in t.selectedItems()}
        opened = getattr(self, '_c_open', {})
        for i in range(t.topLevelItemCount()):
            g = t.topLevelItem(i)
            if not getattr(self, '_c_found', False):    # a search opens all of them
                opened[g.data(0, m.GROUP_ROLE)[1]] = g.isExpanded()
        self._c_open, self._c_found = opened, bool(q)
        with m.bulk(t, keep_current=False):
            t.clear()
            pick = first = None
            for kind, text in (('mine', tr('Categories you changed')), ('none', tr('No category')), ('rest', tr('All the others'))):
                some = sorted((x for x in rows if x['kind'] == kind), key=lambda x: x['mod'].lower())
                if not some:
                    continue
                g = m.header_item(f'{text} ({len(some)})', TINTS[kind], cols=3)
                g.setData(0, m.GROUP_ROLE, ('cats', kind))
                t.addTopLevelItem(g)
                g.setExpanded(bool(q) or opened.get(kind, True))
                for x in some:
                    it = QTreeWidgetItem([x['mod'], x['says'] or tr('not known')])
                    it.setData(0, m.MOD_ROLE, x)
                    it.setData(2, tags.TAGS_ROLE, [tags.category(n) for n in x['now']])
                    it.setToolTip(0, x['mod'])
                    if not x['says']:
                        it.setForeground(1, ui().QBrush(ui().QColor('#8a8a8f')))
                    g.addChild(it)
                    first = first or it
                    if x['mod'] == was:
                        pick = it
            if pick or first:
                t.setCurrentItem(pick or first)
                for it, _path in m._walk_items(t):
                    if pick and it.text(0) in picked and it.data(0, m.MOD_ROLE):
                        it.setSelected(True)

        def there():
            it = t.currentItem()
            if it is not None and it.parent() is t.topLevelItem(0) and it.parent().indexOfChild(it) == 0:
                t.scrollToTop()                         # with the heading above it
            elif it is not None:
                t.scrollToItem(it)
        QTimer.singleShot(0, there)
        self._c_count()
        bare = sum(not x['now'] for x in every)
        can = any(not x['now'] and x['says'] for x in every)
        self.c_note.setText(tr('{n} mods', n=len(every)) + (tr(' · {n} without a category', n=bare) if bare else '') + (' · <a style="color:#e8a04a" href="fill">' + tr('Fill them in…') + '</a>' if can else '')
                            + (' · <a style="color:#e8a04a" href="undo">' + tr('Undo') + '</a>' if self._cat_given else ''))
        self._c_details()
        self._c_asks()

    def _c_count(self):
        n = len(self._c_changes().items)
        self.tabs.setTabText(self.TAB_CATS, tr('Categories') + (f' ({n})' if n else ''))

    def _c_cur(self):
        it = self.cats.currentItem()
        x = it.data(0, ui().MOD_ROLE) if it is not None else None
        return x if isinstance(x, dict) else None

    def _c_some(self):
        return [x for x in (it.data(0, ui().MOD_ROLE) for it in self.cats.selectedItems()) if isinstance(x, dict)]

    # ---- the right side
    def _c_details(self):
        x, e = self._c_cur(), html.escape
        if not x:
            self.c_text.setHtml(e(tr('Nothing here with that name.')) if self.c_search.text().strip() else '')
            return self._c_buttons()
        names = lambda a: e(', '.join(a)) or tr('none')
        out = [f'<p><b>{e(x["mod"])}</b></p>', '<p>' + (tr('Its category: <b>{name}</b>', name=names(x['now'])) if len(x['now']) < 2 else tr('Its categories: <b>{name}</b>', name=names(x['now']))) + '</p>']
        if x['change']:
            out.append('<p>' + tr('Before you changed it: <b>{name}</b>', name=names(x['change']['was'])) + '</p>')
        out.append('<p>' + (tr('On Nexus: <b>{name}</b>', name=e(x['says'])) if x['says'] else tr('MO2 doesn\'t know its category on Nexus.')) + '</p>')
        if x['change'] and x['change']['sent'] is not None and sorted(x['change']['sent']) == sorted(x['now']):
            out.append('<p style="color:#6fd083">' + tr('✓ Reported') + '</p>')
        self.c_text.setHtml(''.join(out))
        self._c_buttons()

    def _c_buttons(self):
        some = self._c_some()
        self.c_pick.setEnabled(bool(some))
        self.c_pick.setText(tr('Change the category…') if len(some) < 2 else tr('Change the category of {n} mods…', n=len(some)))
        back, says = [x for x in some if x['change']], [x for x in some if not x['now'] and x['says']]
        self.c_back.setVisible(bool(back or says))
        self.c_back.setText((tr('Put it back') if len(back) == 1 else tr('Put {n} back', n=len(back))) if back else
                            tr('Use the one from Nexus') if len(says) < 2 else tr('Use the ones from Nexus ({n})', n=len(says)))
        self.c_show.setEnabled(len(some) == 1)

    # NOTE: The report has only categories in it: the mod, what Nexus says, what the plugin would fill in, and what you made of it. Tags
    # have a report of their own on "Tags you set". Nothing is sent until you submit it on GitHub.
    # More: docs/how-it-was-made/categories.md#the-report
    def _c_reports(self):
        """(waiting, sent before): what you changed, if the plugin would have filled in something else"""
        new, sent = [], []
        for x in getattr(self, '_c_list', None) or []:
            if x['change'] and x['now'] and x['now'] != [x['says']]:
                (sent if x['change']['sent'] is not None and sorted(x['change']['sent']) == sorted(x['now']) else new).append(x)
        return new, sent

    def _c_asks(self):
        new, sent = self._c_reports()
        self.c_report.setEnabled(bool(new))
        self.c_report.setText(tr('Report your category changes ({n})', n=len(new)) if new else tr('Report your category changes'))
        why = tr('<p><b>Help make the categories better</b></p><p>Your change only counts for <b>you</b>. When you report it, the plugin can fill in the right one for <b>everyone</b>.</p>')
        if new:
            text = why + tr('<p>It opens a page on GitHub that\'s already filled in, with <b>only the categories</b> you changed. You can read and change all of it. '
                            '<b>Nothing is sent until you submit it there.</b> You need a free GitHub account.</p>')
        elif sent:
            text = why + tr('<p><b style="color:#5fd47a">✓ You reported all of yours. Thank you!</b><br>Didn\'t submit the page? <a style="color:#e8a04a" href="again">Open it again</a></p>')
        else:
            text = why + tr('<p>Change a category that\'s wrong, and you can report it here.</p>')
        self.c_ask.setText(text)

    def _c_report(self, again=False):
        from .installer import open_report
        new, sent = self._c_reports()
        some = sent if again else new
        if not some:
            return
        cell = lambda s: str(s).replace('|', '/').replace('\n', ' ').strip() or '—'
        lines = [f'Category changes from Fomod & Config Manager {".".join(map(str, ui().VERSION))}', '', '| Mod | Nexus | Category number on Nexus | Plugin says | Should be |', '|---|---|---|---|---|']
        lines += [f'| {cell(x["mod"])} | {cell(x["page"])} | {cell(x["nexus"])} | {cell(x["says"])} | {cell(", ".join(x["now"]))} |' for x in some]
        lines += ['', '**Anything to add:** ', '']
        open_report(f'Category changes: {some[0]["mod"]} → {", ".join(some[0]["now"])}' if len(some) == 1 else f'Category changes: {len(some)} mods', '\n'.join(lines), 'category')
        ch = self._c_changes()
        for x in some:
            ch.items[x['mod'].lower()]['sent'] = sorted(x['now'])
        ch.save()
        self.status.setText(tr('The report is open in your browser. It\'s on your clipboard too, in case the page is empty.'))
        self._fill_cats()

    # ---- changing them
    def _c_choose(self):
        """The list of categories, for the selected mods"""
        some = [x['mod'] for x in self._c_some()]
        if some:
            menu = tags.Menu(self)
            self._cat_menu(menu, menu.add, some)
            menu.show_at(self.cats, self.cats.viewport().mapFromGlobal(self.c_pick.mapToGlobal(self.c_pick.rect().bottomLeft())))

    def _c_menu(self, pos):
        it = self.cats.itemAt(pos)
        if it is None or not isinstance(it.data(0, ui().MOD_ROLE), dict):
            return
        if not it.isSelected():
            self.cats.setCurrentItem(it)
        menu = tags.Menu(self)
        self._cat_menu(menu.addMenu(tr('Category')), menu.add, [x['mod'] for x in self._c_some()])
        for b in (self.c_back, self.c_show):
            if not b.isHidden() and b.isEnabled():
                menu.add(b.text(), b.click)
        menu.show_at(self.cats, pos)

    def _c_other(self):
        """Put back what you changed, or take the category Nexus has"""
        some = self._c_some()
        back = [x for x in some if x['change']]
        if not back:
            by = {}
            for x in some:
                if not x['now'] and x['says']:
                    by.setdefault(x['says'], []).append(x['mod'])
            return self._cat_give(by, True)
        ml, bad, said = self.p._org.modList(), '', []
        for x in back:
            was = x['change']['was']
            try:
                mod = ml.getMod(x['mod'])
                for n in x['now']:
                    if n not in was:
                        mod.removeCategory(n)
                for n in was:
                    if n not in x['now']:
                        mod.addCategory(n)
                self._c_changes().items.pop(x['mod'].lower(), None)
                said.append(f'{x["mod"]}: {", ".join(x["now"]) or "—"} → {", ".join(was) or "—"}')
            except Exception as e:
                bad = str(e)
        if said:
            self._c_changes().save()
            self.p._history.add(tr('Put back the category of {n} mods', n=len(said)), said)
        if bad:
            ui().QMessageBox.warning(self, tr('Categories'), tr('MO2 didn\'t change it: {e}', e=html.escape(bad)))
        self._cats_changed()

    def _cats_changed(self):
        self._mods_changed()
        if self.tabs.currentIndex() == self.TAB_CATS:
            self._fill_cats()
        else:
            self._c_count()
