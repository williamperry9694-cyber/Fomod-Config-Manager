"""A list whose rows you can drag: what it looks like, and the mouse. What's allowed and what a move causes is asked from the list
that uses it. Used by the load order and the Mods page."""
import time

from PyQt6.QtCore import QEvent, QRect, QRectF, Qt, QTimer
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QAbstractItemView, QStyleOptionViewItem

from . import look, tags

EDGE = 30                       # this close to the top or bottom, the list scrolls by itself
SLIDE, GLOW = .22, 1.1          # seconds: a row making room, and the light on the one you let go
ASIDE = 18                      # the dragged rows hang this far to the right, so you can see the gap they came from
SHOWN = 5                       # this many of the dragged rows hang on the mouse. Of more, it says how many


# NOTE: Moves the rows while you drag, so you see the new order before you let go. It follows the mouse itself instead of
# using Qt's own drag and drop, because that one only shows a line, and takes the rows out of the list by itself.
# More: docs/how-it-was-made/load-order.md#dragging
class Lift:
    """For a QTreeWidget. It has: take(items, held) -> the rows that go along, or nothing; over(row or None) -> is that allowed; finish(ok);
    key(row) -> what tells it apart from the others, the same all the time while dragging; label(row) -> the same, also after the list is filled again."""

    def __init__(self):
        super().__init__()
        self.live, self._at, self._no, self._held, self._mine = False, None, False, None, set()
        self.setDragEnabled(True)               # so that pressing on one of several selected rows keeps them selected
        self._roll = QTimer(self)
        self._roll.setInterval(30)
        self._roll.timeout.connect(self._scroll)
        self._items, self._grab, self._press = [], 0, None      # what's dragged, how far into the block of rows the mouse has it, where it began
        self._slide, self._land, self._lit = {}, {}, {}         # {row or name: (pixels, since when)} and {name: since when}
        self._tick = QTimer(self)
        self._tick.setInterval(16)
        self._tick.timeout.connect(self._step)

    def key(self, it):
        return id(it)

    def label(self, it):
        return it.text(0)

    def startDrag(self, _actions):
        self.begin(self.selectedItems())

    def begin(self, items):
        self._at = self._press or self.viewport().mapFromGlobal(self.cursor().pos())
        held = self.itemAt(self._at)
        got = self.take(items, held)
        if not got:
            self._no = True                     # nothing happens until you let go, or it would select rows instead
            return
        self.live = True
        self._items, self._mine = list(got), {self.key(x) for x in got}
        k = held is not None and self.key(held)
        held = next((x for x in got if self.key(x) == k), got[0])
        show = self._hanging(held)
        k = next(i for i, x in enumerate(show) if x is held)
        self._grab = k * self._high() + max(0, min(self._at.y() - self.visualItemRect(held).y(), self._high() - 1))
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
        ok = self.over(self.itemAt(p))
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
        names = [self.label(x) for x in self._items]
        hung = {self.label(x): top + i * self._high() for i, x in enumerate(show)}
        self.live, self._at, self._items, self._held, self._mine = False, None, [], None, set()
        self._slide.clear()
        self._roll.stop()
        self.setAutoScroll(True)
        self.viewport().unsetCursor()
        self.setState(QAbstractItemView.State.NoState)
        self.finish(ok)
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
            k = self.key(it)
            if k is not None:
                out[k] = y + self._part(self._slide.get(k), now)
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
        now = time.monotonic()
        new = {k: was[k] - y for k, y in ((self.key(it), self.visualItemRect(it).y()) for it in self._seen()) if k in was and k not in self._mine}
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
            n = self.label(it)
            if n is not None and n in hung:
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
        if self.live and self.key(it) in self._mine:                 # the gap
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
        now, own, off = time.monotonic(), it, 0
        name = self.label(it)
        while own is not None and not off:                          # what's under a line goes with it
            off = self._part(self._slide.get(self.key(own)), now) + (self._part(self._land.get(self.label(own)), now) if self._land else 0)
            own = own.parent()
        off = round(off)
        p.save()
        if off:
            p.translate(0, off)
            p.fillRect(opt.rect, self.palette().base())
        super().drawRow(p, opt, index)
        if name is not None and name in self._lit:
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
