"""Managing mods on the Mods page: dragging, separators, and which mod wins if two have the same files. MO2 makes every change itself."""
import datetime
import html
import os
import re
import shutil
import time

from PyQt6.QtCore import QItemSelectionModel, Qt, QTimer
from PyQt6.QtGui import QBrush, QColor
from PyQt6.QtWidgets import QApplication, QInputDialog, QLineEdit, QMessageBox

from . import dragging, engine, loadorder, tags
from .fomodpage import ui
from .lang import tr
from .modspage import BoxTree
from .tags import TAGS_ROLE

SEP = '_separator'
SEP_NAME = Qt.ItemDataRole.UserRole + 83                # a heading: the separator's full name in MO2
WAS = Qt.ItemDataRole.UserRole + 84                     # a heading's own background, while it's colored
FIGHT = 2                                               # the column with the conflicts
MANY = 60                                               # files listed for one mod
PL = lambda n: 's' * (n != 1)
WAIT = 12                                               # seconds that MO2 gets to show a new or renamed one
WIN, LOSE = '#2fd47b', '#ff5146'
COLORS = tuple((tags.bright(c), tags.quiet(c, .16)) for c in (WIN, LOSE))       # while you drag, and the rest of the time
TINTS = ('#702a9d5c', '#70b3322a')                      # the whole row, for a mod whose files change
for _c in (WIN, LOSE):
    tags.GLOW[_c] = None


# NOTE: Which mods have the same files, and how many. Only loose files, because those are what the order of the mods decides. What's
# packed in a .bsa goes by the load order. Mods that are off don't count.
# More: docs/how-it-was-made/managing-mods.md#conflicts-while-you-drag
def shared_files(files):
    """files: {mod: {its files, in small letters}}. {mod: {other mod: how many files they share}}"""
    who, out = {}, {}
    for mod, fs in files.items():
        for f in fs:
            who.setdefault(f, []).append(mod)
    for mods in who.values():
        if len(mods) > 1:
            for a in mods:
                to = out.setdefault(a, {})
                for b in mods:
                    if b != a:
                        to[b] = to.get(b, 0) + 1
    return out


def only_files(names):
    """The scanner's list has the folders in it too. Without those, and without what the game never sees"""
    folders = set()
    for n in names:
        while '/' in n:
            n = n.rsplit('/', 1)[0]
            if n in folders:
                break
            folders.add(n)
    return {n for n in names if n not in folders and n != 'meta.ini' and not n.startswith('fomod/') and not n.endswith('.mohidden') and '.' in n.rsplit('/', 1)[-1]}


def flips(shares, old, new, moved):
    """What a move changes: [(moved mod, other mod, files, does the moved one win now)]. old, new: {mod: place}"""
    out = []
    for a in moved:
        for b, n in shares.get(a, {}).items():
            if b in moved or a not in old or b not in old:
                continue
            if (old[a] > old[b]) != (new[a] > new[b]):
                out.append((a, b, n, new[a] > new[b]))
    return out


def steps(now, want):
    """The moves that turn now into want, as few as possible: [(name, the one it goes right behind, or None for the very top)]"""
    left = [n for n, _a, _b in loadorder.moves(now, want)]
    out, cur = [], list(now)
    for n in want:                                      # from the top, so what's above it is in its place already
        if n in left:
            i = want.index(n)
            before = want[i - 1] if i else None
            cur.remove(n)
            cur.insert(cur.index(before) + 1 if before is not None else 0, n)
            out.append((n, before))
    assert cur == list(want)
    return out


