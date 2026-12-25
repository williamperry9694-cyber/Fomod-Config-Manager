"""Hold Shift and drag over a list: every line you pass is selected. It's the same for all the lists of the plugin."""
from PyQt6.QtCore import QEvent, QItemSelection, QItemSelectionModel, QObject, QPersistentModelIndex, QPoint, Qt, QTimer
from PyQt6.QtWidgets import QAbstractItemView, QApplication, QComboBox, QListView, QTreeView

EDGE = 24                       # this close to the top or bottom, the list scrolls by itself
HEADS = (Qt.ItemDataRole.UserRole + 1, Qt.ItemDataRole.UserRole + 82)       # GROUP_ROLE and SEP_ROLE: headings, which aren't selected
_FLAG = QItemSelectionModel.SelectionFlag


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
        self.roll = QTimer(self)
        self.roll.setInterval(35)
        self.roll.timeout.connect(self._scroll)
        view.installEventFilter(self)
        view.viewport().installEventFilter(self)

    def eventFilter(self, o, ev):
        t = ev.type()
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
                self.still = not (self.view.dragEnabled() and ix.isValid())             # lists where you can move lines still do that
            return False
        if t != QEvent.Type.MouseButtonRelease and ix.isValid() and self.view.selectionMode() != QAbstractItemView.SelectionMode.NoSelection:
            self._start(ix, ev)
        return True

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
                n, up = 0, ix.parent()
                while up.isValid():
                    n, up = n + 1, up.parent()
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
        got = self.last if self.last.isValid() else self.first
        if _index(got).flags() & Qt.ItemFlag.ItemIsSelectable and not any(_index(got).data(r) for r in HEADS):
            v.selectionModel().setCurrentIndex(_index(got), _FLAG.NoUpdate)
        if hasattr(v, 'itemSelectionChanged'):
            v.itemSelectionChanged.emit()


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
