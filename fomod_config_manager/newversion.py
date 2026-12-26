"""Is there a newer version of this plugin? The one line of its own on the Updates page, and the box in the menu."""
import json
import os
import re
import sys
import time

from PyQt6.QtCore import QObject, QTimer, QUrl
from PyQt6.QtGui import QColor, QDesktopServices
from PyQt6.QtWidgets import QTreeWidget, QTreeWidgetItem

from . import aside, crashlog, engine, look, tags, updates
from .lang import tr

NAME = 'Fomod & Config Manager'
GAME, MOD = 'SkyrimSE', 204623
PAGE = f'https://www.nexusmods.com/skyrimspecialedition/mods/{MOD}'
DAY, AGAIN, PATIENCE = 24 * 3600, 6 * 3600, 30 * 1000      # how long an answer counts, when to try again without one, how long to wait for it

PART = 256 + 90                                        # the color of a heading


def ui():
    return sys.modules[__package__]


def short(v):
    """3.0.0 -> 3.0"""
    return re.sub(r'^(\d+\.\d+)(?:\.0)+$', r'\1', v)


def mine():
    return '.'.join(map(str, ui().VERSION))


class Known:
    """<data>/plugin version.json: what Nexus said last, when it was asked, and the version you clicked Not now for"""

    def __init__(self, data):
        self.path = os.path.join(data, 'plugin version.json')
        self.latest, self.time, self.tried, self.hidden = '', 0, 0, ''
        try:
            with open(self.path, encoding='utf-8') as f:
                d = json.load(f)
            self.latest, self.time, self.tried, self.hidden = str(d.get('latest') or ''), float(d.get('time') or 0), float(d.get('tried') or 0), str(d.get('hidden') or '')
        except (OSError, ValueError, AttributeError, TypeError):
            pass

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path + '.tmp', 'w', encoding='utf-8') as f:
                json.dump({'latest': self.latest, 'time': self.time, 'tried': self.tried, 'hidden': self.hidden}, f)
            os.replace(self.path + '.tmp', self.path)
        except OSError as e:
            crashlog.log('Error saving which version of the plugin is the newest', repr(e))

    def newer(self):
        """The newer version, or nothing"""
        return self.latest if updates.newer(self.latest, mine()) else ''

    def due(self):
        now = time.time()
        return not 0 <= now - self.time < DAY and not 0 <= now - self.tried < AGAIN


# NOTE: Only asks for the version on the plugin's own page, through MO2's own connection. Nothing is downloaded, and it can't replace
# itself: MO2 has its files open.
# More: docs/how-it-was-made/updates.md#the-plugin-itself
class Question(QObject):
    def __init__(self, org, known, then):
        super().__init__()
        self.known, self.then, self.open = known, then, True
        self.bridge = org.createNexusBridge()
        self.bridge.descriptionAvailable.connect(self._answer)
        self.bridge.requestFailed.connect(self._failed)
        self.late = QTimer(self)
        self.late.setSingleShot(True)
        self.late.timeout.connect(lambda: self._end(False))
        self.late.start(PATIENCE)
        known.tried = time.time()
        engine.act('read', 'nexusmods.com', 'Asking which version of this plugin is the newest')
        self.bridge.requestDescription(GAME, MOD, '')

    def _answer(self, _game, mod_id, _user, result):
        try:
            if not self.open or int(mod_id) != MOD:
                return
            v = re.search(r'\d+(?:\.\d+)*', str(dict(result).get('version') or ''))
            if v:
                self.known.latest, self.known.time = v[0], time.time()
            self._end(bool(v))
        except Exception as e:
            crashlog.log('Error reading an answer from Nexus', repr(e))
            self._end(False)

    def _failed(self, _game, mod_id, *_a):
        if self.open and int(mod_id) == MOD:
            self._end(False)

    def _end(self, ok):
        if self.open:
            self.open = False
            self.late.stop()
            self.known.save()
            self.then(ok)


class Parts(QTreeWidget):
    """A list with headings. The airy rows come from a style sheet, and that leaves the color of a heading out."""

    def drawRow(self, p, opt, index):
        c = index.data(PART)
        if c:
            p.fillRect(opt.rect, QColor(c))
        super().drawRow(p, opt, index)


