"""Every tag in the plugin: its name, its color, what it means and what to do about it. And how a tag is drawn."""
import math
import time

from PyQt6.QtCore import QEvent, QObject, QPointF, QRectF, QSize, Qt, QTimer
from PyQt6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import QApplication, QStyle, QStyledItemDelegate, QMenu, QStyleOptionViewItem, QToolTip, QWidget

from . import aside, look
from .lang import tr

TAGS_ROLE = Qt.ItemDataRole.UserRole + 80               # [(text, background, text color, shape, key)]
LABEL, ON, OFF = 'label', 'on', 'off'                   # shapes. False is square, True is round
DARK = '#1e1e1e'


def mix(a, b, part):
    """part of a, the rest b"""
    x, y = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return '#' + ''.join(f'{round(i * part + j * (1 - part)):02x}' for i, j in zip(x, y))


def bright(color):
    return color, '#16130c' if look.readable(color) != '#ffffff' else '#ffffff'


def quiet(color, part=.24):
    """Dark, with an edge in the color itself"""
    bg = mix(color, DARK, part)
    look.EDGES[bg] = color
    return bg, mix(color, '#ffffff', .5)


GREEN, GOLD, PURPLE, RED, YELLOW, GREY = '#2a9d74', '#e0a526', '#8e63c0', '#e02b20', '#f0dc00', '#5a6875'
NEW = '#00c800'
# NOTE: The sets. Red and pulsing: do this now. Yellow: check it. Filled in: worth a look. Dark with an edge: just so you know.
# More: docs/how-it-was-made/tags.md#the-sets
SETS = (('important', tr('Important')), ('caution', tr('Caution')), ('info', tr('Informative')), ('configs', tr('Configs')), ('state', tr('State')))
# key: (set, name, colors, what it means, what to do)
_T = {
    'todo': ('important', tr('Needs patch'), bright(RED), tr('Two of your mods need a patch to work together, and it\'s not installed.'), tr('Install it.')),
    'master': ('important', tr('Missing master'), bright('#e02b21'), tr('It needs a plugin you don\'t have or that\'s off, making the game prone to crashing.'), tr('Install it or turn it on.')),
    'update': ('important', tr('Update'), bright(NEW), tr('A newer version is out.'), tr('Get it when you\'re ready.')),
    'uptodate': ('important', tr('Up to Date'), quiet(NEW), tr('You have the newest version.'), ''),
    'load': ('caution', tr('Load order'), bright(YELLOW), tr('It loads in the wrong spot.'), tr('Move it, or sort.')),
    'replaced': ('caution', tr('Replaced'), bright('#f0dc01'), tr('Another mod\'s version is used instead of this one.'), tr('Fine if you meant it.')),
    'check': ('caution', tr('Mod check'), bright('#f0dc02'), tr('Something in this mod won\'t work as it is.'), ''),
    'info': ('info', tr('Please Define'), bright('#ab49a6'), tr('The plugin isn\'t sure about this one.'), tr('Tell it what\'s right, and report it to help everyone.')),
    'unneeded': ('info', tr('Not needed'), quiet(PURPLE, .27), tr('Left over: the mod it was for is gone.'), tr('Safe to remove.')),
    'wait': ('info', tr('Not needed yet'), quiet(PURPLE), tr('For a mod you don\'t have. It\'ll tell you if you ever need it.'), ''),
    'done': ('info', tr('Installed'), quiet(PURPLE), tr('You have this one.'), ''),
    'alt': ('info', tr('Other option picked'), quiet(PURPLE), tr('You chose something else in this group.'), ''),
    'ignored': ('info', tr('Ignored'), quiet(PURPLE), tr('You told the plugin to ignore it.'), ''),
    'used': ('configs', tr('In use'), bright('#2fd47a'), tr('Several mods have this file. The game uses this one.'), ''),
    'edited': ('configs', tr('Edited'), quiet(GOLD), tr('You changed a file or a choice here.'), tr('The original is backed up.')),
    'rules': ('configs', tr('Rules'), quiet(GOLD), tr('Tells a tool like SPID or KID what to do.'), ''),
    'other': ('configs', tr('Other files'), quiet(GOLD), tr('Probably not a settings file.'), ''),
    'on': ('state', tr('ON'), ('#23382f', '#d9f5ea'), tr('It\'s used in your game.'), ''),
    'off': ('state', tr('OFF'), ('#3a3a3e', '#b5b5b9'), tr('It isn\'t used in your game.'), ''),
}
# NOTE: Only what's really important pulses, and "Please Define", so that more people tell the plugin what's right.
# More: docs/how-it-was-made/tags.md#glow-and-pulse
GLOW = {_T[k][2][0]: None for k in ('update', 'load', 'replaced', 'check', 'unneeded', 'used')}
PULSE = {_T['todo'][2][0]: 1.4, _T['master'][2][0]: 1.4, _T['info'][2][0]: 2.2}         # background: seconds for one beat


