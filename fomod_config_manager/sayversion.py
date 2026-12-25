"""The window where you fill in which game version a file is for, and report it if you like."""
import html
import re
import urllib.parse

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import QApplication, QCheckBox, QComboBox, QDialog, QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout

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
        self.setMinimumWidth(500)
        lay = QVBoxLayout(self)
        self.top(lay)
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
        self.bottom(lay)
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

    def top(self, lay):
        head = QLabel(tr('<p><b>{mod} {version}</b></p><p>Its author didn\'t write down which game version it\'s for, or the plugin couldn\'t find it.<br>'
                         'Look at <a style="color:#6cb6ff" href="{link}">its page on Nexus</a>, and tick what it says there.</p>'
                         '<p>Or download it with MO2, without installing it. If it has a DLL, the plugin reads it from the file.</p>', mod=html.escape(self.r['mod']), version=html.escape(self.version), link=html.escape(updates.link(self.r))))
        head.setOpenExternalLinks(True)
        lay.addWidget(head)

    def bottom(self, lay):
        pass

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

# NOTE: The window of "Report an issue": any version in the list can be wrong, also when it has an answer already.
# More: docs/how-it-was-made/updates.md#if-one-of-them-is-wrong
class WrongVersion(SayVersion):
    """rows: [(version, what the plugin says, True if it was read from the file itself)]. After exec() the same as SayVersion,
    but .version is the one that was picked, or '' for something else."""

    def __init__(self, parent, r, rows, mine, said):
        self.rows, self.said, self.more = rows, said, None
        super().__init__(parent, r, rows[0][0] if rows else '', mine)
        self.setWindowTitle(tr('Report an issue'))
        self._other_one()

    def top(self, lay):
        head = QLabel(tr('<p><b>{mod}</b></p><p>Which one is wrong? If you know what it should be, tick it. '
                         '<a style="color:#6cb6ff" href="{link}">Its page on Nexus</a> usually says so.</p>', mod=html.escape(self.r['mod']), link=html.escape(updates.link(self.r))))
        head.setOpenExternalLinks(True)
        head.setWordWrap(True)
        lay.addWidget(head)
        self.which = QComboBox()
        for v, shown, _file in self.rows:
            self.which.addItem(f'{v}   {shown}', v)
        self.which.addItem(tr('Something else on this page'), '')
        lay.addWidget(self.which)

    def bottom(self, lay):
        self.more = QLineEdit()
        self.more.setPlaceholderText(tr('Note: what\'s wrong, or where does it say so?'))
        self.more.textChanged.connect(self._look)
        lay.addWidget(self.more)
        self.which.currentIndexChanged.connect(self._other_one)

    def row(self):
        return next((x for x in self.rows if x[0] == self.version), ('', '', False))

    def _other_one(self):
        self.version = self.which.currentData()
        old = [x.strip() for x in (self.said.get(self.version) or {}).get('text', '').split(',') if x.strip()]
        for v, b in self.boxes.items():
            b.setChecked(v in old)
            b.setEnabled(bool(self.version))
        self.other.setText(', '.join(x for x in old if x not in self.boxes))
        self.other.setEnabled(bool(self.version))
        self._look()

    def _look(self):
        super()._look()
        if self.more is None:
            return
        picked, file = self.picked(), self.row()[2]
        note = any(c.isalnum() for c in self.more.text())
        self.b_report.setEnabled(note)                  # no tick needed, something else can be wrong. But no empty reports
        self.b_set.setEnabled(self.b_set.isEnabled() and bool(self.version) and not file)
        self.b_report.setText(tr('Set and report') if self.b_set.isEnabled() else tr('Send report'))
        if not note:
            self.note.setText((tr('"Set" keeps your answer for you.') + ' ' if self.b_set.isEnabled() else '') + tr('To report it, write a short note first: what\'s wrong, or where it says so.'))
        elif not self.version or not (picked or self.other.text().strip()):
            self.note.setText(tr('Reporting opens a page on GitHub that\'s filled in. You can add more there before you send it.'))
        elif file and picked:
            self.note.setText(tr('This was read from the file itself, so your answer isn\'t used here. You can report it.'))

    def send(self):
        said = (self.row()[1] or 'not written down') + (' (read from the file)' if self.row()[2] else '') if self.version else 'something else is wrong'
        typed = self.other.text().strip()
        more = ' '.join(x for x in (self.more.text().strip(), f'(typed as game version: {typed})' if typed and not updates.names(typed) else '') if x)
        everything = '' if self.version else '\n**What the page shows:**\n' + '\n'.join(f'- {v}: {shown}' for v, shown, _file in self.rows)
        report(self.r, self.version, self.text, said, f'**What\'s wrong, or where it says so:** {more}{everything}',
               '' if self.text else f'Updates page: {self.r["mod"]} {self.version}'.strip())


def report(r, version, text, said, more='', title=''):
    """A GitHub issue with everything filled in. Nothing is sent until you submit it there."""
    from .installer import ISSUES
    titled = bool(title)
    mine = re.sub(r'^(\d+\.\d+\.\d+)\.0$', r'\1', r['game_version'])
    title = title or (f'Game version: {r["mod"]} {version} is for {text}' if text else f'Game version: {r["mod"]} {version} isn\'t for {mine}' if version else f'Updates page: {r["mod"]}')
    body = '\n'.join([f'- **Mod:** {r["mod"]}', f'- **Nexus:** https://www.nexusmods.com/{updates.domain(r)}/mods/{r["id"]}', f'- **Version of the mod:** {version or r["version"]}',
                      *([f'- **It\'s for game version:** {text or ("not filled in" if titled else "it doesn" + chr(39) + "t name one")}'] if version else []), f'- **My game:** {mine}', f'- **The plugin said:** {said}', '', more, ''])
    QApplication.clipboard().setText(f'{title}\n\n{body}')
    QDesktopServices.openUrl(QUrl(ISSUES + '/new?' + urllib.parse.urlencode({'title': title, 'body': body, 'labels': 'game version'})))
