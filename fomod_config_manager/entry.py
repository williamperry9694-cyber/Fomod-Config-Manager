"""Quick ways in from MO2's own window: a button on its top bar, and clicking a mod's badge (F or pencil).

MO2 has no official way for a plugin to do either, so both look for the parts they need and leave everything alone if
they aren't there. No files of MO2's are changed."""
import os
from collections import Counter

from PyQt6.QtCore import QEvent, QObject, QRect, QSize, Qt, QTimer
from PyQt6.QtGui import QAction, QColor, QIcon, QImage, QPainter, QPixmap
from PyQt6.QtWidgets import QStyle, QStyleOptionViewItem, QToolBar, QToolTip, QTreeView

from . import crashcatch, engine
from .lang import tr

HERE = os.path.dirname(os.path.abspath(__file__))
ICON = os.path.join(HERE, 'fomod_badge.png')            # small: the badge in the mod list
APP_ICON = os.path.join(HERE, 'app_icon.png')           # the same F with the vines drawn out, for the top bar and windows
F_LEFT, F_WIDTH = .19, .66                              # where the green F is in the badge, as a part of its width

BUTTON = 'fomod_config_manager_button'      # not "custom__...": MO2 rebuilds the buttons with that name
# The bar and the button are kept here on purpose. Without that, Python can take them for garbage and empty the function
# behind the button while MO2 still shows it, and the next click crashes MO2.
_state = {'window': None, 'badge': None, 'bar': None, 'button': None}


