"""How the installer window looks: its options, the small light for last time's choices, tags, and its colors."""
from PyQt6.QtCore import QPointF, QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPen, QRadialGradient
from PyQt6.QtWidgets import QCheckBox, QFrame, QHBoxLayout, QLabel, QRadioButton, QSizePolicy, QWidget

from . import look, tags
from .lang import tr

LIGHT = '#c77dff'                                       # last time's choice


def sheet():
    """One style sheet for the whole window. Hundreds of small ones, one per option, make a big page slow."""
    return look.sheet(look.accent()) + '''
QFrame#optrow { background: transparent; border: none; border-radius: 4px; }
QFrame#optrow[on="true"] { background: rgba(255, 255, 255, 26); }
QFrame#optrow QLabel, QFrame#optrow QAbstractButton { background: transparent; }
QPushButton[link="true"] { background: transparent; color: #e8a04a; border: none; text-decoration: underline; padding: 2px 0px; min-width: 0px; min-height: 0px; }
QPushButton[link="true"]:hover, QPushButton[link="true"]:focus { color: #ffc27d; }
QPushButton[link="true"]:disabled { color: #77777c; }
QLabel[grey="true"] { color: #a5a5a8; }
QLabel[pwchange="add"] { color: #7ddc8a; font-weight: bold; }
QLabel[pwchange="remove"] { color: #ff7b72; font-weight: bold; }
QGroupBox { font-weight: bold; }
QLabel#modulekey { color: #5cc4b5; font-size: 8pt; padding-left: 4px; }
QLabel#modulekey:hover { color: #a9e6dc; }
'''


# NOTE: What you picked last time has a small purple light in front of it. It stays on if you untick it, so you can always see what
# you had.
# More: docs/how-it-was-made/installer.md#the-new-look
class Light(QWidget):
    def __init__(self, on, parent=None):
        super().__init__(parent)
        self.on = on
        self.setFixedSize(18, 20)
        if on:
            self.setToolTip(tr('You picked this last time.'))

    def paintEvent(self, _e):
        if not self.on:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        mid = QPointF(self.width() / 2, self.height() / 2)
        g = QRadialGradient(mid, 9)
        for at, a in ((0, 210), (.42, 150), (1, 0)):
            c = QColor('#a64dff')
            c.setAlpha(a)
            g.setColorAt(at, c)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(g)
        p.drawEllipse(mid, 9, 9)
        p.setBrush(QColor(LIGHT))
        p.drawEllipse(mid, 3.8, 3.8)
        p.end()


class Tag(QLabel):
    """A tag, drawn like everywhere else in the plugin. key: the installer's name for it"""

    def __init__(self, text, bg, fg, parent=None):
        super().__init__(text, parent)
        self.bg, self.fg = bg, fg
        f = QFont(self.font())
        f.setBold(True)
        self.setFont(f)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

    def set_look(self, text, bg, fg):
        self.bg, self.fg = bg, fg
        self.setText(text)
        self.updateGeometry()
        self.update()

    def _font(self):
        f = QFont(self.font())
        f.setBold(True)
        return f

    def sizeHint(self):
        fm = QFontMetrics(self._font())
        return QSize(tags.width(fm, self.text(), False) + 10, fm.height() + 11)

    minimumSizeHint = sizeHint

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setFont(self._font())
        tags.draw(p, QRectF(self.rect()).adjusted(5, 4.5, -5, -4.5), self.text(), self.bg, self.fg, view=self)
        p.end()


class _Pick:
    """The box and the text of an option, drawn here so it's the same in every theme. And so an & in a name is shown."""
    ROUND = False

    def sizeHint(self):
        fm = self.fontMetrics()
        return QSize(17 + 10 + fm.horizontalAdvance(self.text()) + 6, max(28, fm.height() + 8))

    def minimumSizeHint(self):
        return self.sizeHint()

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        on, locked, accent = self.isChecked(), not self.isEnabled(), look.accent()
        box = QRectF(1.5, (self.height() - 16) / 2, 16, 16)
        fill, edge = QColor(accent if on else '#1f1f21'), QColor(accent if on else '#8a8a8a')
        if self.hasFocus():
            edge = QColor('#ffffff')
        if locked:
            fill.setAlpha(120)
            edge.setAlpha(120)
        p.setPen(QPen(edge, 1.2))
        p.setBrush(fill)
        p.drawEllipse(box) if self.ROUND else p.drawRoundedRect(box, 2, 2)
        if on:
            c = QColor(look.readable(accent))
            if self.ROUND:
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(c)
                p.drawEllipse(box.center(), 3.6, 3.6)
            else:
                t = QPainterPath(box.topLeft() + QPointF(4, 8.4))
                t.lineTo(box.topLeft() + QPointF(7, 11.4))
                t.lineTo(box.topLeft() + QPointF(12.2, 5))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.setPen(QPen(c, 2, cap=Qt.PenCapStyle.RoundCap, join=Qt.PenJoinStyle.RoundJoin))
                p.drawPath(t)
        p.setPen(QColor('#9a9a9a' if self.property('pwdim') else look.text_color()))
        p.drawText(QRectF(27, 0, self.width() - 27, self.height()), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self.text())
        p.end()


class Check(_Pick, QCheckBox):
    pass


class Radio(_Pick, QRadioButton):
    ROUND = True


class Row(QFrame):
    """One line: light, box and name, tag, and at the end what changes. The line you're looking at is a bit lighter."""

    def __init__(self):
        super().__init__()
        self.setObjectName('optrow')
        self.lay = QHBoxLayout(self)
        self.lay.setContentsMargins(2, 1, 8, 1)
        self.lay.setSpacing(5)

    def light_up(self, on):
        if bool(self.property('on')) != on:
            self.setProperty('on', on)
            self.style().unpolish(self)
            self.style().polish(self)


def link(button):
    """Makes a button look like a link: for what you rarely need"""
    button.setProperty('link', True)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.setAutoDefault(False)
    return button
