"""How the window looks: the menu on the left, and the few buttons and labels with a style of their own.

Everything else keeps the look of your MO2 theme. The accent color comes from that theme too.
"""
import os
import re

from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QColor, QFont, QFontMetrics, QPainter
from PyQt6.QtWidgets import QApplication, QButtonGroup, QFrame, QHBoxLayout, QLabel, QMenu, QPushButton, QScrollArea, QTabWidget, QVBoxLayout

from .lang import tr

FALLBACK = '#cc6600'
WARN = '#f0c04a'
EXPERIMENTAL = '#e07b1a'
# the edge of the quiet tags: {background: edge}
EDGES = {'#38383b': '#77777c', '#2b3a2e': '#3c9a4a', '#2c343c': '#6a7f94', '#37332f': '#8a7f72', '#2c333a': '#5d6d7e', '#1f3a38': '#26a69a', '#323a22': '#7a8b2f'}


# NOTE: The color a theme gives a selected line is its main color. Orange themes give an orange menu, green ones a green menu.
# More: docs/how-it-was-made/window.md#the-new-look
def accent(app=None):
    app = app or QApplication.instance()
    sheet = app.styleSheet() if app is not None else ''
    if sheet.startswith('file:///'):                    # MO2 only gives Qt the place of the file
        try:
            path = sheet[8:] if re.match(r'file:///[A-Za-z]:', sheet) else sheet[7:]
            with open(os.path.normpath(path), encoding='utf-8', errors='replace') as f:
                sheet = f.read()
        except OSError:
            sheet = ''
    for m in re.finditer(r'([^{}]*::item[^{}]*:selected[^{}]*)\{([^{}]*)\}', re.sub(r'/\*.*?\*/', '', sheet, flags=re.S)):
        c = re.search(r'background(?:-color)?\s*:\s*(#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3})\b', m[2])
        if c and ':disabled' not in m[1]:
            return c[1] if len(c[1]) == 7 else '#' + ''.join(x * 2 for x in c[1][1:])
    return FALLBACK


def _bright(c):
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return .2126 * r ** 2.2 + .7152 * g ** 2.2 + .0722 * b ** 2.2


def readable(c):
    """Black or white: what can be read on this color."""
    return '#ffffff' if 1.05 / (_bright(c) + .05) >= 3 else '#101010'


# NOTE: As soon as a style sheet says anything about a selected line, Qt leaves the theme's own color for it out. The text still gets the
# color for a selected line. Without a theme that was white on white. So the colors are always said here.
# More: docs/how-it-was-made/window.md#without-a-theme
def airy(tree):
    """A list with more room between the lines"""
    c, room = accent(), 'padding: 5px 4px; border: none; margin: 0px;'
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    tree.setProperty('airy', True)
    tree.setStyleSheet(f'QTreeView::item {{ {room} }} QTreeView::item:hover {{ {room} background: rgba({r}, {g}, {b}, 60); }} '
                       f'QTreeView::item:selected {{ {room} background: {c}; color: {readable(c)}; }}')


def text_color():
    """The color normal text has in this theme. Buttons often have another one, meant for the theme's own button color."""
    x = QLabel('x')
    x.ensurePolished()
    return x.palette().color(x.foregroundRole()).name()


def _soft(c):
    """The same color, a bit closer to grey"""
    return '#' + ''.join(f'{(int(c[i:i + 2], 16) * 7 + 128 * 3) // 10:02x}' for i in (1, 3, 5))