# NOTE: Two versions of the icon: the simple one stays readable where the detailed one can't.
# More: docs/how-it-was-made/badges.md#a-new-face
def icon():
    """The plugin's own icon: detailed in the top bar, simple where it's tiny (menus, window titles)."""
    i = QIcon()
    big = QPixmap(APP_ICON)
    for z in (16, 20, 24):
        i.addPixmap(QPixmap(ICON).scaled(z, z, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
    for z in range(28, 129, 4):                         # the top bar's button can be any size: have one that fits
        i.addPixmap(big.scaled(z, z, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
    i.addPixmap(big)
    return i


def _toolbar(window):
    return window.findChild(QToolBar, 'toolBar') or next(iter(window.findChildren(QToolBar)), None)


# NOTE: Puts the F button on MO2's top bar. If the bar isn't found, nothing happens.
# More: docs/how-it-was-made/badges.md#being-a-good-guest
def show_button(tool, on):
    """Add or remove the top bar button. Returns True if it's there afterwards."""
    window = _state['window']
    bar = _toolbar(window) if window is not None else None
    if bar is None:
        return False
    for a in bar.actions():
        if a.objectName() == BUTTON:
            bar.removeAction(a)
            a.deleteLater()
    _state['button'] = None
    if not on:
        return False
    a = QAction(icon(), 'Fomod && Config Manager', bar)
    a.setObjectName(BUTTON)
    a.setToolTip(tr('Open Fomod & Config Manager'))
    a.setStatusTip(tr('Open Fomod & Config Manager: patches, installer choices and config files'))
    a.triggered.connect(lambda _=False: tool.display())
    _state['button'] = a
    # MO2 keeps your programs' buttons right before its last separator: join them there
    seps = [x for x in bar.actions() if x.isSeparator()]
    if seps:
        bar.insertAction(seps[-1], a)
    else:
        bar.addAction(a)
    if _state['bar'] is not bar:
        _state['bar'] = bar
        bar.iconSizeChanged.connect(_enlarge)           # MO2 can change the size of its buttons while it runs
    _enlarge()
    b = bar.widgetForAction(a)
    if b is not None and hasattr(b, 'pressed'):
        crashcatch.watch(b, 'MO2\'s top bar', 'F')
    return True


# NOTE: A square icon looks small in MO2's wide buttons, so it gets a little extra.
# More: docs/how-it-was-made/badges.md#a-new-face
def _enlarge(_size=None):
    """The button's icon is square, so in MO2's wide buttons it looks smaller than the rest: give it a little extra."""
    bar, a = _state['bar'], _state['button']
    b = bar.widgetForAction(a) if bar is not None and a is not None else None
    if b is not None and hasattr(b, 'setIconSize'):
        z = bar.iconSize()
        side = round(min(z.width(), z.height()) * 1.12)
        b.setIconSize(QSize(max(side, z.width()), side))


# NOTE: Finds the badge by its colour, because MO2 doesn't say where it drew it.
# More: docs/how-it-was-made/badges.md#clicking-a-badge
def _badge_span(image, blue=False):
    """Where the F badge (or the blue pencil) is drawn in a picture of the cell: (left, right) in pixels, or None. Found
    by its colour (the F is green): MO2 doesn't tell plugins where it puts each icon, and shrinks them to a few pixels when
    the column is narrow. MO2 also colours whole rows (green and red for conflicts), so only what differs from the row counts."""
    edge = Counter(image.pixelColor(min(1, image.width() - 1), y).rgb() for y in range(image.height())).most_common(1)[0][0]
    row = QColor(edge)

    def ours(x, y):
        c = image.pixelColor(x, y)
        r, g, b = c.red(), c.green(), c.blue()
        if abs(r - row.red()) + abs(g - row.green()) + abs(b - row.blue()) < 50:
            return False
        if blue:
            return b > 150 and b - r > 75 and b - g > 40 and g - r > 25
        return g > 62 and g - r > 26 and g - b > 26

    spans, start, last = [], None, None
    for x in range(image.width()):
        if sum(ours(x, y) for y in range(image.height())) >= 2:
            if start is None or x - last > 2:
                start = x
                spans.append([x, x])
            spans[-1][1] = last = x
    r = image.devicePixelRatio()
    spans = [(a, b) for a, b in spans if (3 if blue else 2) * r <= b - a + 1 <= 20 * r]     # wider: a row coloured by the user
    if not spans:
        return None
    a, b = spans[-1]                                    # content types of plugins come last
    if not blue:                                        # the F is inside a frame, which is part of the badge too
        w = (b - a + 1) / F_WIDTH
        a, b = max(0, a - F_LEFT * w), min(image.width() - 1, b + (1 - F_LEFT - F_WIDTH) * w)
    return a, b


class _BadgeClick(QObject):
    """A click on a badge in the Content column. F: the plugin opens at that mod. Pencil: the file you edited last opens
    in the editor, with its place in Config files behind it. MO2 still gets the click."""

    def __init__(self, view, tool):
        super().__init__(view)
        self.view, self.tool, self.mod, self.misses = view, tool, None, 0
        self.seen, self.hand = (None, {}), False

    def _content_column(self):
        m = self.view.model()
        for c in range(m.columnCount()):
            if str(m.headerData(c, Qt.Orientation.Horizontal) or '') == 'Content':
                return c
        return 3                                        # MO2 in another language: the column's place in MO2 2.5

    def _badges(self, ix):
        """{'fomod' or 'edited': (left, right)} for the badges in this cell. Remembered while you stay on the cell."""
        name = str(ix.sibling(ix.row(), 0).data() or '')
        cell = self.view.visualRect(ix)
        c = getattr(self.tool, '_content', None)
        ready = c is not None and c._fomod is not None
        kinds = [k for k, key, mods in (('fomod', 'content_icon', c._fomod), ('edited', 'edited_icon', c._edited))
                 if name.lower() in mods and self.tool._on(key)] if ready else ['fomod']
        key = (name, cell.width(), cell.height(), tuple(kinds))
        if self.seen[0] != key:
            spans = {}
            if name and kinds and self.tool._org.modList().getMod(name) is not None:
                image = self._plain_cell(ix, cell)
                spans = {k: _badge_span(image, k == 'edited') for k in kinds}
                r = image.devicePixelRatio()
                spans = {k: (s[0] / r, s[1] / r) for k, s in spans.items() if s}
            self.seen = (key, spans)
        return name, self.seen[1]

    def _mod_at(self, pos, note=False):
        """(mod, 'fomod' or 'edited') of the badge at this spot, or None."""
        ix = self.view.indexAt(pos)
        if not ix.isValid() or ix.column() != self._content_column():
            return None
        name, spans = self._badges(ix)
        at = pos.x() - self.view.visualRect(ix).x()
        for k, (left, right) in spans.items():
            if left - 1 <= at <= right + 1:
                return name, k
        if note and spans and self.misses < 5:          # a few notes in the activity log, in case it never works
            self.misses += 1
            engine.act('click', 'MO2 mod list', f'Content column of {name}: not on a badge (clicked at {at}, badges at {spans})')
        return None

    def _tip(self, mod, kind):
        if kind == 'edited':
            got = next(iter(self.tool.edited_files(mod).values()), [])
            n = len(got)
            return (tr('File Edited: you edited {n} config file{s} in {mod}', n=n, s="s" * (n != 1), mod=mod)
                    + (tr('\nLast: {got} ({got2})', got=got[0][1].split("/")[-1], got2=got[0][0][:16]) if got else '')
                    + tr('\nClick to open it in the editor, at its place in Config files'))
        n = sum(r['installer'] == mod and r['status'] == engine.STATUS_TODO for r in self.tool._rows)
        return (tr('FOMOD: {mod} was installed with a FOMOD installer', mod=mod)
                + (tr('\n{n} patch{es} needed', n=n, es="es" * (n != 1)) if n else '')
                + tr('\nClick to see its patches and choices in Fomod & Config Manager'))

    # NOTE: Draws the cell again, out of sight and not selected. A selected row can have the badge's own colour.
    # More: docs/how-it-was-made/badges.md#clicking-a-badge
    def _plain_cell(self, ix, cell):
        """The cell as MO2 draws it, but not selected and not under the mouse: a theme can give those rows any colour."""
        v = self.view
        o = QStyleOptionViewItem()
        o.initFrom(v)
        o.widget = v
        o.rect = QRect(0, 0, cell.width(), cell.height())
        o.state = QStyle.StateFlag.State_Enabled
        o.decorationSize = v.iconSize()
        r = v.devicePixelRatioF()
        image = QImage(max(1, round(cell.width() * r)), max(1, round(cell.height() * r)), QImage.Format.Format_RGB32)
        image.setDevicePixelRatio(r)
        image.fill(v.palette().base().color())
        p = QPainter(image)
        try:
            v.itemDelegateForIndex(ix).paint(p, o, ix)
        finally:
            p.end()
        return image

    # NOTE: Watches for clicks on a badge. If this ever fails, it switches itself off until the next start.
    # More: docs/how-it-was-made/badges.md#being-a-good-guest
    def eventFilter(self, obj, ev):
        try:
            t = ev.type()
            if t == QEvent.Type.MouseButtonPress:
                self.mod = None
                if ev.button() == Qt.MouseButton.LeftButton and ev.modifiers() == Qt.KeyboardModifier.NoModifier:
                    self.seen = (None, {})              # look again: the icons may have changed
                    self.mod = self._mod_at(ev.position().toPoint(), note=True)
                    if self.mod:
                        crashcatch.step(f'Clicked the {"pencil" if self.mod[1] == "edited" else "F"} of "{self.mod[0]}" in MO2\'s mod list')
            elif t == QEvent.Type.MouseButtonRelease and self.mod:
                mod, self.mod = self.mod, None
                if self._mod_at(ev.position().toPoint()) == mod:        # not a drag that started on it
                    QTimer.singleShot(0, lambda: self.tool.open_edited(mod[0]) if mod[1] == 'edited'
                                      else self.tool.show_mod(mod[0]))
            elif t == QEvent.Type.ToolTip:
                hit = self._mod_at(ev.pos())
                if hit:                                 # anywhere else MO2 shows its own
                    QToolTip.showText(ev.globalPos(), self._tip(*hit), self.view.viewport())
                    return True
            elif t in (QEvent.Type.MouseMove, QEvent.Type.HoverMove, QEvent.Type.Leave):
                hand = t != QEvent.Type.Leave and self._mod_at(ev.position().toPoint()) is not None
                if hand != self.hand:
                    self.hand = hand
                    if hand:
                        self.view.viewport().setCursor(Qt.CursorShape.PointingHandCursor)
                    else:
                        self.view.viewport().unsetCursor()
            elif t == QEvent.Type.MouseButtonDblClick and self._mod_at(ev.position().toPoint()):
                return True                             # or MO2's own mod window would open on top
        except Exception as e:
            from . import crashlog
            self.view.viewport().removeEventFilter(self)
            crashlog.log('Clicking the F badge stopped working (switched off until the next start)', repr(e))
        return False


def attach(window, tool):
    """Called once MO2's window is ready."""
    _state['window'] = window
    try:
        if tool._on('toolbar_button'):
            if show_button(tool, True):
                engine.act('open', 'MO2 window', 'Added the button to the top bar')
    except Exception as e:
        tool._history.add('Top bar button unavailable', [f'This MO2 doesn\'t have the bar it goes on: {e}'])
    try:
        view = window.findChild(QTreeView, 'modList')
        if view is not None and _state['badge'] is None:
            _state['badge'] = _BadgeClick(view, tool)
            view.viewport().installEventFilter(_state['badge'])
            engine.act('open', 'MO2 window', 'F badges can be clicked')
        elif view is None:
            engine.act('open', 'MO2 window', 'F badges can\'t be clicked: the mod list wasn\'t found')
    except Exception as e:
        tool._history.add('F badge can\'t be clicked', [f'This MO2\'s mod list works differently: {e}'])
