"""Two quick ways in from MO2's own window: a button on its top bar, and clicking the F badge of a mod.

MO2 has no official way for a plugin to do either, so both look for the parts they need and leave everything alone if
they aren't there. No files of MO2's are changed."""
import os

from PyQt6.QtCore import QEvent, QObject, QRect, Qt, QTimer
from PyQt6.QtGui import QAction, QIcon, QImage, QPainter
from PyQt6.QtWidgets import QStyle, QStyleOptionViewItem, QToolBar, QTreeView

from . import engine

ICON = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fomod_badge.png')     # the same picture as the badge

BUTTON = 'fomod_config_manager_button'      # not "custom__...": MO2 rebuilds the buttons with that name
_state = {'window': None, 'badge': None}


def _toolbar(window):
    return window.findChild(QToolBar, 'toolBar') or next(iter(window.findChildren(QToolBar)), None)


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
    if not on:
        return False
    a = QAction(QIcon(ICON), 'Fomod && Config Manager', bar)
    a.setObjectName(BUTTON)
    a.setToolTip('Open Fomod & Config Manager')
    a.setStatusTip('Open Fomod & Config Manager: patches, installer choices and config files')
    a.triggered.connect(lambda _=False: tool.display())
    # MO2 keeps your programs' buttons right before its last separator: join them there
    seps = [x for x in bar.actions() if x.isSeparator()]
    if seps:
        bar.insertAction(seps[-1], a)
    else:
        bar.addAction(a)
    return True


def _badge_span(image):
    """Where the F badge is drawn in a picture of the cell: (left, right) in pixels, or None. Found by its orange: MO2
    doesn't tell plugins where it puts each icon, and shrinks them to a few pixels when the column is narrow."""
    def orange(x, y):
        c = image.pixelColor(x, y)
        r, g, b = c.red(), c.green(), c.blue()
        return r > 170 and r - g > 55 and g - b > 22 and g < 190

    spans, start, last = [], None, None
    for x in range(image.width()):
        if sum(orange(x, y) for y in range(image.height())) >= 2:
            if start is None or x - last > 2:
                start = x
                spans.append([x, x])
            spans[-1][1] = last = x
    r = image.devicePixelRatio()
    spans = [(a, b) for a, b in spans if 3 * r <= b - a + 1 <= 20 * r]     # wider: a row coloured by the user
    return spans[-1] if spans else None                                     # content types of plugins come last


class _BadgeClick(QObject):
    """A click on the F badge in the Content column opens the plugin at that mod. MO2 still gets the click."""

    def __init__(self, view, tool):
        super().__init__(view)
        self.view, self.tool, self.mod, self.misses = view, tool, None, 0

    def _content_column(self):
        m = self.view.model()
        for c in range(m.columnCount()):
            if str(m.headerData(c, Qt.Orientation.Horizontal) or '') == 'Content':
                return c
        return 3                                        # MO2 in another language: the column's place in MO2 2.5

    def _mod_at(self, pos):
        v = self.view
        ix = v.indexAt(pos)
        if not ix.isValid() or ix.column() != self._content_column():
            return None
        name = str(ix.sibling(ix.row(), 0).data() or '')
        if not name or self.tool._org.modList().getMod(name) is None:
            return None
        known = getattr(getattr(self.tool, '_content', None), '_fomod', None)
        if known is not None and name.lower() not in known:
            return None                                 # no badge on this one, whatever is orange there
        cell = v.visualRect(ix)
        image = self._plain_cell(ix, cell)
        span = _badge_span(image)
        at = (pos.x() - cell.x()) * image.devicePixelRatio()
        hit = bool(span) and span[0] - 1 <= at <= span[1] + 1
        if not hit and self.misses < 5:                 # a few notes in the activity log, in case it never works
            self.misses += 1
            engine.act('click', 'MO2 mod list', f'Content column of {name}: not on the F badge (clicked at {at:.0f}, '
                                                f'badge at {span}, cell {image.width()} wide)')
        return name if hit else None

    def _plain_cell(self, ix, cell):
        """The cell as MO2 draws it, but not selected and not under the mouse: some themes make those rows orange too."""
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

    def eventFilter(self, obj, ev):
        try:
            t = ev.type()
            if t == QEvent.Type.MouseButtonPress:
                self.mod = None
                if ev.button() == Qt.MouseButton.LeftButton and ev.modifiers() == Qt.KeyboardModifier.NoModifier:
                    self.mod = self._mod_at(ev.position().toPoint())
            elif t == QEvent.Type.MouseButtonRelease and self.mod:
                mod, self.mod = self.mod, None
                if self._mod_at(ev.position().toPoint()) == mod:        # not a drag that started on it
                    QTimer.singleShot(0, lambda: self.tool.show_mod(mod))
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