def sheet(color):
    on, text = readable(color), text_color()
    big = max(QApplication.font().pointSizeF(), 9) + 1.5         # the pages you work in, a bit bigger than the rest
    return f'''
QFrame#menu {{ background: rgba(0, 0, 0, 70); border: none; }}
QFrame#menu QFrame#line {{ background: rgba(128, 128, 128, 130); border: none; }}
QFrame#menu QLabel {{ background: transparent; border: none; }}
QFrame#menu QPushButton {{ background: transparent; color: {text}; border: none; border-radius: 6px; text-align: left; padding: 0px 12px; min-height: 25px; }}
QFrame#menu QPushButton[big="true"] {{ font-size: {big:g}pt; font-weight: bold; }}
QFrame#menu QPushButton[small="true"] {{ min-height: 20px; color: {_soft(text)}; }}
QFrame#menu QPushButton:hover, QFrame#menu QPushButton:focus {{ background: rgba(255, 255, 255, 22); }}
QFrame#menu QPushButton:checked, QFrame#menu QPushButton:checked:hover {{ background: {color}; color: {on}; font-weight: bold; }}
QPushButton[main="true"] {{ background: {color}; color: {on}; border: none; border-radius: 6px; font-weight: bold; padding: 6px 16px; min-height: 22px; }}
QPushButton[main="true"]:hover, QPushButton[main="true"]:focus {{ background: {color}; border: 1px solid {on}; padding: 5px 15px; }}
QPushButton[main="true"]:disabled {{ background: rgba(128, 128, 128, 60); color: #8a8a8a; }}
QPushButton[quiet="true"] {{ background: transparent; color: {text}; border: 1px solid #6a6d73; border-radius: 6px; padding: 5px 12px; min-height: 20px; }}
QPushButton[quiet="true"]:hover, QPushButton[quiet="true"]:focus {{ border-color: {color}; }}
QPushButton[quiet="true"]:disabled {{ border-color: #45474b; color: #7a7a7a; }}
QPushButton[pill="true"] {{ background: transparent; color: {text}; border: 1px solid #6a6d73; border-radius: 13px; padding: 2px 14px; min-height: 20px; }}
QPushButton[pill="true"]:hover, QPushButton[pill="true"]:focus {{ border-color: {color}; }}
QPushButton[pill="true"]:checked, QPushButton[pill="true"]:checked:hover {{ background: #ececec; color: #1f2023; border-color: #ececec; }}
QLabel[title="true"] {{ font-size: 17pt; font-weight: bold; }}
'''


def style(widget, kind):
    """kind: 'main' (one per page), 'quiet', 'pill' or 'title'"""
    widget.setProperty(kind, True)
    return widget


def switch(button, kind):
    """From 'main' to 'quiet' or back"""
    if not button.property(kind):
        button.setProperty('main', kind == 'main')
        button.setProperty('quiet', kind == 'quiet')
        button.style().unpolish(button)
        button.style().polish(button)


class Tabs(QTabWidget):
    """The pages. The menu on the left shows them, so their own tab bar is hidden."""

    def __init__(self):
        super().__init__()
        self.menu = None
        self.setDocumentMode(True)
        self.tabBar().hide()

    def setTabText(self, i, text):
        super().setTabText(i, text)
        if self.menu is not None:
            self.menu.say(i, text)


class _Page(QPushButton):
    """A page in the menu. In a low window they move closer together, down to the min-height in the style sheet."""
    def __init__(self, high):
        super().__init__()
        self.high = high

    def sizeHint(self):
        return QSize(super().sizeHint().width(), self.high)