class NewVersion:
    """The part of the main window about the plugin's own version."""
    _known, _question, _self_said = None, None, ''

    def _self_known(self):
        if self._known is None:
            self._known = Known(self.p._data_dir)
        return self._known

    def _self_look(self, now=False):
        """now: you asked for it. Otherwise once a day at most, and not while you play."""
        k = self._self_known()
        self._self_box()
        if self._question is not None and self._question.open or not now and (not self.p._on('check_self') or not k.due() or aside.playing()):
            return

        def done(ok):
            self._self_said = '' if ok else tr('Nexus didn\'t answer. Are you signed in? (MO2 → Settings → Nexus)')
            self._self_box()
            self._fill_updates()
        self._self_said = ''
        try:
            self._question = Question(self.p._org, k, done)
        except Exception as e:                          # an MO2 that doesn't let plugins ask Nexus
            self._question, k.tried = None, time.time()
            self._self_said = tr('This MO2 doesn\'t let plugins ask Nexus: {e}', e=e)
            k.save()
        if self._self_picked():
            self._self_details()

    def _self_box(self):
        k = self._self_known()
        v = k.newer()
        self.menu.tell(tr('{version} is out', version=short(v)) if v and k.hidden != v else '', tr('You have {version}', version=short(mine())),
                       tr('There\'s a new version of this plugin. Click to see it.'), self._self_show)

    def _self_show(self):
        self.tabs.setCurrentIndex(self.TAB_UPDATES)
        if self._self_line is None and self.usearch.text():
            self.usearch.clear()
            self._fill_updates()
        if self._self_line is not None:
            self._open[('self',)] = True
            self._self_line.parent().setExpanded(True)
            self._self_head(self._self_line.parent())
            self.upd.setCurrentItem(self._self_line)
            self.upd.scrollToTop()

    _self_line = None

    def _self_fill(self, t, q, n):
        """The first lines of the Updates page: the plugin in a part of its own, and a heading for your mods"""
        self._self_line = None
        if q and q not in NAME.lower():
            return
        m, k = ui(), self._self_known()
        v = k.newer()
        g = m.header_item('')
        g.setData(0, m.KEY_ROLE, 'self')
        g.setToolTip(0, tr('Click to fold'))
        it = self._self_line = QTreeWidgetItem([NAME, f'{short(mine())} → {short(v)}' if v else short(mine()), ''])
        it.setData(0, m.KEY_ROLE, 'self')
        if v or k.latest:
            m.set_chip(it, 2, (tr('Update') if v else tr('Up to Date'), *tags.style('update' if v else 'uptodate')[1:3]), '')
        else:
            it.setText(2, tr('Not checked yet'))
        it.setToolTip(0, NAME)
        it.setToolTip(1, tr('You have {version}', version=short(mine())))
        it.setToolTip(2, tr('Checked: {when}', when=self._ago(k.time)))
        g.addChild(it)
        t.addTopLevelItem(g)
        g.setExpanded(self._open.get(('self',), True))
        self._self_head(g)
        h = m.header_item(tr('Your mods ({n})', n=n))
        t.addTopLevelItem(h)
        g.setData(0, PART, '#59' + look.accent()[1:] if v else '#508a8a8a')
        h.setData(0, PART, '#508a8a8a')
        for x in (g, h):
            x.setFirstColumnSpanned(True)

    def _self_head(self, g):
        if g.data(0, ui().KEY_ROLE) == 'self' and g.childCount():
            g.setText(0, ('▾  ' if g.isExpanded() else '▸  ') + tr('This plugin'))

    def _self_fold(self, it):
        if it.data(0, ui().KEY_ROLE) == 'self' and it.childCount():
            it.setExpanded(not it.isExpanded())
            self._open[('self',)] = it.isExpanded()
            self._self_head(it)

    def _self_picked(self):
        it = self.upd.currentItem()
        return it is not None and it is self._self_line

    def _self_details(self):
        """The right side of the page, for the plugin"""
        k = self._self_known()
        v, asking = k.newer(), self._question is not None and self._question.open
        for x in (self.u_vers, self.u_wrong, self.u_undo):
            x.hide()
        self.u_vers_head.clear()
        out = [f'<p><span style="font-size:x-large"><b>{NAME.replace("&", "&amp;")}</b></span></p>']
        if v:
            out.append('<p>' + tr('There\'s a new version of this plugin: {version}. You have {mine}.', version=short(v), mine=short(mine())) + '</p>')
            out.append(tr('<p><b>How to update</b><br>1. Download it from Nexus.<br>2. Close Mod Organizer.<br>3. Delete the folder <b>{folder}</b>, and put the new one there.</p>',
                          folder='plugins\\fomod_config_manager'))
            out.append(tr('<p style="color:#a9a9ad">Your choices, tags, edited files and backups are kept somewhere else, so they stay.</p>'))
        elif k.latest:
            out.append('<p>' + tr('You have the newest version: {version}.', version=short(mine())) + '</p>')
        else:
            out.append('<p>' + tr('You have {version}', version=short(mine())) + '. ' + tr('Nexus wasn\'t asked yet if there\'s a newer one.') + '</p>')
        out.append(f'<p style="color:#a9a9ad">{tr("Checked: {when}", when=self._ago(k.time))}' + (f'<br>{self._self_said}' if self._self_said else '') + '</p>')
        self.u_top.setText(''.join(out))
        self.u_top.setToolTip('')
        self.u_text.clear()
        for b in (self.u_update, self.u_page, self.u_one):
            b.show()
        self.u_skip.setVisible(bool(v))
        look.switch(self.u_update, 'main' if v else 'quiet')
        self.u_update.setText(tr('Open it on Nexus'))
        self.u_update.setToolTip(PAGE)
        self.u_page.setText(tr('What\'s new in {version}', version=short(v or mine())))
        self.u_page.setToolTip(tr('Opens the changelog on Nexus'))
        self.u_one.setEnabled(not asking)
        self.u_skip.setEnabled(True)
        self.u_skip.setText(tr('Show it again') if k.hidden == v else tr('Not now'))
        self.u_side.fit()

    def _self_open(self, tab):
        QDesktopServices.openUrl(QUrl(f'{PAGE}?tab={tab}'))

    def _self_skip(self):
        k = self._self_known()
        k.hidden = '' if k.hidden == k.newer() else k.newer()
        k.save()
        self._self_box()
        self._self_details()
