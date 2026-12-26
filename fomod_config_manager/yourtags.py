"""The page "Tags you set": everything you tagged yourself, and a way to take it back."""
import html

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QSplitter, QTextBrowser, QTreeWidgetItem, QVBoxLayout, QWidget

from . import engine, look, tags
from .fomodpage import ui
from .lang import tr

ASK = tags.style('info')[1]                              # the color of "Please Define": that one asks for help too
TINTS = {'tag': '#4a2f5c', 'ignored': '#3a3a3d', 'label': '#5a4510'}


class YourTagsPage:
    """The part of the main window that is the "Tags you set" page."""

    def _build_yours(self):
        m = ui()
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(self._intro(tr('Everything <b>you tagged yourself</b>. Your tag always wins from the plugin\'s own, until you take it off.')))
        row = QHBoxLayout()
        row.addWidget(QLabel(tr('Search:')))
        self.y_search = self._search(lambda: self._fill_yours(), tr('mod, option, file or tag…'))
        row.addWidget(self.y_search, 1)
        lay.addLayout(row)
        self.yours = m.make_tree([tr('Option or file'), tr('Mod'), tr('Your tag')], chip_cols=(2,), stretch=(0, 1), name='yours', mins={2: 150})
        side = QWidget()
        sl = QVBoxLayout(side)
        sl.setContentsMargins(0, 0, 0, 0)
        self.y_text = QTextBrowser()
        sl.addWidget(self.y_text, 1)
        box = QFrame()                                          # why it helps to report them
        box.setObjectName('ask')
        box.setStyleSheet(f'QFrame#ask {{ border: 1px solid {ASK}; border-radius: 6px; }} QFrame#ask QLabel {{ border: none; background: transparent; }}')
        bl = QVBoxLayout(box)
        self.y_ask = QLabel()
        self.y_ask.setWordWrap(True)
        self.y_ask.linkActivated.connect(lambda _u: self._y_report(again=True))
        bl.addWidget(self.y_ask)
        sl.addWidget(box)
        self.y_report = QPushButton()
        self.y_report.setStyleSheet(f'QPushButton {{ background: {ASK}; color: #ffffff; border: 1px solid {ASK}; border-radius: 6px; font-weight: bold; padding: 6px 16px; min-height: 22px; }}'
                                    'QPushButton:hover, QPushButton:focus { border-color: #ffffff; } QPushButton:disabled { background: transparent; color: #8a8a8f; border-color: #55555a; }')
        self.y_report.clicked.connect(lambda: self._y_report())
        sl.addWidget(self.y_report)
        self.y_go = look.style(QPushButton(tr('Show it')), 'main')
        self.y_go.clicked.connect(lambda: self._y_show())
        self.y_off = QPushButton(tr('Take the tag off'))
        self.y_off.clicked.connect(lambda: self._y_take([x for x in (self._y_cur(),) if x]))
        sl.addWidget(self.y_go)
        sl.addWidget(self.y_off)
        side.setMinimumWidth(250)
        sp = QSplitter()
        for x, grow in ((self.yours, 1), (side, 0)):
            sp.addWidget(x)
            sp.setStretchFactor(sp.count() - 1, grow)
        sp.setSizes([700, 330])
        lay.addWidget(sp, 1)
        self.yours.currentItemChanged.connect(lambda c, p_: self._y_details())
        self.yours.itemDoubleClicked.connect(lambda it, c: self._y_show())
        tags.button_menu(self.yours, (self.y_go, self.y_off), lambda menu, lines: self._y_many(menu, lines))
        return w

    def _y_cur(self):
        it = self.yours.currentItem()
        x = it.data(0, ui().MOD_ROLE) if it is not None else None
        return x if isinstance(x, dict) else None

    # NOTE: Three places know about tags of yours: the tag you picked for an option, the options you ignore, and the labels on config
    # files. They're read again each time you open the page. Taking one off changes only that place.
    # More: docs/how-it-was-made/tags.md#tags-you-set
    def _y_rows(self):
        store, out = self.p._store, []
        by = {engine.override_key(r['installer'], r['group'], r['option']): r for r in self.p._rows}
        for k, v in store.overrides().items():
            r = by.get(k)
            mod, group, option = (r['installer'], r['group'], r['option']) if r else (k.split('|', 2) + ['', ''])[:3]
            out.append({'kind': 'tag', 'key': k, 'name': option, 'mod': mod, 'group': group, 'tag': v, 'row': r})
        rows = {(r['installer'].lower(), r['option'].lower()): r for r in self.p._rows}
        for mod, option, why in store.ignores():
            r = rows.get((mod, option))
            out.append({'kind': 'ignored', 'key': (mod, option), 'name': tr('every option') if option == '*' else r['option'] if r else option,
                        'mod': r['installer'] if r else mod, 'group': r['group'] if r else '', 'tag': 'skip', 'row': r, 'why': why})
        L = self._labels()
        files = {L.key(r): r for r in self.p._config_rows}
        for k, names in L.files.items():
            r = files.get(k)
            mod, _s, rel = k.partition('|')
            for n in names:
                if L.get(n):
                    out.append({'kind': 'label', 'key': k, 'name': r['rel'] if r else rel, 'mod': r['mod'] if r else mod, 'tag': n, 'row': r, 'color': L.get(n)['color']})
        try:                                                    # they're saved in lower case
            real = {n.lower(): n for n in self.p._org.modList().allModsByProfilePriority()}
        except Exception:
            real = {}
        for x in out:
            x['mod'] = real.get(x['mod'].lower(), x['mod'])
        return out

    @staticmethod
    def _y_name(x):
        return x['tag'] if x['kind'] == 'label' else tr('Needs patch') if x['tag'] == 'need' else engine.TAG_NAMES.get(x['tag'], x['tag'])

    def _y_style(self, x):
        from .installer import TAG_COLOUR
        if x['kind'] == 'label':
            return (x['tag'], *tags.bright(x['color']), '')
        k = {'need': 'todo', 'patch': 'done', 'unneeded': 'unneeded', 'skip': 'ignored', 'wait': 'wait', 'alt': 'alt'}.get(x['tag'])
        if k:
            return (self._y_name(x), *tags.style(k)[1:3], '')
        return (self._y_name(x), *TAG_COLOUR.get(x['tag'], tags.quiet(tags.GREY, .3)), '')

    def _fill_yours(self):
        m, t, q = ui(), self.yours, self.y_search.text().strip().lower()
        every = self._y_rows()
        rows = [x for x in every if not q or any(q in s.lower() for s in (x['name'], x['mod'], self._y_name(x), x.get('group', '')))]
        was = self._y_cur()
        was = was and (was['kind'], was['key'], was['tag'])
        with m.bulk(t):
            t.clear()
            pick = None
            for kind, text in (('tag', tr('Options you gave a tag')), ('ignored', tr('Options you ignore')), ('label', tr('Your labels on config files'))):
                some = sorted((x for x in rows if x['kind'] == kind), key=lambda x: (x['mod'].lower(), x['name'].lower()))
                if not some:
                    continue
                g = m.header_item(f'{text} ({len(some)})', TINTS[kind], cols=3)
                g.setData(0, m.GROUP_ROLE, ('yours', kind))
                t.addTopLevelItem(g)
                g.setExpanded(True)
                for x in some:
                    it = QTreeWidgetItem([x['name'], x['mod']])
                    it.setData(0, m.MOD_ROLE, x)
                    it.setToolTip(0, x['name'])
                    it.setToolTip(1, x['mod'])
                    m.set_chip(it, 2, self._y_style(x), '')
                    g.addChild(it)
                    if pick is None or (x['kind'], x['key'], x['tag']) == was:
                        pick = it
            if pick is not None:
                t.setCurrentItem(pick)
        QTimer.singleShot(0, lambda: t.currentItem() is not None and t.scrollToItem(t.currentItem()))
        self._y_count(len(every))
        self._y_details()
        self._y_asks()

    def _y_count(self, n=None):
        n = len(self._y_rows()) if n is None else n
        self.tabs.setTabText(self.TAB_YOURS, tr('Tags you set') + (f' ({n})' if n else ''))

    # NOTE: Asks to report the tags you changed, and says what that does. Only those: what you ignore, and your labels, say nothing about
    # the rules. It opens a page on GitHub that's filled in, and nothing is sent until you submit it there.
    # More: docs/how-it-was-made/wrong-tags.md#asking-for-it
    def _y_asks(self):
        new, sent = self.p._store.tag_reports()
        self.y_report.setEnabled(bool(new))
        self.y_report.setText(tr('Report your set tags ({n})', n=len(new)) if new else tr('Report your set tags'))
        why = tr('<p><b>Help make the tags better</b></p><p>Your tag only fixes it for <b>you</b>. When you report it, the rule behind it can be fixed for <b>everyone</b>, '
                 'and other mods that are written the same way get the right tag too.</p>')
        if new:
            text = why + tr('<p>It opens a page on GitHub that\'s already filled in: the mod, the option, what the plugin said and what you said. You can read and change '
                            'all of it. <b>Nothing is sent until you submit it there.</b> You need a free GitHub account. Your labels and what you ignore are <b>never</b> in it.</p>')
        elif sent:
            text = why + tr('<p><b style="color:#5fd47a">✓ You reported all of yours. Thank you!</b><br>Didn\'t submit the page? <a style="color:#e8a04a" href="again">Open it again</a></p>')
        else:
            text = why + tr('<p>Change a tag that\'s wrong, and you can report it here.</p>')
        self.y_ask.setText(text)

    def _y_report(self, again=False):
        from .installer import report_tags
        new, sent = self.p._store.tag_reports()
        if report_tags(self, sent if again else new):
            self.status.setText(tr('The report is open in your browser. It\'s on your clipboard too, in case the page is empty.'))
        self._y_asks()

    def _y_details(self):
        x, e = self._y_cur(), html.escape
        for b in (self.y_go, self.y_off):
            b.setEnabled(bool(x))
        if not x:
            self.y_text.setHtml(e(tr('Nothing here with that name.')) if self.y_search.text().strip() else
                                tr('<p><b>You haven\'t set any tags yet.</b></p><p>On the <b>FOMODs</b> page, right-click a tag to say it\'s wrong, or to ignore the option.</p>'
                                   '<p>On the <b>Config files</b> page, right-click a file to give it a label.</p>'))
            return
        grey = lambda s: f'<span style="color:#a9a9ad">{s}</span>'
        out = [f'<p><b>{e(x["name"])}</b><br>{grey(e(tr("in {mod}", mod=x["mod"])))}</p>', '<p>' + tr('Your tag: <b>{tag}</b>', tag=e(self._y_name(x))) + '</p>']
        r = x['row']
        if x['kind'] == 'tag' and r:
            was = r.get('auto_status', r['status'])
            out.append('<p>' + tr('Without it, the plugin would say: <b>{tag}</b>', tag=e(engine.TAG_NAMES.get(ui().STATUS_TAG.get(was, 'notpatch'), ''))) + '</p>')
        if x.get('why'):
            out.append('<p>' + tr('<b>Your reason:</b> {why}', why=e(x['why'])) + '</p>')
        if x.get('group'):
            out.append(f'<p>{grey(e(tr("Group in the installer: {group}", group=x["group"])))}</p>')
        if r is None:
            out.append(f'<p>{grey(e(tr("The mod is not installed right now, or it no longer has this. Your tag is kept in case it comes back.")))}</p>' if x['kind'] != 'label' or self.p._config_rows else '')
        self.y_text.setHtml(''.join(out))
        self.y_go.setEnabled(r is not None or x['kind'] == 'label')
        self.y_go.setText(tr('Show it on the Config files page') if x['kind'] == 'label' else tr('Show it on the FOMODs page'))
        self.y_off.setText(tr('Stop ignoring it') if x['kind'] == 'ignored' else tr('Take the label off') if x['kind'] == 'label' else tr('Let the plugin decide again'))

    def _y_show(self):
        x = self._y_cur()
        if not x:
            return
        if x['kind'] == 'label':
            self._cfg_select_file = x['name']
            self.show_configs_for(x['mod'])
        elif x['row']:
            self.show_fomod_option(x['row'])

    def _y_many(self, menu, lines):
        some = [x for x in (it.data(0, ui().MOD_ROLE) for it in lines) if isinstance(x, dict)]
        menu.add(tr('Take off {n} tags', n=len(some)), lambda: self._y_take(some))

    def _y_take(self, some):
        store, L, scan, said = self.p._store, self._labels(), [], []
        for x in some:
            said.append(f'{x["mod"]} · {x["name"]}: {self._y_name(x)}')
            if x['kind'] == 'label':
                L.files[x['key']] = [n for n in L.files.get(x['key'], []) if n != x['tag']]
                continue
            scan.append(x['mod'])
            if x['kind'] == 'ignored':
                store.remove_ignore(*x['key'])
            elif x['row']:
                self.give_tag(x['row'], None, scan=False)
            else:
                names = (x['key'].split('|', 2) + ['', ''])[:3]
                store.set_override(*names, None)
                store.queue_report(dict(zip(('mod', 'group', 'option'), names), yours=None))       # nothing to report any more
        if not said:
            return
        if any(x['kind'] == 'label' for x in some):
            self._labels_done()
        self.p._history.add(tr('You took off tags of yours'), said)
        self._fill_yours()
        if scan:
            self.p._rescan_async(changed=list(dict.fromkeys(scan)))
