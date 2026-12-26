"""The panel on the Mods page that asks about a "Please Define": it opens next to the list, so you stay where you are."""
import html

from PyQt6.QtCore import QPoint, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QTextBrowser, QVBoxLayout, QWidget

from . import engine, tags
from .lang import tr


# NOTE: It shows the same text and the same answers as the panel on the FOMODs page. A mod can have several of them: then you
# get them one after the other. When a mod is done, it offers the next mod that's still waiting.
# More: docs/how-it-was-made/tags.md#please-define
class AskPanel(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self.mod, self.at, self.done = win, None, None, set()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 0, 0, 0)
        row = QHBoxLayout()
        self.head = QLabel()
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

    @staticmethod
    def key(r):
        return r['installer'], r['group'], r['option']

    def waiting(self, mod=None):
        """The options that still need an answer. An answered one is off this list right away, before the scan is done."""
        return [r for r in self.win.p._rows if r['status'] == engine.STATUS_INFO and mod in (None, r['installer']) and self.key(r) not in self.done]

    def ask(self, mod, key=None):
        """key: start with this option"""
        fresh = self.isHidden()
        if fresh or mod != self.mod:
            self.at = None
            if fresh:
                self.done.clear()
        self.mod, self.at = mod, key or self.at
        self.show()
        if fresh:
            sp = self.parentWidget()                    # wide enough to read, taken from the mod list
            w = sp.sizes()
            take = min(430, max(300, sum(w) // 3))
            sp.setSizes([w[0], max(200, w[1] + w[2] - take), take])
        self.fill()

    def shut(self):
        self.hide()
        self.mod = self.at = None

    def current(self):
        rows = self.waiting(self.mod)
        return next((r for r in rows if self.key(r) == self.at), rows[0] if rows else None)

    def step(self, n):
        rows, r = self.waiting(self.mod), self.current()
        if r is not None:
            self.at = self.key(rows[(rows.index(r) + n) % len(rows)])
            self.fill()

    def next_mod(self):
        """The next one in the list, from here down, and then from the top"""
        left = {r['installer'] for r in self.waiting()}
        names = [n for _s, mods in getattr(self.win, '_mod_groups', None) or [] for n, on in mods if on and (n in left or n == self.mod)]
        i = names.index(self.mod) if self.mod in names else -1
        return next((n for n in names[i + 1:] + names[:max(i, 0)] if n in left), None)

    def fill(self):
        if self.isHidden() or not self.mod:
            return
        rows, r = self.waiting(self.mod), self.current()
        self.head.setText(f'<b>{html.escape(self.mod)}</b>' + ('<br><span style="color:#9b9b9b">' + tr('{n} of {total}', n=rows.index(r) + 1, total=len(rows)) + '</span>' if len(rows) > 1 else ''))
        self.head.setToolTip(self.mod)
        for b in (self.b_back, self.b_next):
            b.setVisible(len(rows) > 1)
        if r is None:
            self.at, n = None, self.next_mod()
            self.text.setHtml(tr('<p><b style="color:#6fd083">✓ Nothing left to define in this mod.</b></p>') + (
                tr('<p>{n} mods are still waiting.</p>', n=len({x['installer'] for x in self.waiting()})) + f'<p><a href="mod"><b>{tr("Next: {mod}", mod=html.escape(n))}</b></a></p>' if n else tr('<p>That was the last one. Thank you!</p>')))
            return
        moved, self.at = self.at != self.key(r), self.key(r)
        bar = self.text.verticalScrollBar()
        at = 0 if moved else bar.value()
        self.text.setHtml(''.join(self.win._fom_option_html(r)))
        bar.setValue(at)

    def _answered(self, r):
        """On to the next one right away, before the scan is done"""
        keys = [self.key(x) for x in self.waiting(self.mod)]
        k = self.key(r)
        i = keys.index(k) if k in keys else len(keys)
        self.done.add(k)
        self.at = keys[i + 1] if i + 1 < len(keys) else None
        self.fill()

    def _link(self, url):
        a, w, r = url.toString(), self.win, self.current()
        if a == 'mod':
            n = self.next_mod()
            if n:
                w.ask_about(n)
        elif a == 'report' and r is None:
            w._report_issue()
        elif a == 'how':
            from .fomodpage import HOW
            QDesktopServices.openUrl(QUrl(HOW))
        elif a.startswith('http'):
            QDesktopServices.openUrl(url)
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
