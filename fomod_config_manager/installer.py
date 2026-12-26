"""Fomod & Config Manager Installer - a FOMOD installer for MO2, written from the public FOMOD format.

Remembers every choice (saved in the mod's meta.ini), restores them on reinstall,
shows which options are patches you need, previews files and conflicts, and logs
everything to Fomod & Config Manager's history.
"""
import functools
import html
import json
import os
import re
import threading

import mobase
from PyQt6.QtCore import QEvent, QObject, QPoint, QPointF, QRect, QRectF, QSize, Qt, QTimer
from PyQt6.QtGui import QColor, QCursor, QFont, QKeySequence, QPainter, QPainterPath, QPen, QPixmap, QShortcut
from PyQt6.QtWidgets import (QAbstractItemView, QApplication, QButtonGroup, QComboBox, QDialog, QGridLayout, QGroupBox, QHBoxLayout,
                             QLabel, QMessageBox, QPushButton, QScrollArea, QSplitter,
                             QStackedWidget, QTextBrowser, QVBoxLayout, QWidget, QLayout, QSizePolicy)

from . import backups, crashcatch, crashlog, engine, instlook, look, tags
from . import filekinds
from . import fomod as fm
from . import lang
from .lang import tr

SHARED = {'tool': None, 'targets': None, 'records': {}, 'last': None}

VISUAL = re.compile(r'textures?|retex|meshe?s?\b|\b[1-8] ?k\b|resolution|outfits?|armou?rs?|cloth|body|bodies|'
                    r'hair|skin|face|eyes?|brows?|colou?rs?|tints?|looks?|style|appearance|cosmetic|visual|'
                    r'glow|model|variant|recolou?r|lod|grass|trees?|water|sky|weather|lighting|ENB|shader', re.I)
# "Style" and the like are also used for how a mod behaves ("PreInput Style"), so on their own they only count as
# looks when none of the group's options install behaviour, plugin-DLL, script or menu files.
VAGUE_LOOK = re.compile(r'styles?|variants?|models?', re.I)
NOT_LOOK_FILES = re.compile(r'(?:^|/)(?:nemesis_engine|pandora_engine|skse|scripts|mcm|interface|behaviou?rs)(?:/|$)'
                            r'|\.(?:dll|pex|psc|ini|toml)$', re.I)
ISSUES = 'https://github.com/williamperry9694-cyber/Fomod-Config-Manager/issues'
# NOTE: A dot only answers one question: is there still something to do on that page? What kind of choices it has doesn't matter for that,
# so those have no color of their own.
# More: docs/how-it-was-made/installer.md#the-page-dots
DOT_COLOURS = {'need': tags.RED, 'warn': tags.YELLOW, 'define': '#ab49a6', 'done': '#3f9b57', 'fresh': '#8a8a8f'}
# NOTE: The names and colors are the ones from the other pages. Only the teal ones are the installer's own, because only an installer
# asks for those choices.
# More: docs/how-it-was-made/installer.md#the-new-look
# key -> (label, set, explanation)
TAGS = {
    'need': (tags.name('todo'), 'need', tr('You have the mod this patch is for, and it isn\'t installed.')),
    'conflict': (tr('Conflicts'), 'warn', tr('The author says not to use this with a mod you have.')),
    'check': (tr('Read first'), 'warn', tr('A patch for a mod you have, but the author says it\'s old, replaced, or only '
              'for some setups. Read the description before ticking it.')),
    'wrongver': (tr('Wrong version'), 'warn', tr('Made for another version of the game or of the other mod.')),
    'nodetect': (tags.name('info'), 'define', tr('A patch for a mod with no plugin (textures, animations…), so only you '
                 'know if you have it. Tick it if you do.')),
    'patch': (tags.name('done'), 'info', tr('A patch for a mod you have. You have this one.')),
    'unneeded': (tags.name('unneeded'), 'info', tr('Ticked, but the mod it patches isn\'t active, so you can untick it.')),
    'wait': (tags.name('wait'), 'info', tr('A patch for a mod you don\'t have (or haven\'t enabled).')),
    'covered': (tr('Covered'), 'info', tr('A merged patch you ticked already covers the same mods (and more), so this one '
                'isn\'t needed.')),
    'alt': (tags.name('alt'), 'info', tr('A patch for a mod you have, but this group allows only one pick and another '
            'option is picked, so this one isn\'t needed.')),
    'skip': (tags.name('ignored'), 'info', tr('On your Fomod & Config Manager ignore list.')),
    'required': (tr('Required'), 'info', tr('The installer always installs this one.')),
    'look': (tr('Look'), 'choice', tr('A choice about how things look: textures, outfits, body, colours.')),
    'setting': (tr('Setting'), 'choice', tr('Turns a feature on or off, or changes a value.')),
    'version': (tr('Version'), 'choice', tr('Picks an edition of the mod itself (lite / full, with or without a plugin…).')),
    'extra': (tr('Extra'), 'choice', tr('An optional extra that only uses this mod\'s own files.')),
    'language': (tr('Language'), 'choice', tr('A translation.')),
    'addon': (tr('Add-on'), 'choice', tr('An optional tweak on top of another patch from this installer. Tick it only if '
              'you want what it describes.')),
    'recommended': (tr('Recommended'), 'choice', tr('The mod author recommends this option.')),
    'notpatch': (tr('Not a patch'), 'choice', tr('Not a patch for another mod.')),
}
TAG_ORDER = list(TAGS)
SETS = {'need': (tr('needs you'), tags.RED), 'warn': (tr('check it first'), tags.YELLOW), 'define': (tr('the plugin isn\'t sure'), '#ab49a6'),
        'info': (tr('just so you know'), tags.PURPLE), 'choice': (tr('your own choice'), '#3f9f92')}
WARN = {k for k, v in TAGS.items() if v[1] == 'warn'}
_YELLOW, _TEAL = tags.style('check')[1:3], tags.quiet('#3f9f92', .3)
# (background, text color)
TAG_COLOUR = {**{k: _YELLOW if v[1] == 'warn' else _TEAL if v[1] == 'choice' else tags.quiet(tags.PURPLE) for k, v in TAGS.items()},
              'need': tags.style('todo')[1:3], 'nodetect': tags.style('info')[1:3], 'unneeded': tags.style('unneeded')[1:3]}
CHIPS = {k: (lab, *TAG_COLOUR[k], tip) for k, (lab, _set, tip) in TAGS.items()}
# the likely answers if a tag is wrong: {tag: ((the right one, what you'd say), ...)}
_NOT = ('setting', tr('It\'s not a patch'))
LIKELY = {'need': (('covered', tr('I already have it')), _NOT), 'unneeded': (('patch', tr('I still need it')), _NOT), 'wait': (('need', tr('I have this mod')), _NOT),
          'patch': (('unneeded', tr('I don\'t need it any more')), _NOT), 'nodetect': (('need', tr('I need it')), ('skip', tr('I don\'t need it')), _NOT)}
TYPE_NOTE = {fm.REQUIRED: tr('required'), fm.RECOMMENDED: tr('recommended'), fm.NOT_USABLE: tr('the installer advises against this'),
             fm.COULD_BE_USABLE: tr('may not work')}
FRIENDLY = {'SelectExactlyOne': tr('pick one'), 'SelectAtMostOne': tr('pick one or none'), 'SelectAny': tr('pick any'),
            'SelectAtLeastOne': tr('pick at least one'), 'SelectAll': tr('all included')}


def chip_label(key, parent=None):
    """A tag for one option"""
    label, bg, fg, tip = CHIPS[key]
    w = instlook.Tag(label, bg, fg, parent)
    w.setProperty('pwchip', key)
    w.setToolTip(tip)
    return w


# --------------------------------------------------------------------------- archive helpers
def walk_tree(tree, prefix=''):
    """{path: entry} for every file in an IFileTree (paths with '/')."""
    out = {}
    for e in tree:
        p = prefix + e.name()
        if e.isDir():
            out.update(walk_tree(e, p + '/'))
        else:
            out[p] = e
    return out


def find_fomod(files):
    """(prefix, ModuleConfig path, info.xml path) or (None, None, None)."""
    best = None
    for p in files:
        lp = p.lower()
        if lp.endswith('fomod/moduleconfig.xml'):
            pre = p[:-len('fomod/moduleconfig.xml')]
            if pre.count('/') <= 1 and (best is None or len(pre) < len(best[0])):
                best = (pre, p)
    if not best:
        return None, None, None
    info = next((p for p in files if p.lower() == (best[0] + 'fomod/info.xml').lower()), None)
    return best[0], best[1], info


def name_choices(name, module=None, archive='', extra=()):
    """Install-as suggestions like MO2's own dropdown: its guesses for the name first, then the
    installer's own title and a tidied file name."""
    out = []

    def add(x):
        x = (x or '').strip()
        if x and x.lower() not in {o.lower() for o in out}:
            out.append(x)
    add(str(name))
    try:
        for v in name.variants():
            add(str(v))
    except Exception:
        pass
    for x in extra:
        add(x)
    if module is not None:
        add(getattr(module, 'name', ''))
    if archive:
        stem = re.sub(r'\.(zip|7z|rar|fomod)$', '', os.path.basename(archive), flags=re.I)
        add(re.sub(r'-\d+(-[\d-]+)?$', '', stem).replace('_', ' ').strip())   # "Mod-1234-1-0-1700000000" -> "Mod"
        add(stem)
    return out


def _name_box(options, text, tip):
    """Editable dropdown: pick a suggestion or type your own."""
    cb = QComboBox()
    cb.setEditable(True)
    cb.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
    cb.addItems(options)
    cb.setEditText(text)
    cb.setToolTip(tip)
    cb.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
    cb.setMinimumContentsLength(20)
    return cb


# NOTE: Swap and Merge skip MO2's own install step, so MO2 has to be told that the download is used.
# More: docs/how-it-was-made/patch-only-changes.md#what-went-wrong-first
def mark_download_installed(archive):
    """Swap and Merge finish without MO2's own install step, so tell MO2's Downloads pane the download is
    installed the way MO2 itself does: installed=true in the download's .meta file."""
    if not archive or not os.path.isfile(archive):
        return False
    try:
        from PyQt6.QtCore import QSettings
        qs = QSettings(archive + '.meta', QSettings.Format.IniFormat)
        qs.setValue('installed', True)
        qs.setValue('uninstalled', False)
        qs.sync()
        engine.act('write', archive + '.meta', 'Marked the download as installed (after Swap / Merge)')
        return qs.status() == QSettings.Status.NoError
    except Exception:
        return False


def find_mod(what, plugin):
    """Ask the finder (finder.py) about a missing plugin: 'label', 'html', 'link' or 'find'. None if it can't say."""
    tool = SHARED.get('tool')
    try:
        f = tool.finder() if tool is not None else None
        return getattr(f, what)(plugin) if f is not None else None
    except Exception:
        return None


def add_find_actions(menu, plugins):
    """"Find <mod>…" at the top of a right-click menu for the plugins you're missing: {action: plugin}."""
    out = {}
    for d in list(dict.fromkeys(plugins or []))[:5]:
        r = find_mod('find', d)
        if r and (r['kind'] in ('off', 'download', 'cc') or r['kind'] == 'version' and not r['url']):
            a = menu.addAction(f'{d}: {r["name"]}, {r["text"]}')
            a.setEnabled(False)
            continue
        if find_mod('link', d):
            out[menu.addAction(tr('Find {name}…', name=r["name"]) if r and r['sure'] else tr('Search for {d}…', d=d))] = d
    if out or plugins:
        menu.addSeparator()
    return out


def open_find(plugin):
    from PyQt6.QtCore import QUrl
    from PyQt6.QtGui import QDesktopServices
    url = find_mod('link', plugin)
    if url:
        QDesktopServices.openUrl(QUrl(url))


def active_names(org):
    """Active plugins and enabled mods: what "don't use with X" in a description is checked against."""
    out = []
    try:
        pl = org.pluginList()
        out += [n for n in pl.pluginNames() if pl.state(n) == mobase.PluginState.ACTIVE]
    except Exception:
        pass
    try:
        ml = org.modList()
        out += [m for m in ml.allModsByProfilePriority() if ml.state(m) & mobase.ModState.ACTIVE]
    except Exception:
        pass
    return out


def make_env(org):
    """FOMOD condition environment from MO2: plugin states, game version, script extender."""
    pl = org.pluginList()

    def plugin_state(n):
        try:
            st = pl.state(n.strip())     # some installers write names with a stray space
        except Exception:
            return 'Missing'
        if st == mobase.PluginState.ACTIVE:
            return 'Active'
        if st == mobase.PluginState.INACTIVE:
            return 'Inactive'
        return 'Missing'
    game = org.managedGame()
    try:
        gv = game.gameVersion()
    except Exception:
        gv = ''
    try:
        gdir = game.gameDirectory().absolutePath()
        skse = any(os.path.exists(os.path.join(gdir, x)) for x in ('skse64_loader.exe', 'sksevr_loader.exe',
                                                                    'skse_loader.exe'))
    except Exception:
        skse = True
    return fm.Env(plugin_state, gv, skse)