# NOTE: The menu. A page's title says what's in it ("Updates (14)"): the menu shows that number on the right.
# More: docs/how-it-was-made/window.md#the-new-look
class Menu(QFrame):
    def __init__(self, tabs, often, seldom, numbers, icon, testing=(), own=()):
        """often, seldom: the pages, in order. numbers: the pages whose number is worth showing. testing: the experimental ones, in a part of their own.
        own: what you made yourself, also in a part of its own"""
        super().__init__()
        self.setObjectName('menu')
        self.setFixedWidth(196)
        self.on, self.soft = readable(accent()), _soft(text_color())
        self.tabs, self.numbers, self.buttons, self.badges = tabs, numbers, {}, {}
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 12, 8, 8)
        lay.setSpacing(2)
        head = QHBoxLayout()
        head.setContentsMargins(8, 0, 0, 10)
        pic = QLabel()
        pic.setPixmap(icon.pixmap(28, 28))
        head.addWidget(pic)
        head.addWidget(QLabel('<b>Fomod &amp;<br>Config Manager</b>'), 1)
        lay.addLayout(head)
        lay.addLayout(self._line())
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        for i in often:
            lay.addWidget(self._button(i))
        if own:
            lay.addSpacing(5)
            lay.addLayout(self._line())
            for i in own:
                lay.addWidget(self._button(i))
        if testing:
            lay.addSpacing(5)
            lay.addLayout(self._line())
            head = QLabel(tr('Experimental'))
            head.setStyleSheet(f'background: transparent; font-weight: normal; font-size: 8pt; color: {EXPERIMENTAL}; padding-left: 12px')
            lay.addWidget(head)
            inner = QVBoxLayout()                       # further in than the others
            inner.setContentsMargins(14, 0, 0, 0)
            inner.setSpacing(2)
            for i in testing:
                inner.addWidget(self._button(i))
            lay.addLayout(inner)
            lay.addSpacing(6)
        lay.addStretch(1)
        self.news = QPushButton()                       # only there when there's something to tell
        self.news.setObjectName('news')
        self.news.setCursor(Qt.CursorShape.PointingHandCursor)
        self.news.clicked.connect(lambda: self._news and self._news())
        self._news = None
        self.news.hide()
        lay.addWidget(self.news)
        lay.addSpacing(6)
        lay.addLayout(self._line())
        for i in seldom:
            lay.addWidget(self._button(i, True))
        tabs.menu = self
        for i in self.buttons:
            self.say(i, tabs.tabText(i))
        for b in self.buttons.values():
            b.ensurePolished()
        # longer names in another language: the menu gets wider, up to a point
        self.setFixedWidth(min(260, max([196] + [b.fontMetrics().horizontalAdvance(b.text()) + 46 for b in self.buttons.values()])))
        tabs.currentChanged.connect(self._now)
        self._now(tabs.currentIndex())

    @staticmethod
    def _line():
        """A thin line, in from both sides, with some room under it."""
        line = QFrame()
        line.setObjectName('line')
        line.setFixedHeight(1)
        row = QHBoxLayout()
        row.setContentsMargins(12, 0, 12, 8)
        row.addWidget(line)
        return row

    def _button(self, i, small=False):
        b = _Page(28 if small else 36)
        b.setCheckable(True)
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        b.setProperty('small' if small else 'big', True)
        row = QHBoxLayout(b)
        row.setContentsMargins(0, 0, 12, 0)
        row.addStretch(1)
        n = QLabel()
        n.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        row.addWidget(n)
        self.group.addButton(b, i)
        self.buttons[i], self.badges[i] = b, n
        b.clicked.connect(lambda _=False: (self.tabs.tabBarClicked.emit(i), self.tabs.setCurrentIndex(i)))
        return b

    def say(self, i, text):
        """'FOMODs (73) · 1 need patch' -> FOMODs, 1 in yellow. 'Updates (14)' -> Updates, 14."""
        if i not in self.buttons:
            return
        b, n = self.buttons[i], self.badges[i]
        b.setText(re.split(r' \(| ·', text)[0].replace('&', '&&'))
        found, warn = re.findall(r'\d+', text), '⚠' in text or ('·' in text and i in self.numbers)
        num = (found[-1] if warn else found[0]) if found and (warn or i in self.numbers) else ''
        n.setText('' if num == '0' else num)
        n.setProperty('warn', warn)
        b.setToolTip(text)
        self._color(i)

    def tell(self, text, small='', tip='', do=None):
        """A box above the last pages. No text: no box."""
        self._news = do
        self.news.setVisible(bool(text))
        self.news.setText(text + (f'\n{small}' if small else ''))
        high = self.news.fontMetrics().lineSpacing() * (1 + bool(small)) + 2
        self.news.setToolTip(tip)
        c = QColor(accent())
        self.news.setStyleSheet(f'QPushButton#news {{ text-align: left; padding: 6px 11px; min-height: {high}px; max-height: {high}px; border: 1px solid {c.name()}; border-radius: 6px; color: {EXPERIMENTAL}; font-weight: bold; '
                                f'background: rgba({c.red()}, {c.green()}, {c.blue()}, 38); }} QPushButton#news:hover, QPushButton#news:focus {{ background: rgba({c.red()}, {c.green()}, {c.blue()}, 85); }}')

    def recolor(self):
        self.on, self.soft = readable(accent()), _soft(text_color())
        self._now(self.tabs.currentIndex())

    def _color(self, i):
        n, on = self.badges[i], self.buttons[i].isChecked()
        n.setStyleSheet('background: transparent; color: ' + (self.on if on else WARN if n.property('warn') else self.soft))

    def _now(self, i):
        if i in self.buttons:
            self.buttons[i].setChecked(True)
        for k in self.buttons:
            self._color(k)