class ModTree(dragging.Lift, BoxTree):
    """The list on the Mods page."""

    def __init__(self, page):
        super().__init__()
        self.page = page

    def key(self, it):
        name = it.data(0, SEP_NAME) or it.data(0, ui().MOD_ROLE)
        return name if isinstance(name, str) else None          # not the files under a mod

    label = key

    def take(self, items, held):
        return self.page._mm_take(items, held)

    def over(self, it):
        return self.page._mm_over(it)

    def pick(self, here, _above, after):
        """A closed separator: the mods go into it, at the end"""
        if here is None or not here.data(0, SEP_NAME) or here.isExpanded() or self.page._mdrag['sep']:
            return None
        first = self._items[0]
        if first.parent() is here and here.indexOfChild(self._items[-1]) == here.childCount() - 1:
            return False
        return here if after is None or self._spot(first) < self._spot(here) else after     # below it: "above the next one" is the end of this one

    def finish(self, ok):
        self.page._mm_finish(ok)

    def mouseMoveEvent(self, e):
        # NOTE: a separator can't be selected, so Qt doesn't start a drag for it
        if not self.live and not self._no and e.buttons() & Qt.MouseButton.LeftButton and self._press is not None and \
                (e.position().toPoint() - self._press).manhattanLength() >= QApplication.startDragDistance():
            it = self.itemAt(self._press)
            if it is not None and it.data(0, SEP_NAME):
                self.begin([it])
                if self.live:
                    self._at = e.position().toPoint()
                    self._over()
                return
        super().mouseMoveEvent(e)

    # NOTE: The rows really move while you drag, like in the load order. Only the dragged ones are touched.
    # More: docs/how-it-was-made/managing-mods.md#moving
    def put(self, items, parent, at):
        """These rows, one after the other, to this place. at: counted without them"""
        bar, y, was = self.verticalScrollBar(), self.verticalScrollBar().value(), self._places()
        self.blockSignals(True)
        self.setUpdatesEnabled(False)
        try:
            opened, cur, picked = [(x, x.isExpanded()) for x in items], self.currentItem(), self.selectedItems()
            for x in items:
                (x.parent() or self.invisibleRootItem()).removeChild(x)
            to = parent or self.invisibleRootItem()
            to.insertChildren(at, items)
            for x, on in opened:
                x.setExpanded(on)
                if x.data(0, SEP_NAME):
                    x.setFirstColumnSpanned(True)
            # taking a row out makes Qt select the one next to it, and then that one would be moved along
            if cur is not None:
                self.setCurrentItem(cur, 0, QItemSelectionModel.SelectionFlag.NoUpdate)
            self.selectionModel().clearSelection()
            for x in picked:
                x.setSelected(True)
        finally:
            self.setUpdatesEnabled(True)
            self.blockSignals(False)
        bar.setValue(y)
        self._make_room(was)


