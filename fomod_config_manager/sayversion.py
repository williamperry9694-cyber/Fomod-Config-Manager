"""The window where you fill in which game version a file is for, and report it if you like."""
import html
import re
import urllib.parse

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import QApplication, QCheckBox, QDialog, QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout

from . import engine, look, tags, updates
from .lang import tr

KNOWN = ('1.5.97', '1.6.640', '1.6.1130', '1.6.1170', '1.6.1179', '1.7.104')
EVERY = '1.5.97+'


class SayVersion(QDialog):
    """After exec(): .text ('1.6.1170', '1.5.97, 1.6.1170', '1.5.97+' or None to take it back) and .report"""

    def __init__(self, parent, r, version, mine, was=None):
        super().__init__(parent)
        self.r, self.version, self.text, self.report = r, version, None, False
        self.setWindowTitle(tr('Which game version is it for?'))
        lay = QVBoxLayout(self)
        e = html.escape
        head = QLabel(tr('<p><b>{mod} {version}</b></p><p>Its author didn\'t write down which game version it\'s for, or the plugin couldn\'t find it.<br>'
                         'Look at <a style="color:#6cb6ff" href="{link}">its page on Nexus</a>, and tick what it says there.</p>'
                         '<p>Or download it with MO2, without installing it. If it has a DLL, the plugin reads it from the file.</p>', mod=e(r['mod']), version=e(version), link=html.escape(updates.link(r))))
        head.setOpenExternalLinks(True)
        lay.addWidget(head)
        old = [x.strip() for x in (was or {}).get('text', '').split(',') if x.strip()]
        self.boxes = {}
        for v in sorted({*KNOWN, *([mine] if updates.GAME.fullmatch(mine) else [])}, key=lambda x: [int(n) for n in x.split('.')]):
            self.boxes[v] = b = QCheckBox(v + (tr('   your game') if v == mine else ''))
        self.boxes[EVERY] = QCheckBox(tr('All of them, from 1.5.97 up'))
        for v, b in self.boxes.items():
            b.setChecked(v in old)
            b.toggled.connect(lambda on, v=v: self._ticked(v, on))
            lay.addWidget(b)
        row = QHBoxLayout()
        row.addWidget(QLabel(tr('Something else:')))
        self.other = QLineEdit(', '.join(x for x in old if x not in self.boxes))
        self.other.setPlaceholderText(tr('for example 1.6.1130+'))
        self.other.textChanged.connect(self._look)
        row.addWidget(self.other, 1)
        lay.addLayout(row)
        self.note = QLabel()
        self.note.setWordWrap(True)
        self.note.setMinimumHeight(self.note.fontMetrics().height() * 3)
        self.note.setAlignment(Qt.AlignmentFlag.AlignTop)
        lay.addWidget(self.note)
        row = QHBoxLayout()
        if was:
            row.addWidget(self._button(tr('Take it back'), self.reject_mine))
        row.addStretch(1)
        self.b_set = self._button(tr('Set'), lambda: self._done(False))
        look.style(self.b_set, 'main')
        self.b_report = self._button(tr('Set and report'), lambda: self._done(True))
        color = tags.style('info')[1]
        self.b_report.setStyleSheet(f'QPushButton {{ background: {color}; color: #ffffff; border: 1px solid {color}; border-radius: 6px; font-weight: bold; padding: 6px 16px; min-height: 22px; }}'
                                    'QPushButton:hover, QPushButton:focus { border-color: #ffffff; } QPushButton:disabled { background: transparent; color: #8a8a8f; border-color: #55555a; }')
        for b in (self.b_set, self.b_report, self._button(tr('Cancel'), self.reject)):
            row.addWidget(b)
        lay.addLayout(row)
        self._look()

    @staticmethod
    def _button(text, do):
        b = QPushButton(text)
        b.setAutoDefault(False)
        b.clicked.connect(lambda: do())
        return b

    def _ticked(self, v, on):
        """All of them, or some: not both"""
        if on:
            for x, b in self.boxes.items():
                if (x == EVERY) != (v == EVERY):
                    b.setChecked(False)
        self._look()

    def picked(self):
        typed = updates.names(self.other.text())
        return ', '.join(dict.fromkeys([v for v, b in self.boxes.items() if b.isChecked()] + typed))

    def _look(self):
        text = self.picked()
        wrong = bool(self.other.text().strip()) and not updates.names(self.other.text())
        for b in (self.b_set, self.b_report):
            b.setEnabled(bool(text) and not wrong)
        if wrong:
            self.note.setText(tr('That isn\'t a game version the plugin knows. Write it like 1.6.1170, or 1.6.1130+ for that one and newer.'))
        elif not text:
            self.note.setText(tr('Tick at least one.'))
        else:
            fits = engine.fits_version(updates.line_of(text), self.r['game_version'])
            self.note.setText((tr('✓ So it\'s for your game.') if fits else tr('✗ So it isn\'t for your game.')) + ' '
                              + tr('Reporting opens a page on GitHub that\'s filled in. Then everyone with this mod can get the answer in a next version.'))

    def _done(self, report):
        self.text, self.report = self.picked(), report
        self.accept()

    def reject_mine(self):
        self.text, self.report = None, False
        self.accept()

    def send(self):
        report(self.r, self.version, self.text, 'not written down', '**Where it says so (a line from the page, or "I tried it"):** ')

def report(r, version, text, said, more=''):
    """A GitHub issue with everything filled in. Nothing is sent until you submit it there."""
    from .installer import ISSUES
    mine = re.sub(r'^(\d+\.\d+\.\d+)\.0$', r'\1', r['game_version'])
    title = f'Game version: {r["mod"]} {version} is for {text}' if text else f'Game version: {r["mod"]} {version} isn\'t for {mine}'
    body = '\n'.join([f'- **Mod:** {r["mod"]}', f'- **Nexus:** https://www.nexusmods.com/{updates.domain(r)}/mods/{r["id"]}', f'- **Version of the mod:** {version}',
                      f'- **It\'s for game version:** {text or "it doesn" + chr(39) + "t name one"}', f'- **My game:** {mine}', f'- **The plugin said:** {said}', '', more, ''])
    QApplication.clipboard().setText(f'{title}\n\n{body}')
    QDesktopServices.openUrl(QUrl(ISSUES + '/new?' + urllib.parse.urlencode({'title': title, 'body': body, 'labels': 'game version'})))