# NOTE: Shown when the mod is already installed: Swap, Merge or Rename.
# More: docs/how-it-was-made/patch-only-changes.md#swap-merge-and-rename
class ExistsDialog(QDialog):
    """The mod is already installed: Swap / Merge / Rename. The window's X cancels."""
    SWAP, MERGE, RENAME = 11, 12, 13

    def __init__(self, parent, mod, n_new, n_remove, can_remove, mods_path, options=()):
        super().__init__(parent)
        self.setWindowTitle(tr('{mod} is already installed', mod=mod))
        self.mods_path = mods_path
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel(tr('<b>{mod}</b> is already installed. What should the installer do with your choices?', mod=html.escape(mod))))
        grid = QGridLayout()
        grid.setColumnStretch(1, 1)

        def row(r, label, tip, text, code):
            b = QPushButton(label)
            b.setToolTip(tip)
            b.setMinimumWidth(90)
            b.clicked.connect(lambda: self._pick(code))
            grid.addWidget(b, r, 0, Qt.AlignmentFlag.AlignTop)
            t = QLabel(text)
            t.setWordWrap(True)
            t.setMinimumWidth(470)
            t.setMinimumHeight(t.heightForWidth(470))
            grid.addWidget(t, r, 1)
            rows.append((b, tip, t, text))
            return b
        rows = []
        rem = (tr('removes {n_remove} file{s} only the old version or your old choices had', n_remove=n_remove, s="s" * (n_remove != 1))
               if can_remove else tr('can\'t tell what you had before, so it only adds and updates'))
        self.b_swap = row(0, tr('Swap'), tr('Change only what\'s different; leave everything else in the mod alone'),
                          tr('Put in only what changed: checks {n_new} file{s} and writes just the ones that differ; {rem}. '
                             'Everything else stays. <i>(recommended)</i>', n_new=n_new, s="s" * (n_new != 1), rem=rem), self.SWAP)
        row(1, tr('Merge'), tr('Copy every file from your choices over the mod; delete nothing'),
            tr('Copy every file from your choices over the mod, overwriting existing ones. Nothing is deleted.'),
            self.MERGE)
        nb = QHBoxLayout()
        free = self._free(f'{mod} (2)')
        opts = [free] + [o for o in options if o.lower() != mod.lower()
                         and not os.path.isdir(os.path.join(mods_path, o))]
        self.name_box = _name_box(opts, free, tr('Name of the new, separate mod. Pick a suggestion or type your own.'))
        self.new_name = self.name_box.lineEdit()
        nb.addWidget(QLabel(tr('Install as a separate mod:')))
        nb.addWidget(self.name_box, 1)
        w = QWidget()
        w.setLayout(nb)
        rb = QPushButton(tr('Rename'))
        rb.setToolTip(tr('Install as a new, separate mod with the name on the right; the existing mod is not touched'))
        rb.setMinimumWidth(90)
        rb.clicked.connect(lambda: self._pick(self.RENAME))
        grid.addWidget(rb, 2, 0)
        grid.addWidget(w, 2, 1)
        lay.addLayout(grid)
        note = QLabel()
        note.setWordWrap(True)
        note.setMinimumHeight(note.fontMetrics().height() * 2 + 4)
        self.keep = backups.box()

        def say(on):
            for b, tip, t, text in rows:                # each button says what happens to the old files
                b.setToolTip(tip + '.\n' + backups.tail(on, False))
                t.setText(text + ' ' + backups.tail(on))
                t.setMinimumHeight(t.heightForWidth(470))
            note.setText('<i>' + (tr('↩ You can undo Swap and Merge with <b>Revert change</b> in the FOMODs tab.') if on else
                                  f'<span style="color:#f0c04a">{backups.cant()}</span>') + ' ' + tr('Close this window (X) to cancel.') + '</i>')
            self.adjustSize()
        self.keep.toggled.connect(say)
        say(self.keep.isChecked())
        lay.addWidget(self.keep)
        lay.addWidget(note)
        self.b_swap.setDefault(True)
        self.setFixedWidth(640)
        self.adjustSize()
        wrap_tips(self)

    def _free(self, name):
        base, n = name, 2
        while os.path.exists(os.path.join(self.mods_path, name)):
            n += 1
            name = f'{base.rsplit(" (", 1)[0]} ({n})'
        return name

    def _pick(self, code):
        if code == self.RENAME:
            n = self.new_name.text().strip()
            if not n or os.path.exists(os.path.join(self.mods_path, n)):
                QMessageBox.warning(self, tr('Rename'), tr('That name is empty or already taken. Pick another one.'))
                return
        self.done(code)


# --------------------------------------------------------------------------- dialog
class _Hover(QObject):
    def __init__(self, cb):
        super().__init__()
        self.cb = cb

    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Type.Enter:
            self.cb()          # the dialog delays the preview until the mouse settles
        return False


def wrap_tip(text, width=80):
    """Long tooltips as a narrow block instead of one line running off the window."""
    import textwrap
    if not text or text.lstrip().startswith('<'):
        return text
    out = []
    for line in str(text).split('\n'):
        out.append(textwrap.fill(line, width) if len(line) > width else line)
    return '\n'.join(out)



# NOTE: Long tooltips would run off the screen as one line. This wraps them, only in this plugin's windows. It's attached to
# what's in a window, never to the window itself or to all of MO2: Python would then be asked about every step of moving a
# window, and has to wait its turn while mods are read in the background.
# More: docs/how-it-was-made/window.md#tooltips
class _TipWrap(QObject):
    """Shows the plugin's own tooltips wrapped to a readable width."""

    def attach(self, widget):
        for w in widget.findChildren(QWidget):
            if not w.isWindow():
                w.installEventFilter(self)              # a second time does nothing

    def eventFilter(self, obj, ev):
        t = ev.type()
        if t == QEvent.Type.ChildPolished:              # something new in the window
            try:
                w = ev.child()
                if isinstance(w, QWidget) and not w.isWindow():
                    w.installEventFilter(self)
                    self.attach(w)
            except Exception:
                pass
            return False
        if t != QEvent.Type.ToolTip:
            return False
        try:
            from PyQt6.QtWidgets import QToolTip
            if not isinstance(obj, QWidget):
                return False
            view = obj.parent() if isinstance(obj.parent(), QAbstractItemView) else None
            if view is not None and obj is view.viewport():
                idx = view.indexAt(ev.pos())
                text = idx.data(Qt.ItemDataRole.ToolTipRole) if idx.isValid() else None
            else:
                text = obj.toolTip()
            if not text or len(str(text)) <= 80 or str(text).lstrip().startswith('<'):
                return False
            QToolTip.showText(ev.globalPos(), wrap_tip(str(text)), obj)
            return True
        except Exception:
            return False


_TIP_FILTER = []


def wrap_tips(window):
    """Call this when a window has been built."""
    from PyQt6.QtWidgets import QApplication
    if not _TIP_FILTER:
        _TIP_FILTER.append(_TipWrap(QApplication.instance()))
    _TIP_FILTER[0].attach(window)


def fill_tag_menu(m, cur, auto=None, mine=False):
    """The list of all tags, by what they mean, each with a heading. Returns {action: tag key}."""
    from PyQt6.QtGui import QIcon
    from PyQt6.QtWidgets import QWidgetAction
    m.setToolTipsVisible(True)
    acts = {}
    for n, (name, color) in SETS.items():
        m.addSeparator()
        h = QWidgetAction(m)
        hl = QLabel(f'<span style="color:{color}; font-size:11pt">●</span> <span style="color:#aaaaaa">{name}</span>')
        hl.setContentsMargins(8, 2, 8, 0)
        h.setDefaultWidget(hl)
        m.addAction(h)
        for k in TAG_ORDER:
            if TAGS[k][1] != n:
                continue
            px = QPixmap(12, 12)
            px.fill(QColor(look.EDGES.get(TAG_COLOUR[k][0], TAG_COLOUR[k][0])))
            a = m.addAction(QIcon(px), '   ' + TAGS[k][0] + (tr('   (the plugin\'s pick)') if k == auto and mine else ''))
            a.setCheckable(True)
            a.setChecked(k == cur)
            a.setToolTip(TAGS[k][2])
            acts[a] = k
    return acts


class FlowLayout(QLayout):
    """Lays widgets out left to right and wraps to a new line when the window is narrow, so a long page name,
    many page dots or the legend never force the installer wider than the screen."""
    def __init__(self, parent=None, spacing=4):
        super().__init__(parent)
        self._items = []
        self.setSpacing(spacing)
        self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, item):
        self._items.append(item)

    def count(self):
        return len(self._items)

    def itemAt(self, i):
        return self._items[i] if 0 <= i < len(self._items) else None

    def takeAt(self, i):
        return self._items.pop(i) if 0 <= i < len(self._items) else None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, w):
        return self._do(QRect(0, 0, w, 0), True)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        size = QSize()
        for it in self._items:
            size = size.expandedTo(it.minimumSize())
        w = self.geometry().width()
        if w > 0:                       # tall enough for the lines it wraps into at the current width
            size.setHeight(max(size.height(), self.heightForWidth(w)))
        return size

    def setGeometry(self, rect):
        old = self.geometry().width()
        QLayout.setGeometry(self, rect)
        self._do(rect, False)
        if rect.width() != old:
            self.invalidate()
            w = self.parentWidget()
            if w is not None:
                w.updateGeometry()

    def _do(self, rect, test):
        x, y, line = rect.x(), rect.y(), 0
        sp = self.spacing()
        for it in self._items:
            if it.widget() is not None and it.widget().isHidden():
                continue
            hint = it.sizeHint()
            if x + hint.width() > rect.right() and line > 0:
                x, y, line = rect.x(), y + line + sp, 0
            if not test:
                it.setGeometry(QRect(QPoint(x, y), hint))
            x += hint.width() + sp
            line = max(line, hint.height())
        return y + line - rect.y()


class _FitImage(QLabel):
    """Shows the whole picture, scaled down (never cropped) to whatever space the panel gives it."""
    def __init__(self):
        super().__init__()
        self._src = QPixmap()
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def set_source(self, px):
        self._src = px
        self._fit()

    def clear(self):
        self._src = QPixmap()
        super().clear()

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        self._fit()

    def _fit(self):
        if self._src.isNull() or self.width() < 2 or self.height() < 2:
            return
        w = min(self.width(), self._src.width() * 2)
        h = min(self.height(), self._src.height() * 2)
        self.setPixmap(self._src.scaled(w, h, Qt.AspectRatioMode.KeepAspectRatio,
                                        Qt.TransformationMode.SmoothTransformation))


class _Dot(QLabel):
    """A clickable page dot. sign: a number, "!", "?" or a check. here: the page you're on. square: the summary"""
    SIZE = 26

    def __init__(self, kind, sign, here, cb, square=False):
        super().__init__(sign)
        self.kind, self.here, self.square, self._cb = kind, here, square, cb
        self.setFixedSize(self.SIZE, self.SIZE)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        col, mid = QColor(DOT_COLOURS[self.kind]), QRectF(self.rect()).center()

        def shape(r):
            box = QRectF(mid.x() - r, mid.y() - r, 2 * r, 2 * r)
            p.drawRoundedRect(box, r * .4, r * .4) if self.square else p.drawEllipse(box)
        if self.here or self.underMouse():
            p.setPen(QPen(QColor('#ffffff'), 1.8 if self.here else 1))
            shape(11.6)
        full = self.kind != 'fresh'
        p.setPen(Qt.PenStyle.NoPen if full else QPen(col, 2))
        p.setBrush(col if full else Qt.BrushStyle.NoBrush)
        shape(8.6 if full else 7.6)
        ink = QColor('#16130c' if self.kind == 'warn' else '#ffffff')
        if self.text() == '✓':
            t = QPainterPath(mid + QPointF(-3.7, .3))
            t.lineTo(mid + QPointF(-1.1, 2.9))
            t.lineTo(mid + QPointF(3.8, -2.7))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(ink, 2, cap=Qt.PenCapStyle.RoundCap, join=Qt.PenJoinStyle.RoundJoin))
            p.drawPath(t)
        elif self.text():
            f = QFont(self.font())
            f.setPixelSize(12 if len(self.text()) < 2 else 10)
            f.setBold(True)
            p.setFont(f)
            p.setPen(ink)
            p.drawText(QRectF(self.rect()), Qt.AlignmentFlag.AlignCenter, self.text())
        p.end()

    def enterEvent(self, ev):
        self.update()
        super().enterEvent(ev)

    def leaveEvent(self, ev):
        self.update()
        super().leaveEvent(ev)

    def mousePressEvent(self, ev):
        if ev.button() == Qt.MouseButton.LeftButton:
            self._cb()


_KEY = []


# NOTE: What every dot, light and tag color means. The pictures are made by the same code that draws them in the window, so the key
# can't say something else than what you see.
# More: docs/how-it-was-made/installer.md#the-page-dots
def module_key():
    """The key, as a tooltip"""
    from PyQt6.QtCore import QBuffer, QByteArray, QIODevice

    def pic(w):
        w.resize(w.sizeHint() if isinstance(w, instlook.Tag) else w.size())
        px = QPixmap(w.size())
        px.fill(Qt.GlobalColor.transparent)
        w.render(px, flags=QWidget.RenderFlag.DrawChildren)
        data = QByteArray()
        buf = QBuffer(data)
        buf.open(QIODevice.OpenModeFlag.WriteOnly)
        px.save(buf, 'PNG')
        w.deleteLater()
        return f'<img src="data:image/png;base64,{bytes(data.toBase64()).decode()}">'
    if not _KEY:
        def dot(kind, sign='', here=False, square=False):
            return pic(_Dot(kind, sign, here, None, square))

        def table(title, rows):
            return f'<p style="margin-bottom:2px"><b>{title}</b></p><table cellspacing="0" cellpadding="1">' + ''.join(
                f'<tr><td style="vertical-align:middle" align="center">{a}</td><td style="vertical-align:middle; white-space:nowrap">&nbsp;{b}</td></tr>' for a, b in rows) + '</table>'
        _KEY.append(table(tr('Pages'), (
            (dot('need', '2'), tr('needed patches that aren\'t picked yet')), (dot('warn', '!'), tr('something to check')), (dot('define', '?'), tr('a question for you')),
            (dot('done'), tr('nothing left to do')), (dot('done', '✓'), tr('nothing left to do, and you changed something')), (dot('fresh'), tr('not visited yet')),
            (dot('done', here=True), tr('the page you\'re on')), (dot('fresh', square=True), tr('the summary'))))
            + table(tr('Options'), (
                (pic(instlook.Light(True)), tr('you picked this last time')),
                (pic(chip_label('need')), tr('pick this one')), (pic(chip_label('check')), tr('yellow: check it first')), (pic(chip_label('nodetect')), tr('the plugin isn\'t sure, so tell it')),
                (pic(chip_label('wait')), tr('dark purple: just so you know')), (pic(chip_label('setting')), tr('teal: your own choice')))))
    return _KEY[0]


# NOTE: Puts all the tags you changed in one report, so ten fixes don't become ten reports.
# More: docs/how-it-was-made/wrong-tags.md#one-report-for-all-of-them
def report_tags(parent=None, items=None):
    """One GitHub issue with every tag change you haven't reported yet, or with these."""
    store = getattr(SHARED.get('tool'), '_store', None)
    items = items or (store.pending_reports() if store else [])
    if not items:
        return False
    def cell(x):
        return str(x).replace('|', '/').replace('\n', ' ')
    tool = SHARED.get('tool')
    try:
        import sys
        ver = '.'.join(map(str, sys.modules[type(tool).__module__].VERSION))
    except Exception:
        ver = ''
    lines = [f'Tag changes from Fomod & Config Manager {ver}'.strip(), '',
             '| Installer | Nexus | Page → group | Option | Plugin said | Should be | Needs |', '|---|---|---|---|---|---|---|']
    for r in items:
        lines.append(f'| {cell(r["mod"])} | {cell(r.get("page") or "—")} | {cell(r.get("step", ""))} → {cell(r["group"])} | {cell(r["option"])} | '
                     f'{cell(lang.english(engine.TAG_NAMES.get(r["auto"], r["auto"])))} | '
                     f'{cell(lang.english(engine.TAG_NAMES.get(r["yours"], r["yours"])))} | {cell(", ".join(r.get("needs") or []) or "—")} |')
    lines += ['', '<details><summary>Option descriptions</summary>', '']
    lines += [f'- **{cell(r["option"])}** ({cell(r["mod"])}): {cell(r.get("desc") or "—")}' for r in items]
    lines += ['', '</details>', '', '**Anything to add (why the tag was wrong):** ', '']
    body = '\n'.join(lines)
    open_report((f'Tag changes: {items[0]["mod"]} → {items[0]["option"]}' if len(items) == 1
             else f'Tag changes: {len(items)} options ({", ".join(sorted({r["mod"] for r in items}))[:80]})'), body, 'wrong tag')
    store.mark_reported(items)
    return True


def open_report(title, body, label):
    """A new issue on GitHub, filled in. Nothing is sent until you submit it there."""
    import urllib.parse
    from PyQt6.QtCore import QUrl
    from PyQt6.QtGui import QDesktopServices
    QApplication.clipboard().setText(f'{title}\n\n{body}')
    url = ISSUES + '/new?' + urllib.parse.urlencode({'title': title, 'body': body, 'labels': label})
    if len(url) > 7500:              # too long for a link: the report is on the clipboard
        short = ('The full report is on your clipboard: paste it here (Ctrl+V) in place of this line.')
        url = ISSUES + '/new?' + urllib.parse.urlencode({'title': title, 'body': short, 'labels': label})
    QDesktopServices.openUrl(QUrl(url))