class ModManager:
    """The part of the main window that changes MO2's mod list."""
    _mdrag, _mm_shares, _mm_seen = None, None, None

    # ---------------------------------------------------------------- the order, and the conflicts in it
    def _mm_order(self):
        """All mods and separators the way MO2 has them, from the top of the list down"""
        return [n for n in self.p._org.modList().allModsByProfilePriority() if n.lower() != 'overwrite']

    def _mm_tree_order(self):
        """The same, the way the list on the page has them now"""
        out, t = [], self.modlist
        for i in range(t.topLevelItemCount()):
            g = t.topLevelItem(i)
            out.append(t.key(g))
            if g.data(0, SEP_NAME):
                out += [t.key(g.child(k)) for k in range(g.childCount())]
        return out

    def _mm_look(self):
        """Reads which mods share files, beside MO2. Only again if something changed."""
        on = frozenset(n for _s, mods in getattr(self, '_mod_groups', None) or [] for n, x in mods if x)
        sc = self.p._scanner
        at = on, getattr(sc, 'walk_gen', 0)
        if at == self._mm_seen or getattr(self, '_mm_busy', False) or self.p.scanning():
            return
        self._mm_busy, base = True, self.p._org.modsPath()

        def work():
            return shared_files({n: only_files(sc._files(base, n)) for n in on})

        def done(got):
            self._mm_busy = False
            if got is not None:
                self._mm_shares, self._mm_seen = got, at
                self._mm_fights()
                if self.asker.kind == 'fight':
                    self.asker.fill()
        self.p.run_bg(work, done)

    def _mm_rows(self):
        t = self.modlist
        return {t.key(it): it for it, _p in ui()._walk_items(t) if t.key(it) and not it.data(0, SEP_NAME)}

    def _mm_fights(self, moved=None):
        """Fills the column. moved: (what a move changes) while you drag, else how it is now"""
        t, shares = self.modlist, self._mm_shares
        if shares is None or t.columnCount() <= FIGHT:
            return
        live = {}
        for a, b, n, wins in moved or ():
            live.setdefault(a, ([], []))[0 if wins else 1].append((b, n))
            live.setdefault(b, ([], []))[1 if wins else 0].append((a, n))
        rows, place = self._mm_rows(), {n: i for i, n in enumerate(self._mm_tree_order())}
        self._mm_who = {}                               # {mod: ([(mod it wins over, files)], [(mod it loses to, files)])}
        many = lambda x: x[0][0] if len(x) == 1 else tr('{n} mods', n=len(x))
        for n, it in rows.items():
            glow = n in live
            if glow:
                win, lose = live[n]
                text = [('▲ ' + tr('{n} file{s} · {mod}', n=sum(k for _m, k in win), s=PL(sum(k for _m, k in win)), mod=many(win))) if win else '', ('▼ ' + tr('{n} file{s} · {mod}', n=sum(k for _m, k in lose), s=PL(sum(k for _m, k in lose)), mod=many(lose))) if lose else '']
            else:
                with_ = shares.get(n, {})
                win = [(m, k) for m, k in with_.items() if m in place and place[n] > place[m]]
                lose = [(m, k) for m, k in with_.items() if m in place and place[n] < place[m]]
                text = [f'▲ {len(win)}' if win else '', f'▼ {len(lose)}' if lose else '']
            it.setData(FIGHT, TAGS_ROLE, [(text[k], *COLORS[k][not glow], False, ('win', 'lose')[k]) for k in ((1, 0) if glow else (0, 1)) if text[k]])
            self._mm_who[n] = win, lose
            tint = QBrush(QColor(TINTS[bool(lose)])) if glow else QBrush()
            for c in range(t.columnCount()):
                it.setBackground(c, tint)
        if moved is None:
            self._mm_light()

    # NOTE: The rows get the same color as in the panel: green for a mod that this one wins over, red for a mod that it loses to. A
    # closed separator gets the color of what's inside it, else you'd see nothing.
    # More: docs/how-it-was-made/managing-mods.md#what-it-wins-and-loses
    def _mm_light(self):
        """While the conflicts of a mod are open: the mods it's about, in green and red"""
        t, a = self.modlist, self.asker
        if a.kind == 'move' or t.columnCount() <= FIGHT:
            return                                      # while you drag, _mm_fights does it
        win, lose = getattr(self, '_mm_who', {}).get(a.mod, ((), ())) if a.kind == 'fight' else ((), ())
        color = {n: TINTS[k] for k, x in enumerate((win, lose)) for n, _files in x}
        if not color and not getattr(self, '_mm_lit', False):
            return
        self._mm_lit = bool(color)
        for it, _p in ui()._walk_items(t):
            if it.data(0, SEP_NAME):
                has = [color[k] for k in (t.key(it.child(i)) for i in range(it.childCount())) if k in color] if not it.isExpanded() else []
                now = max(has, key=TINTS.index) if has else None
                if it.data(0, WAS) is None:
                    if now is None:
                        continue
                    it.setData(0, WAS, [it.background(c) for c in range(t.columnCount())])
                for c, old in enumerate(it.data(0, WAS)):
                    it.setBackground(c, QBrush(QColor(now)) if now else old)
            elif t.key(it):
                now = color.get(t.key(it))
                for c in range(t.columnCount()):
                    it.setBackground(c, QBrush(QColor(now)) if now else QBrush())

    def _mm_fight_tip(self, mod, tag):
        """Which mods, when you point at one of the arrows"""
        win = tag[4] == 'win'
        x = sorted(self._mm_who.get(mod, ((), ()))[0 if win else 1], key=lambda y: -y[1])
        rows = '<br>'.join(tr('{mod}: {n} file{s}', mod=html.escape(m), n=n, s=PL(n)) for m, n in x[:12]) + (tr('<br>… and {n} more', n=len(x) - 12) if len(x) > 12 else '')
        return '<p style="white-space:nowrap; font-size:small; margin:0"><b>' + (tr('It wins over:') if win else tr('It loses to:')) + '</b><br>' + rows + '</p>'

    def _mm_fight_open(self, mod, key):
        """A click on an arrow"""
        self._mm_unfold = set()                         # the mods whose files are listed
        self.ask_about(mod, key, 'fight')

    # NOTE: Per mod it says how many files the two have in common. The line on top is about what the game really uses: with three mods
    # that have the same file, only the last one counts.
    # More: docs/how-it-was-made/managing-mods.md#what-it-wins-and-loses
    def _mm_fight_html(self, mod, first=None):
        e, sc, base = html.escape, self.p._scanner, self.p._org.modsPath()
        if self._mm_shares is None:
            return tr('<p>⏳ Still reading which mods have the same files…</p>')
        with_ = self._mm_shares.get(mod, {})
        if not with_:
            return tr('<p style="color:#6fd083">✓ No other mod has the same files.</p>')
        place = {n: i for i, n in enumerate(self._mm_tree_order())}
        files = lambda n: only_files(sc._files(base, n))
        mine = files(mod)
        after = [n for n in with_ if n in place and place[n] > place.get(mod, 0)]
        others = {n: mine & files(n) for n in with_}
        lost = set().union(*(others[n] for n in after)) if after else set()
        out = ['<p>' + (tr('The game uses all of its {n} files.', n=len(mine)) if not lost else
                        tr('The game uses <b>{used}</b> of its {n} files. The rest ({lost}) comes from the mods it loses to.', used=len(mine) - len(lost), n=len(mine), lost=len(lost))) + '</p>']
        opened, self._mm_listed = getattr(self, '_mm_unfold', set()), sorted(with_, key=str.lower)
        for key in ('win', 'lose') if first == 'win' else ('lose', 'win'):
            some = sorted((n for n in with_ if n in place and (n in after) == (key == 'lose')), key=lambda n: (-len(others[n]), n.lower()))
            if not some:
                continue
            out.append(f'<p style="margin-bottom:2px"><b style="color:{WIN if key == "win" else LOSE}">{"▲" if key == "win" else "▼"} ' + (
                tr('Wins over {n} mod{s}', n=len(some), s=PL(len(some))) if key == 'win' else tr('Loses to {n} mod{s}', n=len(some), s=PL(len(some)))) + '</b><br><span style="color:#9b9b9b">'
                + (tr('Further up in the list') if key == 'win' else tr('Further down in the list')) + '</span></p>')
            for n in some:
                i, on = self._mm_listed.index(n), n in opened
                out.append(f'<p style="margin-top:4px; margin-bottom:0"><a href="fight:files:{i}" style="text-decoration:none">{"▾" if on else "▸"} <b>{e(n)}</b></a> · '
                           + tr('{n} file{s}', n=len(others[n]), s=PL(len(others[n]))) + f' · <a href="fight:go:{i}">{tr("Go to it")}</a></p>')
                if on:
                    names = sorted((sc.real_case(mod, f) for f in others[n]), key=str.lower)
                    out.append('<p style="margin:0 0 4px 16px; color:#b9b9bd">' + '<br>'.join(e(f) for f in names[:MANY]) + (tr('<br>… and {n} more', n=len(names) - MANY) if len(names) > MANY else '') + '</p>')
        return ''.join(out)

    def _mm_fight_link(self, a):
        what, i = a.split(':')
        n = self._mm_listed[int(i)]
        if what == 'files':
            self._mm_unfold = getattr(self, '_mm_unfold', set()) ^ {n}
            self.asker.fill()
        else:
            self._mm_fight_open(n, None)

    # ---------------------------------------------------------------- dragging
    def _mm_foreign(self, name):
        try:
            mod = self.p._org.modList().getMod(name)
            return bool(mod.isForeign()) if mod is not None else True
        except Exception:
            return False

    def _mm_take(self, items, held):
        """The rows that go along: a separator with its mods, or the selected mods"""
        t = self.modlist
        if self._mfilter or self.msearch.text().strip():
            self.status.setText(tr('Clear the search and the tags on the left first. Then you can see where a mod really goes.'))
            return None
        one = held if held is not None and held.data(0, SEP_NAME) else None
        rows = [one] if one is not None else [it for it in items if t.key(it) and not it.data(0, SEP_NAME)]
        if not rows:
            return None
        order = self._mm_tree_order()
        if order != self._mm_order():                   # MO2's list was changed meanwhile
            QTimer.singleShot(0, self._fill_mods)
            return None
        for it in rows:
            if one is None and self._mm_foreign(t.key(it)):
                self.status.setText(tr('{mod} is part of the game, so it can\'t be moved.', mod=t.key(it)))
                return None
        at = {n: i for i, n in enumerate(order)}
        rows.sort(key=lambda it: at[t.key(it)])
        names = [t.key(it) for it in rows]
        folded = []
        # NOTE: While you drag a separator, all of them are closed. They're short to cross then, and its mods come along by themselves.
        self._mfill = True
        if one is not None:
            for i in range(t.topLevelItemCount()):
                g = t.topLevelItem(i)
                if g.data(0, SEP_NAME) and g.isExpanded():
                    folded.append(t.key(g))
                    g.setExpanded(False)
            names += [t.key(one.child(k)) for k in range(one.childCount())]
        else:
            for it in rows:
                it.setExpanded(False)
        self._mfill = False
        self._mdrag = {'items': rows, 'names': names, 'sep': one is not None, 'order': order, 'place': at, 'folded': folded, 'now': order, 'panel': None if self.asker.isHidden() or self.asker.kind == 'move' else (self.asker.mod, self.asker.at, self.asker.kind)}
        self._mm_say()
        return rows

    def _mm_over(self, it):
        d, t = self._mdrag, self.modlist
        while it is not None and t.key(it) is None:             # a file under a mod
            it = it.parent()
        mine = {id(x) for x in d['items']}
        if it is not None and id(it) in mine:
            return True
        tops = [t.topLevelItem(i) for i in range(t.topLevelItemCount())]
        first = next((i for i, g in enumerate(tops) if g.data(0, SEP_NAME)), len(tops))         # mods above the first separator
        if d['sep']:
            rest = [g for g in tops if id(g) not in mine]
            if it is not None and it.parent() is not None:
                it = it.parent()
            k = rest.index(it) if it is not None else len(rest) - 1
            down = it is None or tops.index(it) > tops.index(d['items'][0])
            if k < first and not down:
                k, ok = first, False                            # it would take the mods above it along
            else:
                k, ok = max(first, k + 1 if down else k), True
            to = None, k
        else:
            ok = True
            seq, home = [], {}                                  # every place in the list, without the dragged ones: (row, its separator, its number there)
            for g in tops:
                if id(g) in mine:
                    continue
                seq.append(g)
                if g.data(0, SEP_NAME):
                    n = 0
                    for k in range(g.childCount()):
                        c = g.child(k)
                        if id(c) not in mine:
                            seq.append(c)
                            home[id(c)] = g, n
                            n += 1
            loose = [g for g in seq if g.parent() is None and not g.data(0, SEP_NAME)]
            if it is None:
                it = seq[-1]
                down = True
            else:
                full = [t.key(x) for x in d['items'][:1]][0]
                now = self._mm_tree_order()
                down = now.index(t.key(it)) > now.index(full)
            left = lambda g: sum(id(g.child(k)) not in mine for k in range(g.childCount()))
            if it.data(0, SEP_NAME):
                if down:                                        # into it: at its top, or at the end if it's closed
                    to = it, 0 if it.isExpanded() else left(it)
                else:                                           # above it: the end of the one before
                    i = tops.index(it)
                    g = tops[i - 1] if i else None
                    to = (g, left(g)) if g is not None and g.data(0, SEP_NAME) else (None, len(loose))
            elif it.parent() is not None:
                g, n = home[id(it)]
                to = g, n + down
            else:
                to = None, loose.index(it) + down
        was = d['now']
        x = d['items'][0]
        if d['sep']:
            same = [g for g in tops if id(g) not in mine][:to[1]] == [g for g in tops[:tops.index(x)]]
        else:
            block = [id(c) for c in d['items']]
            box = to[0] or t.invisibleRootItem()
            have = [id(box.child(k)) for k in range(box.childCount())]
            same = have[to[1]:to[1] + len(block)] == block
        if not same:
            t.put(d['items'], *to)
            d['now'] = self._mm_tree_order()
            if d['now'] != was:
                self._mm_told()
        return ok

    # NOTE: This runs on every row you pass. It only compares places: which mods share files was looked up before.
    # More: docs/how-it-was-made/managing-mods.md#conflicts-while-you-drag
    def _mm_told(self):
        d = self._mdrag
        d['flips'] = flips(self._mm_shares or {}, d['place'], {n: i for i, n in enumerate(d['now'])}, {n for n in d['names'] if not n.endswith(SEP)})
        self._mm_fights(d['flips'])
        self._mm_say()

    def _mm_where(self, name, order):
        """The separator a mod is under"""
        sep = ''
        for n in order:
            if n.endswith(SEP):
                sep = n[:-len(SEP)]
            if n == name:
                return sep
        return sep

    def _mm_html(self, d):
        e, some = html.escape, [n for n in d['names'] if not n.endswith(SEP)]
        sep = self._mm_where(d['names'][0], d['now'])
        head = tr('{name}, with {n} mod{s}', name=e(d['names'][0][:-len(SEP)]), n=len(some), s=PL(len(some))) if d['sep'] else e(some[0]) if len(some) == 1 else tr('{n} mods', n=len(some))
        out = [f'<p><b>{head}</b>' + ('' if d['sep'] or not sep else '<br><span style="color:#9b9b9b">' + tr('goes to {name}', name=e(sep)) + '</span>') + '</p>']
        if self._mm_shares is None:
            out.append(tr('<p>⏳ Still reading which mods have the same files…</p>'))
        elif not d.get('flips'):
            out.append(tr('<p style="color:#6fd083">✓ No conflict changes.</p>'))
        else:
            win, lose = {}, {}
            for _a, b, n, w in d['flips']:
                to = win if w else lose
                to[b] = to.get(b, 0) + n
            for text, x in ((tr('It loses files to:') if len(some) == 1 else tr('They lose files to:'), lose), (tr('It now wins over:') if len(some) == 1 else tr('They now win over:'), win)):
                if x:
                    rows = sorted(x.items(), key=lambda y: -y[1])
                    out.append(f'<p><b style="color:{LOSE if x is lose else WIN}">{"▼" if x is lose else "▲"} {text}</b><br>' + '<br>'.join(tr('{mod}: {n} file{s}', mod=e(m), n=n, s=PL(n)) for m, n in rows[:8]) + (tr('<br>… and {n} more', n=len(rows) - 8) if len(rows) > 8 else '') + '</p>')
        out.append(tr('<p style="color:#8a8a8a">Let go to keep it. Esc puts it back.</p>'))
        return ''.join(out)

    def _mm_say(self):
        self.asker.tell(tr('Moving'), self._mm_html(self._mdrag))

    def _mm_finish(self, ok):
        d, t = self._mdrag, self.modlist
        self._mdrag = None
        self._mfill = True
        for i in range(t.topLevelItemCount()):
            g = t.topLevelItem(i)
            if t.key(g) in d['folded']:
                g.setExpanded(True)
        self._mfill = False
        if ok and d['now'] != d['order']:
            some = [n for n in d['names'] if not n.endswith(SEP)]
            what = d['names'][0][:-len(SEP)] if d['sep'] else some[0] if len(some) == 1 else tr('{n} mods', n=len(some))
            if self._mm_apply(d['now'], tr('Moved {what}', what=what)):
                return self._mm_quiet(d)
        self._fill_mods()
        self._mm_quiet(d)

    def _mm_quiet(self, d):
        """The panel about moving is only there while you move something. What was open before comes back."""
        if self.asker.kind == 'move':
            self.asker.shut()
            if d['panel']:
                self.asker.ask(*d['panel'])

    # ---------------------------------------------------------------- MO2 does it
    # NOTE: The first change of the day makes a backup the way MO2 does it itself, so MO2's own "Restore backup" button finds it.
    # More: docs/how-it-was-made/managing-mods.md#undo-and-backups
    def _mm_backup(self):
        path = os.path.join(self.p._org.profilePath(), 'modlist.txt')
        now = datetime.datetime.now()
        try:
            if any(re.fullmatch(r'modlist\.txt\.' + now.strftime('%Y_%m_%d') + r'(_\d\d){3}', n) for n in os.listdir(os.path.dirname(path))):
                return True
            to = f'{path}.{now:%Y_%m_%d_%H_%M_%S}'
            shutil.copy2(path, to)
            engine.act('backup', to, 'Your mod order, before the first change of the day')
            return True
        except OSError as e:
            QMessageBox.warning(self, tr('Mods'), tr('Nothing was changed, because the backup of your mod order couldn\'t be made: {e}', e=e))
            return False

    def _mm_set(self, want):
        """Asks MO2 for this order. True: it has it now"""
        ml, now = self.p._org.modList(), self._mm_order()
        if sorted(now) != sorted(want):
            return False
        for name, before in steps(now, want):
            at, to = ml.priority(name), ml.priority(before) if before is not None else ml.priority(self._mm_order()[0])
            if before is not None and at > to:
                to += 1                                         # it comes from below: behind the other one
            if at != to:
                ml.setPriority(name, to)
        return self._mm_order() == list(want)

    def _mm_apply(self, want, what, undo=True):
        was = self._mm_order()
        if not self._mm_backup():
            return False
        try:
            done, why = self._mm_set(want), ''
        except Exception as e:
            done, why = False, str(e)
        if not done:
            try:
                self._mm_set(was)
            except Exception:
                pass
            QMessageBox.warning(self, tr('Mods'), tr('MO2 didn\'t take the new order, so everything is where it was. {e}', e=why))
            self._fill_mods()
            return False
        if undo:
            self._mm_done(what, lambda: self._mm_set(was))
        self.p._history.add(what, [f'{self._mm_where(n, was) or "—"} → {self._mm_where(n, want) or "—"}: {n}' for n, _a, _b in loadorder.moves(was, want) if not n.endswith(SEP)][:40] or [what])
        engine.act('write', os.path.join(self.p._org.profilePath(), 'modlist.txt'), what)
        self._mm_after()
        return True

    def _mm_done(self, what, undo):
        self._mm_undos = getattr(self, '_mm_undos', [])[-19:] + [(what, undo)]

    def _mm_undo(self):
        if not getattr(self, '_mm_undos', None):
            return
        what, undo = self._mm_undos.pop()
        try:
            ok = undo()
        except Exception:
            ok = False
        if ok is False:
            QMessageBox.warning(self, tr('Undo'), tr('This can\'t be undone any more, because MO2\'s list has changed since.\n\nA backup of your order is in MO2: the "Restore backup" button above its mod list.'))
        else:
            self.p._history.add(tr('Undone: {what}', what=what), [what])
            self.status.setText(tr('Undone: {what}', what=what))
        self._mm_after()

    def _mm_after(self):
        """The list and the other pages right away. Only MO2 reading everything again itself waits until you stop for a moment."""
        self._fill_mods()
        self.p._acted()
        if getattr(self, '_mm_timer', None) is None:
            self._mm_timer = QTimer(self)
            self._mm_timer.setSingleShot(True)
            self._mm_timer.setInterval(1500)
            self._mm_timer.timeout.connect(self._mm_settle)
        self._mm_timer.start()

    def _mm_settle(self):
        if self._mdrag is not None:
            return self._mm_timer.start()
        try:
            self.p._org.refresh(True)                           # MO2 saves the order, and its own conflict marks are right again
        except Exception:
            pass
        self.p._acted()

    def _mm_until(self, there, then, failed):
        """MO2 shows a new or renamed mod only after it read its folder again"""
        end = time.monotonic() + WAIT

        def look():
            try:
                ok = there()
            except Exception:
                ok = False
            if ok:
                then()
            elif time.monotonic() > end:
                failed()
            else:
                QTimer.singleShot(150, look)
        look()

    # ---------------------------------------------------------------- separators
    def _mm_ask_name(self, title, text=''):
        """A name that Windows and MO2 accept, or None"""
        label, have = tr('Name of the separator:'), {n.lower() for n in self._mm_order()}
        while True:
            name, ok = QInputDialog.getText(self, title, label, QLineEdit.EchoMode.Normal, text)
            name = ' '.join(name.split())
            if not ok or name == text and text:
                return None
            if not name or re.search(r'[<>:"/\\|?*]', name) or name.endswith('.'):
                label = tr('A name can\'t be empty, end with a dot, or have one of these in it: {signs}', signs='< > : " / \\ | ? *')
            elif (name + SEP).lower() in have - {(text + SEP).lower()}:
                label = tr('There is already one with that name. Another one:')
            else:
                return name
            text = name if name else text

    def _mm_new(self, above=None, name=None, then=None, undo=True):
        """A new separator. above: the mod or separator it goes in front of. None: at the end"""
        name = name or self._mm_ask_name(tr('New separator'))
        if not name or not self._mm_backup():
            return
        import mobase
        full = name + SEP
        try:
            made = self.p._org.createMod(mobase.GuessedString(full))
        except Exception as e:
            made = None
            engine.act('error', full, str(e))
        if made is None:
            QMessageBox.warning(self, tr('New separator'), tr('MO2 couldn\'t make "{name}".', name=name))
            return
        self.p._org.refresh(True)

        def there():
            now = self._mm_order()
            want = [n for n in now if n != full]
            want.insert(want.index(above) if above in want else len(want), full)
            if not self._mm_set(want):
                QMessageBox.warning(self, tr('New separator'), tr('"{name}" was made, but it\'s at the end of the list.', name=name))
            if undo:
                self._mm_done(tr('New separator {name}', name=name), lambda: self._mm_gone(full))
                self.p._history.add(tr('New separator {name}', name=name), [name])
            self._mm_after()
            if then:
                then()
        self._mm_until(lambda: full in self._mm_order(), there,
                       lambda: QMessageBox.warning(self, tr('New separator'), tr('"{name}" was made, but MO2 doesn\'t show it yet. Press F5 in MO2.', name=name)))

    def _mm_gone(self, full):
        """MO2 removes it. False: it didn't"""
        ml = self.p._org.modList()
        mod = ml.getMod(full)
        if mod is None or not ml.removeMod(mod):
            return False
        self.p._org.refresh(True)
        self._mm_until(lambda: full not in self._mm_order(), self._mm_after, self._mm_after)
        return True

    def _mm_rename(self, full):
        old = full[:-len(SEP)]
        name = self._mm_ask_name(tr('Rename separator'), old)
        if name and self._mm_backup():
            self._mm_named(full, name + SEP, True)

    def _mm_named(self, old, new, undo):
        ml, was = self.p._org.modList(), self._mm_order()
        want = [new if n == old else n for n in was]
        try:
            ml.renameMod(ml.getMod(old), new)
        except Exception as e:
            QMessageBox.warning(self, tr('Rename separator'), tr('MO2 didn\'t change it: {e}', e=html.escape(str(e))))
            return False
        self.p._org.refresh(True)

        def there():
            self._mm_set(want)                                  # some versions of MO2 put it at the end
            a, b = old[:-len(SEP)], new[:-len(SEP)]
            if undo:
                self._mm_done(tr('Renamed {old} to {new}', old=a, new=b), lambda: self._mm_named(new, old, False))
                self.p._history.add(tr('Renamed {old} to {new}', old=a, new=b), [f'{a} → {b}'])
            if ('mods', a) in self._open:
                self._open[('mods', b)] = self._open.pop(('mods', a))
            self._mm_after()
        self._mm_until(lambda: new in self._mm_order(), there,
                       lambda: QMessageBox.warning(self, tr('Rename separator'), tr('MO2 doesn\'t show the new name yet. Press F5 in MO2.')))
        return True

    def _mm_drop(self, full):
        """Takes a separator away. Its mods stay, under the one above."""
        name, order = full[:-len(SEP)], self._mm_order()
        n = next((len(mods) for s, mods in self._mod_groups if s == name), 0)
        if QMessageBox.question(self, tr('Remove separator'), tr('Remove the separator "{name}"?\n\nIts {n} mod{s} stay where they are, under the separator above it.\n\n↩ You can undo this.', name=name, n=n, s=PL(n)),
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.Yes) != QMessageBox.StandardButton.Yes or not self._mm_backup():
            return
        i = order.index(full)
        after = order[i + 1] if i + 1 < len(order) else None
        if not self._mm_gone(full):
            QMessageBox.warning(self, tr('Remove separator'), tr('MO2 didn\'t remove "{name}".', name=name))
            return
        self._mm_done(tr('Removed the separator {name}', name=name), lambda: self._mm_new(after, name, undo=False))
        self.p._history.add(tr('Removed the separator {name}', name=name), [name])

    def _mm_all(self, sep, on):
        """All mods under a separator on or off"""
        mods = [n for s, ms in self._mod_groups if s == sep for n, x in ms if x != on and not self._mm_foreign(n)]
        if not mods:
            return
        if not on:
            need = self._mm_needed(mods)
            if QMessageBox.question(self, tr('Turn off'), tr('Turn off {n} mod{s} under "{name}"?', n=len(mods), s=PL(len(mods)), name=sep)
                                    + (tr('\n\n⚠ These mods need them, and stay on:\n{list}\n\nThe game can crash when it starts.', list='\n'.join(f'  • {x}' for x in need[:10])) if need else '') + tr('\n\n↩ You can undo this.'),
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No if need else QMessageBox.StandardButton.Yes) != QMessageBox.StandardButton.Yes:
                return
        if not self._mm_backup():
            return
        self._mm_switch(mods, on)
        what = tr('Turned on {n} mod{s}', n=len(mods), s=PL(len(mods))) if on else tr('Turned off {n} mod{s}', n=len(mods), s=PL(len(mods)))
        self._mm_done(what, lambda: self._mm_switch(mods, not on))
        self.p._history.add(what, mods)
        self._mm_after()

    def _mm_needed(self, mods):
        """The mods that stay on and need one of these"""
        rows = getattr(self, '_load_rows', None) or []
        mine = [r['name'] for r in rows if r['mod'] in mods and r['state'] != 'off']
        need = set(loadorder.needed_by(rows, mine)) if mine else set()
        return sorted({r['mod'] for r in rows if r['name'] in need and r['mod'] not in mods}, key=str.lower)

    def _mm_switch(self, mods, on):
        ml = self.p._org.modList()
        for n in mods:
            ml.setActive(n, on)
        return True

    # ---------------------------------------------------------------- mods
    def _mm_send(self, mods, sep):
        """To the end of a separator"""
        order = self._mm_order()
        mods = [n for n in order if n in mods and not self._mm_foreign(n)]
        want = [n for n in order if n not in mods]
        i = want.index(sep) + 1
        while i < len(want) and not want[i].endswith(SEP):
            i += 1
        want[i:i] = mods
        if not mods or want == order:
            return
        name = sep[:-len(SEP)]
        if self._mm_apply(want, tr('Moved {what}', what=mods[0] if len(mods) == 1 else tr('{n} mods', n=len(mods)))):
            self.status.setText(tr('Moved to {name}', name=name))

    def _mm_remove(self, mod):
        """MO2 removes a mod. This one can't be undone."""
        need = self._mm_needed([mod])
        text = tr('Remove "{mod}"?\n\nMO2 deletes the folder of the mod, with everything in it. This can\'t be undone here.\nThe file you installed it from stays in your downloads.', mod=mod) + (
            tr('\n\n⚠ These mods need it:\n{list}', list='\n'.join(f'  • {x}' for x in need[:10])) if need else '')
        if QMessageBox.warning(self, tr('Remove mod'), text, QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No) != QMessageBox.StandardButton.Yes or not self._mm_backup():
            return
        ml = self.p._org.modList()
        try:
            ok, why = ml.removeMod(ml.getMod(mod)), ''
        except Exception as e:
            ok, why = False, str(e)
        if not ok:
            QMessageBox.warning(self, tr('Remove mod'), tr('MO2 didn\'t remove "{name}".', name=mod) + (f'\n\n{why}' if why else ''))
            return
        self.p._history.add(tr('Removed {mod}', mod=mod), [mod])
        self.p._org.refresh(True)
        self._mm_until(lambda: mod not in self._mm_order(), self._mm_after, self._mm_after)

    # ---------------------------------------------------------------- the menus
    def _mm_sep_menu(self, add, it):
        full = it.data(0, SEP_NAME)
        name = full[:-len(SEP)]
        states = [x for s, ms in self._mod_groups if s == name for _n, x in ms]
        add(tr('New separator above'), lambda: self._mm_new(full))
        add(tr('Rename…'), lambda: self._mm_rename(full))
        if not all(states):
            add(tr('Turn all its mods on'), lambda: self._mm_all(name, True))
        if any(states):
            add(tr('Turn all its mods off'), lambda: self._mm_all(name, False))
        add(tr('Remove separator…'), lambda: self._mm_drop(full))

    def _mm_mod_menu(self, menu, add, mods):
        if any(self._mm_foreign(n) for n in mods):
            return
        to = menu.addMenu(tr('Move to separator'))
        here = {self._mm_where(n, self._mm_order()) for n in mods}
        for n in self._mm_order():
            if n.endswith(SEP):
                add(n[:-len(SEP)], lambda n=n: self._mm_send(mods, n), to).setEnabled(here != {n[:-len(SEP)]})
        to.setEnabled(not to.isEmpty())
        if len(mods) == 1:
            add(tr('New separator above'), lambda: self._mm_new(mods[0]))
            add(tr('Remove mod…'), lambda: self._mm_remove(mods[0]))
