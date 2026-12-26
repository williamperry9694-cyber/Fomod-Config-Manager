"""Select several lines with Shift: drag over them with the mouse, or use the arrow keys. It's the same for all the lists of the plugin."""
from PyQt6.QtCore import QEvent, QItemSelection, QItemSelectionModel, QObject, QPersistentModelIndex, QPoint, Qt, QTimer
from PyQt6.QtGui import QColor, QKeyEvent, QPainter, QPen
from PyQt6.QtWidgets import QAbstractItemView, QApplication, QComboBox, QListView, QTreeView, QWidget

from . import arrows

EDGE = 24                       # this close to the top or bottom, the list scrolls by itself
HEADS = (Qt.ItemDataRole.UserRole + 1, Qt.ItemDataRole.UserRole + 82)       # GROUP_ROLE and SEP_ROLE: headings, which aren't selected
_FLAG = QItemSelectionModel.SelectionFlag
_MOVES = (Qt.Key.Key_Up, Qt.Key.Key_Down, Qt.Key.Key_PageUp, Qt.Key.Key_PageDown, Qt.Key.Key_Home, Qt.Key.Key_End)


class Ring(QWidget):
    """The outline around the line you're on, while other lines are marked"""
    def __init__(self, view):
        super().__init__(view.viewport())
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.hide()

    def paintEvent(self, _ev):
        from . import look
        p = QPainter(self)
        p.setPen(QPen(QColor(look.text_color()), 1, Qt.PenStyle.DashLine))     # not the accent colour: marked lines have that one
        p.drawRect(self.rect().adjusted(0, 0, -1, -1))
        p.end()