# NOTE: Which options a page allows depends on everything you picked before it, so it takes a while to work out. It was asked again
# for every option. Now it's remembered while a page is being drawn, because nothing can change in between.
# More: docs/how-it-was-made/installer.md#the-new-look
def _in_one_go(fn):
    @functools.wraps(fn)
    def run(self, *a, **k):
        if self._memo is not None:
            return fn(self, *a, **k)
        self._memo = {}
        try:
            return fn(self, *a, **k)
        finally:
            self._memo = None
    return run


class InstallerDialog(QDialog):
    _summary_changes = ()                               # [(page, group, picks before, picks now)]
    _memo = None                                        # {page: what its options are, for you}

    def _types(self, i):
        if self._memo is None:
            return self.s.types(i)
        if i not in self._memo:
            self._memo[i] = self.s.types(i)
        return self._memo[i]

    USE_MO2 = 2
    APPLY_ONLY = 3

    def __init__(self, parent, module, session, info, ctx):
        super().__init__(parent)
        self.m, self.s, self.ctx = module, session, ctx
        self.images = ctx.get('images', {})
        self._pix = {}                       # (image, height) -> scaled picture, loaded once
        self._expanded = {}                  # option -> files it installs, worked out once
        self._dep_cache, self._look_cache = {}, {}
        self._pv_args = None
        self._pv_timer = QTimer(self)
        self._pv_timer.setSingleShot(True)
        self._pv_timer.timeout.connect(lambda: self._pv_args and self._preview(*self._pv_args))
        self.result_name = ctx['name']
        self._hovers = []
        self.setWindowTitle(tr('Fomod & Config Manager Installer — {name}', name=module.name or ctx["name"]))
        from . import entry
        self.setWindowIcon(entry.icon())
        self.resize(1150, 720)
        self.setMinimumSize(820, 480)
        self.setSizeGripEnabled(True)
        try:                                     # never open bigger than the screen
            av = (parent.screen() if parent is not None else QApplication.primaryScreen()).availableGeometry()
            self.resize(min(1150, av.width() - 40), min(720, av.height() - 60))
        except Exception:
            pass
        self.setWindowFlags(self.windowFlags() | Qt.WindowType.WindowMaximizeButtonHint)
        self.setStyleSheet(instlook.sheet())
        preview = bool(ctx.get('preview'))
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(8)

        # The layout is the one people know from other installers: the options on the left, a picture and the text on the right, and
        # Back, Next and Cancel below. What's special about this one is on the lines themselves.
        head = QHBoxLayout()
        head.setSpacing(14)
        self.logo = QLabel()
        if self._set_pix(self.logo, module.image, 64):
            head.addWidget(self.logo)
        tl = QVBoxLayout()
        name = module.name or ctx['name']
        t = QLabel(f'<span style="font-size:15pt"><b>{html.escape(name)}</b></span>&nbsp; <span style="color:#a5a5a8">'
                   + (html.escape(str(info.get('version'))) if info.get('version') else '')
                   + (tr(' by {author}', author=html.escape(info.get('author'))) if info.get('author') else '') + '</span>')
        t.setWordWrap(True)
        t.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        tl.addWidget(t)
        nl = QHBoxLayout()
        nl.addWidget(self._grey(tr('Install as:')))
        self.name_box = _name_box(ctx.get('name_options') or [ctx['name']], ctx['name'],
                                  tr('The mod\'s name in MO2. Pick a suggestion (like MO2\'s own list) or type your own.'))
        self.name_edit = self.name_box.lineEdit()
        self.name_box.setMaximumWidth(620)
        nl.addWidget(self.name_box, 1)
        nl.addStretch()
        tl.addLayout(nl)
        head.addLayout(tl, 1)
        lay.addLayout(head)
        self.prev_note = self._grey('')
        self.prev_note.setWordWrap(True)
        self.prev_note.hide()
        lay.addWidget(self.prev_note)

        step = QHBoxLayout()
        step.setSpacing(12)
        self.title_label, self.step_label = QLabel(), self._grey('')
        dotw = QWidget()
        self.dot_box = FlowLayout(dotw, 2)
        self.need_note = QLabel()
        self.b_need = instlook.link(QPushButton(tr('Select it')))
        self.b_need.setToolTip(tr('Select every "Needs patch" option on this page.'))
        self.b_need.clicked.connect(self._select_needed)
        step.addWidget(self.title_label)
        step.addWidget(self.step_label)
        step.addWidget(dotw, 1)
        step.addWidget(self.need_note)
        step.addWidget(self.b_need)
        lay.addLayout(step)
        self._dot_timer = QTimer(self)
        self._dot_timer.setSingleShot(True)
        self._dot_timer.timeout.connect(self._refresh_dots)

        split = QSplitter(Qt.Orientation.Horizontal)
        split.setChildrenCollapsible(False)          # neither side can be dragged away to nothing
        self.stack = QStackedWidget()
        self.stack.setMinimumWidth(380)              # the options list stays readable
        self.scroll, self.summary = QScrollArea(), QScrollArea()
        for x in (self.scroll, self.summary):
            x.setWidgetResizable(True)
            self.stack.addWidget(x)
        split.addWidget(self.stack)
        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(8, 0, 0, 0)
        self.p_img = _FitImage()
        self.p_img.setMinimumHeight(120)
        rl.addWidget(self.p_img, 2)
        self.p_text = QTextBrowser()
        self.p_text.setOpenLinks(False)
        self.p_text.anchorClicked.connect(self._text_link)
        self.p_text.document().setDefaultStyleSheet('a { color: #e8a04a; } p { margin-top: 0px; margin-bottom: 9px; }')
        self.p_text.document().setDocumentMargin(10)
        rl.addWidget(self.p_text, 3)
        right.setMinimumWidth(300)
        split.addWidget(right)
        split.setSizes([620, 500])
        lay.addWidget(split, 1)

        bb = QHBoxLayout()
        bb.setSpacing(18)
        self.b_prev = instlook.link(QPushButton(tr('My choices from last time')))
        self.b_prev.setToolTip(tr('Put this page back to what you chose last time.'))
        self.b_prev.clicked.connect(lambda: self._reset_page(True))
        self.b_clear = instlook.link(QPushButton(tr('Installer\'s defaults')))
        self.b_clear.setToolTip(tr('Put this page back to the installer\'s own defaults.'))
        self.b_clear.clicked.connect(lambda: self._reset_page(False))
        b = instlook.link(QPushButton(tr('Use MO2\'s installer')))
        b.setToolTip(tr('Close this and let MO2\'s built-in FOMOD installer handle this mod instead.'))
        b.clicked.connect(lambda: self.done(self.USE_MO2))
        b.setVisible(not preview)
        rb = instlook.link(QPushButton(tr('Report an issue')))
        rb.setToolTip(tr('Open a new issue on GitHub about this installer page (details filled in). For a wrong tag on '
                         'one option, right-click that option instead.'))
        rb.clicked.connect(self._report_page)
        rb.setVisible(not preview)
        self.prev_light = instlook.Light(True)
        last = QHBoxLayout()
        last.setSpacing(2)
        last.addWidget(self.prev_light)
        last.addWidget(self.b_prev)
        bb.addLayout(last)
        for x in (self.b_clear, b, rb):
            bb.addWidget(x)
        self.note = QLabel()
        self.note.setWordWrap(True)
        bb.addWidget(self.note, 1)
        self.b_back = look.style(QPushButton(tr('Back')), 'quiet')
        self.b_back.setToolTip(tr('Go back to the previous page. The left arrow key does it too'))
        self.b_back.clicked.connect(self._back)
        self.b_next = look.style(QPushButton(tr('Next')), 'main')
        self.b_next.setToolTip(tr('Go to the next page, or press the right arrow key. On the summary this installs your choices, and so does Enter'))
        self.b_next.setDefault(True)
        self.b_next.setMinimumWidth(96)
        self.b_next.clicked.connect(self._next)
        b_cancel = look.style(QPushButton(tr('Cancel')), 'quiet')
        b_cancel.setToolTip(tr('Close the installer without installing or changing anything'))
        b_cancel.clicked.connect(self.reject)
        end = QHBoxLayout()
        end.setSpacing(8)
        for b in (self.b_back, self.b_next, b_cancel):
            end.addWidget(b)
        bb.addLayout(end)
        lay.addLayout(bb)
        for key, by in ((Qt.Key.Key_Left, -1), (Qt.Key.Key_Right, 1)):
            QShortcut(QKeySequence(key), self, activated=lambda by=by: self._turn(by)).setAutoRepeat(False)
        for key, by in ((Qt.Key.Key_Up, -1), (Qt.Key.Key_Down, 1)):
            QShortcut(QKeySequence(key), self, activated=lambda by=by: self._move(by))
            QShortcut(QKeySequence(Qt.Modifier.SHIFT | key), self, activated=lambda by=by: self._row(by))
        from .engine import fill_missing_tips
        fill_missing_tips(self)

        if session.previous and ctx.get('prev_source') != 'installer':
            self.prev_note.setText(tr('Your choices from last time were worked out from the files you have. Check them.'))
            self.prev_note.show()
        elif not session.previous and ctx.get('reinstall'):
            self.prev_note.setText(tr('No previous choices found for this mod: starting from the installer\'s defaults.'))
            self.prev_note.show()
        self.order = session.visible_steps()
        self.pos = 0
        if not self.order:
            self._show_summary()
        else:
            self._show_step()
        crashcatch.watch(self, tr('the installer'))
        wrap_tips(self)

    @staticmethod
    def _grey(text):
        w = QLabel(text)
        w.setProperty('grey', True)
        return w

    def _title(self, text, more):
        fm = self.title_label.fontMetrics()
        self.title_label.setText(f'<span style="font-size:12pt"><b>{html.escape(fm.elidedText(text, Qt.TextElideMode.ElideRight, 330))}</b></span>')
        self.title_label.setToolTip(text)
        self.step_label.setText(more)

    # ---------------------------------------------------------------- pictures
    def _set_pix(self, label, path, h):
        if isinstance(label, _FitImage):
            h = 0                                  # full size: the label scales it to fit
        key = ((path or '').lower(), h)
        px = self._pix.get(key)
        if px is None:
            f = self.images.get(key[0])
            px = QPixmap(f) if f and os.path.exists(f) else QPixmap()
            if not px.isNull() and h:
                px = px.scaledToHeight(h, Qt.TransformationMode.SmoothTransformation)
            self._pix[key] = px
        if not px.isNull():
            if isinstance(label, _FitImage):
                label.set_source(px)
            else:
                label.setPixmap(px)
            return True
        label.clear()
        return False

    def _hover_preview(self, *args):
        self._pv_args = args
        self._pv_timer.start(120)

    # ---------------------------------------------------------------- pages
    def _cur(self):
        return self.order[self.pos] if 0 <= self.pos < len(self.order) else None

    def _show_step(self):
        i, self._memo = self._cur(), None
        if i not in self.s.visited:
            self.s.defaults(i)
            self.s.visited.add(i)
        types = self.s.types(i)
        st = self.m.steps[i]
        # enforce types if flags changed since the page was set up
        for gi, g in enumerate(st.groups):
            cur = self.s.sel.get((i, gi), [])
            own = {x.lower() for x in self.s.own_before.get((st.name.lower(), g.name.lower()), ())}
            cur = [n for n in cur if types[(gi, n)] != fm.NOT_USABLE or (i, gi, n) in self.s.own_risk or n.lower() in own]
            for p in g.plugins:
                if types[(gi, p.name)] == fm.REQUIRED and p.name not in cur:
                    cur.append(p.name)
            self.s.sel[(i, gi)] = cur
        self._title(st.name or tr('Page'), tr('Step {pos} of {n}', pos=self.pos + 1, n=len(self.order)))
        page = QWidget()
        pl = QVBoxLayout(page)
        self._buttons = {}
        self._chips = {}
        self._marks = {}
        self._rows, self._lit, self._walk = {}, None, []
        self._hovers = []
        first = None
        self._memo = {i: types}
        for gi, g in enumerate(st.groups):
            box = QGroupBox(f'{g.name}   ({FRIENDLY.get(g.type, g.type)})' if g.name else FRIENDLY.get(g.type, ''))
            bl = QVBoxLayout(box)
            bl.setContentsMargins(6, 8, 6, 6)
            bl.setSpacing(2)
            single = g.type in ('SelectExactlyOne', 'SelectAtMostOne')
            grp = QButtonGroup(box) if single else None
            prev = self.s.prev_for(i, gi)
            prevl = [x.lower() for x in prev] if prev is not None else None
            if g.type == 'SelectAtMostOne' or (single and self.s.nothing_usable(i, gi, types)):
                none = instlook.Radio(tr('None'))
                none.setToolTip(tr('Install nothing from this group.'))
                none.setChecked(not self.s.sel.get((i, gi)))
                grp.addButton(none)
                none.toggled.connect(lambda on, gi=gi: on and self._set(i, gi, None, False, True))
                line = instlook.Row()
                line.lay.addWidget(instlook.Light(False))
                line.lay.addWidget(none)
                line.lay.addStretch()
                bl.addWidget(line)
                self._walk.append((none, line, gi, None))
            for p in g.plugins:
                line = instlook.Row()
                row = line.lay
                had = prevl is not None and p.name.lower() in prevl
                row.addWidget(instlook.Light(had))
                b = instlook.Radio(p.name) if single else instlook.Check(p.name)
                if grp:
                    grp.addButton(b)
                ty = types[(gi, p.name)]
                b.setChecked(p.name in self.s.sel.get((i, gi), []))
                if ty == fm.REQUIRED or g.type == 'SelectAll':
                    b.setEnabled(False)
                    b.setChecked(True)
                if ty == fm.NOT_USABLE:                  # never locked: it's your call
                    b.setProperty('pwdim', '1')
                    b.setToolTip(self._risk_note(i, gi, p) + tr(' You can still pick it.'))
                if not b.toolTip():
                    d = ' '.join(p.desc.split())
                    b.setToolTip((d[:300] + ('…' if len(d) > 300 else '') + '\n\n' if d else '')
                                 + tr('Hover to see what it needs, installs and conflicts with on the right.'))
                b.toggled.connect(lambda on, gi=gi, name=p.name, single=single: self._set(i, gi, name, on, single))
                b.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
                b.customContextMenuRequested.connect(lambda pos, b=b, gi=gi, p=p: self._opt_menu(b, pos, i, gi, p))
                if not self.ctx.get('preview'):
                    b.setToolTip(b.toolTip() + tr('\n\nRight-click (or right-click its tag) to change the tag.'))
                if ty == fm.REQUIRED:
                    b.setToolTip(tr('Required by the installer: always picked.'))
                row.addWidget(b)
                if ty in (fm.NOT_USABLE, fm.COULD_BE_USABLE):
                    miss = self._missing(i, gi, p) if ty == fm.NOT_USABLE else []
                    who = list(dict.fromkeys(find_mod('label', d) or d for d in miss))
                    lab = QLabel(tr('<i>(needs {who}{what})</i>', who=html.escape(", ".join(who[:2])), what="…" if len(who) > 2 else "") if miss
                                 else f'<i>({TYPE_NOTE[ty]})</i>')
                    lab.setToolTip(b.toolTip() if ty == fm.NOT_USABLE else '')
                    row.addWidget(lab)
                ck = self._chip_key(i, gi, p)
                c = chip_label(ck)
                self._style_chip(c, i, gi, p, ck)
                c.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
                c.customContextMenuRequested.connect(lambda pos, c=c, gi=gi, p=p: self._opt_menu(c, pos, i, gi, p))
                row.addWidget(c)
                b.setProperty('pw_chip', ck)
                self._chips[(gi, p.name)] = c
                row.addStretch()
                mk = QLabel()
                self._marks[(gi, p.name)] = mk
                row.addWidget(mk)
                self._style_mark(i, gi, p)
                if had:
                    b.setProperty('pwprev', '1')
                    b.setToolTip((b.toolTip() + '\n' if b.toolTip() else '') + tr('You picked this last time.'))
                self._rows[(gi, p.name)] = line
                self._walk.append((b, line, gi, p))
                bl.addWidget(line)
                h = _Hover(lambda p=p, gi=gi, ty=ty: self._hovered(p, i, gi, ty))
                line.installEventFilter(h)
                b.installEventFilter(h)
                self._hovers.append(h)
                self._buttons[(gi, p.name)] = b
                if first is None:
                    first = (p, i, gi, ty)
            pl.addWidget(box)
        self._memo = None
        pl.addStretch()
        self.scroll.setWidget(page)
        self.stack.setCurrentIndex(0)
        self.b_back.setEnabled(self.pos > 0)
        self.b_next.setText(tr('Next'))
        self.b_clear.setVisible(True)
        for b in (self.b_prev, self.prev_light):
            b.setVisible(bool(self.s.previous))
        self._update_note()
        self._refresh_dots()
        if first:
            self._stand(next(n for n, x in enumerate(self._walk) if x[3] is first[0]))     # ready for the keys
        else:
            self.scroll.setFocus()                      # not the name: then the arrow keys would move in there
            self.p_text.setHtml('')
            self.p_img.setVisible(self._set_pix(self.p_img, self.m.image, 220))

    def _from_mod(self, d):
        """Needs list: the line under a plugin that isn't active, saying which mod it comes from."""
        if self.s.env.plugin_state(d) == 'Active':
            return ''
        line = find_mod('html', d)
        return tr('<span style="color:#c9b27a">&nbsp;&nbsp;&nbsp;&nbsp;↳ from {line}</span><br>', line=line) if line and not line.startswith('I don') \
            else f'<span style="color:#c9b27a">&nbsp;&nbsp;&nbsp;&nbsp;↳ {line}</span><br>' if line else ''

    def _missing(self, i, gi, p):
        """The plugins this option asks for that aren't active."""
        return [d for d in self._deps(i, gi, p) if self.s.env.plugin_state(d) != 'Active']

    def _risk_note(self, i, gi, p):
        miss = self._missing(i, gi, p)
        if not miss:
            return tr('The installer\'s author marked this option as not usable with your mods or your other choices.')
        off = [d for d in miss if self.s.env.plugin_state(d) == 'Inactive']
        return (tr('This option is made for ') + ', '.join(miss) + (tr(', which is installed but turned off.') if len(off) == len(miss)
                else tr(', which you don\'t have active.')))

    # NOTE: Options the author marked "not usable" can still be picked. The summary lists them, so you know.
    # More: docs/how-it-was-made/installer.md#what-went-wrong-first
    def _own_risk(self):
        """Picked options the installer calls not usable: [(option, note, plugins it adds)]."""
        out = []
        for i in self.s.visible_steps():
            types = self.s.types(i)
            for gi, g in enumerate(self.m.steps[i].groups):
                for p in g.plugins:
                    if p.name in self.s.sel.get((i, gi), []) and types.get((gi, p.name)) == fm.NOT_USABLE:
                        files = fm.expand(p.files, self.ctx['names'], self.ctx['prefix'])
                        out.append((p.name, self._risk_note(i, gi, p),
                                    [v[1] for v in files.values() if v[1].lower().endswith(engine.PLUGIN_EXTS)]))
        return out

    def _set(self, i, gi, name, on, single):
        self._tap = False                               # a Shift+click already ticked it: letting go of Shift must not do it again
        cur = self.s.sel.setdefault((i, gi), [])
        if on and name:
            if self.s.types(i).get((gi, name)) == fm.NOT_USABLE:
                self.s.own_risk.add((i, gi, name))
            else:
                self.s.own_risk.discard((i, gi, name))
        if single:
            self.s.sel[(i, gi)] = [name] if (on and name) else ([] if name is None else
                                                                [n for n in cur if n != name])
        elif on and name not in cur:
            cur.append(name)
        elif not on and name in cur:
            cur.remove(name)
        self._update_chips(i)
        self._update_note()
        self._dot_timer.start(150)
        if self._shown and self._shown[0] == i and self.stack.currentIndex() == 0:         # what it says on the right may have changed too
            self._hover_preview(self._shown[2], i, self._shown[1], self.s.types(i).get((self._shown[1], self._shown[2].name)))

    def _covering(self, i, gi, p, sel=None):
        """The ticked merged / all-in-one patch (any page) whose other-mod requirements include all of this
        one's and more. Combo patches without "merged" in the name don't count: patch hubs usually want
        those as well as the single patches."""
        mine = {d.lower() for d in self._outside_deps(i, gi, p)}
        if not mine:
            return None
        sel = self.s.sel if sel is None else sel
        picked = dict(self.s.sel)
        picked.update({k: v for k, v in sel.items() if k[0] == i})
        whole = self._everything(p, picked)
        if whole:
            return whole
        for (i2, g2), names in picked.items():
            if i2 >= len(self.m.steps) or g2 >= len(self.m.steps[i2].groups):
                continue
            for q in self.m.steps[i2].groups[g2].plugins:
                if q.name in names and (i2, g2, q.name) != (i, gi, p.name) and \
                        engine.is_merged(q.name, [o.source for o in q.files] + [o.target() or '' for o in q.files]):
                    theirs = {d.lower() for d in self._outside_deps(i2, g2, q)}
                    if mine < theirs and all(self.s.env.plugin_state(d) == 'Active' for d in theirs):
                        return q.name
        return None

    def _files_of(self, p):
        files = self._expanded.get(id(p))
        if files is None:
            files = self._expanded[id(p)] = fm.expand(p.files, self.ctx['names'], self.ctx['prefix'])
        return files

    # NOTE: "Install Everything" brings patches in without ticking them, so they'd look missing without this.
    # More: docs/how-it-was-made/installer.md#what-went-wrong-first
    def _everything(self, p, picked):
        """The ticked "Install Everything" option that already puts in every file this one has."""
        for (i2, g2), names in picked.items():
            if i2 >= len(self.m.steps) or g2 >= len(self.m.steps[i2].groups):
                continue
            for q in self.m.steps[i2].groups[g2].plugins:
                if q is not p and q.name in names and engine.EVERYTHING.search(q.name):
                    mine = self._files_of(p)
                    if mine and set(mine) <= set(self._files_of(q)):
                        return q.name
        return None

    def _installed_before(self, i, gi, p):
        prev = self.s.prev_for(i, gi)
        return prev is not None and p.name.lower() in [x.lower() for x in prev]

    def _style_mark(self, i, gi, p):
        """Change icon: ✚ ticked but not installed yet, − installed but unticked (applies when you Install)."""
        mk = getattr(self, '_marks', {}).get((gi, p.name))
        if mk is None:
            return
        prev = self.s.prev_for(i, gi)
        ticked = p.name in self.s.sel.get((i, gi), [])
        ck = self._chips[(gi, p.name)].property('pwchip') if (gi, p.name) in self._chips else None
        kind = 'none'
        if not p.files:
            pass                                  # installs nothing, so ticking it changes nothing
        elif prev is not None:
            was = p.name.lower() in [x.lower() for x in prev]
            kind = 'add' if ticked and not was else 'remove' if was and not ticked else 'none'
        elif ticked and ck in ('need', 'unneeded'):
            kind = 'add'
        mk.setText({'add': tr('+ will be added'), 'remove': tr('− will be removed'), 'none': ''}[kind])
        mk.setToolTip({'add': tr('You ticked this: it gets installed when you press Install.'),
                       'remove': tr('Installed now, but you unticked it: it gets removed when you press Install.'),
                       'none': ''}[kind])
        mk.setVisible(kind != 'none')
        if mk.property('pwchange') != kind:
            mk.setProperty('pwchange', kind)
            mk.style().unpolish(mk)
            mk.style().polish(mk)

    def _style_chip(self, c, i, gi, p, ck):
        by = self._override(i, gi, p, True)[1]
        mine = by == 'you'
        c.set_look(CHIPS[ck][0] + (tr(' · you') if mine else ''), *CHIPS[ck][1:3])
        tip = self._chip_tip(i, gi, p, ck)
        if mine:
            auto = self._auto_tag(i, gi, p)
            tip += tr('\n\nYou set this tag (the plugin said "{tags}").', tags=TAGS[auto][0])
        elif by == 'community':
            tip += tr('\n\nThis tag comes from the community (the plugin said "{tags}").', tags=TAGS[self._auto_tag(i, gi, p)][0])
        if not self.ctx.get('preview'):
            tip += tr('\n\nRight-click to change this tag.')
        c.setToolTip(tip)
        c.setProperty('pwchip', ck)

    def _chip_tip(self, i, gi, p, ck):
        tip = CHIPS[ck][3]
        if ck == 'unneeded':
            miss = [d for d in self._outside_deps(i, gi, p) if self.s.env.plugin_state(d) != 'Active']
            if miss:
                tip = tr("Ticked, but you don't have {miss} active, so you can untick it.", miss=", ".join(miss))
        if ck == 'conflict':
            w = engine.conflict_with(p.desc, self._active_names())
            if w:
                tip = tr('The author says not to use this with {w}, which you have.', w=w)
        if ck == 'wrongver':
            g = self.m.steps[i].groups[gi]
            w = engine.wrong_version(p.name, self.s.env.game_version, g.name)
            if w:
                tip = tr('Made for another version ("{w}"). Your game is {game_version}.', w=w, game_version=self.s.env.game_version or tr("unknown"))
        if ck == 'addon':
            tip = (tr('An optional add-on to {addon_to} (another patch from this installer). Tick it only if you want what it '
                      'describes.', addon_to=", ".join(self._addon_to(i, gi, p))))
        if ck == 'check':
            tip = tr('The installer says: "{caution}"\nTick it only if that fits your setup.', caution=engine.caution(p.desc))
        if ck == 'covered':
            tip = tr('Covered by "{covering}", which you ticked: it patches the same mods and more, or has the same files.', covering=self._covering(i, gi, p))
        return tip

    @_in_one_go
    def _update_chips(self, i):
        """Picking an option changes the page's chips (Needs patch → Patch ✓ / Other one picked / Covered)."""
        for gi, g in enumerate(self.m.steps[i].groups):
            for p in g.plugins:
                c = getattr(self, '_chips', {}).get((gi, p.name))
                b = self._buttons.get((gi, p.name))
                if c is None or b is None:
                    continue
                ck = self._chip_key(i, gi, p)
                self._style_chip(c, i, gi, p, ck)
                b.setProperty('pw_chip', ck)
                self._style_mark(i, gi, p)

    def _deps(self, i, gi, p):
        d = p.file_deps()
        if not d:
            d = self.ctx.get('known_deps', {}).get((self.m.steps[i].groups[gi].name.lower(), p.name.lower()), [])
        return d

    def _outside_deps(self, i, gi, p):
        """Requirements on other mods: not the installer's baseline, the base game or its own family."""
        key = (i, gi, p.name)
        got = self._dep_cache.get(key)
        if got is None:
            origin = self.ctx.get('origin', lambda d: '')
            own = self._own_plugins()
            me = {self.ctx['name'].lower(), (self.ctx.get('target') or '').lower()} - {''}
            got = self._dep_cache[key] = [
                d for d in self._deps(i, gi, p) if d.lower() not in self.ctx['baseline']
                and d.lower() not in engine.BASE_PLUGINS
                and d.strip().lower() not in own                     # this installer ships it itself
                and (origin(d) or '').lower() not in me              # it comes from the mod being installed
                and not engine.same_family(self.ctx['name'], d, origin(d))]
        return got

    def _addon_to(self, i, gi, p):
        """Plugins that other options of this installer install and this option needs (Lux - Vigilant
        patch.esp for "Vigilant weathers"): it's a tweak on top of that patch. Plugins most options need are
        the installer's base, so they don't count."""
        if getattr(self, '_addon_idx', None) is None:
            from collections import Counter
            by_opt, cnt = {}, Counter()
            for si, st in enumerate(self.m.steps):
                for g_, g in enumerate(st.groups):
                    for q in g.plugins:
                        outs = set()
                        for o in q.files:
                            for x in (o.target(), o.source):
                                x = (x or '').replace('\\', '/').split('/')[-1].lower()
                                if x.endswith(engine.PLUGIN_EXTS):
                                    outs.add(x)
                        by_opt[(si, g_, q.name)] = outs
                        cnt.update({d.lower() for d in self._deps(si, g_, q)})
            self._addon_idx = (by_opt, cnt)
        by_opt, cnt = self._addon_idx
        key = (i, gi, p.name)
        mine = by_opt.get(key, set())
        deps = {d.lower(): d for d in self._deps(i, gi, p)}
        base = [k for k in deps if k not in mine and cnt[k] < 3
                and any(k in v for kk, v in by_opt.items() if kk != key)]
        if len(base) != 1:       # none, or a bridge between two patches (needed when you have both)
            return []
        # the patches it builds on must already need every other mod it needs (no new target of its own)
        covered = set(base)
        for (si, g_, name), outs in by_opt.items():
            if (si, g_, name) != key and outs & set(base):
                q = next(q for q in self.m.steps[si].groups[g_].plugins if q.name == name)
                covered |= {d.lower() for d in self._deps(si, g_, q)}
        allp = set().union(*by_opt.values())
        if any(k not in covered and cnt[k] < 3 and k not in allp for k in deps):
            return []
        return [deps[k] for k in base]

    def _own_plugins(self):
        """Every plugin this installer can install (any page, any option): needing one of them is the
        installer's own business (Lux - Resources.esp for Lux), never a patch for another mod."""
        if getattr(self, '_own', None) is None:
            ops = list(self.m.required) + [o for dep, fs in self.m.conditional for o in fs]
            ops += [o for st in self.m.steps for g in st.groups for q in g.plugins for o in q.files]
            own = set()
            try:
                for t in fm.expand(ops, self.ctx.get('names') or [], self.ctx.get('prefix') or ''):
                    if t.lower().endswith(engine.PLUGIN_EXTS) and '/' not in t.strip('/'):
                        own.add(t.lower().strip('/'))
            except Exception:
                pass
            for o in ops:                                   # file entries name their plugin directly
                for x in (o.target(), o.source):
                    x = (x or '').replace('\\', '/').split('/')[-1].lower()
                    if x.endswith(engine.PLUGIN_EXTS):
                        own.add(x)
            self._own = own
        return self._own

    def _visual(self, i, gi, p):
        """For the page dots: is this a choice about how things look?"""
        st, g = self.m.steps[i], self.m.steps[i].groups[gi]
        words = [w.group(0) for w in VISUAL.finditer(f'{st.name} {g.name} {p.name}')]
        if words and all(VAGUE_LOOK.fullmatch(w) for w in words) and any(
                NOT_LOOK_FILES.search(x.replace('\\', '/'))
                for q in g.plugins for o in q.files for x in (o.source, o.target())):
            words = []
        if words:
            return True
        srcs = [o.source.lower().replace('\\', '/') for o in p.files]
        return bool(srcs) and all(x.endswith(('.dds', '.nif', '.png', '.tga')) or '/textures' in x
                                  or x.startswith(('textures', 'meshes')) or '/meshes' in x for x in srcs)

    def _is_look(self, i, gi, p):
        key = (i, gi, p.name)
        if key not in self._look_cache:
            self._look_cache[key] = self._is_look_uncached(i, gi, p)
        return self._look_cache[key]

    def _is_look_uncached(self, i, gi, p):
        st, g = self.m.steps[i], self.m.steps[i].groups[gi]
        sib = [{'option': q.name, 'deps': self._deps(i, gi, q), 'files': [o.source for o in q.files] or [1]}
               for q in g.plugins]
        files = [x for o in p.files for x in (o.source, o.target())]
        return engine.is_look_choice(g.type, p.name, files, sib, f'{st.name} {g.name}')

    def _override(self, i, gi, p, who=False):
        """The tag that counts instead of the plugin's own: yours, or the community's. who=True: (tag, 'you' or 'community')"""
        store, got = getattr(SHARED.get('tool'), '_store', None), (None, None)
        if store is not None and not self.ctx.get('preview'):
            try:
                got = store.community.get(self.ctx['name'], self.m.steps[i].groups[gi].name, p.name, self.ctx.get('page', ''))
            except Exception:
                pass
        return got if who else got[0]

    def _scan_status(self, group, option):
        """The FOMODs tab's status for this option (scan results), so the installer and the tables agree."""
        if getattr(self, '_scan', None) is None:
            self._scan = {}
            tool = SHARED.get('tool')
            names = {self.ctx['name'].lower(), (self.ctx.get('target') or '').lower()} - {''}
            for r in (getattr(tool, '_rows', None) or []) if tool is not None and not self.ctx.get('preview') else []:
                try:
                    if r['installer'].lower() in names:
                        self._scan[(r['group'].lower(), r['option'].lower())] = r.get('auto_status', r['status'])
                except Exception:
                    pass
        return self._scan.get((group.lower(), option.lower()))

    def _active_names(self):
        f = self.ctx.get('active_names')
        if getattr(self, '_names', None) is None:
            try:
                own = self._own_plugins() | {self.ctx['name'].lower(), (self.ctx.get('target') or '').lower()}
                self._names = [n for n in (f() if f else []) if n.lower() not in own
                               and not engine.same_family(self.ctx['name'], n, '')]
            except Exception:
                self._names = []
        return self._names

    def _named(self, option):
        """The mod you have that this option is named after, or ''."""
        if getattr(self, '_name_index', None) is None:
            self._name_index = {}
            for n in sorted(self._active_names(), key=len):
                k = engine._bare(n)
                if len(k) >= 5 and k not in engine.PLAIN and not engine.is_always_active(n):
                    self._name_index.setdefault(k, n)
        return engine.named_mod(option, self._name_index, self.ctx['name'])

    # NOTE: Right-click on a tag: pick the right one. It's saved and goes before every rule.
    # More: docs/how-it-was-made/wrong-tags.md#your-tag-wins
    def _opt_menu(self, w, pos, i, gi, p):
        """Right-click an option or its tag: pick the tag it should have. Remembered, and listed on the summary
        page so you can report all your changes in one GitHub issue before installing."""
        if self.ctx.get('preview'):
            return
        from PyQt6.QtWidgets import QMenu
        store = getattr(SHARED.get('tool'), '_store', None)
        if store is None:
            return
        cur = self._chip_key(i, gi, p)
        got, by = self._override(i, gi, p, True)
        mine = got if by == 'you' else None
        auto = store.community.community(self.ctx.get('page', ''), self.m.steps[i].groups[gi].name, p.name) or self._auto_tag(i, gi, p)
        m, acts = QMenu(self), {}
        for v, text in LIKELY.get(cur, ()):              # the answers that fit this tag, the full list is one step further
            if v != cur:
                acts[m.addAction(text)] = v
        m.addSeparator()
        finds = add_find_actions(m, self._missing(i, gi, p))
        sub = m.addMenu(tr('The tag is wrong'))
        acts.update(fill_tag_menu(sub, cur, auto, bool(mine)))
        a_auto = None
        if mine:
            sub.addSeparator()
            a_auto = sub.addAction(tr('Let the plugin decide again'))
        a_how = m.addAction(tr('How tags are picked'))
        a = m.exec(w.mapToGlobal(pos))
        if a in finds:
            open_find(finds[a])
            return
        if a is a_how and a is not None:
            from .fomodpage import HOW
            self._open(HOW)
            return
        if a is None or (a in acts and acts[a] == cur and not (mine and acts[a] == auto)):
            return
        g = self.m.steps[i].groups[gi]
        val = None if a is a_auto else acts[a]
        if val == auto:
            val = None                                   # same as the plugin's own pick: nothing to remember
        store.set_override(self.ctx['name'], g.name, p.name, val)
        store.queue_report({'mod': self.ctx['name'], 'step': self.m.steps[i].name, 'group': g.name, 'option': p.name,
                            'auto': auto, 'yours': val, 'page': self.ctx.get('page', ''), 'needs': self._deps(i, gi, p),
                            'desc': ' '.join((p.desc or '').split())[:500]})
        tool = SHARED.get('tool')
        if tool is not None:
            tool._history.add(tr('You changed a tag'), [f'{self.ctx["name"]} → {g.name} → {p.name}: '
                                                    + (f'{TAGS[auto][0]} → {TAGS[val][0]}' if val else
                                                       tr('back to the plugin\'s pick'))])
        self._dep_cache.pop((i, gi, p.name), None)
        self._update_chips(i)
        self._last_action = (tr('Tag changed. You can report your tag changes on the summary page before you install.')
                             if val else tr('Back to the plugin\'s own tag.'))
        self._update_note()
        self._dot_timer.start(150)

    def _report_page(self):
        """A GitHub issue about this page: the kind of problem comes from the option you're looking at."""
        from . import report
        i = self._cur()
        on_page = i is not None and self.stack.currentIndex() == 0
        gi, p = self._shown[1:] if on_page and self._shown and self._shown[0] == i else (None, None)
        tag, miss = '', []
        if not on_page:
            kind = 'Summary page'
        elif p is None:
            kind = 'Installer page'
        else:
            c = self._chips.get((gi, p.name))
            tag = c.text().strip() if c is not None else ''
            miss = self._missing(i, gi, p)
            kind = (f'Tag "{tag}"' if tag else 'Installer option') + (', missing plugin' if miss else '')
        step = self.m.steps[i] if on_page else None
        org = getattr(SHARED.get('tool'), '_org', None)
        kind = report.open_issue(org, 'Installer', kind, self.ctx['name'], [
            ('Installer', self.ctx['name']), ('Page', step.name if step else 'Summary'),
            ('Option', f'{step.groups[gi].name} → {p.name}' if p is not None else ''), ('Tag shown', tag),
            ('Plugins it needs that you don\'t have', [f'{d} ({find_mod("label", d) or "mod not known"})' for d in miss])])
        self.note.setText(report.done_text(kind))

    def _report_tags(self):
        if report_tags(self):
            self._show_summary()
            self.note.setText('Report opened on GitHub (also copied to the clipboard). Submit it there, then Install.')

    # NOTE: The tag you see: yours if you set one, otherwise the one the rules picked.
    # More: docs/how-it-was-made/wrong-tags.md#your-tag-wins
    def _chip_key(self, i, gi, p, sel=None):
        ovr = self._override(i, gi, p)
        if ovr:
            if ovr in engine.PATCH_TAGS:
                sel = self.s.sel if sel is None else sel
                return 'patch' if p.name in sel.get((i, gi), []) and self._installed_before(i, gi, p) else 'need'
            return ovr if ovr in TAGS else 'notpatch'
        return self._auto_tag(i, gi, p, sel)

    # NOTE: Decides an option's tag by asking questions in a fixed order. The first one that fits wins.
    # More: docs/how-it-was-made/installer.md#giving-every-option-a-tag
    def _auto_tag(self, i, gi, p, sel=None):
        """The plugin's own tag for an option (before any tag you set yourself)."""
        sel = self.s.sel if sel is None else sel
        g = self.m.steps[i].groups[gi]
        try:
            ty = self._types(i).get((gi, p.name))
        except Exception:
            ty = None
        ticked = p.name in sel.get((i, gi), []) or ty == fm.REQUIRED or g.type == 'SelectAll'
        scan = self._scan_status(g.name, p.name)
        other = g.type in ('SelectExactlyOne', 'SelectAtMostOne') and any(
            x != p.name for x in sel.get((i, gi), []))
        if scan == engine.STATUS_TODO and not other and not self.ctx['ignored'](p.name, g.name):
            return 'patch' if ticked and self._installed_before(i, gi, p) else 'need'   # same verdict as the scan
        if scan == engine.STATUS_UNNEEDED and ticked:
            return 'unneeded'
        deps = self._outside_deps(i, gi, p)
        wrong = engine.wrong_version(p.name, self.s.env.game_version, g.name)
        look = self._is_look(i, gi, p)
        if deps and not look:
            if self.ctx['ignored'](p.name, g.name):
                return 'skip'
            if all(self.s.env.plugin_state(d) == 'Active' for d in deps):
                if wrong:
                    return 'wrongver'
                if engine.conflict_with(p.desc, self._active_names()):
                    return 'conflict'
                if engine.STANDALONE.search(p.desc or ''):
                    return 'extra'               # a standalone variant made for that mod, not a patch
                if ticked:      # "Patch ✓" once it's installed; ticked but not installed yet stays "Needs patch"
                    return 'patch' if (self._installed_before(i, gi, p) or ty == fm.REQUIRED) else 'need'
                picked = sel.get((i, gi), [])
                if g.type in ('SelectExactlyOne', 'SelectAtMostOne') and any(
                        self._outside_deps(i, gi, q) and all(self.s.env.plugin_state(d) == 'Active'
                                                            for d in self._outside_deps(i, gi, q))
                        for q in g.plugins if q.name in picked):
                    return 'alt'                 # pick-one group: another patch is picked (not "None")
                if self._covering(i, gi, p, sel):
                    return 'covered'             # a ticked merged patch covers the same mods
                if engine.caution(p.desc):
                    return 'check'               # the author says it's old / replaced / only for some setups
                if self._addon_to(i, gi, p):
                    return 'addon'               # needs another patch from this installer: a tweak on top
                return 'need'
            if ticked and ty != fm.REQUIRED and g.type != 'SelectAll':
                if not any(self.s.env.plugin_state(d) == 'Active' for d in deps):
                    return 'unneeded'            # none of the mods it's for are active
                if self._installed_before(i, gi, p):
                    return 'patch'               # one listed name missing isn't proof (often an "if you have X" note)
            return 'wait'
        # not a patch for another mod
        if ty == fm.REQUIRED or g.type == 'SelectAll':
            return 'required'
        if re.fullmatch(r'\s*(?:none|nothing|no(?:ne)?\s*(?:patch|thanks)?|skip|disabled?|off)\s*', p.name, re.I) or (
                not p.files and not self._deps(i, gi, p) and engine.NOTHING.search(p.name)):
            return 'notpatch'
        if wrong:
            return 'wrongver'
        if engine.conflict_with(p.desc, self._active_names()):
            return 'conflict'
        if not self._deps(i, gi, p) and not look and (engine.PATCHY.search(p.name) or engine.PATCHY.search(g.name)):
            if engine.RETIRED.search(p.desc or ''):
                return 'check'                   # the installer says it isn't needed any more
            if self._named(p.name) and not other and not engine.caution(p.desc):     # named after a mod you have, as in the scan
                return 'patch' if ticked and self._installed_before(i, gi, p) else 'need'
        if not deps and (engine.MANUAL.search(p.desc or '') or
                         (engine.PATCHY.search(p.name) and not self._deps(i, gi, p) and not look)):
            return 'patch' if ticked and self._installed_before(i, gi, p) else 'nodetect'      # you had it last time: no need to ask again
        if engine.LANGUAGE.search(p.name):
            return 'language'
        if self._visual(i, gi, p) or (deps and look):
            return 'look'
        if self._addon_to(i, gi, p):
            return 'addon'
        if ty == fm.RECOMMENDED:
            return 'recommended'
        if not self._deps(i, gi, p) and engine.is_setting(p.name, p.desc):
            return 'setting'
        if engine.VERSIONY.search(p.name) or engine.names_version(p.name):
            return 'version'
        if self._deps(i, gi, p):
            return 'extra'
        return 'setting'

    # ---------------------------------------------------------------- page dots
    # NOTE: Adds up the tags on a page for its dot. Red: patches to pick. Yellow: something to check. Purple: something to define. Something
    # you only have to read is done once you've been there. A question stays until it's answered.
    # More: docs/how-it-was-made/installer.md#the-page-dots
    def _page_info(self, i):
        """(what its dot says, tooltip, how many)"""
        st, seen, here = self.m.steps[i], i in self.s.visited, self.stack.currentIndex() == 0 and self._cur() == i
        sel = self.s.sel if seen else self.s.default_pick(i)
        try:
            types = self._types(i)
        except Exception:
            types = {}
        need, ticked, read, untick, ask, mine = 0, 0, [], 0, 0, 0
        for gi, g in enumerate(st.groups):
            for p in g.plugins:
                on = p.name in sel.get((i, gi), [])
                if types.get((gi, p.name)) == fm.NOT_USABLE and not on:
                    continue
                ck = self._chip_key(i, gi, p, sel)
                if ck == 'need':
                    need += not on
                    ticked += on
                elif ck in WARN and (on or ck != 'wrongver' and (here or not seen)):
                    read.append(ck)
                elif ck == 'unneeded':
                    untick += 1
                elif ck == 'nodetect':
                    ask += not on
                elif ck != 'notpatch' and TAGS[ck][1] == 'choice':
                    mine += g.type != 'SelectAll'
        name, bits = st.name or tr('Page'), []
        if need:
            bits.append(tr('{need} needed patch{es} not picked yet', need=need, es='es' * (need != 1)))
        if read:
            bits.append(tr('{n} to check ({what})', n=len(read), what=', '.join(sorted({TAGS[k][0] for k in read}))))
        if untick:
            bits.append(tr("{red} ticked patch{es} for mods you don't have active (you can untick)", red=untick, es='es' * (untick != 1)))
        if ask:
            bits.append(tr("{ask} the plugin isn't sure about", ask=ask))
        kind = 'need' if need else 'warn' if read or untick else 'define' if ask else 'done' if seen else 'fresh'
        if ticked:
            bits.append(tr('{n} needed patch{es} picked', n=ticked, es='es' * (ticked != 1)))
        if kind in ('done', 'fresh') and mine:
            bits.append(tr('{n} choice{s} of your own', n=mine, s='s' * (mine != 1)))
        if seen and self._changed(i):
            bits.append(tr('you changed something here'))
        elif kind == 'done':
            bits.append(tr('nothing left to do'))
        elif kind == 'fresh':
            bits.append(tr('not visited yet'))
        return kind, f'{name}: ' + ' · '.join(bits), need or len(read) + untick or ask

    def _changed(self, i):
        """Did you change something on this page? Compared to last time, or for a new mod to what the installer itself picks."""
        start = self.s.default_pick(i, False)
        for gi, _g in enumerate(self.m.steps[i].groups):
            was = self.s.prev_for(i, gi)
            was = start.get((i, gi), []) if was is None else was
            if {x.lower() for x in was if x.lower() != 'none'} != {x.lower() for x in self.s.sel.get((i, gi), []) if x.lower() != 'none'}:
                return True
        return False

    @_in_one_go
    def _refresh_dots(self):
        box = self.dot_box
        while box.count():
            w = box.takeAt(0).widget()
            if w:
                w.hide()
                w.setParent(None)
                w.deleteLater()
        summary = self.stack.currentIndex() == 1
        if not summary:
            self.order = self.s.visible_steps()        # what you pick can add a page, or take one away
            self.step_label.setText(tr('Step {pos} of {n}', pos=self.pos + 1, n=len(self.order)))
        left = changed = False
        for k, i in enumerate(self.order):
            kind, tip, n = self._page_info(i)
            here, was = not summary and k == self.pos, i in self.s.visited and self._changed(i)
            left, changed = left or kind != 'done', changed or was
            b = _Dot(kind, {'need': str(n) if n < 10 else '9+', 'warn': '!', 'define': '?', 'done': '✓' if was else ''}.get(kind, ''), here, lambda k=k: self._goto(k))
            b.setToolTip(tr('Step {k}: {tip}', k=k + 1, tip=tip))
            box.addWidget(b)
        sep = QLabel('│')
        sep.setStyleSheet('color: #777;')
        sep.setFixedHeight(_Dot.SIZE)
        sep.setAlignment(Qt.AlignmentFlag.AlignCenter)
        box.addWidget(sep)
        b = _Dot('done' if summary and not left else 'fresh', '✓' if summary and not left and changed else '', summary, lambda: self._goto(len(self.order)), True)
        b.setToolTip(tr('Summary: check your choices, then Install'))
        box.addWidget(b)
        key = QLabel(tr('(module key)'))
        key.setObjectName('modulekey')
        key.setFixedHeight(_Dot.SIZE)
        key.setCursor(Qt.CursorShape.WhatsThisCursor)
        key.setToolTip(module_key())
        box.addWidget(key)

    def jump_to(self, step, group, option):
        """Open on the page with this option (filling in the pages before it) and point at it."""
        i = next((n for n, st in enumerate(self.m.steps) if st.name.lower() == (step or '').lower()
                  and any(g.name.lower() == group.lower() for g in st.groups)), None)
        if i is None or i not in self.s.visible_steps():
            self.note.setText(tr('"{option}" isn\'t on a page you can reach with your current choices.', option=html.escape(option)))
            return
        self._goto(self.s.visible_steps().index(i))
        if self._cur() != i:
            return                                   # stopped earlier: a page needs a pick first
        gi = next(n for n, g in enumerate(self.m.steps[i].groups) if g.name.lower() == group.lower())
        b = self._buttons.get((gi, next((p.name for p in self.m.steps[i].groups[gi].plugins
                                         if p.name.lower() == option.lower()), option)))
        if b is not None:
            self.scroll.ensureWidgetVisible(b, 50, 80)
            b.setFocus()
            self._point(gi, next(p for p in self.m.steps[i].groups[gi].plugins if p.name == b.text()))
            self.note.setText(tr('<b>Here: "{option}".</b> Tick it, then finish with <b>Install → Swap</b> to put in just this patch.', option=html.escape(option)))

    def _goto(self, k):
        """Jump to page k (k == number of pages: the summary). Going forward fills in each page
        on the way and stops at one that still needs a pick."""
        summary = self.stack.currentIndex() == 1
        order = self.order
        if not summary and k == self.pos:
            return
        if summary or k < self.pos:
            self.order = self.s.visible_steps()
            self.pos = min(k, len(self.order) - 1)
            if self.pos >= 0:
                self._last_action = ''
                self._show_step()
            return
        target = order[k] if k < len(order) else None
        while True:
            i = self._cur()
            if i not in self.s.visited:
                self.s.defaults(i)
                self.s.visited.add(i)
            probs = self.s.problems(i)
            if probs:
                self._show_step()
                QMessageBox.warning(self, tr('Fomod & Config Manager Installer'),
                                    tr('Stopped on "{name}":\n', name=self.m.steps[i].name) + '\n'.join(probs))
                return
            self.order = self.s.visible_steps()
            nxt = self.order.index(i) + 1
            if target is not None and target in self.order and self.order.index(target) <= nxt:
                self.pos = self.order.index(target)
                break
            if nxt >= len(self.order):
                self.pos = len(self.order)
                break
            self.pos = nxt
        self._last_action = ''
        if self.pos >= len(self.order):
            self._show_summary()
        else:
            self._show_step()

    def _update_note(self):
        i = self._cur()
        if i is None:
            return
        need = sel = unneeded = 0
        for (gi, name), b in self._buttons.items():
            ck = b.property('pw_chip')
            if ck in ('need', 'patch'):
                if b.isChecked():
                    sel += 1
                else:
                    need += 1
            unneeded += ck == 'unneeded' and b.isChecked()
        for w in (self.need_note, self.b_need):
            w.setVisible(need > 0)
        self.need_note.setText(tr('1 patch is needed on this page.') if need == 1 else tr('{n} patches are needed on this page.', n=need))
        self.b_need.setText(tr('Select it') if need == 1 else tr('Select them'))
        extra = getattr(self, '_last_action', '')
        self.note.setText((tr('{unneeded} ticked patch{es} for mods you don\'t have active: you can untick {end}. ',
                              unneeded=unneeded, es="es" * (unneeded != 1), end="them" if unneeded != 1 else "it") if unneeded else '') + extra)

    def _select_needed(self):
        i = self._cur()
        done, skipped = [], []
        for gi, g in enumerate(self.m.steps[i].groups):
            single = g.type in ('SelectExactlyOne', 'SelectAtMostOne')
            needs = [p for p in g.plugins if self._buttons[(gi, p.name)].property('pw_chip') == 'need'
                     and not self._buttons[(gi, p.name)].isChecked()]
            if single and len(needs) > 1:
                skipped += [tr('{name} (pick one yourself)', name=p.name) for p in needs]
                continue
            for p in needs:
                b = self._buttons[(gi, p.name)]
                if not b.isEnabled():
                    skipped.append(tr('{name} (locked)', name=p.name))
                    continue
                b.setChecked(True)
                done.append(p.name)
        self._last_action = ((tr('Selected: ') + ', '.join(done)) if done else '') + \
                            ((tr('  ·  Not selected: ') + ', '.join(skipped)) if skipped else '')
        self.ctx['auto'].extend(done)
        self._show_step()

    def _reset_page(self, previous):
        i = self._cur()
        self.s.defaults(i, use_previous=previous)
        self._last_action = tr('Your choices from last time are back on this page.') if previous else \
            tr('Reset this page to the installer\'s defaults.')
        self._show_step()

    _shown = None            # (page, group, option) on the right-hand side

    _files_open = False      # the list of files is open

    @staticmethod
    def _open(url):
        from PyQt6.QtCore import QUrl
        from PyQt6.QtGui import QDesktopServices
        QDesktopServices.openUrl(QUrl(url))

    def _text_link(self, url):
        a = url.toString()
        if a == 'fcm:files':
            self._files_open = not self._files_open
            if self.stack.currentIndex() == 1:
                self._show_summary()
            elif self._shown:
                i, gi, p = self._shown
                self._preview(p, i, gi, self.s.types(i).get((gi, p.name)))
        elif a == 'fcm:report-tags':
            self._report_tags()
        elif a.startswith('fcm:go:'):
            i, gi, n = (int(x) for x in a[7:].split(':'))
            if i in self.s.visible_steps():
                self._goto(self.s.visible_steps().index(i))
                self._point(gi, self.m.steps[i].groups[gi].plugins[n])
        else:
            self._open(a)

    def _point(self, gi, p):
        """Shows this option of the current page"""
        b = self._buttons.get((gi, p.name))
        if b is not None:
            self._stand(next(n for n, x in enumerate(self._walk) if x[0] is b))

    def _says(self, i, gi, p):
        """The first line on the right: what its tag means for you. (color, bold part, the rest)"""
        ck, e = self._chip_key(i, gi, p), html.escape
        tip = e(self._chip_tip(i, gi, p, ck)).replace('\n', '<br>')
        if ck == 'need':
            who = [self.ctx.get('origin', lambda d: '')(d) or d for d in self._outside_deps(i, gi, p)] or [self._named(p.name) or '']
            who = [w for w in dict.fromkeys(who) if w]
            return '#ff7b72', tr('You need this patch.'), tr('You have {mods}, and the patch isn\'t installed.', mods=e(', '.join(who[:3]))) if who else tip
        kind = TAGS[ck][1]
        if kind == 'warn':
            return '#f0dc00', TAGS[ck][0] + '.', tip
        if kind == 'define':
            return '#e58be0', tr('The plugin isn\'t sure about this one.'), tip
        first = {'patch': tr('Installed.'), 'wait': tr('You don\'t need this yet.'), 'unneeded': tr('You don\'t need this patch any more.'),
                 'covered': tr('Already covered.'), 'alt': tr('You picked another option here.'), 'skip': tr('Ignored.'), 'required': tr('Always installed.')}.get(ck)
        if first:
            return '#cbb6f0', first, tip + (' ' + tr('You can still pick it.') if ck == 'wait' else '')
        return '#a9e6dc', tr('Your own choice.'), tip

    def _files_html(self, files):
        """What the files do, in words. The names are one click away."""
        kinds = filekinds.effects([v[1] for v in files.values()])
        lines = [f'<b>{html.escape(a)}</b>{f" ({c})" if c > 1 else ""}: {html.escape(t)}' for a, c, t, _f in kinds]
        if filekinds.tools_only(kinds):
            lines.insert(0, tr('<span style="color:#e0a040"><b>Nothing changes in the game yet.</b> These files are for a tool:</span>'))
        if not lines:
            return tr('Nothing by itself: it installs no files.')
        out = '<br>'.join(lines[:5]) + (tr('<br>… and {n} other kinds', n=len(lines) - 5) if len(lines) > 5 else '')
        out += f'<br><a href="fcm:files">{tr("Hide the files") if self._files_open else tr("Show the {n} file{s}", n=len(files), s="s" * (len(files) != 1))}</a>'
        if self._files_open:
            names = [v[1] for v in files.values()]
            out += '<br><span style="color:#b9b9bd">' + '<br>'.join(html.escape(x) for x in names[:60]) + (tr('<br>… and {n} more', n=len(names) - 60) if len(names) > 60 else '') + '</span>'
        return out

    @staticmethod
    def _wins(conflicts, most):
        """Which of your mods have the same files, and which one the game uses"""
        return '<br>'.join(tr('{m}: {n} file{s}.', m=html.escape(m), n=n, s="s" * (n != 1)) + (
            f' <b style="color:#7ddc8a">{tr("This one wins.")}</b>' if win else f' <b style="color:#ff7b72">{tr("The other one wins.")}</b>') for m, n, win in conflicts[:most]) + (
            tr('<br>… and {n} more', n=len(conflicts) - most) if len(conflicts) > most else '')

    def _preview(self, p, i, gi, ty):
        if self.stack.currentIndex() == 1:
            return                                      # the summary is there now, a late hover doesn't count
        if not self._shown or self._shown[2] is not p:
            self._files_open = False
        self._shown = (i, gi, p)
        line = self._rows.get((gi, p.name))
        self._light(line)
        self.p_img.setVisible(bool(p.image and self._set_pix(self.p_img, p.image, 240) or self._set_pix(self.p_img, self.m.image, 240)))
        need = ''
        for d in self._deps(i, gi, p):
            st = self.s.env.plugin_state(d)
            ok = st == 'Active'
            who = (self.ctx.get('origin', lambda d: '')(d) or '') if ok else ''
            need += (f'{"✔" if ok else "✘"} {html.escape(d)}' + ('' if ok else f' ({tr(st.lower())})')
                     + (tr(' <span style="color:#d8b36a">from {mod}</span>', mod=html.escape(who)) if who and who.lower() != 'data' else '') + '<br>' + self._from_mod(d))
        files = self._files_of(p)
        conflicts = self.ctx['conflicts']([k for k in list(files)[:25]])
        if conflicts is None:
            conf = tr('<i>checking…</i>')
            self._pv_args = (p, i, gi, ty)
            self._pv_timer.start(500)        # try again once the file lists are read
        else:
            conf = self._wins(conflicts, 6) if conflicts else tr('None with your other mods.') if len(files) <= 25 else tr('none (checked the first 25 files)')
        color, first, rest = self._says(i, gi, p)
        says = (tr('<p><b>The author says:</b><br>{text}</p>', text=re.sub(r'\n\s*\n\s*\n+', '\n\n', html.escape(p.desc.strip().replace('\r', ''))).replace('\n', '<br>')) if p.desc.strip() else '')
        own = TAGS[self._chip_key(i, gi, p)][1] in ('choice', 'warn', 'define')     # then the author's words help most
        at = self.p_text.verticalScrollBar().value() if self._files_open else 0
        self.p_text.setHtml(
            f'<p><span style="font-size:large"><b>{html.escape(p.name)}</b></span>' + (f' <i>({TYPE_NOTE[ty]})</i>' if ty in TYPE_NOTE else '') + '</p>'
            + f'<p><b style="color:{color}">{first}</b> {rest}</p>' + (says if own else '')
            + (tr('<p><b>What it needs:</b><br>{need}</p>', need=need[:-4] if need.endswith('<br>') else need) if need else '')
            + tr('<p><b>What it does in your game:</b><br>{effect}</p>', effect=self._files_html(files))
            + (tr('<p><b>Conflicts:</b><br>{conf}</p>', conf=conf) if files else '') + ('' if own else says))
        self.p_text.verticalScrollBar().setValue(at)

    # ---------------------------------------------------------------- navigation
    # NOTE: The left and right arrow keys turn the pages. They stop at the summary: installing always takes a real click or Enter. While
    # you type a name they move in the text, as usual.
    # More: docs/how-it-was-made/installer.md#the-new-look
    def _turn(self, by):
        if by > 0 and self.stack.currentIndex() == 0:
            self._next()
        elif by < 0 and self.b_back.isEnabled():
            self._back()

    # NOTE: Up and down go from option to option, also into the next group. Going over an option never picks it: that's what Space is for.
    # In a normal installer the arrows change your pick in a "pick one" group, and then it's easy to lose a choice without noticing.
    # More: docs/how-it-was-made/installer.md#without-the-mouse
    def _move(self, by):
        at = QApplication.focusWidget()
        if at in (self.name_edit, self.name_box):
            n = self.name_box.currentIndex() + by
            if 0 <= n < self.name_box.count():
                self.name_box.setCurrentIndex(n)
            return
        area = self.p_text if at is self.p_text else self.summary if self.stack.currentIndex() == 1 else None
        if area is not None:
            bar = area.verticalScrollBar()
            bar.setValue(bar.value() + by * 3 * bar.singleStep())
            return
        now = next((n for n, x in enumerate(self._walk) if x[0] is at), self._at)
        if 0 <= now + by < len(self._walk):
            self._stand(now + by)

    def _stand(self, n):
        """Go to this option: it's the one that Space ticks"""
        b, line, gi, p = self._walk[n]
        self._at, self._still = n, QCursor.pos()
        self._pv_timer.stop()
        (b if b.isEnabled() else self.scroll).setFocus()        # a locked one can't be ticked, so Space must not tick the one before it
        self.scroll.ensureWidgetVisible(line, 0, 60)
        if p is not None:
            i = self._cur()
            self._preview(p, i, gi, self.s.types(i).get((gi, p.name)))
        else:
            self._light(line)

    def _light(self, line):
        """The line you're on is a bit lighter"""
        if self._lit is not line:
            for x, on in ((self._lit, False), (line, True)):
                if x is not None:
                    x.light_up(on)
            self._lit = line

    def _hovered(self, *a):
        """The mouse is over an option. Not if the list moved under a mouse that lies still, because of the arrow keys"""
        if QCursor.pos() != self._still:
            self._still = None
            self._hover_preview(*a)

    _walk, _at, _still = (), 0, None                    # every option of this page, top to bottom: [(button, line, group, option or None)]

    def keyPressEvent(self, ev):
        if ev.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and ev.isAutoRepeat():
            return                                      # held down, it would go through all pages and install
        if ev.key() == Qt.Key.Key_Shift:
            if not ev.isAutoRepeat():
                self._tap, self._from = not ev.modifiers() & (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.AltModifier), None
        else:
            self._tap = False
        super().keyPressEvent(ev)

    def keyReleaseEvent(self, ev):
        if ev.key() == Qt.Key.Key_Shift and not ev.isAutoRepeat():
            at = QApplication.focusWidget()
            if self._tap and self.stack.currentIndex() == 0 and any(x[0] is at for x in self._walk):
                at.click()                              # the same as Space
            self._tap, self._from = False, None
        super().keyReleaseEvent(ev)

    _tap, _from, _had = False, None, {}                 # Shift is down and nothing else yet, where Shift + arrows began, how the boxes were before

    # NOTE: Shift and an arrow key tick one box after the other, and going back puts them back to how they were. In a "pick one" group
    # it only moves: ticking them all is impossible, and it would leave you with the last one.
    # More: docs/how-it-was-made/installer.md#without-the-mouse
    def _row(self, by):
        self._tap = False
        if self.stack.currentIndex() == 1 or QApplication.focusWidget() in (self.name_edit, self.name_box, self.p_text) or not self._walk:
            return
        at = QApplication.focusWidget()
        now = next((n for n, x in enumerate(self._walk) if x[0] is at), self._at)
        if self._from is None:
            self._from, self._had = now, {}
        to = max(0, min(now + by, len(self._walk) - 1))
        mine = range(min(self._from, to), max(self._from, to) + 1)
        for n, (b, _line, _gi, p) in enumerate(self._walk):
            if p is None or not isinstance(b, instlook.Check) or not b.isEnabled():
                continue
            if n in mine:
                self._had.setdefault(n, b.isChecked())
                b.setChecked(True)
            elif n in self._had:
                b.setChecked(self._had.pop(n))
        if to != now:
            self._stand(to)

    def _back(self):
        if self.stack.currentIndex() == 1:
            self.order = self.s.visible_steps()
            self.pos = len(self.order) - 1
        else:
            self.pos -= 1
        self._last_action = ''
        self._show_step() if self.pos >= 0 else None

    def _next(self):
        if self.stack.currentIndex() == 1:
            self.result_name = self.name_edit.text().strip() or self.ctx['name']
            self.accept()
            return
        i = self._cur()
        probs = self.s.problems(i)
        if probs:
            QMessageBox.warning(self, tr('Fomod & Config Manager Installer'), '\n'.join(probs))
            return
        self.order = self.s.visible_steps()      # later pages may appear/disappear
        self.pos = self.order.index(i) + 1
        self._last_action = ''
        if self.pos >= len(self.order):
            self._show_summary()
        else:
            self._show_step()

    # NOTE: The last page: runs the same rules once more, to show what will change before you install.
    # More: docs/how-it-was-made/installer.md#what-went-wrong-first
    @_in_one_go
    def _show_summary(self):
        self.stack.setCurrentIndex(1)
        self._pv_timer.stop()
        for b in (self.b_need, self.need_note, self.b_prev, self.prev_light, self.b_clear):
            b.setVisible(False)
        self.note.setText('')
        self.b_back.setEnabled(bool(self.order))
        self.b_next.setText(tr('Close preview') if self.ctx.get('preview') else tr('Install'))
        self._title(tr('Summary'), tr('This is a preview: nothing is installed.') if self.ctx.get('preview') else tr('This is what changes when you press Install.'))
        self._refresh_dots()
        self.p_img.setVisible(self._set_pix(self.p_img, self.m.image, 220))
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            plan = self.s.plan()
            files = fm.expand(plan, self.ctx['names'], self.ctx['prefix'])
            conflicts = self.ctx['conflicts'](list(files))
        finally:
            QApplication.restoreOverrideCursor()
        added, removed, same, reads, asks = [], [], [], [], []
        for i in self.s.visible_steps():
            types = self._types(i)
            for gi, g in enumerate(self.m.steps[i].groups):
                prev = self.s.prev_for(i, gi)
                was = None if prev is None else {x.lower() for x in prev}
                now = {x.lower() for x in self.s.sel.get((i, gi), [])}
                for n, p in enumerate(g.plugins):
                    k, on = p.name.lower(), p.name.lower() in now
                    ck, row = self._chip_key(i, gi, p), (i, gi, n)
                    if on and not p.files and not p.flags and (types.get((gi, p.name)) == fm.REQUIRED or g.type == 'SelectAll'):
                        continue                        # only a text on a page
                    if on and was is not None and k in was:
                        same.append(row)
                    elif on:
                        added.append(row)
                    elif was and k in was:
                        removed.append(row)
                    if ck in WARN and on:
                        reads.append(row)
                    if ck == 'nodetect' and not on and not (was and k in was):
                        asks.append(row)
        changes = [(st, g, prev, sel) for st, g, sel in self.s.chosen() for prev in [self.s.previous.get((st.lower(), g.lower()))] if prev is not None
                   for prev in [[x for x in prev if x.lower() != 'none']] if {x.lower() for x in prev} != {x.lower() for x in sel if x.lower() != 'none'}]
        page = QWidget()
        pl = QVBoxLayout(page)
        again = bool(self.s.previous)
        for title, color, rows, light in ((tr('+ Will be added ({n})', n=len(added)) if again else tr('+ Will be installed ({n})', n=len(added)), '#7ddc8a', added, False),
                                          (tr('− Will be removed ({n})', n=len(removed)), '#ff7b72', removed, True),
                                          (tr('Same as last time ({n})', n=len(same)), '', same, True)):
            if rows:
                pl.addWidget(self._sum_box(title, color, rows, light, 6 if light and not color else 40))
        if not (added or removed or same):
            pl.addWidget(self._grey(tr('Nothing is picked.')))
        pl.addStretch()
        self.summary.setWidget(page)
        self.summary.setFocus()
        wrap_tips(page)
        self._sum_text(files, conflicts, reads, asks)
        self._summary_changes = changes

    def _sum_box(self, title, color, rows, light, most):
        """One box of the summary, with its options. A long one opens with a click."""
        box = QGroupBox(title)
        if color:
            box.setStyleSheet(f'QGroupBox {{ color: {color}; }}')
        bl = QVBoxLayout(box)
        bl.setContentsMargins(6, 8, 6, 6)
        bl.setSpacing(2)

        def show(some):
            for i, gi, n in some:
                g = self.m.steps[i].groups[gi]
                line = instlook.Row()
                line.lay.addWidget(instlook.Light(light))
                line.lay.addWidget(QLabel(g.plugins[n].name, textFormat=Qt.TextFormat.PlainText))
                line.lay.addWidget(chip_label(self._chip_key(i, gi, g.plugins[n])))
                line.lay.addStretch()
                line.lay.addWidget(self._grey(html.escape(self.m.steps[i].name or g.name)))
                line.setToolTip(tr('Click to go to it'))
                line.setCursor(Qt.CursorShape.PointingHandCursor)
                line.mouseReleaseEvent = lambda _e, r=(i, gi, n): QTimer.singleShot(0, lambda: self._sum_go(r))
                bl.addWidget(line)
        show(rows[:most])
        if len(rows) > most:                            # the others only if you ask for them: a big installer has a thousand
            b = instlook.link(QPushButton(tr('Show all {n}', n=len(rows))))
            b.clicked.connect(lambda: (b.hide(), show(rows[most:])))
            bl.addWidget(b, 0, Qt.AlignmentFlag.AlignLeft)
        return box

    def _sum_go(self, row):
        from PyQt6.QtCore import QUrl
        self._text_link(QUrl('fcm:go:' + ':'.join(map(str, row))))

    @_in_one_go
    def _sum_text(self, files, conflicts, reads, asks):
        """The right side of the summary: is everything all right?"""
        e, t = html.escape, []

        def options(rows):
            return ', '.join(f'<a href="fcm:go:{i}:{gi}:{n}">{e(self.m.steps[i].groups[gi].plugins[n].name)}</a>' for i, gi, n in rows[:12]) + (
                tr(' and {n} more', n=len(rows) - 12) if len(rows) > 12 else '')
        left = [(i, gi, n) for i in self.s.visible_steps() for gi, g in enumerate(self.m.steps[i].groups) for n, p in enumerate(g.plugins)
                if p.name not in self.s.sel.get((i, gi), []) and self._chip_key(i, gi, p) == 'need']
        if left:
            says = tr('1 needed patch isn\'t picked') if len(left) == 1 else tr('{n} needed patches aren\'t picked', n=len(left))
            t.append(f'<p><span style="font-size:large; color:#ff7b72"><b>{says}</b></span><br>{options(left)}</p>')
        else:
            t.append(f'<p><span style="font-size:large"><b>{tr("All needed patches are picked ✓")}</b></span></p>')
        risk = self._own_risk()
        if risk:
            t.append('<p><b style="color:#f0dc00">' + tr('Picked, although the installer advises against it:') + '</b><br>' + '<br>'.join(
                f'<b>{e(n)}</b>: {e(why)}' + (tr(' It adds {pl}: leave that turned off until then, or the game may crash on launch.', pl=e(', '.join(pl))) if pl else '')
                for n, why, pl in risk) + '</p>')
        if reads:
            t.append(f'<p><b style="color:#f0dc00">{tr("Check these first:")}</b> {options(reads)}</p>')
        if asks:
            t.append(f'<p><b style="color:#e58be0">{tr("Still to define:")}</b> {options(asks)}</p>')
        t.append(tr('<p><b>Files:</b> {n} in all{new}.</p>', n=len(files), new=self._new_files(files)))
        t.append(tr('<p><b>What it does in your game:</b><br>{effect}</p>', effect=self._files_html(files)))
        t.append('<p><b>' + tr('Conflicts with your other mods:') + '</b><br>' + (tr('<i>checking…</i>') if conflicts is None else self._wins(conflicts, 15) if conflicts else tr('None.')) + '</p>')
        if conflicts is None:
            QTimer.singleShot(600, lambda: self.isVisible() and self.stack.currentIndex() == 1 and self._sum_text(files, self.ctx['conflicts'](list(files)), reads, asks))
        if self.ctx['auto']:
            t.append(tr('<p>Picked by "Select it": {auto}.</p>', auto=e(', '.join(self.ctx['auto']))))
        store = getattr(SHARED.get('tool'), '_store', None)
        try:
            pend = store.pending_reports() if (store and not self.ctx.get('preview')) else []
        except Exception:
            pend = []
        if pend:
            t.append('<p><b>' + (tr('You changed 1 tag.') if len(pend) == 1 else tr('You changed {n} tags.', n=len(pend))) + '</b> '
                     + tr('Report it, so the plugin gets it right for everyone. Install works either way.') + f' <a href="fcm:report-tags">{tr("Report it")}</a><br>'
                     + '<br>'.join(f'{e(r["mod"])} → {e(r["option"])}: {e(engine.TAG_NAMES.get(r["auto"], r["auto"]))} → <b>{e(engine.TAG_NAMES.get(r["yours"], r["yours"]) or "")}</b>' for r in pend) + '</p>')
        self.p_text.setHtml(''.join(t))

    def _new_files(self, files):
        """", 26 new": how many the installed mod doesn't have yet. Not for a new mod, then it's all of them."""
        org = getattr(SHARED.get('tool'), '_org', None)
        try:
            base = os.path.join(org.modsPath(), self.name_edit.text().strip() or self.ctx['name'])
            if self.ctx.get('preview') or not os.path.isdir(base) or len(files) > 20000:
                return ''
            n = sum(not os.path.exists(os.path.join(base, *v[1].replace('\\', '/').split('/'))) for v in files.values())
            return tr(', {n} new', n=n) if n else tr(', none of them new')
        except Exception:
            return ''