def tip(k):
    _set, _name, _c, what, do = _T[k]
    return what + ('\n' + do if do else '')


def rich(k, text=''):
    """The tooltip of one tag: only what it means, small. The name is on the tag, and the mouse turns into a hand if it's a button."""
    return small(' '.join(x for x in (text or _T[k][3], _T[k][4]) if x))


def small(text):
    """A small tooltip. The lines are broken here, because Qt leaves an empty strip below small text it wraps itself."""
    import html
    import textwrap
    return '<p style="white-space:nowrap; font-size:small; margin:0">' + '<br>'.join(html.escape(x) for x in textwrap.wrap(text, 52)) + '</p>'


def style(k):
    """(name, background, text color, tooltip), the way the lists want it"""
    return (_T[k][1], *_T[k][2], tip(k))


def name(k):
    return _T[k][1]


def tag(k):
    """(text, background, text color, shape, key), for a cell with several tags"""
    return (_T[k][1], *_T[k][2], {'on': ON, 'off': OFF}.get(k, False), k)


def in_set(s):
    return [k for k, v in _T.items() if v[0] == s]


def category(text):
    bg, fg = quiet(GREY, .3)
    return text, bg, fg, True, None


def label(text, color):
    return text, *bright(color), LABEL, None


# ---------------------------------------------------------------- the beat
class _Beat(QObject):
    """Lets the pulsing tags that are on the screen move. A tag that's drawn says where it is; every beat only those spots are
    drawn again. Nothing pulsing in view, or another program in front: nothing happens at all. While you move the window, or while
    mods are read in the background, they hold still: drawing them would hold up the window."""

    def __init__(self):
        super().__init__()
        self.spots, self.timer, self.places = {}, None, {}

    def now(self, bg):
        """0 to 1, and back"""
        return .5 + .5 * math.cos(time.monotonic() * 2 * math.pi / PULSE[bg])

    def seen(self, view, rect):
        if view is None or not animated():
            return
        self.spots.setdefault(id(view), (view, set()))[1].add((rect.x(), rect.y(), rect.width(), rect.height()))
        if self.timer is None:
            self.timer = QTimer(self)
            self.timer.setInterval(90)
            self.timer.timeout.connect(self.step)
        if not self.timer.isActive():
            self.timer.start()

    def step(self):
        spots, self.spots = self.spots, {}
        wait, places, away = aside.busy(), {}, True
        for view, rects in spots.values():
            try:
                if not view.isVisible():
                    continue
                w = view.window()
                at = places[id(w)] = QWidget.pos(w)             # the installer has a pos of its own
                away = away and not w.isActiveWindow()
                if wait or not w.isActiveWindow() or self.places.get(id(w), at) != at:         # draw it once more when it's quiet
                    self.spots[id(view)] = (view, rects)
                    continue
                for r in rects:
                    view.update(*r)
            except RuntimeError:                                # the list is gone
                continue
        self.places = places
        self.timer.setInterval(600 if away else 90)             # another program is in front, such as the game
        if not self.spots and not spots:
            self.timer.stop()


BEAT = _Beat()


