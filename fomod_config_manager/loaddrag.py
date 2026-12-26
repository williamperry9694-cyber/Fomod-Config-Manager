"""The list on the Load order page that you can drag plugins in. It only handles the mouse: what's allowed and what a move
causes is asked from the page."""
import time

from PyQt6.QtCore import QEvent, QRect, QRectF, Qt, QTimer
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QAbstractItemView, QStyleOptionViewItem, QTreeWidget

from . import look, tags

EDGE = 30                       # this close to the top or bottom, the list scrolls by itself
SLIDE, GLOW = .22, 1.1          # seconds: a row making room, and the light on the one you let go
ASIDE = 18                      # the dragged rows hang this far to the right, so you can see the gap they came from
SHOWN = 5                       # this many of the dragged rows hang on the mouse. Of more, it says how many
NAME = 2                        # the column with the plugin's name


# NOTE: Moves the rows while you drag, so you see the new order before you let go. It follows the mouse itself instead of
# using Qt's own drag and drop, because that one only shows a line, and takes the rows out of the list by itself.
# More: docs/how-it-was-made/load-order.md#dragging
class DragList(QTreeWidget):
    """page.drag_start(items) -> True to go on; page.drag_over(row item or None, below) while moving; page.drag_end(ok)."""

    def __init__(self, page=None):
        super().__init__()
        self.page, self.live, self._at, self._no, self._held = page, False, None, False, None
        self.setDragEnabled(True)               # so that pressing on one of several selected rows keeps them selected
        self._roll = QTimer(self)
        self._roll.setInterval(30)
        self._roll.timeout.connect(self._scroll)
        self._items, self._grab, self._press = [], 0, None      # what's dragged, how far into the block of rows the mouse has it, where it began
        self._slide, self._land, self._lit = {}, {}, {}         # {row or name: (pixels, since when)} and {name: since when}
        self._tick = QTimer(self)
        self._tick.setInterval(16)
        self._tick.timeout.connect(self._step)

    def startDrag(self, _actions):
        if self.page is None or not self.page.drag_start(self.selectedItems()):
            self._no = True                     # nothing happens until you let go, or it would select rows instead
            return
        self.live = True
        self._items = list(self.page._drag['items'])
        self._at = self._press or self.viewport().mapFromGlobal(self.cursor().pos())
        held = self.itemAt(self._at)
        show = self._hanging(held)
        k = next((i for i, x in enumerate(show) if x is held), 0)
        self._grab = k * self._high() + max(0, min(self._at.y() - self.visualItemRect(held).y() if held is not None else 0, self._high() - 1))
        self._held = held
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
        self.viewport().update()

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
        top, show = self._top(), self._hanging(self._held)
        names = [x.text(NAME) for x in self._items]
        hung = {x.text(NAME): top + i * self._high() for i, x in enumerate(show)}
        self.live, self._at, self._items, self._held = False, None, [], None
        self._slide.clear()
        self._roll.stop()
        self.setAutoScroll(True)
        self.viewport().unsetCursor()
        self.setState(QAbstractItemView.State.NoState)
        self.page.drag_end(ok)
        self._landed(names, hung, ok)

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
        self._press = e.position().toPoint()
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
        cur, was = self.currentItem(), self._places()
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
        self._make_room(was)

    # ---------------------------------------------------------------- what you see while dragging
    # NOTE: The rows really are in their new order already. This only draws them a bit off for a moment, and lets them slide to where
    # they are. The dragged ones hang on the mouse, and an outline shows where they'd land. With animations turned off in Windows,
    # nothing slides or lights up.
    # More: docs/how-it-was-made/load-order.md#what-you-see-while-dragging
    def _high(self):
        it = self.topLevelItem(0)
        return max(1, self.visualItemRect(it).height()) if it is not None else 1

    def _hanging(self, held):
        """The dragged rows that are drawn at the mouse: the one you have, and the ones around it"""
        k = next((i for i, x in enumerate(self._items) if x is held), 0)
        k = max(0, min(k - 2, len(self._items) - SHOWN))
        return self._items[k:k + SHOWN]

    def _top(self):
        return self._at.y() - self._grab if self._at is not None else 0

    def _places(self):
        """{row: where it's drawn right now}, of the ones you can see"""
        out, it, h, now = {}, self.itemAt(1, 1), self.viewport().height(), time.monotonic()
        while it is not None:
            y = self.visualItemRect(it).y()
            if y > h:
                break
            out[id(it)] = y + self._part(self._slide.get(id(it)), now)
            it = self.itemBelow(it)
        return out

    @staticmethod
    def _part(x, now):
        """What's left of a move: all of it at first, and it slows down at the end"""
        if x is None:
            return 0
        left = 1 - (now - x[1]) / SLIDE
        return x[0] * left ** 3 if left > 0 else 0

    def _make_room(self, was):
        if not self.live or not tags.animated():
            return
        now, mine = time.monotonic(), {id(x) for x in self._items}
        new = {k: was[k] - y for k, y in ((id(it), self.visualItemRect(it).y()) for it in self._seen()) if k in was and k not in mine}
        self._slide = {k: (d, now) for k, d in new.items() if abs(d) >= 1}
        if self._slide:
            self._tick.start()
        self.viewport().update()

    def _seen(self):
        it, h = self.itemAt(1, 1), self.viewport().height()
        while it is not None and self.visualItemRect(it).y() <= h:
            yield it
            it = self.itemBelow(it)

    def _landed(self, names, hung, ok):
        """You let go. The list may be filled again by now, so this goes by name."""
        if not tags.animated():
            return
        now, h = time.monotonic(), self.viewport().height()
        for it in self._seen():
            n = it.text(NAME)
            if n in hung and it.data(0, Qt.ItemDataRole.UserRole + 2):
                self._land[n] = (max(-h, min(hung[n] - self.visualItemRect(it).y(), h)), now)
        if ok:
            self._lit = {n: now for n in names}
        self._tick.start()

    def _step(self):
        now = time.monotonic()
        self._slide = {k: x for k, x in self._slide.items() if now - x[1] < SLIDE}
        self._land = {k: x for k, x in self._land.items() if now - x[1] < SLIDE}
        self._lit = {k: t for k, t in self._lit.items() if now - t < GLOW}
        if not (self._slide or self._land or self._lit):
            self._tick.stop()
        self.viewport().update()

    def drawRow(self, p, opt, index):
        if not (self.live or self._slide or self._land or self._lit):
            return super().drawRow(p, opt, index)
        it = self.itemFromIndex(index)
        if self.live and any(it is x for x in self._items):         # the gap
            r = QRectF(opt.rect).adjusted(4, 2.5, -4, -2.5)
            c = QColor(look.accent())
            p.save()
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setPen(QPen(c, 1.4, Qt.PenStyle.DashLine))
            c.setAlpha(38)
            p.setBrush(c)
            p.drawRoundedRect(r, 4, 4)
            p.restore()
            return
        now, own = time.monotonic(), it if it.parent() is None else it.parent()         # what's under a line goes with it
        name = it.text(NAME) if self._land or self._lit else ''
        real = bool(name) and bool(it.data(0, Qt.ItemDataRole.UserRole + 2))            # not the copy under Locked
        off = round(self._part(self._slide.get(id(own)), now) + (self._part(self._land.get(name), now) if real else 0))
        p.save()
        if off:
            p.translate(0, off)
            p.fillRect(opt.rect, self.palette().base())
        super().drawRow(p, opt, index)
        if real and name in self._lit:
            left = max(0, 1 - (now - self._lit[name]) / GLOW)
            p.fillRect(opt.rect, QColor(255, 255, 255, round(120 * left * left)))
        p.restore()

    def paintEvent(self, e):
        super().paintEvent(e)
        if not self.live or self._at is None:
            return
        show, h, w = self._hanging(self._held), self._high(), self.viewport().width()
        top = max(-h // 2, min(self._top(), self.viewport().height() - h // 2))
        box = QRect(ASIDE, top, w, h * len(show))
        p = QPainter(self.viewport())
        for i in range(7, 0, -1):                                   # a soft shadow, a bit lower than the rows
            p.fillRect(box.adjusted(0, 3 - i, 0, 3 + i), QColor(0, 0, 0, 20))
        p.fillRect(box, self.palette().base())
        opt = QStyleOptionViewItem()
        self.initViewItemOption(opt)
        for i, it in enumerate(show):
            opt.rect = QRect(0, self.visualItemRect(it).y(), w, h)
            p.save()
            p.translate(ASIDE, top + i * h - opt.rect.y())
            super().drawRow(p, opt, self.indexFromItem(it))
            p.restore()
        p.setPen(QPen(QColor(look.text_color()), 1))
        p.drawRect(box.adjusted(0, 0, 0, -1))
        if len(self._items) > len(show):
            f = self.font()
            f.setBold(True)
            p.setFont(f)
            text = f'  × {len(self._items)}  '
            r = QRect(w - p.fontMetrics().horizontalAdvance(text) - 8, box.bottom() - h // 2, p.fontMetrics().horizontalAdvance(text), h)
            p.fillRect(r, QColor(look.text_color()))
            p.setPen(self.palette().base().color())
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, text)
        p.end()
