"""The panel next to the list on the Mods page: what a tag is about, and what you can do about it, without leaving the page."""
import html
import os

from PyQt6.QtCore import QPoint, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QTextBrowser, QVBoxLayout, QWidget

from . import engine, loadorder, look, tags
from .fomodpage import ui
from .lang import tr

CONFIGS = ('replaced', 'edited')
STATUS = {'info': engine.STATUS_INFO, 'todo': engine.STATUS_TODO, 'unneeded': engine.STATUS_UNNEEDED}


# NOTE: One panel for every tag. A mod can have several things with the same tag: then you get them one after the other. The text and
# the answers are the same as on the page the tag comes from.
# More: docs/how-it-was-made/mods-page.md#the-panel
UI_STATE = lambda: ui().UI_STATE


class AskPanel(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self.mod, self.at, self.done, self.kind = win, None, None, set(), None
        self.loan, self._home, self._put = None, None, None     # a panel from another page, where it belongs, and what it shows
        lay = self.lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 0, 0, 0)
        row = QHBoxLayout()
        self.head = QLabel()
        self.head.setWordWrap(True)
        self.head.linkActivated.connect(lambda _u: self.win._tag_page(self.mod, self.kind))
        row.addWidget(self.head, 1)
        self.b_back = self._small('‹', tr('The one before'), lambda: self.step(-1))
        self.b_next = self._small('›', tr('The next one'), lambda: self.step(1))
        self.b_close = self._small('✕', tr('Close this panel'), self.shut)
        for b in (self.b_back, self.b_next, self.b_close):
            row.addWidget(b)
        lay.addLayout(row)
        self.text = QTextBrowser()
        self.text.setOpenLinks(False)
        self.text.document().setDefaultStyleSheet('a { color: #e8a04a; }')
        self.text.anchorClicked.connect(self._link)
        lay.addWidget(self.text, 1)
        self.buttons, self._do = [], [None] * 3
        for i in range(3):
            b = look.style(QPushButton(), 'quiet' if i else 'main')
            b.clicked.connect(lambda _=False, i=i: self._do[i] and self._do[i]())
            b.hide()
            lay.addWidget(b)
            self.buttons.append(b)
        self.setMinimumWidth(300)
        self.hide()

    @staticmethod
    def _small(text, tip, do):
        b = QPushButton(text)
        b.setStyleSheet('QPushButton { padding: 0; min-height: 24px; max-height: 24px; min-width: 26px; max-width: 26px; color: #ffffff; background: transparent; border: 1px solid #6a6a6a; border-radius: 4px; }'
                        'QPushButton:hover, QPushButton:focus { border-color: #ffffff; } QPushButton:disabled { border-color: transparent; }')
        b.setToolTip(tip)
        b.clicked.connect(lambda: do())
        return b

    # ---- what there is
    def key(self, r):
        if 'installer' in r:
            return r['installer'], r['group'], r['option']
        if 'rel' in r:
            return 'file', os.path.normcase(r['path'])
        if 'kind' in r:
            return 'check', r['kind'], r['mod'], str(r.get('data')), r['detail']
        return ('update', r['mod']) if 'fid' in r else ('plugin', r.get('name'))

    def waiting(self, mod=None, kind='info'):
        """Everything with this tag. An answered "Please Define" is off this list right away, before the scan is done."""
        w, one = self.win, lambda r: mod in (None, r['mod'])
        if kind in STATUS:
            return [r for r in w.p._rows if r['status'] == STATUS[kind] and mod in (None, r['installer']) and not (kind == 'info' and self.key(r) in self.done)]
        if kind == 'update':
            from . import updates
            return [r for r in getattr(w, '_upd_rows', None) or [] if one(r) and r.get('shown') in updates.TO_LOOK_AT]
        if kind == 'replaced':
            return [r for r in w.p._config_rows if one(r) and (r.get('conflict') or {}).get('wins') is False and r.get('section') != 'Other']
        if kind == 'edited':
            return [r for r in w._cfg_projects(search=False) if one(r)]
        bad = [r for r in loadorder.problems(getattr(w, '_load_rows', None) or []) if one(r) and (r['state'] == 'missing') == (kind == 'master')] if kind in ('load', 'master') else []
        have = {r['name'].lower() for r in bad}
        return bad + [r for r in w.p._check_rows if one(r) and not r['ok'] and kind != 'load' and (r['kind'] == 'master') == (kind == 'master')
                      and os.path.basename(str(r.get('data') or '')).lower() not in have]

    def ask(self, mod, key=None, kind='info'):
        """key: start with this one"""
        fresh = self.isHidden()
        if (self.mod, self.kind) != (mod, kind) and not self._leave():
            return
        if fresh or (mod, kind) != (self.mod, self.kind):
            self.at = self._put = None
            if fresh:
                self.done.clear()
        self.mod, self.kind, self.at = mod, kind, key or self.at
        if fresh:
            self.open_up()
        self.fill()
        self.win._mm_light()

    def tell(self, title, text):
        """Something that isn't about a tag, like a move. Not if a file with unsaved changes is open here."""
        if self.kind in CONFIGS and not self.isHidden() and self.win._cfg_dirty():
            return
        fresh = self.isHidden()
        self.give_back()
        self.mod = self.at = None
        self.kind = 'move'
        self.head.setText(f'<b>{title}</b>')
        self.head.setToolTip('')
        for b in (self.b_back, self.b_next):
            b.hide()
        self._offer(())
        self.text.setHtml(text)
        if fresh:
            self.open_up()

    def open_up(self):
        self.show()
        sp = self.parentWidget()                        # wide enough to read, taken from the mod list
        w = sp.sizes()
        take = min(UI_STATE().get('panel') or min(430, max(300, sum(w) // 3)), max(200, sum(w) - w[0] - 200))    # as wide as you made it
        sp.setSizes([w[0], max(200, w[1] + w[2] - take), take])

    def sized(self, *_):
        """You dragged a divider: the panel opens this wide from now on"""
        wide = self.parentWidget().sizes()[2]
        if not self.isHidden() and wide >= 100 and wide != UI_STATE().get('panel'):
            UI_STATE()['panel'] = wide
            if ui().UI_SAVE[0]:
                ui().UI_SAVE[0]()

    def _leave(self):
        """False: there's something in the config editor that isn't saved, and you want to stay with it"""
        return self.kind not in CONFIGS or self.isHidden() or self.win._cfg_leave()

    def shut(self):
        if not self._leave():
            return
        self.give_back()
        self.hide()
        self.mod = self.at = self.kind = None
        self.win._mm_light()

    def current(self):
        rows = self.waiting(self.mod, self.kind)
        return next((r for r in rows if self.key(r) == self.at), rows[0] if rows else None)

    def step(self, n):
        rows, r = self.waiting(self.mod, self.kind), self.current()
        if r is not None and self._leave():
            keys = [self.key(x) for x in rows]
            self.at = keys[(keys.index(self.key(r)) + n) % len(rows)]
            self.fill()

    def next_mod(self):
        """The next one in the list, from here down, and then from the top"""
        left = {r.get('installer') or r['mod'] for r in self.waiting(kind=self.kind)}
        names = [n for _s, mods in getattr(self.win, '_mod_groups', None) or [] for n, on in mods if on and (n in left or n == self.mod)]
        i = names.index(self.mod) if self.mod in names else -1
        return next((n for n in names[i + 1:] + names[:max(i, 0)] if n in left and n != self.mod), None)

    # ---- the panel of another page
    # NOTE: Updates and Config files have a whole panel of their own, with an editor or a list of versions in it. It isn't made a second
    # time: the panel itself comes over here, and goes back when you open its page or close this one.
    # More: docs/how-it-was-made/mods-page.md#the-panel
    def borrow(self, w):
        if self.loan is w:
            return
        self.give_back()
        sp = w.parentWidget()
        self._home, self.loan = (sp, sp.indexOf(w), sp.sizes()), w
        self.text.hide()
        self.lay.addWidget(w, 1)
        w.show()

    def give_back(self):
        if self.loan is None:
            return
        (sp, i, sizes), w = self._home, self.loan
        self.loan = self._home = self._put = None
        sp.insertWidget(i, w)
        if any(sizes):
            sp.setSizes(sizes)
        w.show()
        self.text.show()

    def _pick_update(self):
        w = self.win
        find = lambda: next((w.upd.topLevelItem(i) for i in range(w.upd.topLevelItemCount()) if w.upd.topLevelItem(i).text(0) == self.mod), None)
        it = find()
        if it is None and w.usearch.text():
            w.usearch.clear()                           # it's hidden by the search on that page
            w._fill_updates()
            it = find()
        if it is None:
            return False
        if w.upd.currentItem() is not it:
            w.upd.setCurrentItem(it)
        return True

    def _pick_file(self, r):
        w = self.win
        if self._put == self.key(r):                    # already there: what you're doing in it stays
            return
        self._put = self.key(r)
        w._cpick, w._cfg_want, w._cfg_select_file = set(), r['mod'], r['path']
        w.csearch.blockSignals(True)
        w.csearch.clear()
        w.csearch.blockSignals(False)
        w._fill_configs()

    # ---- showing it
    def fill(self):
        w = self.win
        if self.isHidden() or not self.mod or w.tabs.currentIndex() != w.TAB_MODS or getattr(self, '_busy', False):
            return
        self._busy = True                               # picking a file or an update fills lists, and those come here again
        try:
            self._fill()
        finally:
            self._busy = False

    def _fill(self):
        w, k = self.win, self.kind
        if k == 'fight':                                # conflicts: in modmanage.py
            self.give_back()
            self.head.setText(f'<b>{html.escape(self.mod)}</b><br><span style="color:#9b9b9b">{tr("Conflicts")}</span>')
            self.head.setToolTip(self.mod)
            for b in (self.b_back, self.b_next):
                b.hide()
            self._offer(())
            at = self.text.verticalScrollBar().value() if self._put == ('fight', self.mod) else 0
            self._put = 'fight', self.mod
            self.text.setHtml(w._mm_fight_html(self.mod, self.at))
            return self.text.verticalScrollBar().setValue(at)
        rows, r = self.waiting(self.mod, k), self.current()
        if r is None and k == 'update' and self._pick_update():
            r = w._update_cur()                         # just updated: undoing it is still there
        page = {'info': tr('FOMODs'), 'todo': tr('FOMODs'), 'unneeded': tr('FOMODs'), 'update': tr('Updates'), 'load': tr('Load order'), 'master': tr('Load order'), 'check': tr('Mod checks')}.get(k, tr('Config files'))
        if k == 'master' and r is not None and 'kind' in r:
            page = tr('Mod checks')
        grey = f'{html.escape(tags.name(k))}' + (' · ' + tr('{n} of {total}', n=[self.key(x) for x in rows].index(self.key(r)) + 1, total=len(rows)) if len(rows) > 1 else '')
        self.head.setText(f'<b>{html.escape(self.mod)}</b><br><span style="color:#9b9b9b">{grey} · <a style="color:#e8a04a" href="page">{tr("{page} page", page=page)}</a></span>')
        self.head.setToolTip(self.mod)
        for b in (self.b_back, self.b_next):
            b.setVisible(len(rows) > 1)
        self._offer(())
        if r is None:
            return self._none_left()
        moved, self.at = self.at != self.key(r), self.key(r)
        if k == 'update':
            if self._pick_update():
                return self.borrow(w.u_panel)
            return self._none_left()
        if k in CONFIGS:
            self._pick_file(r)
            return self.borrow(w.cf_panel)
        self.give_back()
        bar = self.text.verticalScrollBar()
        at = 0 if moved else bar.value()
        self.text.setHtml(''.join(w._fom_option_html(r)) if k in STATUS else w._load_html(r) if 'state' in r else self._check_html(r))
        bar.setValue(at)
        self._offer(self._what(k, r, len(rows)))

    def _none_left(self):
        self.give_back()
        self.at, n, k = None, self.next_mod(), self.kind
        left = len({x.get('installer') or x['mod'] for x in self.waiting(kind=k)} - {self.mod})
        self.text.setHtml((tr('<p><b style="color:#6fd083">✓ Nothing left to define in this mod.</b></p>') if k == 'info' else tr('<p><b style="color:#6fd083">✓ Nothing left to do here.</b></p>')) + (
            (tr('<p>{n} mods are still waiting.</p>', n=left) if k == 'info' else tr('<p>Mods that still have this tag: {n}</p>', n=left))
            + f'<p><a href="mod"><b>{tr("Next: {mod}", mod=html.escape(n))}</b></a></p>' if n else tr('<p>That was the last one. Thank you!</p>') if k == 'info' else tr('<p>That was the last one.</p>')))

    def _check_html(self, r):
        e, (name, what) = html.escape, engine.CHECK_INFO[r['kind']]
        todo = r['todo']
        if r.get('miss'):
            links = [x for x in (self.win.p.finder().html(d) for d in r['miss'][:6]) if x]
            todo = tr('Install what\'s missing, or turn off {data}', data=os.path.basename(str(r['data'])))
        else:
            links = []
        return (f'<p><b style="color:#f0dc00">{e(name)}</b></p><p>{e(r["detail"])}</p>' + (tr('<p><b>To fix it:</b> {todo}</p>', todo=e(todo)) if todo else '')
                + ('<p>' + '<br>'.join(links) + '</p>' if links else '') + tr('<p><b>What this check is for:</b><br>{text}</p>', text=what))

    # ---- what you can do
    def _offer(self, some):
        """Up to three buttons: [(text, what it does)]"""
        self._do = [x[1] for x in some] + [None] * 3
        for i, b in enumerate(self.buttons):
            b.setVisible(i < len(some))
            if i < len(some):
                b.setText(some[i][0].replace('&', '&&'))

    def _what(self, k, r, n):
        w = self.win
        if k == 'todo':
            return [(tr('Install the needed patch') if n == 1 else tr('Install {n} needed patches', n=n), lambda: w.p.install_needed(self.mod))]
        if k == 'unneeded':
            return [(tr('Remove the unneeded patch') if n == 1 else tr('Remove {n} unneeded patches', n=n), lambda: w.p.remove_unneeded(self.mod))]
        if 'state' in r:
            def off():
                want = w._load_ask_off([r['name']])
                if want:
                    w._load_change(None, off=want)
            return [(tr('Turn this plugin off'), off)] if r['state'] == 'missing' else [(tr('Sort with LOOT…'), w._load_sort)]
        if k in ('check', 'master'):
            out = []
            if r['kind'] == 'kid' and r.get('data'):
                out.append((tr('Fix'), lambda: w._fix_one(r)))
            if r.get('miss'):
                from .installer import open_find
                out.append((tr('Find the mod…'), lambda: [open_find(d) for d in r['miss'][:3]]))
            if str(r.get('data') or '').lower().endswith(engine.CONFIG_EXTS):
                out.append((tr('Edit file'), lambda: w._edit_path(r['data'])))
            return out
        return ()

    def _answered(self, r):
        """On to the next one right away, before the scan is done"""
        keys = [self.key(x) for x in self.waiting(self.mod, self.kind)]
        k = self.key(r)
        i = keys.index(k) if k in keys else len(keys)
        if self.kind == 'info':
            self.done.add(k)
        self.at = keys[i + 1] if i + 1 < len(keys) else None
        self.fill()

    def _link(self, url):
        a, w = url.toString(), self.win
        if a.startswith('fight:'):
            return w._mm_fight_link(a[6:])
        r = self.current()
        if a == 'mod':
            n = self.next_mod()
            if n:
                w.ask_about(n, kind=self.kind)
        elif a == 'how':
            from .fomodpage import HOW
            QDesktopServices.openUrl(QUrl(HOW))
        elif a.startswith('http'):
            QDesktopServices.openUrl(url)
        elif a == 'report' and (r is None or self.kind != 'info'):
            w._report_issue()
        elif r is None:
            return
        elif a == 'report':
            w._define_report(self.text, r, lambda: self._answered(r))
        elif a == 'tag':
            menu = tags.Menu(w)
            w._wrong_part(menu, menu, r, lambda: self._answered(r))
            menu.show_at(self.text, self.text.viewport().mapFromGlobal(self.text.cursor().pos()) + QPoint(4, 4))
        elif a == 'skip':
            w._ignore_keys({self.key(r)})
