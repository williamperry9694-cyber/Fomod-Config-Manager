"""Tags from the community: wrong tags that people reported on GitHub, corrected in a list that comes with the plugin.

Your own tags are never deleted or changed by it. What you choose only decides which tag counts, so you can always go back.
"""
import json
import os

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QBrush, QColor
from PyQt6.QtWidgets import (QAbstractItemView, QDialog, QHBoxLayout, QHeaderView, QLabel, QPushButton, QTreeWidget, QTreeWidgetItem,
                             QVBoxLayout)

from . import engine
from .lang import tr

SHIPPED = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'community_tags.json')
ALL, MINE, NONE = 'all', 'mine', 'none'


def _low(x):
    return str(x or '').strip().lower()


def shipped():
    """The list that came with this version: [{page, mod, group, option, tag}]. page: the mod's number on Nexus."""
    try:
        with open(SHIPPED, encoding='utf-8') as f:
            got = json.load(f).get('tags') or []
        # other kinds of tags may be added later: a version that doesn't know them leaves them alone
        return [t for t in got if t.get('kind', 'option') == 'option' and t.get('tag') in engine.TAG_NAMES and t.get('page') and t.get('option')]
    except Exception:
        return []


def page_of(meta_general):
    p = str((meta_general or {}).get('modid') or '').strip().strip('"')
    return p if p not in ('0', '-1') else ''


def page_of_download(archive):
    try:
        with open(archive + '.meta', encoding='utf-8', errors='ignore') as f:
            return page_of({'modid': next((x.split('=', 1)[1] for x in f if x.lower().startswith('modid=')), '')})
    except (OSError, TypeError):
        return ''


# NOTE: What you chose, and the list you use now. Your own tags stay in their own file: this only says which one counts.
# More: docs/how-it-was-made/wrong-tags.md#tags-from-the-community
class Tags:
    def __init__(self, store):
        self.store, self.path = store, os.path.join(store.data_dir, 'community tags.json')
        fresh = not store.cache                         # never used before: nothing to ask, just use the list
        try:
            with open(self.path, encoding='utf-8') as f:
                d = json.load(f)
        except Exception:
            d = {'asked': None, 'choice': MINE, 'use': MINE, 'list': shipped() if fresh else [], 'hidden': [], 'before': None, 'fresh': fresh}
        self.d = d
        self._read()

    def _read(self):
        self.by = {(_low(t['page']), _low(t.get('group')), _low(t['option'])): t['tag'] for t in self.d['list']}

    def save(self):
        with open(self.path, 'w', encoding='utf-8') as f:
            json.dump(self.d, f, indent=1, ensure_ascii=False)
        engine.act('write', self.path, 'Saved your choice about community tags')

    # ---- which tag counts
    def community(self, page, group, option):
        return self.by.get((_low(page), _low(group), _low(option))) if page else None

    def get(self, mod, group, option, page):
        """(tag, 'you' or 'community'), or (None, None) if the plugin's own rules decide"""
        k = engine.override_key(mod, group, option)
        own, com = self.store.overrides().get(k), self.community(page, group, option)
        if own and not (com and self.d['use'] == ALL and k in self.d['hidden']):
            return own, 'you'
        return (com, 'community') if com else (None, None)

    def touched(self, mod, group, option):
        """You just picked a tag yourself: from now on that one counts, whatever you chose before."""
        k = engine.override_key(mod, group, option)
        if k in self.d['hidden']:
            self.d['hidden'].remove(k)
            self.save()

    # ---- what's new
    def news(self, mods, rows=(), again=False):
        """The tags in this version's list that would change something. mods: {folder: its number on Nexus}.
        [{mod, group, option, now (a tag or None), yours, new}]. again: what it changed, after you've already chosen."""
        base = self.by
        if again and self.d['before'] and self.d['list'] == shipped():
            base = {(_low(t['page']), _low(t.get('group')), _low(t['option'])): t['tag'] for t in self.d['before']['list']}
        elif again and self.d['list'] == shipped():
            base = {}
        auto = {engine.override_key(r['installer'], r['group'], r['option']): r.get('auto_tag') for r in rows}
        on = {}
        for m, p in mods.items():
            if p:
                on.setdefault(_low(p), []).append(m)
        out = []
        for t in shipped():
            for m in on.get(_low(t['page']), ()):
                k = engine.override_key(m, t.get('group'), t['option'])
                own, old = self.store.overrides().get(k), base.get((_low(t['page']), _low(t.get('group')), _low(t['option'])))
                if old == t['tag'] or own == t['tag']:
                    continue
                now = own or old or auto.get(k)
                if now != t['tag']:
                    out.append({'mod': m, 'group': t.get('group') or '', 'option': t['option'], 'now': now, 'yours': bool(own), 'new': t['tag']})
        return sorted(out, key=lambda x: (not x['yours'], x['mod'].lower(), x['option'].lower()))

    def due(self, version):
        return self.d['asked'] != version

    def seen(self, version):
        """Once for each version, whatever the answer was."""
        self.d['asked'] = version
        self.save()

    # ---- your choice
    def choose(self, what):
        d = self.d
        if what == NONE:
            if d['choice'] != NONE and d['before']:
                d.update(use=d['before']['use'], list=d['before']['list'], hidden=d['before']['hidden'])
            elif d['choice'] != NONE and not d['before'] and d.get('fresh'):
                d.update(use=MINE, list=[], hidden=[])
            d['choice'] = NONE
        else:
            new = shipped()
            if d['list'] != new:
                d['before'] = {'use': d['use'], 'list': d['list'], 'hidden': list(d['hidden'])}
            d.update(choice=what, use=what, list=new, hidden=sorted(self.store.overrides()) if what == ALL else [])
        self._read()
        self.save()

    def quietly(self):
        """The new list changes nothing for the mods you have: take it along, for the ones you install later."""
        if self.d['choice'] != NONE and self.d['list'] != shipped():
            self.d['before'] = {'use': self.d['use'], 'list': self.d['list'], 'hidden': list(self.d['hidden'])}
            self.d['list'] = shipped()
            self._read()


