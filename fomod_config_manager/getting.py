"""Updating a mod from the Updates tab: Mod Organizer downloads the file, and then the question how to install it opens by itself.

Nothing is downloaded without your click. Mod Organizer does the downloading, with its own Nexus login. Nexus only allows
that for Premium members. Everybody else gets the file with "Mod Manager Download" on its page.
"""
import html
import os
import time

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QApplication, QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from . import crashlog, engine, updates
from .lang import tr

NOTHING = 25                                            # seconds without a new file: it probably didn't start


# NOTE: Mod Organizer only says "a download is done", not which one. So the number of the file is looked up in the note it
# saves next to every download.
# More: docs/how-it-was-made/updates.md#updating-from-here
class Getter:
    def __init__(self, tool, say, changed):
        """say(text): a line for the Updates page. changed(): there's something new in your downloads"""
        self.tool, self.say, self.changed, self.wanted, self.ready = tool, say, changed, {}, []
        self.waiting = False
        try:
            dm = tool._org.downloadManager()
            dm.onDownloadComplete(lambda _i: QTimer.singleShot(700, self.look))
            dm.onDownloadFailed(lambda _i: QTimer.singleShot(700, self.failed))
        except Exception as e:
            engine.act('open', 'MO2 downloads', f'This MO2 doesn\'t tell when a download is done: {e!r}')

    def start(self, r, f):
        """True if MO2 was asked to download this file of this mod."""
        if f['fid'] in self.wanted:
            return True
        try:
            org = self.tool._org
            if updates.domain(r) != updates.domain({'game': org.managedGame().gameShortName()}):
                return False                            # a mod made for another game: MO2 would look on the wrong site
            self.wanted[f['fid']] = {'mod': r['mod'], 'version': f['version'], 'id': str(r['id']), 'since': time.time()}
            engine.act('open', 'MO2 downloads', f'Asked MO2 to download file {f["fid"]} of mod {r["id"]}, to update {r["mod"]}')
            org.downloadManager().startDownloadNexusFile(int(r['id']), int(f['fid']))
        except Exception as e:
            self.wanted.pop(f['fid'], None)
            crashlog.log('Error starting a download in MO2', repr(e))
            return False
        self.say(tr('⏳ MO2 is downloading {mod}. When it\'s done, you\'re asked how to install it.', mod=r['mod']))
        QTimer.singleShot(NOTHING * 1000, lambda: self.check(f['fid']))
        return True

    def check(self, fid):
        """Did it start at all?"""
        w = self.wanted.get(fid)
        if w is None:
            return
        try:
            with os.scandir(self.tool._org.downloadsPath()) as d:
                if any(x.stat().st_mtime >= w['since'] - 2 for x in d if x.is_file()):
                    return
        except OSError:
            return
        self.wanted.pop(fid)
        self.changed()
        self.say(tr('⚠ The download of {mod} didn\'t start. Nexus only allows this for Premium members: use the Nexus button instead.', mod=w['mod']))

    def failed(self):
        if self.wanted:
            self.wanted.clear()
            self.changed()
            self.say(tr('⚠ The download failed. You can try it again in MO2\'s Downloads list.'))

    def look(self, tries=6):
        """A download is done: is it one of these?"""
        path = self.tool._org.downloadsPath()
        found = False
        if self.wanted:
            try:
                names = os.listdir(path)
            except OSError:
                names = []
            here = set(names)
            for n in names:
                if not n.lower().endswith('.meta') or n[:-5] not in here:
                    continue
                try:
                    if os.path.getmtime(os.path.join(path, n)) < min(w['since'] for w in self.wanted.values()) - 5:
                        continue
                except OSError:
                    continue
                g = updates.ini(os.path.join(path, n)).get('general', {})
                fid = int(g['fileid']) if (g.get('fileid') or '').isdigit() else 0
                w = self.wanted.get(fid)
                if w and g.get('modid') == w['id']:
                    self.wanted.pop(fid)
                    self.test(os.path.join(path, n[:-5]), w)
                    found = True
                if not self.wanted:
                    break
        if self.wanted and not found and tries > 1:     # MO2 may still be writing its note
            QTimer.singleShot(1000, lambda: self.look(tries - 1))
        self.changed()
        self.next()

    def test(self, path, w):
        """Before it's installed: is it for your game version? If not, it stays in your downloads and nothing changes."""
        def done(fit):
            if fit == 'bad':
                self.tool.update_failed(w['mod'], w['version'])
            else:
                self.install(path, w['mod'])
        game = str(self.tool._game_version())

        def work():
            fit = updates.fits(path, game)
            self.tool.answers.fits[updates.fit_key(path, game)] = fit       # so the page doesn't have to unpack it again
            return fit
        self.tool.run_bg(work, done)

    def install(self, path, mod):
        self.ready.append((path, mod))
        self.next()

    def next(self):
        """One at a time, and never on top of another installer."""
        if self.waiting or not self.ready:
            return
        if self.tool._busy or QApplication.activeModalWidget() is not None:
            QTimer.singleShot(1500, self.next)
            return
        path, mod = self.ready.pop(0)
        self.waiting = True
        try:
            self.tool.install_update(path, mod)
        finally:
            self.waiting = False
        self.changed()
        if self.ready:
            QTimer.singleShot(300, self.next)


class Prompt(QDialog):
    """"Update this mod?" For a file that isn't downloaded yet."""
    GO, PAGE = 10, 11

    def __init__(self, parent, mod, mine, new, file, day, fits, game):
        """fits: True, False or None (not known) for your game version. '': it has no DLL, so it doesn't matter"""
        from . import entry, look
        super().__init__(parent)
        e = html.escape
        self.setWindowTitle(tr('Update {mod}', mod=mod))
        self.setWindowIcon(entry.icon())
        self.setStyleSheet(look.sheet(look.accent()))
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 16, 20, 16)
        lay.setSpacing(12)
        color, line = {True: ('#7ddc8a', tr('✓ It\'s for your game version ({game}).', game=game)),
                       False: ('#ff7b72', tr('✗ It isn\'t for your game version ({game}).', game=game)),
                       None: ('#f0c04a', tr('⚠ It isn\'t known if it\'s for your game version ({game}). Read its page first.', game=game)), '': ('', '')}[fits]
        t = QLabel(tr('<p style="font-size:15pt"><b>Update {mod}?</b></p>', mod=e(mod)) + f'<p><b>{e(mine)} → {e(new)}</b><br>'
                   + tr('{file}, uploaded {day}', file=e(file), day=day) + '</p>' + (f'<p style="color:{color}">{e(line)}</p>' if line else '') + '<p>'
                   + tr('MO2 downloads it first. Then you\'re asked how to install it. You can undo an update afterwards, unless you turn its backup off.') + '</p>')
        t.setTextFormat(Qt.TextFormat.RichText)
        t.setWordWrap(True)
        t.setMinimumWidth(440)
        lay.addWidget(t)
        row = QHBoxLayout()
        self.b_go = look.style(QPushButton(tr('Update')), 'main')
        self.b_page = look.style(QPushButton(tr('Look at it on Nexus')), 'quiet')
        self.b_no = look.style(QPushButton(tr('Cancel')), 'quiet')
        for b, code in ((self.b_go, self.GO), (self.b_page, self.PAGE), (self.b_no, 0)):
            b.clicked.connect(lambda _=False, code=code: self.done(code))
            row.addWidget(b, 1)
        (self.b_page if fits is None else self.b_go).setDefault(True)
        lay.addLayout(row)