def animated():
    """No, when animations are turned off in Windows."""
    app = QApplication.instance()
    return app is not None and app.style().styleHint(QStyle.StyleHint.SH_Widget_Animation_Duration) > 0


# ---------------------------------------------------------------- drawing one tag
def width(fm, text, shape):
    if shape in (ON, OFF):
        return max(fm.horizontalAdvance(tr('ON')), fm.horizontalAdvance(tr('OFF'))) + 25
    return fm.horizontalAdvance(text) + (27 if shape == LABEL else 14)


def draw(p, box, text, bg, fg, shape=False, view=None):
    """box: a QRectF. The font is the painter's. view: the widget it's on, for the ones that pulse."""
    p.save()
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    round_ = box.height() / 2 if shape is True else 5 if shape in (ON, OFF) else 3
    edge, power = look.EDGES.get(bg), 1.
    if shape in (ON, OFF):
        edge = GREEN if shape == ON else '#6b6b70'
    elif bg in PULSE or bg in GLOW:
        if bg in PULSE and animated():
            power = BEAT.now(bg)
            if view is not None:
                BEAT.seen(view, box.adjusted(-5, -5, 5, 5).toRect())
        c = QColor(edge or bg)
        p.setBrush(Qt.BrushStyle.NoBrush)
        for grow, a in ((3.2, 38), (2.2, 70), (1.2, 125)):
            c.setAlpha(int(a * (.15 + .85 * power)))
            p.setPen(QPen(c, 1.4))
            p.drawRoundedRect(box.adjusted(-grow, -grow, grow, grow), round_ + grow, round_ + grow)
    inner = box.adjusted(.5, .5, -.5, -.5)
    fill = QColor(bg)
    if bg in PULSE:
        fill = QColor(mix(bg, DARK, .62 + .38 * power))
    p.setPen(QColor(edge) if edge else Qt.PenStyle.NoPen)
    p.setBrush(fill)
    if shape == LABEL:                                          # a paper label, with a hole
        y, mid, tail = inner, inner.center().y(), 9
        p.drawPolygon(QPolygonF([QPointF(y.left(), mid), QPointF(y.left() + tail, y.top()), QPointF(y.right(), y.top()), QPointF(y.right(), y.bottom()), QPointF(y.left() + tail, y.bottom())]))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(DARK))
        p.drawEllipse(QPointF(y.left() + tail + 1.5, mid), 2.4, 2.4)
        inner = inner.adjusted(15, 0, -4, 0)
    else:
        p.drawRoundedRect(inner, round_, round_)
    if shape in (ON, OFF):
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor('#38e6a4' if shape == ON else '#66666c'))
        p.drawEllipse(QPointF(inner.left() + 9, inner.center().y()), 3.2, 3.2)
        inner = inner.adjusted(16, 0, -3, 0)
        p.setPen(QColor(fg))
        p.drawText(inner, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, text)
    else:
        p.setPen(QColor(fg))
        p.drawText(inner, Qt.AlignmentFlag.AlignCenter, text)
    p.restore()


class Hand(QObject):
    """The mouse turns into a hand over a tag you can click."""

    def __init__(self, tree):
        super().__init__(tree)
        self.tree, self.on, self.at, self.cols = tree, False, None, {}         # cols: {column: (role, is it a button?)}
        tree.setMouseTracking(True)
        tree.viewport().installEventFilter(self)

    def eventFilter(self, o, ev):
        if ev.type() == QEvent.Type.MouseButtonRelease:
            self.at = ev.position()
        if ev.type() in (QEvent.Type.MouseMove, QEvent.Type.Leave):
            on = False
            if ev.type() == QEvent.Type.MouseMove and not ev.buttons():
                pos = ev.position().toPoint()
                ix = self.tree.indexAt(pos)
                d = self.tree.itemDelegateForIndex(ix) if ix.isValid() else None
                if ix.isValid() and ix.column() in self.cols:
                    role, can = self.cols[ix.column()]
                    chip = ix.data(role)
                    on = bool(chip) and can(self.tree.itemFromIndex(ix)) and chip_box(self.tree.visualRect(ix), self.tree.font(), chip)[0].contains(QPointF(pos))
                elif isinstance(d, TagDelegate) and ix.data(TAGS_ROLE):
                    op = QStyleOptionViewItem()
                    op.initFrom(self.tree)
                    op.rect, op.font = self.tree.visualRect(ix), self.tree.font()
                    on = bool(d.at(op, ix, pos))
            if on != self.on:
                self.on = on
                self.tree.viewport().setCursor(Qt.CursorShape.PointingHandCursor) if on else self.tree.viewport().unsetCursor()
        return False


