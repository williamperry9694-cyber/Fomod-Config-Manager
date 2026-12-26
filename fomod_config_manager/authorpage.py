"""The small page about the author, with a link to Ko-fi."""
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from . import entry, look
from .lang import tr

KOFI = 'https://ko-fi.com/reiji_kishigami'


# NOTE: This page is the only place that mentions it. Nothing pops up, and nothing reminds you.
# More: docs/how-it-was-made/window.md#author-support
def build():
    w = QWidget()
    out = QVBoxLayout(w)
    box = QFrame()
    box.setObjectName('author')
    box.setFixedWidth(460)
    box.setStyleSheet('QFrame#author { border: 1px solid rgba(128, 128, 128, 90); border-radius: 8px; } QFrame#author QLabel { background: transparent; border: none; }')
    lay = QVBoxLayout(box)
    lay.setContentsMargins(28, 24, 28, 22)
    lay.setSpacing(12)

    def add(x):
        x.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        lay.addWidget(x)
    pic = QLabel()
    pic.setPixmap(entry.icon().pixmap(64, 64))
    add(pic)
    add(QLabel('<b style="font-size:large">Fomod &amp; Config Manager</b><br><span style="color:#a9a9ad">' + tr('made by {name}', name='Reiji_Kishigami') + '</span>'))
    text = QLabel(tr('If this saves you time and you\'d like to say thanks, you can buy me a coffee. It\'s never expected, and the mod stays free either way.'))
    text.setWordWrap(True)
    add(text)
    b = look.style(QPushButton(tr('Support me on Ko-fi')), 'main')
    b.setToolTip(tr('Opens in your browser:') + '\n' + KOFI)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(KOFI)))
    lay.addWidget(b)
    row = QHBoxLayout()
    row.addStretch(1)
    row.addWidget(box)
    row.addStretch(1)
    out.addStretch(2)
    out.addLayout(row)
    out.addStretch(3)
    return w