class NoteMenu(QMenu):
    """A right-click menu where a line can have a small orange note on the right. Qt draws a line in one color, so the note
    is painted on top, in room that's kept free for it."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._notes = []

    def _small(self):
        f = QFont(self.font())
        f.setBold(False)
        f.setPointSizeF(max(self.font().pointSizeF(), 9) - 1)
        return f

    def add_noted(self, text, note):
        room = QFontMetrics(self._small()).horizontalAdvance(note) + 10
        a = self.addAction(text + '\t' + '\u00a0' * (room // max(1, self.fontMetrics().horizontalAdvance('\u00a0')) + 1))
        self._notes.append((a, note))
        return a

    def paintEvent(self, ev):
        super().paintEvent(ev)
        p = QPainter(self)
        p.setFont(self._small())
        p.setPen(QColor(EXPERIMENTAL))
        for a, note in self._notes:
            p.drawText(self.actionGeometry(a).adjusted(0, 0, -12, 0), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, note)
        p.end()


class Side(QScrollArea):
    """The text next to a list. It scrolls when the window is too small for all of it."""

    def __init__(self, page):
        super().__init__()
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setWidget(page)
        for x in (page, self.viewport()):
            x.setAutoFillBackground(False)

    # NOTE: Qt doesn't count how high wrapped text gets, so without this the texts are pushed over each other.
    # More: docs/how-it-was-made/window.md#the-new-look
    def fit(self):
        page = self.widget()
        page.setMinimumHeight(max(0, page.layout().heightForWidth(self.viewport().width())))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.fit()


# NOTE: A window that belongs to another one has no minimize and maximize buttons, and no button on the taskbar. Without that last
# one, Windows puts a minimized window in the corner of the screen as a small bar. It still belongs to MO2: it closes with it.
# More: docs/how-it-was-made/window.md#minimize-and-maximize
def full_window(w):
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QKeySequence, QShortcut
    w.setWindowFlags(w.windowFlags() | Qt.WindowType.WindowTitleHint | Qt.WindowType.WindowSystemMenuHint | Qt.WindowType.WindowMinMaxButtonsHint | Qt.WindowType.WindowCloseButtonHint)
    QShortcut(QKeySequence('F11'), w, activated=lambda: w.setWindowState(w.windowState() ^ Qt.WindowState.WindowFullScreen))


def on_taskbar(w):
    """Before it's shown. Only Windows needs this, and without it the window still works."""
    import ctypes
    if not hasattr(ctypes, 'WinDLL'):
        return
    try:
        u, style, app = ctypes.WinDLL('user32'), -20, 0x00040000           # GWL_EXSTYLE, WS_EX_APPWINDOW
        u.GetWindowLongPtrW.restype = u.SetWindowLongPtrW.restype = ctypes.c_ssize_t
        u.GetWindowLongPtrW.argtypes = [ctypes.c_void_p, ctypes.c_int]
        u.SetWindowLongPtrW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_ssize_t]
        h = int(w.winId())
        now = u.GetWindowLongPtrW(h, style)
        if not now & app:
            u.SetWindowLongPtrW(h, style, now | app)
    except (OSError, AttributeError):
        pass


_LOCKS = {}


def padlock(closed, color=None):
    """A small padlock: closed and orange, or open and grey."""
    from PyQt6.QtCore import QRectF, Qt
    from PyQt6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap
    color = color or ('#ff9a2e' if closed else '#7d7d7d')
    if (closed, color) in _LOCKS:
        return _LOCKS[closed, color]
    px = QPixmap(64, 64)
    px.fill(Qt.GlobalColor.transparent)
    p = QPainter(px)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(QPen(QColor(color), 7, cap=Qt.PenCapStyle.RoundCap))
    x = 20 if closed else 34                            # open: the shackle stands to the side, only one end in the lock
    w = QPainterPath()
    w.moveTo(x, 32)
    w.lineTo(x, 20)
    w.arcTo(QRectF(x, 8, 24, 24), 180, -180)
    w.lineTo(x + 24, 32 if closed else 24)
    p.drawPath(w)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(color))
    p.drawRoundedRect(QRectF(10, 30, 44, 28), 6, 6)
    p.end()
    icon = _LOCKS[closed, color] = QIcon(px)
    for m in (QIcon.Mode.Selected, QIcon.Mode.Active):              # keep the colour on a selected row
        icon.addPixmap(px, m)
    return icon
