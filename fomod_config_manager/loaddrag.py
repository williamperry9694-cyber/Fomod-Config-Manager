"""The list on the Load order page that you can drag plugins in. What's allowed and what a move causes is asked from the page."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QTreeWidget

from .dragging import Lift

NAME = 2                        # the column with the plugin's name


# NOTE: The load order list. How dragging looks and follows the mouse is in dragging.py.
# More: docs/how-it-was-made/load-order.md#dragging
class DragList(Lift, QTreeWidget):
    """page.drag_start(items) -> True to go on; page.drag_over(row item or None, below) while moving; page.drag_end(ok)."""

    def __init__(self, page=None):
        super().__init__()
        self.page = page

    def label(self, it):
        return it.text(NAME) if it.data(0, Qt.ItemDataRole.UserRole + 2) else None      # not a heading, or the copy under Locked

    def take(self, items, _held):
        return self.page._drag['items'] if self.page is not None and self.page.drag_start(items) else None

    def over(self, it):
        return self.page.drag_over(it)

    def pick(self, here, above, _after):
        """Above the plugins that are on, it's the group that counts, not the place: turned off, locked, or with a problem"""
        ok = self.indexOfTopLevelItem(self.page.l_heads['ok'])
        own = here if here is not None else above
        while own is not None and own.parent() is not None:
            own = own.parent()
        return own if own is not None and self.indexOfTopLevelItem(own) < ok else None

    def finish(self, ok):
        self.page.drag_end(ok)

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