LABELS = {ALL: tr('Update all tags'), MINE: tr('Save yours'), NONE: tr('No changes')}
TIPS = {ALL: tr('Yours are replaced too'), MINE: tr('Updates the rest'), NONE: tr('Everything stays as it is')}


class Question(QDialog):
    """Once after each update of the plugin, and only if something changed for the mods you have."""

    def __init__(self, tool, news, colors, on_pick, parent=None, again=False):
        from . import entry, look
        super().__init__(parent)
        self.on_pick = on_pick
        self.setWindowTitle('Fomod & Config Manager')
        self.setWindowIcon(entry.icon())
        self.setStyleSheet(look.sheet(look.accent()))
        lay = QVBoxLayout(self)
        lay.setContentsMargins(22, 18, 22, 16)
        lay.setSpacing(12)
        head = QHBoxLayout()
        pic = QLabel()
        pic.setPixmap(entry.icon().pixmap(40, 40))
        head.addWidget(pic)
        t = QLabel(tr('Tags have been updated by the community.'))
        t.setStyleSheet('font-size: 15pt; font-weight: bold')
        head.addWidget(t, 1)
        lay.addLayout(head)
        own = sum(x['yours'] for x in news)
        s = QLabel(tr('<b>{n}</b> changed for mods you have.', n=len(news)) + (
            tr(' <b>{n}</b> of them you picked yourself, and those are different now.', n=own) if own else ''))
        s.setWordWrap(True)
        lay.addWidget(s)
        self.list = QTreeWidget()
        self.list.setRootIsDecorated(False)
        self.list.setHeaderLabels([tr('Mod'), tr('Option'), tr('Before') if again else tr('Now'), tr('Community')])
        self.list.setStyleSheet('QTreeView::item { padding: 5px 4px; }')
        self.list.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.list.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        for x in news:
            now = engine.TAG_NAMES.get(x['now'], tr('The plugin\'s pick'))
            it = QTreeWidgetItem([x['mod'], x['option'], now + (tr('   (yours)') if x['yours'] else ''), engine.TAG_NAMES[x['new']]])
            it.setToolTip(1, f'{x["group"]} → {x["option"]}' if x['group'] else x['option'])
            for c, k in ((2, x['now']), (3, x['new'])):
                if k in colors:
                    it.setForeground(c, QBrush(QColor(colors[k])))
            if x['yours']:
                f = it.font(2)
                f.setBold(True)
                it.setFont(2, f)
            self.list.addTopLevelItem(it)
        h = self.list.header()
        h.setStretchLastSection(False)
        h.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        for c, w in ((0, 190), (2, 170), (3, 140)):
            self.list.setColumnWidth(c, w)
        lay.addWidget(self.list, 1)
        row = QHBoxLayout()
        self.buttons = {}
        for k in (ALL, MINE, NONE):
            col = QVBoxLayout()
            b = self.buttons[k] = look.style(QPushButton(LABELS[k]), 'main' if k == MINE else 'quiet')
            b.setAutoDefault(k == MINE)
            b.setDefault(k == MINE)
            b.clicked.connect(lambda _=False, k=k: self._pick(k))
            col.addWidget(b)
            n = QLabel(TIPS[k])
            n.setAlignment(Qt.AlignmentFlag.AlignCenter)
            n.setStyleSheet('color: #a4a7ad')
            col.addWidget(n)
            row.addLayout(col, 1)
        lay.addLayout(row)
        end = QLabel(tr('Nothing is permanent: your own tags are kept, and you can change this in Settings. Closing this window changes nothing.'))
        end.setStyleSheet('color: #a4a7ad')
        end.setWordWrap(True)
        lay.addWidget(end)
        self.resize(860, 460)

    def _pick(self, k):
        self.accept()
        self.on_pick(k)