class TagDelegate(QStyledItemDelegate):
    """Draws the tags of a cell next to each other. clicked(index, key): a tag, or the ON/OFF button in front of them."""

    def __init__(self, parent=None, clicked=None, say=None):
        """say(what it's about, tag): its own tooltip, or None for the usual one"""
        super().__init__(parent)
        self.clicked, self.say, self._down = clicked, say, None
        if parent is not None and clicked is not None:
            self._hand = Hand(parent)

    @staticmethod
    def _font(option):
        f = QFont(option.font)
        f.setBold(True)
        return f

    def _boxes(self, option, tags):
        """[(QRectF, tag)], and how many there was no room for"""
        fm, r, out = QFontMetrics(self._font(option)), option.rect, []
        h = min(r.height() - 4, fm.height() + 1)
        x, y, end = r.x() + 5, r.y() + (r.height() - h) / 2, r.right() - 4
        for i, t in enumerate(tags):
            w = width(fm, t[0], t[3])
            if x + w > end and i:
                return out, len(tags) - i, x
            out.append((QRectF(x, y, w, h), t))
            x += w + (9 if t[3] in (ON, OFF) or t[1] in GLOW or t[1] in PULSE else 6)
        return out, 0, x

    def paint(self, p, option, index):
        super().paint(p, option, index)
        tags = index.data(TAGS_ROLE)
        if not tags:
            return
        p.save()
        p.setClipRect(option.rect)
        p.setFont(self._font(option))
        boxes, more, x = self._boxes(option, tags)
        view = option.widget.viewport() if option.widget is not None and hasattr(option.widget, 'viewport') else None
        for box, t in boxes:
            draw(p, box, *t[:4], view=view)
        if more:                                                # no room: say how many more there are
            p.setPen(option.palette.color(option.palette.ColorRole.Text))
            p.drawText(QRectF(x, option.rect.y(), 40, option.rect.height()), Qt.AlignmentFlag.AlignVCenter, f'+{more}')
        p.restore()

    def helpEvent(self, ev, view, option, index):
        """Each tag has its own tooltip, not one for the whole cell."""
        if ev.type() == QEvent.Type.ToolTip and index.data(TAGS_ROLE):
            self.initStyleOption(option, index)
            found = self.over(option, index, ev.pos())
            if found is None:
                QToolTip.hideText()
            else:
                box, t = found
                k = t[4]
                text = self.say(index.siblingAtColumn(0).data(Qt.ItemDataRole.UserRole + 2), t) if self.say is not None else None
                QToolTip.showText(ev.globalPos(), text or (rich(k) if k in _T else ''), view, box.toRect())
            return True
        return super().helpEvent(ev, view, option, index)

    def sizeHint(self, option, index):
        s = super().sizeHint(option, index)
        return QSize(s.width(), max(s.height(), 23))

    def over(self, option, index, pos):
        """(where it is, the tag) at this spot, or None"""
        tags = index.data(TAGS_ROLE)
        return next(((box, t) for box, t in self._boxes(option, tags)[0] if box.contains(QPointF(pos))), None) if tags else None

    def at(self, option, index, pos):
        got = self.over(option, index, pos)
        return got[1][4] if got else None

    def editorEvent(self, ev, model, option, index):
        if self.clicked is not None and ev.type() in (QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonRelease) and ev.button() == Qt.MouseButton.LeftButton:
            k, was = self.at(option, index, ev.position().toPoint()), self._down
            if ev.type() == QEvent.Type.MouseButtonPress:
                self._down = (index.row(), index.parent().row(), k) if k else None
            elif k and was == (index.row(), index.parent().row(), k):
                self._down = None
                QTimer.singleShot(0, lambda c=self.clicked, i=index.siblingAtColumn(0).data(Qt.ItemDataRole.UserRole + 2), k=k: c(i, k))    # what it's about (MOD_ROLE)
                return True
        return super().editorEvent(ev, model, option, index)


