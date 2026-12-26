"""A list whose rows you can drag: what it looks like, and the mouse. What's allowed and what a move causes is asked from the list
that uses it. Used by the load order and the Mods page."""
import time

from PyQt6.QtCore import QEvent, QPointF, QRect, QRectF, Qt, QTimer
from PyQt6.QtGui import QColor, QHoverEvent, QPainter, QPen, QPixmap, QRegion
from PyQt6.QtWidgets import QAbstractItemView, QApplication, QStyleOptionViewItem

from . import look, tags

EDGE = 30                       # this close to the top or bottom, the list scrolls by itself
SLIDE, GLOW = .22, 1.1          # seconds: a row making room, and the light on the one you let go
ASIDE = 18                      # the dragged rows hang this far to the right, so you can see the gap they came from
TEAL = '#1fc4b8'                # where the dragged rows came from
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
        self._left, self._moved, self._low, self._ok = [], False, False, True   # where they came from: see _leave()
        self._dy, self._home, self._teal = {}, True, []         # how it's drawn right now: see _lay_out()
        self._pix, self._look, self._plain = {}, {}, False      # pictures of the dragged rows, as they were and as you pick them up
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
        self._leave()
        self.setAutoScroll(False)
        self.setFocus()
        self.viewport().setCursor(Qt.CursorShape.ClosedHandCursor)
        self._roll.start()

    def _over(self):
        h = self.viewport().height()
        p = self._at
        p.setY(max(0, min(p.y(), h - 1)))
        p.setX(max(0, min(p.x(), self.viewport().width() - 1)))
        it = self._aim(p.y())
        if it is not None:
            self._ok = self.over(it)
        self.viewport().setCursor(Qt.CursorShape.ClosedHandCursor if self._ok else Qt.CursorShape.ForbiddenCursor)
        self.viewport().update()

    def _scroll(self):
        if self._at is None:
            return
        y, h, bar = self._at.y(), self.viewport().height(), self.verticalScrollBar()
        step = -1 if y < EDGE else 1 if y > h - EDGE else 0
        near = EDGE - (y if step < 0 else h - y)
        if step and bar.minimum() < bar.value() + step <= bar.maximum() or step < 0 and bar.value() > bar.minimum():
            bar.setValue(bar.value() + step * (1 + near // 12))
            self._low = False
            self._over()
        elif step and self._low != (step > 0):              # at the very end: up a bit, or the teal row keeps the last ones out of sight
            self._low = step > 0
            self._over()

    def _stop(self, ok):
        top, show, was = self._top(), self._hanging(self._held), self._named()
        names = [self.label(x) for x in self._items]
        hung = {self.label(x): top + i * self._high() for i, x in enumerate(show)}
        self.live, self._at, self._items, self._held, self._mine = False, None, [], None, set()
        self._left, self._pix, self._look, self._dy, self._teal, self._moved, self._low, self._ok = [], {}, {}, {}, [], False, False, True
        self._slide.clear()
        self._roll.stop()
        self.setAutoScroll(True)
        self.viewport().unsetCursor()
        self.setState(QAbstractItemView.State.NoState)
        self.finish(ok)
        self._landed(names, hung, ok, was)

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

    def viewportEvent(self, e):                             # orange only means "it lands here" while dragging
        if self.live and e.type() in (QEvent.Type.HoverEnter, QEvent.Type.HoverMove):
            return True
        return super().viewportEvent(e)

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

    # NOTE: The dragged rows leave a teal copy where they came from. That copy isn't a row of the list: the rows below it are only
    # drawn lower, and the mouse is told the same. So whatever counts rows never sees it.
    # More: docs/how-it-was-made/load-order.md#what-you-see-while-dragging
    def _leave(self):
        """Remembers where the dragged rows are now, and what they look like: [(the row above, [the rows])]"""
        self._left, self._moved, self._pix = [], False, {}
        for it in self._items:
            up = self.itemAbove(it)
            while up is not None and (self.key(up) is None or self.key(up) in self._mine):
                up = self.itemAbove(up)
            k = self.key(up) if up is not None else None
            if self._left and self._left[-1][0] == k:
                self._left[-1][1].append(it)
            else:
                self._left.append((k, [it]))
        QApplication.sendEvent(self.viewport(), QHoverEvent(QEvent.Type.HoverLeave, QPointF(-1, -1), QPointF(-1, -1), QPointF(self._at)))     # no mouse-over color in the pictures
        self._look = {self.key(it): self._picture(it) for it in self._hanging(self._held)}
        sel, keep = self.selectionModel(), [it for it in self._items if it.isSelected()]
        sel.blockSignals(True)                          # drawn as they are when they're not selected
        try:
            for it in keep:
                it.setSelected(False)
            for _k, rows in self._left:
                for it in rows[:max(0, 80 - len(self._pix))]:         # more don't fit on a screen
                    self._pix[self.key(it)] = self._picture(it)
        finally:
            for it in keep:
                it.setSelected(True)
            sel.blockSignals(False)

    def _picture(self, it):
        """What a row looks like. Qt takes how far it's indented from the row it painted last, so Qt has to go to that row itself.
        It can't for one that's scrolled out of sight: that gets the indent of the row you have."""
        h, w, ratio = self._high(), self.viewport().width(), self.devicePixelRatioF()
        px = QPixmap(max(1, round(w * ratio)), max(1, round(h * ratio)))
        px.setDevicePixelRatio(ratio)
        px.fill(self.palette().base().color())
        y = self.visualItemRect(it).y()
        seen = 0 <= y < self.viewport().height()
        p = QPainter(px)
        p.setFont(self.font())
        self._plain = True
        try:
            p.save()
            at = y if seen else self.visualItemRect(self._held).y()
            p.translate(0, -at)
            self.drawTree(p, QRegion(0, at, w, h))
            p.restore()
            if not seen:
                opt = QStyleOptionViewItem()
                self.initViewItemOption(opt)
                opt.rect = QRect(0, y, w, h)
                p.fillRect(0, 0, w, h, self.palette().base())
                p.translate(0, -y)
                super().drawRow(p, opt, self.indexFromItem(it))
        finally:
            self._plain = False
            p.end()
        return px

    def _lay_out(self):
        """Where everything is drawn: self._dy {y of a row: how much lower}, self._teal [(y, rows)]. The same without the dragged rows is
        returned, for the mouse: (where it starts, [a row, or None for a teal one])."""
        h, rows = self._high(), list(self._seen())
        self._dy, self._teal, out, off = {}, [], [], 0
        if not rows:
            return 0, out
        # still where they were, or back there
        first = next((it for it in rows if self.key(it) in self._mine), None)
        self._home = not self._moved
        if self._moved and len(self._left) == 1 and first is not None:
            up = self.itemAbove(first)
            while up is not None and self.key(up) is None:
                up = self.itemAbove(up)
            self._home = (self.key(up) if up is not None else None) == self._left[0][0]
        left = dict(self._left)
        wait = left.get(None) if self.itemAbove(rows[0]) is None else None

        def teal(y):
            nonlocal off
            n = len(wait)
            if not self._home:
                self._teal.append((y, wait))
                off += n * h
            out.extend([None] * n)
        for it in rows:
            y, k = self.visualItemRect(it).y(), self.key(it)
            if wait and k is not None:
                teal(y + off)
                wait = None
            self._dy[y] = off
            if k is None or k not in self._mine:
                out.append(it)
                wait = left.get(k) if k is not None and k in left else wait
        end = y + off + h
        if wait:
            teal(end)
            end = y + off + h
        if self._low and self.itemBelow(rows[-1]) is None and end > self.viewport().height():
            up = end - self.viewport().height()
            self._dy = {y: d - up for y, d in self._dy.items()}
            self._teal = [(y - up, x) for y, x in self._teal]
        return self.visualItemRect(rows[0]).y() + self._dy[self.visualItemRect(rows[0]).y()] - (len(out) and out[0] is None and not self._home) * h * len(left.get(None) or ()), out

    def _spot(self, it):
        """Its place in the whole list, to compare two rows"""
        out = []
        while it is not None:
            up = it.parent()
            out.insert(0, up.indexOfChild(it) if up is not None else self.indexOfTopLevelItem(it))
            it = up
        return tuple(out)

    # NOTE: The gap opens where the mouse is: the row there makes room. This is worked out as if the dragged rows weren't in the list,
    # only their teal copy. So a row that makes room can't change the answer, or the list would jump back and forth.
    # More: docs/how-it-was-made/load-order.md#what-you-see-while-dragging
    def _aim(self, y):
        """The row that over() is asked about, or None if they're there already"""
        start, rows = self._lay_out()
        if not any(x is not None for x in rows):
            return None
        at = (y - start) / self._high()
        k = max(0, min(int(at), len(rows) - 1))
        here = rows[k]
        # half of a row is enough where there's no gap to point at yet: right below the teal one, and at the very end
        b = k + (here is not None and at - k >= .5 and (k == len(rows) - 1 or k > 0 and rows[k - 1] is None))
        above = next((x for x in reversed(rows[:b]) if x is not None), None)
        below = next((x for x in rows[b:] if x is not None), None)
        own = self.pick(here, above, next((x for x in rows[k + 1:] if x is not None), None))
        if own is False:
            self._ok = True
            return None
        if own is not None:
            return own
        mine = [self._spot(x) for x in (self._items[0], self._items[-1])]
        if (self._moved or len(self._left) == 1) and (above is None or self._spot(above) < mine[0]) and (below is None or mine[1] < self._spot(below)):
            self._ok = True
            return None
        return below if below is not None and (above is None or self._spot(below) < mine[0]) else above

    def pick(self, here, above, after):
        """For rows that mean more than a place: the row over() is asked about, or False if they're there already. here: under the mouse,
        None for the teal one. after: the row below that."""

    def _named(self):
        """{label: where it's drawn right now}"""
        self._lay_out()
        return {self.label(it): y + self._dy.get(y, 0) for it, y in ((it, self.visualItemRect(it).y()) for it in self._seen())
                if self.label(it) is not None and self.key(it) not in self._mine}

    def _places(self):
        """{row: where it's drawn right now}, of the ones you can see"""
        if self.live:
            self._lay_out()
        out, now = {}, time.monotonic()
        for it in self._seen():
            y, k = self.visualItemRect(it).y(), self.key(it)
            if k is not None:
                out[k] = y + (self._dy.get(y, 0) if self.live else 0) + self._part(self._slide.get(k), now)
        return out

    @staticmethod
    def _part(x, now):
        """What's left of a move: all of it at first, and it slows down at the end"""
        if x is None:
            return 0
        left = 1 - (now - x[1]) / SLIDE
        return x[0] * left ** 3 if left > 0 else 0

    def _make_room(self, was):
        if self.live:
            self._moved = True
            self._lay_out()
        if not self.live or not tags.animated():
            return
        now = time.monotonic()
        new = {k: was[k] - y - self._dy.get(y, 0) for k, y in ((self.key(it), self.visualItemRect(it).y()) for it in self._seen()) if k in was and k not in self._mine}
        self._slide = {k: (d, now) for k, d in new.items() if abs(d) >= 1}
        if self._slide:
            self._tick.start()
        self.viewport().update()

    def _seen(self):
        it, h = self.itemAt(1, 1), self.viewport().height()
        while it is not None and self.visualItemRect(it).y() <= h:
            yield it
            it = self.itemBelow(it)

    def _landed(self, names, hung, ok, was):
        """You let go. The list may be filled again by now, so this goes by name."""
        if not tags.animated():
            return
        now, h = time.monotonic(), self.viewport().height()
        for it in self._seen():
            n = self.label(it)
            if n is not None and n in hung:
                self._land[n] = (max(-h, min(hung[n] - self.visualItemRect(it).y(), h)), now)
            elif n is not None and 1 <= abs(was.get(n, self.visualItemRect(it).y()) - self.visualItemRect(it).y()) <= h:
                self._land[n] = was[n] - self.visualItemRect(it).y(), now           # the teal row is gone: the others close up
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
        if self._plain or not (self.live or self._slide or self._land or self._lit):
            return super().drawRow(p, opt, index)
        it = self.itemFromIndex(index)
        low = self._dy.get(opt.rect.y(), 0) if self.live else 0
        if self.live and self.key(it) in self._mine:
            if self._home:                                          # it's still there, or back there: teal
                return self._draw_teal(p, opt.rect.y() + low, self._pix.get(self.key(it)))
            r = QRectF(opt.rect).adjusted(4, 2.5, -4, -2.5).translated(0, low)       # where it would land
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
        off = round(off) + low
        p.save()
        if off:
            p.translate(0, off)
            p.fillRect(opt.rect, self.palette().base())
        super().drawRow(p, opt, index)
        if name is not None and name in self._lit:
            left = max(0, 1 - (now - self._lit[name]) / GLOW)
            p.fillRect(opt.rect, QColor(255, 255, 255, round(120 * left * left)))
        p.restore()

    def _draw_teal(self, p, y, px):
        r = QRect(0, y, self.viewport().width(), self._high())
        p.save()
        p.fillRect(r, self.palette().base())
        if px is not None:
            p.setOpacity(.55)
            p.drawPixmap(0, y, px)
            p.setOpacity(1)
        c = QColor(TEAL)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(c, 1.4))
        c.setAlpha(70)
        p.setBrush(c)
        p.drawRoundedRect(QRectF(r).adjusted(4, 1.5, -4, -1.5), 4, 4)
        p.restore()

    def paintEvent(self, e):
        if self.live:
            self._lay_out()
        super().paintEvent(e)
        if not self.live or self._at is None:
            return
        show, h, w = self._hanging(self._held), self._high(), self.viewport().width()
        top = max(-h // 2, min(self._top(), self.viewport().height() - h // 2))
        box = QRect(ASIDE, top, w, h * len(show))
        p = QPainter(self.viewport())
        for y, rows in self._teal:
            for i, it in enumerate(rows):
                if -h < y + i * h < self.viewport().height():
                    self._draw_teal(p, y + i * h, self._pix.get(self.key(it)))
        for i in range(7, 0, -1):                                   # a soft shadow, a bit lower than the rows
            p.fillRect(box.adjusted(0, 3 - i, 0, 3 + i), QColor(0, 0, 0, 20))
        p.fillRect(box, self.palette().base())
        for i, it in enumerate(show):
            if self.key(it) in self._look:
                p.drawPixmap(ASIDE, top + i * h, self._look[self.key(it)])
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