# --------------------------------------------------------------------------- MO2 plugin
class PatchWatchInstaller(mobase.IPluginInstallerSimple):
    def __init__(self):
        super().__init__()
        self._org = None
        self._archive = ''
        self._current = None
        self._reinstall = False
        self._pending = None
        self._update = False

    def init(self, organizer):
        self._org = organizer
        return True

    def name(self):
        return engine.KEY + ' Installer'

    def localizedName(self):
        return tr('Fomod & Config Manager Installer')

    def author(self):
        return 'Reiji_Kishigami & Claude'

    def description(self):
        return tr('FOMOD installer that remembers your choices and shows which patches you need.')

    def version(self):
        return mobase.VersionInfo(2, 2, 0, mobase.ReleaseType.FINAL)

    def settings(self):
        return [mobase.PluginSetting('enabled', tr('Use Fomod & Config Manager for FOMOD installers'), True),
                mobase.PluginSetting('ask_updates', tr('Ask if you only want what changed when you update a mod'), True)]

    def isActive(self):
        return bool(self._org and self._org.pluginSetting(self.name(), 'enabled'))

    def priority(self):
        return 1000          # ahead of MO2's built-in FOMOD installer

    def isManualInstaller(self):
        return False

    def isArchiveSupported(self, tree):
        try:
            for e in tree:
                if e.isDir() and e.name().lower() == 'fomod' and e.find('ModuleConfig.xml'):
                    return True
            dirs = [e for e in tree if e.isDir()]
            if len(dirs) == 1:
                f = dirs[0].find('fomod/ModuleConfig.xml')
                if f is not None:
                    return True
        except Exception:
            return False
        return self._is_update() is not None

    # NOTE: Is this download another version of a mod you have? Then the question "only what changed?" comes up.
    # More: docs/how-it-was-made/updating.md#is-it-an-update
    def _is_update(self):
        if self._update is False:
            self._update = None
            try:
                if not self._reinstall and SHARED.get('tool') is not None and str(self._org.pluginSetting(self.name(), 'ask_updates')).lower() not in ('false', '0'):
                    from . import updating
                    self._update = updating.find(self._org, self._archive)
            except Exception as e:
                crashlog.log('Error looking for the mod this updates', repr(e))
        return self._update

    def _install_update(self, name, tree, files):
        from . import updating
        tool = SHARED.get('tool')
        tdlg = getattr(tool, '_dialog', None)
        parent = tdlg if (tdlg is not None and tdlg.isVisible()) else self._parentWidget()
        got = updating.ask(self, self._update, files, self._archive, parent, tool)
        if got == 'mo2':
            return mobase.InstallResult.NOT_ATTEMPTED
        if got in ('done', 'cancel'):
            if got == 'done':
                SHARED['applied'] = self._update['mod']
                mark_download_installed(self._archive)
            return mobase.InstallResult.CANCELED
        _both, new_name, target = got
        while os.path.exists(os.path.join(self._org.modsPath(), new_name)):
            new_name += ' (2)'
        name.update(new_name, mobase.GuessQuality.USER)
        out, real = tree.createOrphanTree(), {n.lower(): e for n, e in files.items()}
        for tgt, src in target.items():
            if src.lower() in real:
                out.copy(real[src.lower()], tgt, mobase.IFileTree.InsertPolicy.REPLACE)
        return out

    def onInstallationStart(self, archive, reinstallation, current_mod):
        self._archive = archive
        self._reinstall = reinstallation
        self._current = current_mod
        self._pending = None
        self._update = False                            # not looked at yet

    # NOTE: Only now is the install really done, so only now are your choices saved in the mod's meta.ini.
    # More: docs/how-it-was-made/installer.md#remembering-your-choices
    def onInstallationEnd(self, result, new_mod):
        try:
            if result == mobase.InstallResult.SUCCESS and new_mod is not None and self._pending:
                rec = self._pending
                new_mod.setPluginSetting(engine.KEY, 'choices', json.dumps(rec, ensure_ascii=False))
                engine.act('write', os.path.join(new_mod.absolutePath(), 'meta.ini'),
                           f'Saved your installer choices ([Plugins] {engine.KEY}\\choices)')
                SHARED['records'][new_mod.name()] = rec
        except Exception as e:
            tool = SHARED.get('tool')
            if tool:
                tool._history.add(tr('Fomod & Config Manager Installer: could not save choices'), [str(e)])
        self._pending = None

    # ---------------------------------------------------------------- install
    # NOTE: If anything goes wrong in here, you see the error and can use MO2's own installer instead.
    # More: docs/how-it-was-made/installer.md#if-it-fails
    def install(self, name, tree, version, nexus_id):
        self._version = str(version or '')
        try:
            return self._install(name, tree)
        except Exception as e:
            import traceback
            msg = f'{e}\n\n{traceback.format_exc()[-1500:]}'
            tool = SHARED.get('tool')
            if tool:
                tool._history.add(tr('Fomod & Config Manager Installer error: {name}', name=name), [str(e)])
            r = QMessageBox.question(self._parentWidget(), tr('Fomod & Config Manager Installer'),
                                     tr("Fomod & Config Manager couldn't run this installer:\n{msg}\n\nUse MO2's normal installer instead?", msg=msg))
            if r == QMessageBox.StandardButton.Yes:
                return mobase.InstallResult.NOT_ATTEMPTED
            return mobase.InstallResult.FAILED

    # NOTE: The whole install from start to finish: read the installer, look up your last choices, show the
    # window, hand the files to MO2.
    # More: docs/how-it-was-made/installer.md#remembering-your-choices
    def _install(self, name, tree):
        files = walk_tree(tree)
        prefix, mc_path, info_path = find_fomod(files)
        if mc_path is None:
            return self._install_update(name, tree, files) if self._is_update() else mobase.InstallResult.NOT_ATTEMPTED
        want = [files[mc_path]] + ([files[info_path]] if info_path else [])
        paths = self._manager().extractFiles(want, True)
        engine.act('read', self._archive or str(name), 'Installer: read ModuleConfig.xml'
                   + (' + info.xml' if info_path else '') + f' (MO2 temp: {os.path.dirname(paths[0])})')
        with open(paths[0], 'rb') as f:
            raw = f.read()
        module = fm.parse(raw)
        info = {}
        if info_path and len(paths) > 1:
            with open(paths[1], 'rb') as f:
                info = fm.parse_info(f.read())
        names = list(files)

        # images, extracted in one go
        img_paths = {pl.image for st in module.steps for g in st.groups for pl in g.plugins if pl.image}
        if module.image:
            img_paths.add(module.image)
        lower = {p.lower(): p for p in files}
        img_entries, img_keys = [], []
        for ip in img_paths:
            real = lower.get((prefix + ip).lower()) or lower.get(ip.lower())
            if real:
                img_entries.append(files[real])
                img_keys.append(ip.lower())
        images = {}
        if img_entries:
            try:
                got = self._manager().extractFiles(img_entries, True)
                images = dict(zip(img_keys, got))
                engine.act('read', self._archive or str(name), f'Installer: read {len(got)} option images (MO2 temp)')
            except Exception:
                images = {}

        # plugin states / game info
        pl = self._org.pluginList()

        def plugin_state(n):
            try:
                st = pl.state(n.strip())     # some installers write names with a stray space
            except Exception:
                return 'Missing'
            if st == mobase.PluginState.ACTIVE:
                return 'Active'
            if st == mobase.PluginState.INACTIVE:
                return 'Inactive'
            return 'Missing'
        game = self._org.managedGame()
        try:
            gv = game.gameVersion()
        except Exception:
            gv = ''
        try:
            gdir = game.gameDirectory().absolutePath()
            skse = any(os.path.exists(os.path.join(gdir, x)) for x in ('skse64_loader.exe', 'sksevr_loader.exe',
                                                                        'skse_loader.exe'))
        except Exception:
            skse = True
        env = fm.Env(plugin_state, gv, skse)

        # previous choices: saved record, else worked out from the installed files
        previous, prev_source = {}, ''
        mod_name = self._current.name() if (self._reinstall and self._current is not None) else str(name)
        mods_path = self._org.modsPath()
        rec = SHARED['records'].get(mod_name)
        if rec is None and self._current is not None:
            try:
                raw_rec = self._current.pluginSetting(engine.KEY, 'choices', '')
                for old in engine.OLD_NAMES:
                    raw_rec = raw_rec or self._current.pluginSetting(old, 'choices', '')
                parsed = engine.parse_record(raw_rec) if raw_rec else None
                rec = parsed['rec'] if parsed else None
            except Exception:
                rec = None
        if rec is None:
            meta = engine.read_meta(os.path.join(mods_path, mod_name))
            rec = meta['choices']['rec'] if meta.get('choices') else None
        if rec is None and self._current is not None and os.path.isdir(os.path.join(mods_path, mod_name)):
            try:
                have = set()
                base = os.path.join(mods_path, mod_name)
                for r, ds, fs in os.walk(base):
                    for x in fs:
                        have.add(engine.norm(os.path.relpath(os.path.join(r, x), base)))
                rec, _ = engine.infer_record(raw, names, have)
            except Exception:
                rec = None
        own_before = {}
        if rec:
            previous = fm.previous_from_record(rec)
            own_before = fm.own_from_record(rec)
            prev_source = rec.get('source', '')
        session = fm.Session(module, env, previous, own_before)

        # baseline deps: plugins most options require (the installer's own main plugin)
        from collections import Counter
        allp = [p for st in module.steps for g in st.groups for p in g.plugins]
        freq = Counter(d.lower() for p in allp for d in set(p.file_deps()))
        baseline = {d for d, c in freq.items() if len(allp) >= 4 and c >= 0.6 * len(allp)}
        tool = SHARED.get('tool')
        ign = tool._store.ignores() if tool else []
        # masters read from the patch plugins inside the archive (Fomod & Config Manager's index)
        known_deps = {}
        if tool and self._archive and os.path.exists(self._archive):
            try:
                res = tool._scanner.cached(self._archive) or {}
                for o in res.get('options', []):
                    known_deps[(o['group'].lower(), o['option'].lower())] = o['deps']
            except Exception:
                pass

        def ignored(option, group):
            o, g = option.lower(), group.lower()
            return any(m == mod_name.lower() and opt in (o, '*', g) for m, opt, r in ign)

        # conflicts: which enabled mods already have these files
        ml = self._org.modList()
        try:
            order = [m for m in ml.allModsByProfilePriority()
                     if ml.state(m) & mobase.ModState.ACTIVE and not m.endswith('_separator') and m != mod_name]
        except Exception:
            order = []
        my_pos = len(order) + 1
        if self._reinstall:
            try:
                my_prio = ml.priority(mod_name)
                my_pos = sum(1 for m in order if ml.priority(m) < my_prio)
            except Exception:
                pass

        # file lists of the enabled mods: the ones the scanner remembers, the rest read once in the
        # background, so previews never touch the disk while you flip pages
        tool = SHARED.get('tool')
        scanner = getattr(tool, '_scanner', None)
        lists = {}
        ready = {'done': False}

        def build():
            for m in list(order):
                try:
                    lists[m] = scanner._files(mods_path, m) if scanner is not None else engine.walk_set(
                        os.path.join(mods_path, m))
                except Exception:
                    lists[m] = set()
            ready['done'] = True
        threading.Thread(target=build, daemon=True).start()

        def conflicts(targets):
            """None while the file lists are still being read."""
            if not ready['done']:
                return None
            want = [engine.norm(t) for t in targets]
            hits = {}
            for idx, m in enumerate(order):
                fs = lists.get(m) or ()
                n = sum(1 for t in want if t in fs)
                if n:
                    hits[(idx, m)] = n
            return [(m, n, idx < my_pos) for (idx, m), n in sorted(hits.items(), key=lambda kv: -kv[1])]

        def origin(d):
            try:
                return pl.origin(d.strip())
            except Exception:
                return ''

        from . import patcher
        prev_rec = rec
        from . import community
        ctx = {'origin': origin, 'name': str(name), 'page': community.page_of_download(self._archive)
               or community.page_of(engine.read_meta(os.path.join(mods_path, mod_name))['general']), 'names': names, 'prefix': prefix, 'images': images, 'baseline': baseline,
               'ignored': ignored, 'conflicts': conflicts, 'reinstall': self._reinstall,
               'prev_source': prev_source, 'auto': [], 'known_deps': known_deps,
               'active_names': lambda: active_names(self._org),
               'name_options': name_choices(name, module, self._archive or '')}
        # open on top of whatever window started it (the tool window, a message box, or MO2 itself),
        # so it can never end up hidden behind another window while it blocks the rest of MO2
        tdlg = getattr(SHARED.get('tool'), '_dialog', None)
        parent = tdlg if (tdlg is not None and tdlg.isVisible()) else self._parentWidget()
        dlg = InstallerDialog(parent, module, session, info, ctx)
        dlg.setWindowModality(Qt.WindowModality.ApplicationModal)

        def front():
            dlg.raise_()
            dlg.activateWindow()
        QTimer.singleShot(0, front)
        QTimer.singleShot(400, front)
        jump = SHARED.pop('jump_to', None)
        if jump:
            QTimer.singleShot(50, lambda: dlg.jump_to(*jump))
        res = dlg.exec()
        if res == InstallerDialog.USE_MO2:
            return mobase.InstallResult.NOT_ATTEMPTED
        if res != QDialog.DialogCode.Accepted:
            return mobase.InstallResult.CANCELED

        new_name = dlg.result_name
        if new_name and new_name != str(name):
            try:
                name.update(new_name, mobase.GuessQuality.USER)
            except Exception:
                pass

        # already installed: our own Swap / Merge / Rename instead of MO2's question
        target = mod_name if self._reinstall else (new_name or str(name))
        if tool and os.path.isdir(os.path.join(mods_path, target)):
            if target != mod_name:              # installing a download over a mod of the same name
                rec_t = SHARED['records'].get(target)
                if rec_t is None:
                    m_t = engine.read_meta(os.path.join(mods_path, target))
                    rec_t = (m_t.get('choices') or {}).get('rec')
                prev_rec = rec_t
            new_map = fm.expand(session.plan(), names, prefix)
            old_map = tool.old_plan(target, prev_rec, self._archive, module, names, prefix)
            remove = {k: v[1] for k, v in old_map.items() if k not in new_map} if old_map is not None else {}
            ex = ExistsDialog(parent, target, len(new_map), len(remove), old_map is not None, mods_path,
                              ctx.get('name_options', []))
            pick = ex.exec()
            if pick == ExistsDialog.RENAME:
                try:
                    name.update(ex.new_name.text().strip(), mobase.GuessQuality.USER)
                except Exception:
                    pass
                tool._history.add(tr('Install as a separate mod: {new_name}', new_name=ex.new_name.text().strip()),
                                  [tr('"{target}" is already installed and was left untouched.', target=target)])
            elif pick in (ExistsDialog.SWAP, ExistsDialog.MERGE):
                swap = pick == ExistsDialog.SWAP

                def fetch(srcs):
                    have = [x for x in srcs if x in files]
                    got = self._manager().extractFiles([files[x] for x in have], True) if have else []
                    return dict(zip(have, got))
                new_rec = session.record(os.path.basename(self._archive or ''))
                lines = [f'🎨 {g}: {", ".join(p) or tr("(none)")} → {", ".join(s) or tr("(none)")}'
                         for st, g, p, s in getattr(dlg, '_summary_changes', [])]
                ok = tool.swap_or_merge(target, new_map, remove if swap else {}, fetch, prev_rec, new_rec,
                                        tr('Swap') if swap else tr('Merge'), lines, parent=parent,
                                        archive=self._archive, version=getattr(self, '_version', ''), keep=ex.keep.isChecked())
                if ok:
                    SHARED['applied'] = target
                    mark_download_installed(self._archive)
                return mobase.InstallResult.CANCELED
            else:
                return mobase.InstallResult.CANCELED          # closed with X

        plan = session.plan()
        mapping = fm.expand(plan, names, prefix)
        out = tree.createOrphanTree()
        for key, (src, tgt) in mapping.items():
            e = files.get(src)
            if e is None:
                continue
            out.copy(e, tgt, mobase.IFileTree.InsertPolicy.REPLACE)
        rec = session.record(os.path.basename(self._archive or ''))
        self._pending = rec
        lines = [tr('{n} files from {n2} choice groups', n=len(mapping), n2=len(session.chosen()))]
        if ctx['auto']:
            lines.append(tr('Selected by "Select needed patches": ') + ', '.join(f'"{a}"' for a in ctx['auto']))
        for st, g, p, s in getattr(dlg, '_summary_changes', []):
            lines.append(f'🎨 {g}: {", ".join(p) or tr("(none)")} → {", ".join(s) or tr("(none)")}')
        SHARED['last'] = {'mod': new_name or str(name), 'lines': lines, 'record': rec}
        engine.act('write', os.path.join(self._org.modsPath(), new_name or str(name)),
                   f'Installer: MO2 installs {len(mapping)} files from {os.path.basename(self._archive or "")}')
        return out
