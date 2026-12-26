"""Up and down go through the list you clicked last, wherever the keyboard happens to be in the window."""
from PyQt6.QtCore import QEvent, QObject, Qt
from PyQt6.QtGui import QKeyEvent
from PyQt6.QtWidgets import (QAbstractButton, QAbstractItemView, QAbstractScrollArea, QAbstractSpinBox, QApplication, QComboBox, QHeaderView, QLineEdit,
                             QRadioButton, QTreeWidget)


# NOTE: After a click on a button, the button keeps the keyboard. In a group of buttons, like the menu, up and down then went to the
# next button, and that opened another page. Now they go to the part of the page you clicked last. A page you haven't clicked in yet
# starts with its first list.
# More: docs/how-it-was-made/window.md#the-arrow-keys
class Arrows(QObject):
    def __init__(self, win):
        super().__init__(win)
        self.win, self.last = win, {}                   # {page: the part you used last}
        for kind in (QAbstractButton, QLineEdit):
            for w in win.findChildren(kind):
                if not isinstance(w.parent(), (QComboBox, QAbstractSpinBox)) and not isinstance(w, QRadioButton) and w.window() is win:
                    w.installEventFilter(self)
        QApplication.instance().focusChanged.connect(self._focus)

    def _page(self):
        tabs = getattr(self.win, 'tabs', None)          # the main window has pages, the other windows are one
        return tabs.currentWidget() if tabs is not None else self.win

    def _focus(self, _old, now):
        """The part of the page that has the keyboard: remembered, for when a button takes it over"""
        try:
            page = self._page()
        except RuntimeError:                            # the window is gone
            return
        while now is not None and now is not page:
            if isinstance(now, QAbstractScrollArea) and page.isAncestorOf(now):
                self.last[page] = now
                return
            now = now.parentWidget()

    def part(self):
        page = self._page()
        got = self.last.get(page)
        if got is not None:
            try:
                if got.isVisible() and got.isEnabled():
                    return got
            except RuntimeError:                        # it's gone
                pass
            self.last.pop(page)
        side = [getattr(self.win, n, None) for n in ('mtags', 'ctags')]         # a filter, not the list itself
        seen = [w for w in page.findChildren(QAbstractScrollArea) if w.isVisible() and not isinstance(w, QHeaderView) and w not in side]
        lists = [w for w in seen if isinstance(w, QAbstractItemView)]
        return min(lists or seen, key=lambda w: (w.mapTo(page, w.rect().topLeft()).x() // 40, w.mapTo(page, w.rect().topLeft()).y()), default=None)

    def go(self, key, mods=Qt.KeyboardModifier.NoModifier):
        """True if there was something to go through"""
        w = self.part()
        if w is None:
            return False
        now = w.currentItem() if isinstance(w, QTreeWidget) else None
        fresh = isinstance(w, QTreeWidget) and not w.selectedItems() and (now is None or bool(now.flags() & Qt.ItemFlag.ItemIsSelectable))
        w.setFocus()
        if fresh:                                       # nothing picked yet: begin with the first line
            it = now or w.topLevelItem(0)           # Qt may be on a line without selecting it
            while it is not None and not (it.flags() & Qt.ItemFlag.ItemIsSelectable):
                it = w.itemBelow(it)
            if it is not None:
                w.setCurrentItem(it)
                return True
        QApplication.sendEvent(w, QKeyEvent(QEvent.Type.KeyPress, key, mods))
        return True

    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Type.KeyPress and ev.key() in (Qt.Key.Key_Up, Qt.Key.Key_Down) and not (
                ev.modifiers() & ~(Qt.KeyboardModifier.KeypadModifier | Qt.KeyboardModifier.ShiftModifier)):
            menu = getattr(self.win, 'menu', None)
            if self.go(ev.key(), ev.modifiers()) or menu is not None and menu.isAncestorOf(obj):
                return True                             # and in the menu never to another page
        return False