# NOTE: While Shift is held, a click only selects. The list never sees it, so nothing opens, no tag works as a button, and no plugin is
# dragged by accident. Without Shift, dragging selects nothing. If the mouse was too fast and skipped a line, that one is selected too.
# Going back lets lines go again.
# More: docs/how-it-was-made/window.md#shift-and-drag
class Sweep(QObject):
    """The mouse, for one list."""

    def __init__(self, view):
        super().__init__(view)
        self.view, self.first, self.last, self.anchor, self.live, self.moved, self.at, self.before = view, None, None, None, False, False, None, None
        self.still = self.over = False                  # a drag without Shift, and what's left of one after Shift was let go
        self.keep = self.tap = False                    # keep: lines are marked, so the arrow keys only move. tap: Shift is down, and nothing else yet
        self.start = None                               # where Shift + arrow keys began
        self.ring = Ring(view)
        self.roll = QTimer(self)
        self.roll.setInterval(35)
        self.roll.timeout.connect(self._scroll)
        view.installEventFilter(self)
        view.viewport().installEventFilter(self)

    def eventFilter(self, o, ev):
        t = ev.type()
        if o is not self.view and t == QEvent.Type.Paint:
            QTimer.singleShot(0, self._ring)
            return False
        if o is self.view and t in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease, QEvent.Type.FocusOut) and self._keys(t, ev):
            return True
        if t in (QEvent.Type.MouseButtonPress, QEvent.Type.Wheel):
            self.tap = False
        if t == QEvent.Type.KeyPress:
            return bool(o is self.view and ev.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and ev.modifiers() & Qt.KeyboardModifier.ShiftModifier)
        if t not in (QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonRelease, QEvent.Type.MouseMove, QEvent.Type.MouseButtonDblClick) or o is self.view:
            return False
        if self.live:
            if t == QEvent.Type.MouseMove:
                if not ev.buttons() & Qt.MouseButton.LeftButton:            # let go outside the window
                    self._end()
                    return True
                if not ev.modifiers() & Qt.KeyboardModifier.ShiftModifier:  # Shift was let go: it stops right here
                    self._end()
                    self.over = True
                    return True
                self.at = ev.position().toPoint()
                self._over()
            elif t == QEvent.Type.MouseButtonRelease and ev.button() == Qt.MouseButton.LeftButton:
                self._end()
            return True
        if t == QEvent.Type.MouseMove:                                      # without Shift, dragging selects nothing
            return bool(ev.buttons() & Qt.MouseButton.LeftButton and (self.still or self.over))
        if ev.button() != Qt.MouseButton.LeftButton:
            return False
        if t == QEvent.Type.MouseButtonRelease and self.over:
            self.over = False
            return True
        self.over = False
        ix = self.view.indexAt(ev.position().toPoint())
        if not ev.modifiers() & Qt.KeyboardModifier.ShiftModifier:
            if t == QEvent.Type.MouseButtonPress:
                self.anchor = QPersistentModelIndex(ix.siblingAtColumn(0)) if ix.isValid() else None
                self.keep = bool(ev.modifiers() & Qt.KeyboardModifier.ControlModifier)
                self.still = not (self.view.dragEnabled() and ix.isValid())             # lists where you can move lines still do that
            return self._one(t, ix, ev)
        if t != QEvent.Type.MouseButtonRelease and ix.isValid() and self.view.selectionMode() != QAbstractItemView.SelectionMode.NoSelection:
            self._start(ix, ev)
        return True

    # NOTE: In a list of tags, a click picks only that tag, and another click on it lets it go. Ctrl or Shift adds one to the others. Qt
    # adds with every click, so going from one tag to the next picked both, and hardly anything has both.
    # More: docs/how-it-was-made/window.md#marking-with-the-keys
    def _one(self, t, ix, ev):
        v = self.view
        if v.selectionMode() != QAbstractItemView.SelectionMode.MultiSelection or t == QEvent.Type.MouseButtonRelease \
                or ev.modifiers() & Qt.KeyboardModifier.ControlModifier:
            return False
        ix, model = ix.siblingAtColumn(0), v.selectionModel()
        v.setFocus(Qt.FocusReason.MouseFocusReason)
        self.over = True                                # and nothing more until the button is let go
        if self._can(ix):
            off = [(x.row(), x.parent()) for x in model.selectedRows()] == [(ix.row(), ix.parent())]
            model.setCurrentIndex(ix, _FLAG.NoUpdate)
            model.select(ix, (_FLAG.Clear if off else _FLAG.ClearAndSelect) | _FLAG.Rows)
        return True

    # NOTE: Shift marks the line you're on, and then the arrow keys only move, so the marked lines stay. Without a mark they select, as in
    # any other list. The mark is set when Shift is let go, because before that it could still become a Shift+click or Shift+arrow.
    # More: docs/how-it-was-made/window.md#marking-with-the-keys
    def _keys(self, t, ev):
        """True: handled here, the list doesn't see it"""
        v, Mod = self.view, Qt.KeyboardModifier
        if t == QEvent.Type.FocusOut or v.selectionMode() == QAbstractItemView.SelectionMode.NoSelection or getattr(v, 'live', False):
            self.tap, self.start = False, None
            return False
        if ev.key() == Qt.Key.Key_Shift:
            if ev.isAutoRepeat():
                return False
            if t == QEvent.Type.KeyPress:
                self.tap, self.start = not ev.modifiers() & (Mod.ControlModifier | Mod.AltModifier), None
            else:
                if self.tap:
                    self._mark()
                self.tap, self.start = False, None
            return False
        if t == QEvent.Type.KeyRelease:
            return False
        self.tap = False
        self.keep = self.keep and v.selectionModel().hasSelection()
        mods = ev.modifiers() & ~Mod.KeypadModifier
        if ev.key() in (Qt.Key.Key_Up, Qt.Key.Key_Down) and mods == Mod.ShiftModifier:
            self._row(ev.key() == Qt.Key.Key_Down)
            return True
        if self.keep and mods == Mod.NoModifier:
            if ev.key() in _MOVES and v.selectionMode() == QAbstractItemView.SelectionMode.ExtendedSelection:
                QApplication.sendEvent(v, QKeyEvent(t, ev.key(), Mod.ControlModifier))      # with Ctrl, a list moves without selecting
                return True
            if ev.key() == Qt.Key.Key_Escape:                               # lets the marks go. The next Esc closes the window
                self.keep = False
                self._select(v.currentIndex(), _FLAG.ClearAndSelect)
                return True
        return False

    def _can(self, ix):
        return ix.isValid() and bool(ix.flags() & Qt.ItemFlag.ItemIsSelectable) and not any(ix.data(r) for r in HEADS)

    def _select(self, ix, how):
        ix = ix.siblingAtColumn(0)
        self.view.selectionModel().select(ix, (how if self._can(ix) else _FLAG.Clear) | _FLAG.Rows)
        self.view.viewport().update()

    def _mark(self):
        """Marks the line you're on, or takes its mark away again"""
        v, ix = self.view, self.view.currentIndex().siblingAtColumn(0)
        if not self._can(ix):
            return
        on = v.selectionModel().isSelected(ix)
        if self.keep or v.selectionMode() == QAbstractItemView.SelectionMode.MultiSelection:
            self._select(ix, _FLAG.Deselect if on else _FLAG.Select)
        elif not on:
            self._select(ix, _FLAG.ClearAndSelect)
        self.keep = v.selectionModel().hasSelection()
        v.viewport().update()

    def _row(self, down):
        """Shift and an arrow key: one line further, all in a row. Going back lets them go again."""
        v, now = self.view, self.view.currentIndex().siblingAtColumn(0)
        if not now.isValid():
            return
        if self.start is None or not self.start.isValid():
            multi = v.selectionMode() == QAbstractItemView.SelectionMode.MultiSelection
            self.before = QItemSelection(v.selectionModel().selection()) if self.keep or multi else QItemSelection()
            self.start = QPersistentModelIndex(now) if self._can(now) else None
        deep, ix = _deep(_index(self.start)) if self.start is not None else None, self._next(now, down).siblingAtColumn(0)
        while ix.isValid() and not (self._can(ix) and (deep is None or _deep(ix) == deep)):     # not the headings, or the files under a mod
            ix = self._next(ix, down).siblingAtColumn(0)
        if not ix.isValid():
            ix = now
        if self.start is None:
            if not self._can(ix):
                return
            self.start = QPersistentModelIndex(ix)
        self._pick(_index(self.start), ix)
        self.anchor, self.keep = self.start, True
        v.selectionModel().setCurrentIndex(ix, _FLAG.NoUpdate)
        v.scrollTo(ix)
        if hasattr(v, 'itemSelectionChanged'):
            v.itemSelectionChanged.emit()

    def _ring(self):
        try:
            v, ix = self.view, self.view.currentIndex()
            r = v.visualRect(ix) if self.keep and ix.isValid() and v.selectionModel().hasSelection() else None
            if r is None or r.height() <= 0:
                self.ring.hide()
                return
            r.setLeft(0)
            r.setWidth(v.viewport().width())
            if self.ring.geometry() != r:
                self.ring.setGeometry(r)
            if self.ring.isHidden():
                self.ring.show()
                self.ring.raise_()
        except RuntimeError:                            # the list is gone
            pass

    def _start(self, ix, ev):
        v = self.view
        v.setFocus(Qt.FocusReason.MouseFocusReason)
        keep = ev.modifiers() & Qt.KeyboardModifier.ControlModifier or v.selectionMode() == QAbstractItemView.SelectionMode.MultiSelection
        self.before = v.selectionModel().selection() if keep else QItemSelection()
        self.first = self.last = QPersistentModelIndex(ix.siblingAtColumn(0))
        self.live, self.moved, self.at = True, False, ev.position().toPoint()
        self.roll.start()

    def _next(self, ix, down):
        v = self.view
        if isinstance(v, QTreeView):
            return v.indexBelow(ix) if down else v.indexAbove(ix)
        return ix.sibling(ix.row() + (1 if down else -1), ix.column())

    def _between(self, a, b):
        """The lines from a to b that can be selected: no headings, and only lines of the same kind (mods, or the files under them)"""
        v, out, deep = self.view, [], None
        down, ix = v.visualRect(b).y() >= v.visualRect(a).y(), a
        while ix.isValid():
            if ix.flags() & Qt.ItemFlag.ItemIsSelectable and not any(ix.data(r) for r in HEADS):
                n = _deep(ix)
                deep = n if deep is None else deep
                if n == deep:
                    out.append(ix)
            if ix == b:
                break
            ix = self._next(ix, down).siblingAtColumn(0)
        return out

    def _pick(self, a, b):
        """Selects them. The page hears about it when you let go, so that nothing is filled in while you're still dragging."""
        got, m = QItemSelection(self.before), self.view.model()
        for ix in self._between(a, b):
            got.select(ix, m.index(ix.row(), m.columnCount(ix.parent()) - 1, ix.parent()))
        self.view.blockSignals(True)
        try:
            self.view.selectionModel().select(got, _FLAG.ClearAndSelect)
        finally:
            self.view.blockSignals(False)
        self.view.viewport().update()

    def _over(self):
        v = self.view
        if not self.first.isValid():                                        # the list was filled again meanwhile
            self.live = False
            self.roll.stop()
            return
        ix = v.indexAt(QPoint(max(0, min(self.at.x(), v.viewport().width() - 1)), max(0, min(self.at.y(), v.viewport().height() - 1)))).siblingAtColumn(0)
        if not ix.isValid() or ix == self.last and self.moved:
            return
        if not self.moved and ix == self.first:
            return
        self.moved, self.last = True, QPersistentModelIndex(ix)
        self._pick(_index(self.first), ix)

    def _scroll(self):
        if not QApplication.keyboardModifiers() & Qt.KeyboardModifier.ShiftModifier:
            return
        y, h, bar = self.at.y(), self.view.viewport().height(), self.view.verticalScrollBar()
        step = -1 if y < EDGE else 1 if y > h - EDGE else 0
        if step and self.moved:
            per = 1 if self.view.verticalScrollMode() == QAbstractItemView.ScrollMode.ScrollPerItem else 12
            bar.setValue(bar.value() + step * per)
            self._over()

    def _end(self):
        self.live = False
        self.roll.stop()
        v = self.view
        if not self.first.isValid():
            return
        if not self.moved:                                                  # a Shift+click: from the line you clicked before, up to this one
            start = self.anchor if self.anchor is not None and self.anchor.isValid() else None
            start = _index(start) if start else v.currentIndex().siblingAtColumn(0)
            if v.selectionMode() == QAbstractItemView.SelectionMode.MultiSelection or not start.isValid():
                start = _index(self.first)
            self._pick(start, _index(self.first))
        else:
            self.anchor = self.first
        self.keep = len(v.selectionModel().selectedRows()) > 1               # so the arrow keys don't undo it
        got = self.last if self.last.isValid() else self.first
        if _index(got).flags() & Qt.ItemFlag.ItemIsSelectable and not any(_index(got).data(r) for r in HEADS):
            v.selectionModel().setCurrentIndex(_index(got), _FLAG.NoUpdate)
        if hasattr(v, 'itemSelectionChanged'):
            v.itemSelectionChanged.emit()


def _deep(ix):
    """0 for a line at the top, 1 for one under it, ..."""
    n, up = 0, ix.parent()
    while up.isValid():
        n, up = n + 1, up.parent()
    return n


def _index(p):
    return p.model().index(p.row(), p.column(), p.parent())


def everywhere(window):
    """For all the lists in this window. Calling it again only adds the new ones."""
    for v in window.findChildren(QAbstractItemView):
        if isinstance(v, (QTreeView, QListView)) and not isinstance(v.parent(), QComboBox) and not hasattr(v, '_pw_sweep') \
                and v.window() is window:
            if v.selectionMode() == QAbstractItemView.SelectionMode.SingleSelection:
                v.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
            v._pw_sweep = Sweep(v)
    if not hasattr(window, 'arrows'):
        window.arrows = arrows.Arrows(window)