# ---------------------------------------------------------------- a cell with one tag
def shape_of(bg):
    return ON if bg == _T['on'][2][0] else OFF if bg == _T['off'][2][0] else False


def chip_box(rect, font, chip):
    """Where the tag is in its cell"""
    f = QFont(font)
    f.setBold(True)
    fm = QFontMetrics(f)
    h = min(rect.height() - 4, fm.height() + 1)
    return QRectF(rect.x() + 5, rect.y() + (rect.height() - h) / 2, min(width(fm, chip[0], shape_of(chip[1])), rect.width() - 10), h), f


def hit(tree, item, col, role):
    """Was the tag itself clicked, and not just its cell? tree: one with a Hand, which knows where the click was."""
    chip, at = item.data(col, role), tree._hand.at
    return bool(chip and at is not None) and chip_box(tree.visualRect(tree.indexFromItem(item, col)), tree.font(), chip)[0].contains(at)


def chip_at(tree, pos, col, role):
    """The line whose tag is at this spot, or None"""
    ix = tree.indexAt(pos)
    it = tree.itemFromIndex(ix) if ix.isValid() and ix.column() == col else None
    chip = it.data(col, role) if it is not None else None
    return it if chip and chip_box(tree.visualRect(ix), tree.font(), chip)[0].contains(QPointF(pos)) else None


def tag_at(tree, pos):
    """(line, tag) at this spot, in a list with several tags in a cell, or (None, None)"""
    ix = tree.indexAt(pos)
    d = tree.itemDelegateForIndex(ix) if ix.isValid() else None
    if not isinstance(d, TagDelegate):
        return None, None
    op = QStyleOptionViewItem()
    op.initFrom(tree)
    op.rect, op.font = tree.visualRect(ix), tree.font()
    got = d.over(op, ix, pos)
    return (tree.itemFromIndex(ix), got[1]) if got else (None, None)


class Menu(QMenu):
    """A right-click menu: add(text, what it does), then show(where)"""

    def __init__(self, parent):
        super().__init__(parent)
        self.acts = {}

    def add(self, text, do, to=None):
        a = (to or self).addAction(text.replace('&', '&&'))
        self.acts[a] = do
        return a

    def show_at(self, tree, pos):
        got = self.exec(tree.viewport().mapToGlobal(pos)) if self.acts else None
        if got in self.acts:
            self.acts[got]()


def button_menu(tree, buttons, many=None):
    """Right-click a line: the buttons next to the list that work for it. many(menu, lines): what's in it for several selected lines"""
    def show(pos):
        it = tree.itemAt(pos)
        if it is None or not it.flags() & Qt.ItemFlag.ItemIsSelectable:
            return
        m, picked = Menu(tree), tree.selectedItems()
        if many is not None and it.isSelected() and len(picked) > 1:
            many(m, picked)
            return m.show_at(tree, pos)
        tree.setCurrentItem(it)
        for b in buttons:
            if not b.isHidden() and b.isEnabled() and b.text():
                m.add(b.text().replace('&&', '&'), b.click)
        m.show_at(tree, pos)
    tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
    tree.customContextMenuRequested.connect(show)


def button(tree, col, role, do, can=lambda it: True):
    """The tags in this column are buttons: do(item) when one is clicked. can(item): is this one a button?"""
    hand = getattr(tree, '_hand', None) or Hand(tree)
    tree._hand = hand
    hand.cols[col] = (role, can)
    tree.itemClicked.connect(lambda it, c: c == col and can(it) and hit(tree, it, col, role) and QTimer.singleShot(0, lambda: do(it)))
