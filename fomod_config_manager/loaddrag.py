"""The list on the Load order page that you can drag plugins in. It only handles the mouse: what's allowed and what a move
causes is asked from the page."""
from PyQt6.QtCore import QEvent, Qt, QTimer
from PyQt6.QtWidgets import QAbstractItemView, QTreeWidget

EDGE = 30                       # this close to the top or bottom, the list scrolls by itself


# NOTE: Moves the rows while you drag, so you see the new order before you let go. It follows the mouse itself instead of
# using Qt's own drag and drop, because that one only shows a line, and takes the rows out of the list by itself.
# More: docs/how-it-was-made/load-order.md#dragging
class DragList(QTreeWidget):
    """page.drag_start(items) -> True to go on; page.drag_over(row item or None, below) while moving; page.drag_end(ok)."""

    def __init__(self, page=None):
        super().__init__()
        self.page, self.live, self._at, self._no = page, False, None, False
        self.setDragEnabled(True)               # so that pressing on one of several selected rows keeps them selected
        self._roll = QTimer(self)
        self._roll.setInterval(30)
        self._roll.timeout.connect(self._scroll)

    def startDrag(self, _actions):
        if self.page is None or not self.page.drag_start(self.selectedItems()):
            self._no = True                     # nothing happens until you let go, or it would select rows instead
            return
        self.live = True
        self.setAutoScroll(False)
        self.setFocus()
        self.viewport().setCursor(Qt.CursorShape.ClosedHandCursor)
        self._roll.start()

    def _over(self):
        h = self.viewport().height()
        p = self._at
        p.setY(max(0, min(p.y(), h - 1)))
        p.setX(max(0, min(p.x(), self.viewport().width() - 1)))
        ok = self.page.drag_over(self.itemAt(p))
        self.viewport().setCursor(Qt.CursorShape.ClosedHandCursor if ok else Qt.CursorShape.ForbiddenCursor)

    def _scroll(self):
        if self._at is None:
            return
        y, h, bar = self._at.y(), self.viewport().height(), self.verticalScrollBar()
        step = -1 if y < EDGE else 1 if y > h - EDGE else 0
        near = EDGE - (y if step < 0 else h - y)
        if step and bar.minimum() < bar.value() + step <= bar.maximum() or step < 0 and bar.value() > bar.minimum():
            bar.setValue(bar.value() + step * (1 + near // 12))
            self._over()

    def _stop(self, ok):
        self.live, self._at = False, None
        self._roll.stop()
        self.setAutoScroll(True)
        self.viewport().unsetCursor()
        self.setState(QAbstractItemView.State.NoState)
        self.page.drag_end(ok)

    def mouseMoveEvent(self, e):
        if self._no and e.buttons():
            return
        if not self.live:
            return super().mouseMoveEvent(e)
        if not e.buttons() & Qt.MouseButton.LeftButton:     # let go somewhere this window didn't notice
            return self._stop(False)
        self._at = e.position().toPoint()
        self._over()

    def mouseReleaseEvent(self, e):
        self._no = False
        if self.live and e.button() == Qt.MouseButton.LeftButton:
            return self._stop(True)
        super().mouseReleaseEvent(e)

    def mousePressEvent(self, e):
        self._no = False
        if self.live:                                       # the right button while dragging: never mind
            return self._stop(False)
        super().mousePressEvent(e)

    def event(self, e):                                     # Esc would close the window otherwise
        if self.live and e.type() == QEvent.Type.ShortcutOverride and e.key() == Qt.Key.Key_Escape:
            e.accept()
            return True
        return super().event(e)

    def keyPressEvent(self, e):
        if self.live:
            if e.key() == Qt.Key.Key_Escape:
                self._stop(False)
            return
        super().keyPressEvent(e)

    def focusOutEvent(self, e):
        if self.live:
            self._stop(False)
        super().focusOutEvent(e)

    # NOTE: Puts these rows at these places. Only rows that really have to move are touched, which keeps it smooth.
    # More: docs/how-it-was-made/load-order.md#dragging
    def put_rows(self, items, first, want):
        """`want`: all rows of one group in the new order, starting at line `first`. `items`: the ones being dragged."""
        bar, at = self.verticalScrollBar(), self.verticalScrollBar().value()
        cur = self.currentItem()
        self.blockSignals(True)
        self.setUpdatesEnabled(False)
        try:
            for it in items:
                k = self.indexOfTopLevelItem(it)
                if k >= 0:
                    self.takeTopLevelItem(k)
            first = first()
            mine = {id(it) for it in items}
            for k, it in enumerate(want):
                if id(it) in mine:
                    self.insertTopLevelItem(first + k, it)
            if cur is not None:
                self.setCurrentItem(cur)
            for it in items:
                it.setSelected(True)
        finally:
            self.setUpdatesEnabled(True)
            self.blockSignals(False)
        bar.setValue(at)
