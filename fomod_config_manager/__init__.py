"""Fomod & Config Manager - an MO2 tool plugin.

Watches for FOMOD patch options that apply to mods/plugins you have, lets you
reinstall the right installer in one click, checks new installs, and writes a
readable history. See README.md.
"""
import datetime
import json
import re
import os
import shutil
import threading
import time
import traceback

import mobase
import html

from PyQt6.QtCore import QEvent, QObject, QPoint, QRectF, Qt, QTimer, QUrl
from PyQt6.QtGui import QBrush, QColor, QDesktopServices, QFont, QFontMetrics, QIcon, QPainter, QTextCharFormat, QTextCursor, QTextListFormat
from PyQt6.QtWidgets import (QAbstractButton, QAbstractItemView, QApplication, QCheckBox, QComboBox,
                             QButtonGroup, QDialog, QFrame, QGridLayout, QHBoxLayout, QHeaderView, QInputDialog, QLabel, QLineEdit,
                             QMenu, QMessageBox, QPushButton, QRadioButton, QScrollArea, QScrollBar, QSizePolicy, QSplitter, QStackedWidget, QStyle, QStyledItemDelegate,
                             QStyleOptionViewItem,
                             QTabBar, QTabWidget, QTextBrowser, QTreeView, QTreeWidget, QTreeWidgetItem,
                             QVBoxLayout, QWidget, QFileDialog)

from . import backups, crashcatch, crashlog
from . import detect
from . import engine
from . import entry
from .installer import SHARED, PatchWatchInstaller, wrap_tips
from . import editor as cfg_editor
from . import fomod as fm
from . import forms
from . import loaddrag
from . import loadorder
from . import patcher
from . import updates
from . import nexuskey
from . import look
from . import modnotes
from . import histview
from . import packed
from . import release
from . import memorypage
from . import getting
from . import ties
from . import lang
from .lang import tr

VERSION = (2, 2, 0)
# status -> (label, background, text colour, hover explanation)
STATUS_STYLE = {
    engine.STATUS_TODO: (tr('Needs patch'), '#d4a017', '#1a1400',
                         tr('Mods detected, but the patch isn\'t installed. Reinstall and select this option.')),
    engine.STATUS_WAIT: (tr('Not needed yet'), '#7d7d7d', '#ffffff',
                         tr('The mod this patch is for isn\'t installed or enabled. Nothing to do.')),
    engine.STATUS_DONE: (tr('Installed'), '#3c9a4a', '#ffffff', tr('Patch is installed. Nothing to do.')),
    engine.STATUS_ALT: (tr('Other option picked'), '#6a7f94', '#ffffff',
                        tr('Pick-one choice; you selected a different option. Fine as is.')),
    engine.STATUS_IGNORED: (tr('Skipped'), '#8a7f72', '#ffffff', tr('On your ignore list.')),
    engine.STATUS_INFO: (tr('Unclear'), '#c2185b', '#ffffff',
                         tr('Looks like a patch, but it only needs this mod\'s own plugins, or the mod it\'s for '
                            'can\'t be detected. See Why. Check yourself.')),
    engine.STATUS_CHOICE: (tr('Preference'), '#5d6d7e', '#ffffff',
                           tr('A personal choice (outfits, colours), not a patch. Listed for review only.')),
}
STATUS_STYLE[engine.STATUS_UNNEEDED] = (tr('○ Not needed'), '#8e6bbf', '#ffffff',
                                       tr('Installed, but the mod it patches isn\'t active, so you can untick it '
                                          '(reinstall).'))
STATUS_STYLE[engine.STATUS_SETTING] = (tr('Setting'), '#26a69a', '#ffffff',
                                      tr('Turns a feature of the mod on or off. Your choice, not a patch for another mod.'))
# only a label: a row that's STATUS_ALT because another pick already brings its patch
STATUS_STYLE['covered'] = (tr('Covered'), '#7a8b2f', '#ffffff', tr('Another option you installed already takes care of this patch '
                              '(see Why). Nothing to do.'))
# scan status -> the installer tag it stands for (right-click "This should be…")
STATUS_TAG = {engine.STATUS_TODO: 'need', engine.STATUS_WAIT: 'wait', engine.STATUS_DONE: 'patch',
              engine.STATUS_ALT: 'alt', engine.STATUS_IGNORED: 'skip', engine.STATUS_INFO: 'notpatch',
              engine.STATUS_CHOICE: 'look', engine.STATUS_UNNEEDED: 'unneeded',
              engine.STATUS_SETTING: 'setting'}
STATUS_ORDER = [engine.STATUS_TODO, engine.STATUS_UNNEEDED, engine.STATUS_WAIT, engine.STATUS_DONE, 'covered', engine.STATUS_ALT,
                engine.STATUS_IGNORED, engine.STATUS_SETTING, engine.STATUS_INFO, engine.STATUS_CHOICE]
STATUS_TEXT = {k: v[0] for k, v in STATUS_STYLE.items()}
MOD_UPTODATE = (tr('Patched'), '#3c9a4a', '#ffffff', tr('Nothing needed: every patch you can use is installed.'))
MOD_NOPATCH = (tr('No patch options'), '#6b6b6b', '#ffffff',
               tr('A FOMOD with only regular choices (textures, sizes, styles). Nothing to patch.'))


def shown_status(r):
    return 'covered' if r['status'] == engine.STATUS_ALT and r.get('covered_by') else r['status']


def status_chip(status, parent=None, button=False, style=None):
    label, bg, fg, tip = style or STATUS_STYLE.get(status, (status, '#444', '#fff', ''))
    w = QPushButton(label, parent) if button else QLabel(label, parent)
    w.setStyleSheet(f'background:{bg}; color:{fg}; border-radius:3px; padding:2px 8px; font-weight:bold;'
                    + (' border:none;' if button else ''))
    if not button:
        w.setAlignment(Qt.AlignmentFlag.AlignCenter)
    w.setToolTip(tip)
    return w

GOLD = 'border: 2px solid #d4a017; border-radius: 3px; font-weight: bold; padding: 1px 4px;'
BLUE = 'border: 2px dashed #4a90d9; border-radius: 3px; padding: 1px 4px;'


def _key(text):
    return ' '.join((text or '').replace('&', '').split()).lower()


class PatchWatch(mobase.IPluginTool):

    def __init__(self):
        super().__init__()
        self._org = None
        self._store = None
        self._scanner = None
        self._history = None
        self._dialog = None
        self._rows, self._problems, self._checks = [], [], []
        self._check_rows, self._check_label = [], tr('Not run yet')
        self._known_todo = set()
        self._busy = False
        self._ready = False
        self._fixed_notes = set()
        self._scan_thread = None
        self._scan_again = False
        self._waiters = []
        self._need_records = False
        self._dirty_mods = set()        # mods whose files must be re-read on the next scan
        self._full_next = False
        self._facts = {}                # mod -> check facts (cached until the mod changes)
        self._results_time = ''
        self._pending_plugins = {}

    # ------------------------------------------------------------- plugin identity
    def name(self):
        return engine.KEY

    def author(self):
        return 'Reiji_Kishigami & Claude'

    def description(self):
        return (tr('Finds FOMOD patch options for the mods you have, reinstalls them in one click, '
                   'checks new installs and keeps a readable history.'))

    def version(self):
        return mobase.VersionInfo(*VERSION, mobase.ReleaseType.FINAL)

    def settings(self):
        return [
            mobase.PluginSetting('data_folder', tr('Folder for cache.json and ignore.txt (blank = auto)'), ''),
            mobase.PluginSetting('history_file', tr('History file path (blank = auto)'), ''),
            mobase.PluginSetting('popup_on_change', tr('Open the window by itself when a new patch or a problem turns up (it says why at the top)'), True),
            mobase.PluginSetting('check_installs', tr('Check new installs (KID files, masters, DLL version)'), True),
            mobase.PluginSetting('find_edits', tr('Find config files you edited outside this plugin'), True),
            mobase.PluginSetting('make_backups', tr('Start with "Make a backup" ticked in every question that has it'), True),
            mobase.PluginSetting('language', tr('Language of this plugin: the name of a file in its lang folder, such as ru, or en for English '
                                             '(blank = the same as MO2)'), ''),
            mobase.PluginSetting('game_version', tr('Game version for DLL checks (blank = ask MO2)'), ''),
            mobase.PluginSetting('sevenzip_path', tr('7-Zip program (7z.exe) to read .7z/.rar downloads (blank = find it)'), ''),
            mobase.PluginSetting('loot_exe', tr('LOOT.exe for the Load order tab (blank = find it)'), ''),
            mobase.PluginSetting('external_editor', tr('Program for "Open in external program" (blank = Windows default app)'), ''),
            mobase.PluginSetting('content_icon', tr('Show an F badge in MO2\'s mod list (and a "Contains FOMOD" filter) '
                                    'for mods installed from a FOMOD'), True),
            mobase.PluginSetting('edited_icon', tr('Show a blue pencil in MO2\'s mod list (and a "Contains File Edited" '
                                    'filter) for mods with config files you edited'), True),
            # for everyone else the Content column stays the normal place until the Flags column is tried out
            mobase.PluginSetting('icons_in_flags', tr('Show those two in the Flags column (off = the Content column)'), nexuskey.offered()),
            mobase.PluginSetting('toolbar_button', tr('Show a button for this window on MO2\'s top bar'), True),
            mobase.PluginSetting('crash_catcher', tr('Tell me at the next start if this plugin crashed MO2'), True),
            mobase.PluginSetting('bodyslide_exe', tr('MO2 executable to start for "Open BodySlide" (blank = first one named BodySlide)'), ''),
        ]

    def displayName(self):
        return 'Fomod & Config Manager'

    def tooltip(self):
        return tr('Needed patches highlighted, one-click reinstall, install checks and history')

    def icon(self):
        return entry.icon()

    # ------------------------------------------------------------- setup
    def _setting(self, key):
        v = self._org.pluginSetting(self.name(), key)
        if v in (None, ''):
            try:
                for name in engine.OLD_NAMES:                         # settings saved before a rename
                    old = self._org.pluginSetting(name, key)
                    if old not in (None, ''):
                        return old
            except Exception:
                pass
        return v

    def _paths(self, data_setting=None, hist_setting=None):
        """Plugin data folder + history file: the Paths-tab settings, else the defaults."""
        if data_setting is None:
            data_setting = self._setting('data_folder')
        if hist_setting is None:
            hist_setting = self._setting('history_file')
        base = self._org.basePath()
        parent = os.path.dirname(base)
        project = os.path.dirname(parent) if os.path.basename(parent).lower() == 'instances' else base
        data = data_setting or os.path.join(project, 'tools', engine.KEY)
        if os.path.normcase(project) == os.path.normcase(base):
            data = data_setting or os.path.join(base, engine.KEY)
        inst = os.path.basename(base)
        hist = hist_setting or os.path.join(project, f'{engine.KEY} History - {inst}.md')
        return data, hist, inst

    # NOTE: The plugin had other names before. This moves the files from under those names, once.
    # More: docs/how-it-was-made/paths.md#what-went-wrong-first
    def _migrate(self, data, hist, project, inst):
        """One-time move from older names (FOMOD Manager, Patch Watch): data files, history, activity log."""
        moved = []
        keep = ('cache.json', 'ignore.txt', 'backups')
        for old in engine.OLD_NAMES:
            old_data = os.path.join(os.path.dirname(data), old)
            if os.path.isdir(old_data) and os.path.normcase(old_data) != os.path.normcase(data):
                os.makedirs(data, exist_ok=True)
                for n in os.listdir(old_data):
                    if n in keep or (n.startswith(('results - ', 'ui - ')) and n.endswith('.json')):
                        src, dst = os.path.join(old_data, n), os.path.join(data, n)
                        if not os.path.exists(dst):
                            shutil.move(src, dst)
                            moved.append((src, dst))
                try:
                    os.rmdir(old_data)          # only removes the old folder if nothing else is left in it
                except OSError:
                    pass
            for kind in ('History', 'Activity'):
                new = hist if kind == 'History' else os.path.join(project, f'{engine.KEY} Activity - {inst}.md')
                src = os.path.join(os.path.dirname(new), f'{old} {kind} - {inst}.md')
                if os.path.exists(src) and not os.path.exists(new):
                    with open(src, encoding='utf-8') as f:
                        txt = f.read()
                    txt = txt.replace(f'# {old} {kind}', f'# {engine.NAME} {kind}', 1)
                    with open(new, 'w', encoding='utf-8') as f:
                        f.write(txt)
                    os.remove(src)
                    moved.append((src, new))
        # a short-lived build kept everything in <instance>\Fomod and Config Manager\: bring it back
        inst_dir = os.path.join(self._org.basePath(), engine.KEY) if self._org else ''
        if inst_dir and os.path.isdir(inst_dir) and os.path.normcase(os.path.abspath(inst_dir)) != os.path.normcase(os.path.abspath(data)):
            back = {f'results - {inst}.json': os.path.join(data, f'results - {inst}.json'),
                    f'ui - {inst}.json': os.path.join(data, f'ui - {inst}.json'),
                    f'History - {inst}.md': hist,
                    f'Activity - {inst}.md': os.path.join(project, f'{engine.KEY} Activity - {inst}.md'),
                    'cache.json': os.path.join(data, 'cache.json'),
                    'ignore.txt': os.path.join(data, 'ignore.txt'),
                    'backups': os.path.join(data, 'backups')}
            for n, dst in back.items():
                src = os.path.join(inst_dir, n)
                if not os.path.exists(src):
                    continue
                if not os.path.exists(dst):
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.move(src, dst)
                    moved.append((src, dst))
                elif n in ('cache.json', 'ignore.txt') or (n.endswith('.md') and os.path.getmtime(src) <= os.path.getmtime(dst)):
                    os.remove(src)                # an extra copy of a file that's still in place
                elif n.endswith('.md') or n.endswith('.json'):
                    os.replace(src, dst)          # the newer copy wins
                    moved.append((src, dst))
            try:
                os.rmdir(inst_dir)
            except OSError:
                pass
        return moved

    def init(self, organizer):
        self._org = organizer
        data, hist, inst = self._paths()
        project = os.path.dirname(hist)
        try:
            moved = self._migrate(data, hist, project, inst)
        except Exception as e:
            moved = [('error', str(e))]
        try:
            got = cfg_editor.move_old_folder(data)
            moved += [got] if got else []
        except OSError as e:
            moved.append(('error', tr('Config history is still in "{old_folder}": {e}', old_folder=cfg_editor.OLD_FOLDER, e=e)))
        self._data_dir = data
        cfg_editor.INSTANCE[0] = inst
        backups.STARTS[0] = lambda: self._on(backups.SETTING)
        crashlog.install(data, self._show_error)
        self._crash = None
        if self._on('crash_catcher'):
            self._crash = crashcatch.last_crash(data, inst, os.path.join(self._org.basePath(), 'crashDumps'))
            crashcatch.start(data, inst)
        self._activity = engine.Activity(os.path.join(project, f'{engine.KEY} Activity - {inst}.md'), inst)
        engine.ACTIVITY = self._activity
        for src, dst in moved:
            engine.act('move', dst, f'Moved here (was {src})')
        self._store = engine.Store(data)
        self._store.community                           # now, while it's still clear if this is the first start ever
        self._changes = patcher.Changes(data)
        engine.SEVENZIP = (self._setting('sevenzip_path') or '').strip()
        self._scanner = engine.Scanner(self._store)
        self._history = engine.History(hist, inst)
        if moved:
            self._history.add(tr('Renamed to {name}', name=engine.NAME),
                              [tr('Moved {s} → {d}', s=os.path.basename(s_), d=d) for s_, d in moved])
        self._configs = engine.ConfigIndex()
        self._form_scan = forms.Scan()
        self._config_rows = []
        self._scanner.records = SHARED['records']
        SHARED['tool'] = self
        self._results_path = os.path.join(data, f'results - {inst}.json')
        self._ui_path = os.path.join(data, f'ui - {inst}.json')
        self.edits = detect.State(os.path.join(data, f'edited files - {inst}.json'))
        self.form_log = forms.Log(data, inst)
        self.orders, self.locks = loadorder.Orders(data, inst), loadorder.Locks(data, inst)
        self.ties = ties.Ties(os.path.join(data, 'plugin ties.json'))
        self.answers = updates.Answers(data, inst)
        try:
            self.load_rules = loadorder.Rules(organizer.basePath(), organizer.managedGame().gameName())
        except Exception:
            self.load_rules = loadorder.Rules(organizer.basePath())
        try:
            with open(self._ui_path, encoding='utf-8') as f:
                UI_STATE.update(json.load(f))
            engine.act('read', self._ui_path, 'Loaded window layout (column widths)')
        except Exception:
            pass
        UI_SAVE[0] = self._save_ui
        self._load_results()
        try:
            organizer.modList().onModRemoved(lambda name: self._dirty_mods.add(name))
        except Exception:
            pass
        organizer.modList().onModInstalled(self._on_mod_installed)
        organizer.pluginList().onPluginStateChanged(self._on_plugin_state)
        try:
            organizer.pluginList().onPluginMoved(lambda *_a: self._on_order())
            organizer.pluginList().onRefreshed(self._on_order)
        except Exception:
            pass
        organizer.onUserInterfaceInitialized(lambda w: QTimer.singleShot(1500, self._initial_scan))
        organizer.onUserInterfaceInitialized(lambda w: QTimer.singleShot(0, lambda: entry.attach(w, self)))
        if self._crash:
            organizer.onUserInterfaceInitialized(lambda w: QTimer.singleShot(800, lambda: self._show_crash(w)))
        try:
            from . import content
            self._content = content.register(self)
        except Exception:
            self._content = None
        self.getter = getting.Getter(self, self._say_updates, self._new_downloads)
        return True

    def _say_updates(self, text):
        if self._dialog is not None:
            self._dialog.say_updates(text)

    def _new_downloads(self):
        """A download finished, or an update is installed: the Updates page looks at your downloads again."""
        d = self._dialog
        if d is None:
            return
        if d.isVisible() and d.tabs.currentIndex() == d.TAB_UPDATES:
            d.updates_scan()
        else:
            d._stale.add(d.TAB_UPDATES)

    def install_update(self, path, mod):
        """MO2 installs it. The question about what changed, or the installer, comes by itself."""
        self._org.installMod(path, mod)
        SHARED.pop('applied', None)

    def _show_crash(self, window):
        """MO2 crashed last time, and it points at this plugin: say so, once."""
        self._crash_window = crashcatch.CrashDialog(self, self._crash, window)
        self._crash_window.show()
        engine.act('open', 'Crash message', 'MO2 crashed last time, probably because of this plugin')

    def _show_error(self):
        """Something broke that nothing caught: say so in the window instead of failing silently."""
        if self._dialog is not None:
            self._dialog.status.setText(tr('<b style="color:#e06c6c">⚠ Something went wrong.</b> It\'s in the crash log: '
                                           'press "Report an issue…" to send it with your report.'))

    def _game_version(self):
        v = self._setting('game_version')
        if v:
            return v
        try:
            return self._org.managedGame().gameVersion() or '1.6.1170'
        except Exception:
            return '1.6.1170'

    # NOTE: Asks MO2 for your mods and plugins. It has to happen in the main program, and it's quick.
    # More: docs/how-it-was-made/speed.md#in-the-background
    def _context(self):
        ml, pl = self._org.modList(), self._org.pluginList()
        mods = list(ml.allModsByProfilePriority())
        enabled = [m for m in mods if ml.state(m) & mobase.ModState.ACTIVE]
        plugins = list(pl.pluginNames())
        active = [p for p in plugins if pl.state(p) == mobase.PluginState.ACTIVE]
        origin = {p: pl.origin(p) for p in plugins}
        return engine.Context(self._org.basePath(), self._org.modsPath(), self._org.downloadsPath(),
                              mods, enabled, plugins, active, origin, self._game_version())

    def _todo_set(self):
        return {(r['installer'], r['group'], r['option']) for r in self._rows
                if r['status'] == engine.STATUS_TODO}

    # NOTE: Runs a slow job beside MO2, then hands the result back to the window.
    # More: docs/how-it-was-made/speed.md#in-the-background
    def run_bg(self, fn, then):
        """Run fn() in a background thread; then(result) on the UI thread."""
        box = {}

        def work():
            try:
                box['res'] = fn()
            except Exception:
                box['err'] = traceback.format_exc()
                crashlog.log('Error in the background', box['err'])
        t = threading.Thread(target=work, daemon=True)
        t.start()

        def poll():
            if t.is_alive():
                QTimer.singleShot(250, poll)
                return
            if 'err' in box:
                self._history.add(tr('Fomod & Config Manager error'), [box['err'][-800:]])
                then(None)
            else:
                then(box['res'])
        QTimer.singleShot(250, poll)

    def _save_ui(self):
        """Column widths you dragged: saved a second after you stop, so it isn't written on every pixel."""
        if getattr(self, '_ui_timer', None) is None:
            self._ui_timer = QTimer()
            self._ui_timer.setSingleShot(True)
            self._ui_timer.timeout.connect(self._write_ui)
        self._ui_timer.start(1000)

    def _write_ui(self):
        try:
            with open(self._ui_path, 'w', encoding='utf-8') as f:
                json.dump(UI_STATE, f, indent=1)
            engine.act('write', self._ui_path, 'Saved window layout (column widths you set)')
        except Exception:
            pass

    def _save_results(self):
        """Save the last results so the window opens instantly next time MO2 starts."""
        c = getattr(self, '_content', None)
        if c is not None and c._fomod is not None:          # newly found FOMOD mods get their F badge
            new = {m for m in (getattr(self._scanner, 'fomods', None) or {}) if m.lower() not in c._fomod}
            if new:
                c.reset()
                for m in new:
                    try:
                        mi = self._org.modList().getMod(m)
                        if mi is not None:
                            self._org.modDataChanged(mi)
                    except Exception:
                        pass
        try:
            data = {'saved': self._results_time, 'date': __import__('datetime').date.today().isoformat(),
                    'rows': self._rows, 'problems': self._problems,
                    'fomods': getattr(self._scanner, 'fomods', {}),
                    'prefs': getattr(self._scanner, 'prefs', {}),
                    'check_rows': self._check_rows, 'check_label': self._check_label}
            packed.write(self._results_path, packed.dumps(data, 1, list))
            engine.act('write', self._results_path, f'Saved results ({len(self._rows)} patch options) '
                                                     'so the window opens instantly next start')
        except Exception as e:
            self._history.add(tr('Fomod & Config Manager: could not save results'), [str(e)])

    # NOTE: Shows the results from last time, until the new scan is done.
    # More: docs/how-it-was-made/speed.md#in-the-background
    def _load_results(self):
        try:
            d = packed.read(self._results_path)
        except Exception:
            return
        self._rows = d.get('rows', [])
        self._problems = [tuple(x) for x in d.get('problems', [])]
        self._scanner.fomods = d.get('fomods', {})
        self._scanner.prefs = d.get('prefs', {})
        self._check_rows = d.get('check_rows', [])
        self._check_label = d.get('check_label', tr('Not run yet'))
        self._results_time = tr('{saved} (last session)', saved=d.get("saved", "?"))
        engine.act('read', self._results_path, 'Loaded last results (shown until the background scan finishes)')

    def build_configs(self, then):
        """Config file index (background thread). Re-uses the remembered mod file lists."""
        ctx = self._context()
        try:
            ow = self._org.overwritePath()
        except Exception:
            ow = None

        def work():
            rows = self._configs.build(ctx, self._scanner, ow)
            engine.act('read', ctx.mods_path, f'Config files: indexed {len(rows)} settings files '
                                              '(distributor .ini files read for plugin names)')
            return rows

        def done(rows):
            if rows is not None:
                self._config_rows = rows
            then()
        self.run_bg(work, done)

    def storage_rows(self):
        """Every place Fomod & Config Manager reads or writes."""
        import tempfile
        data = self._data_dir
        base = self._org.basePath()

        def size(p):
            try:
                if os.path.isdir(p):           # top level only: never walk a big folder on the UI thread
                    n = len(os.listdir(p))
                    return tr('{n} item{s}', n=n, s="s" * (n != 1))
                b = os.path.getsize(p)
                return tr('{n:.1f} MB', n=b / 1048576) if b > 1048576 else tr('{n} KB', n=max(1, b // 1024))
            except OSError:
                return '—'
        n_rec = len(SHARED['records']) or sum(1 for m in (getattr(self._scanner, 'fomods', {}) or {}))
        try:
            ow = self._org.overwritePath()
        except Exception:
            ow = os.path.join(base, 'overwrite')
        rows = [
            (tr('Installer index (cache)'), self._store.cache_path, tr('read / write'),
             tr('What every FOMOD download contains (options, file lists, plugin masters). Safe to delete: rebuilt.')),
            (tr('Saved results'), self._results_path, tr('read / write'),
             tr('Last scan results, so the window opens instantly at MO2 start.')),
            (tr('Ignore list'), self._store.ignore_path, tr('read / write'), tr('Options you chose to skip.')),
            (tr('Window layout & favourites'), self._ui_path, tr('read / write'),
             tr('Column widths you set by dragging, and your favourite mods in Config files.')),
            (tr('History'), self._history.path, 'write', tr('Readable log of installs, choices, patches, edits.')),
            (tr('Activity log'), self._activity.path, 'write', tr('Every file read/write/move/backup (this list below).')),
            (tr('Crash log'), crashlog.path(), 'write', tr('Errors in this plugin, newest first (the last 40).')),
            (tr('Crash record'), crashcatch.path(), tr('read / write'),
             tr('What you clicked in this plugin since MO2 started, and what was running if MO2 crashed. Started over at every start.')),
            ('Config Changes', os.path.join(data, cfg_editor.FOLDER), 'write',
             tr('A copy of each config file before every save or restore, and "your copy" of each file you edited.')),
            (tr('Edited files check'), self.edits.path, tr('read / write'),
             tr('Which config files were compared with their mod\'s download, and the ones you said aren\'t your edit.')),
            ('Converted plugins', self.form_log.root, 'write',
             tr('Form 43 converter: the original of every plugin you converted, and a report of what was changed.')),
            (tr('Converted plugins list'), self.form_log.path, tr('read / write'), tr('Which plugins you converted, so they stay in the Form 43 converter.')),
            (tr('What locked plugins are tied to'), self.ties.path, tr('read / write'), tr('Which plugins change the same things as the ones you locked, so they don\'t have to be read again')),
            (tr('Locked plugins'), self.locks.path, tr('read / write'), tr('The plugins you locked on the Load order page, for each profile')),
            (tr('Saved load orders'), self.orders.path, tr('read / write'),
             tr('Load order tab: your orders from before each sort, and the first one of each day it changed.')),
            (tr('What Nexus said'), self.answers.path, tr('read / write'),
             tr('Updates tab: whether each file you have is still current on Nexus, when it was asked, and what you chose to leave as it is.')),
            (tr('Patch backups'), self._changes.root, 'write',
             tr('Patch-only changes per mod (changes.json) and the files they replaced or removed, for Revert change.')),
            (tr('Saved choices'), os.path.join(self._org.modsPath(), '<mod>', 'meta.ini'), tr('read / write'),
             tr("[Plugins] {key}\\choices in each FOMOD mod's meta.ini (~{n_rec} mods). Written through MO2.", key=engine.KEY, n_rec=n_rec)),
            (tr('Downloads'), self._org.downloadsPath(), tr('read only'), tr('Installers are read, never changed.')),
            (tr('Mod folders'), self._org.modsPath(), tr('read; write on KID fixes & config edits'),
             tr('Scanned for installed files; written only by Fix buttons and the config editor.')),
            ('Overwrite', ow, tr('read; write on config edits'), tr('Config files here are listed and editable.')),
            (tr('Temporary files'), tempfile.gettempdir(), tr('write / delete'),
             tr('pw_* folders: plugin files unpacked to read their masters, deleted right after. '
                'The installer uses MO2\'s own temp folder.')),
            (tr('MO2 settings'), os.path.join(base, 'ModOrganizer.ini'), tr('read (MO2 writes)'),
             tr('[Plugins] {key} / {key} Installer settings (Settings → Plugins).', key=engine.KEY)),
            (tr('Plugin files'), os.path.dirname(os.path.abspath(__file__)), tr('read by MO2'), tr('This plugin\'s code.')),
        ]
        out = []
        for what, loc, access, why in rows:
            probe = os.path.dirname(os.path.dirname(loc)) if '<mod>' in loc else loc
            r, w = self._activity.last(probe)
            sz = tr('{n_rec} mods', n_rec=n_rec) if '<mod>' in loc else ('—' if what == tr('Temporary files') else size(loc))
            out.append((what, loc, access, r or '—', w or '—', sz,
                        why, probe))
        return out

    # ------------------------------------------------------------- paths (Paths tab)
    # NOTE: Asks MO2 where its folders are, so any setup works.
    # More: docs/how-it-was-made/paths.md#asking-instead-of-guessing
    def mo2_paths(self):
        """Folders MO2 itself reports: (label, path, what it's used for)."""
        org = self._org
        out = [(tr('MO2 instance'), org.basePath(), tr('Where ModOrganizer.ini lives. Plugin settings are saved there.')),
               (tr('Mods'), org.modsPath(), tr('Scanned for installed files and saved choices (meta.ini).')),
               (tr('Downloads'), org.downloadsPath(), tr('FOMOD installers are read from here, never changed.')),
               ('Overwrite', getattr(org, 'overwritePath', lambda: os.path.join(org.basePath(), 'overwrite'))(),
                tr('Config files here are listed and editable.'))]
        try:
            out.append((tr('Profile'), org.profilePath(), tr('Active mod list and plugin list.')))
        except Exception:
            pass
        try:
            g = org.managedGame()
            out.append((tr('Game'), g.gameDirectory().absolutePath(), tr('The game folder MO2 runs.')))
            out.append((tr('Game Data'), g.dataDirectory().absolutePath(),
                        tr('Base game and Creation Club plugins are read from here.')))
        except Exception:
            pass
        return out

    def mo2_executables(self):
        """Titles of the executables set up in MO2 (Executables → Edit)."""
        titles = []
        try:
            ini = os.path.join(self._org.basePath(), 'ModOrganizer.ini')
            for line in open(ini, encoding='utf-8', errors='ignore'):
                m = re.match(r'\d+\\title=(.*)', line.strip())
                if m:
                    titles.append(m.group(1).strip().strip('"'))
        except Exception:
            pass
        return titles

    def sevenzip(self):
        """(path in use or '', 'setting' | 'found' | '')"""
        p = (self._setting('sevenzip_path') or '').strip()
        if p and os.path.isfile(p):
            return p, 'setting'
        for kind, exe in engine.find_extractors():
            if kind == '7z':
                return exe, 'found'
        return '', ''

    def open_external(self, path, parent=None):
        """Back the file up, then open it in the chosen program (or the Windows default app)."""
        if not path or not os.path.isfile(path):
            return False
        mods = self._org.modsPath()
        rel = os.path.relpath(path, mods).replace('\\', '/')
        mod, rel = (rel.split('/', 1) + [''])[:2] if not rel.startswith('..') else ('Other', os.path.basename(path))
        try:
            r2 = os.path.relpath(path, self._org.overwritePath()).replace('\\', '/')
            if mod == 'Other' and not r2.startswith('..'):
                mod, rel = 'Overwrite', r2
        except Exception:
            pass
        try:
            if os.path.getsize(path) <= 50 * 1024 * 1024:
                bk = cfg_editor.Backups(self._data_dir, mod, rel)
                if mod != 'Other' and path.lower().endswith(engine.CONFIG_EXTS) and bk.master_state(path) in ('none', 'same'):
                    import time
                    bk.set_master(path, mod, rel, external=time.time())     # what you save there becomes your copy
                bk.add(path, 'Before opening in an external program')
                self.refresh_edited([mod])
        except Exception:
            pass
        prog = (self._setting('external_editor') or '').strip()
        try:
            if prog and os.path.isfile(prog):
                import subprocess
                subprocess.Popen([prog, path], close_fds=True)
            elif hasattr(os, 'startfile'):
                os.startfile(path)
            else:
                return False
        except Exception as e:
            QMessageBox.warning(parent, tr('Open in external program'), tr("Couldn't open it:\n{e}", e=e))
            return False
        engine.act('open', path, f'Opened in {os.path.basename(prog) if prog else "the default app"} (backed up first)')
        self._history.add(tr('Opened a file in an external program'),
                          [tr('{mod}: {rel} → {prog} (backup kept in Config Changes)', mod=mod, rel=rel, prog=prog or tr("Windows default app"))])
        return True

    def default_paths(self):
        return self._paths('', '')

    def set_tool_paths(self, sevenzip, bodyslide, editor=None):
        self._org.setPluginSetting(self.name(), 'sevenzip_path', sevenzip or '')
        self._org.setPluginSetting(self.name(), 'bodyslide_exe', bodyslide or '')
        if editor is not None:
            self._org.setPluginSetting(self.name(), 'external_editor', editor or '')
        engine.SEVENZIP = sevenzip or ''
        self._scanner.extractors = engine.find_extractors()
        engine.act('write', os.path.join(self._org.basePath(), 'ModOrganizer.ini'),
                   f'Tool paths saved (7-Zip: {sevenzip or "auto"}, BodySlide: {bodyslide or "auto"})')

    # NOTE: Moves the plugin's files to another folder. A file that's already there is never overwritten.
    # More: docs/how-it-was-made/paths.md#moving-the-files
    def set_paths(self, data_setting, hist_setting, move):
        """Change where the plugin keeps its own files. '' = default. move=True carries the files over.
        Returns a list of lines describing what happened."""
        old_data, old_hist, inst = self._paths()
        old_act = self._activity.path
        self._org.setPluginSetting(self.name(), 'data_folder', data_setting or '')
        self._org.setPluginSetting(self.name(), 'history_file', hist_setting or '')
        data, hist, inst = self._paths()
        act_path = os.path.join(os.path.dirname(hist), os.path.basename(old_act))
        done = []
        os.makedirs(data, exist_ok=True)
        os.makedirs(os.path.dirname(hist), exist_ok=True)
        if move:
            pairs = []
            if os.path.normcase(os.path.abspath(old_data)) != os.path.normcase(os.path.abspath(data)):
                for n in ('cache.json', 'ignore.txt', cfg_editor.FOLDER, 'patch backups', 'crash log.txt', f'results - {inst}.json', f'ui - {inst}.json',
                          f'edited files - {inst}.json', f'load orders - {inst}.json', f'locked plugins - {inst}.json', f'updates - {inst}.json', f'converted plugins - {inst}.json', 'Converted plugins'):
                    pairs.append((os.path.join(old_data, n), os.path.join(data, n)))
            pairs += [(old_hist, hist), (old_act, act_path)]
            for src, dst in pairs:
                if os.path.normcase(os.path.abspath(src)) == os.path.normcase(os.path.abspath(dst)):
                    continue
                if os.path.exists(src) and not os.path.exists(dst):
                    shutil.move(src, dst)
                    done.append(tr('Moved {src} → {dst}', src=src, dst=dst))
                elif os.path.exists(src):
                    done.append(tr('Kept {dst} (already there); {src} left where it was', dst=dst, src=src))
        cache = self._store.cache
        self._data_dir = data
        crashlog.set_dir(data)
        if crashcatch.path():
            crashcatch.stop(remove=True)
            crashcatch.start(data, inst)
        chosen, self._store = self._store.community.d, engine.Store(data)
        if not os.path.exists(self._store.community.path):
            self._store.community.d = chosen
            self._store.community._read()
        self._changes = patcher.Changes(data)
        if not self._store.cache:
            self._store.cache = cache            # nothing at the new place yet: keep what's in memory
        self._scanner.store = self._store
        self._results_path = os.path.join(data, f'results - {inst}.json')
        self._ui_path = os.path.join(data, f'ui - {inst}.json')
        self.edits = detect.State(os.path.join(data, f'edited files - {inst}.json'))
        self.form_log = forms.Log(data, inst)
        self.orders, self.locks = loadorder.Orders(data, inst), loadorder.Locks(data, inst)
        self.ties = ties.Ties(os.path.join(data, 'plugin ties.json'))
        self.answers = updates.Answers(data, inst)
        self._history.path = hist
        self._activity.path = act_path
        self._save_results()
        self._write_ui()
        engine.act('write', os.path.join(self._org.basePath(), 'ModOrganizer.ini'),
                   f'Paths saved: data folder {data}, history {hist}')
        self._history.add(tr('Changed where the plugin keeps its files'),
                          [tr('Data folder: {old_data} → {data}', old_data=old_data, data=data), tr('History file: {old_hist} → {hist}', old_hist=old_hist, hist=hist)] + done)
        return done

    def open_bodyslide(self, hint=''):
        """Start BodySlide through MO2 (so it sees your mods). The name to look for goes to the clipboard."""
        if hint:
            QApplication.clipboard().setText(hint)
        title, binary = None, None
        try:
            ini = os.path.join(self._org.basePath(), 'ModOrganizer.ini')
            cur = {}
            for line in open(ini, encoding='utf-8', errors='ignore'):
                m = re.match(r'(\d+)\\(title|binary)=(.*)', line.strip())
                if m:
                    cur.setdefault(m.group(1), {})[m.group(2)] = m.group(3).strip().strip('"')
            engine.act('read', ini, 'Looked up the BodySlide executable')
            want = (self._setting('bodyslide_exe') or '').strip()
            for e in cur.values():
                t = e.get('title', '')
                if (t == want) if want else ('bodyslide' in t.lower() and 'outfit' not in t.lower()):
                    title, binary = t, e.get('binary')
                    break
        except Exception:
            pass
        if not title:
            QMessageBox.information(self._parentWidget(), 'Fomod & Config Manager',
                                    tr('BodySlide isn\'t set up as an MO2 executable (Executables → Edit). '
                                       'Add it there, then try again.'))
            return
        try:
            self._org.startApplication(title)
        except Exception:
            try:
                self._org.startApplication(binary)
            except Exception as e:
                QMessageBox.warning(self._parentWidget(), 'Fomod & Config Manager', tr("Couldn't start BodySlide:\n{e}", e=e))
                return
        engine.act('read', binary or title, f'Started BodySlide through MO2' + (f' (clipboard: "{hint}")' if hint else ''))

    def scanning(self):
        return self._scan_thread is not None

    def finder(self):
        """Names the mod behind a missing plugin (see finder.py). Rebuilt when your mods or downloads changed."""
        from . import finder
        key = (getattr(self, '_gen', 0), len(self._store.cache))
        if getattr(self, '_finder_key', None) != key:
            ctx = self._context()
            try:
                game = self._org.managedGame().gameName()
            except Exception:
                game = 'Skyrim Special Edition'
            self._finder = finder.Finder(self._org.basePath(), self._org.modsPath(), self._store.cache, game, ctx.enabled_mods)
            self._finder_key = key
            if self._finder.loot:
                engine.act('read', self._finder.loot, 'LOOT\'s list: which mod a plugin belongs to')
        return self._finder

    def _rescan_async(self, then=None, full=False, changed=()):
        """Scan in a background thread so MO2 never freezes. then(todo set) runs on the UI thread after.
        Only mods in `changed` (plus any marked dirty) have their files re-read; full=True re-reads everything."""
        self._waiters.append(then)
        self._dirty_mods.update(changed)
        self._full_next = self._full_next or full
        if self._scan_thread is not None:
            self._scan_again = True
            return
        self._start_scan()

    # NOTE: The slow part of a scan runs beside MO2, so MO2 doesn't freeze.
    # More: docs/how-it-was-made/speed.md#in-the-background
    def _start_scan(self):
        ctx = self._context()           # MO2 API: read on the UI thread
        if self._full_next:
            self._scanner.forget()
            self._facts.clear()
        else:
            for m in self._dirty_mods:
                self._scanner.forget(m)
                self._facts.pop(m, None)
        self._full_next = False
        self._dirty_mods = set()
        box = {}
        want_records = self._need_records

        def work():
            try:
                box['res'] = self._scanner.scan(ctx)
                if want_records:
                    box['recs'] = self._compute_records(ctx)
                    self._scanner.save_if_dirty()
            except Exception:
                box['err'] = traceback.format_exc()
                crashlog.log('Error in the background', box['err'])

        t = threading.Thread(target=work, name='PatchWatchScan', daemon=True)
        self._scan_thread = t
        if self._dialog is not None:
            self._dialog.show_scanning(True)
        t.start()
        QTimer.singleShot(250, lambda: self._poll_scan(t, box))

    def _poll_scan(self, t, box):
        if t.is_alive():
            QTimer.singleShot(250, lambda: self._poll_scan(t, box))
            return
        self._scan_thread = None
        if 'err' in box:
            self._history.add(tr('Fomod & Config Manager error during scan'), [box['err'][-800:]])
        else:
            self._rows, self._problems = box['res']
            self._gen = getattr(self, '_gen', 0) + 1
            import datetime
            self._results_time = datetime.datetime.now().strftime('%H:%M')
            self._save_results()
            if 'recs' in box:
                self._need_records = False
                try:
                    self._write_records(box['recs'])
                except Exception as e:
                    self._history.add(tr('Fomod & Config Manager error saving choices'), [str(e)])
        if self._scan_again:
            self._scan_again = False
            self._start_scan()
            return
        try:
            self.orders.daily(loadorder.names(self._org), self.profile_name())
        except Exception:
            pass                                        # an MO2 that doesn't tell the order
        waiters, self._waiters = self._waiters, []
        todo = self._todo_set()
        for w in waiters:
            if w is None:
                continue
            try:
                w(todo)
            except Exception:
                self._history.add(tr('Fomod & Config Manager error'), [traceback.format_exc()[-800:]])
        if self._dialog is not None:
            self._dialog.show_scanning(False)
            if self._dialog.isVisible():
                self._dialog.refresh()
        if 'err' not in box:
            QTimer.singleShot(500, self._start_resolve)

    # ------------------------------------------------------------- settle "can't tell" by file contents
    def _resolve_candidates(self):
        """Mods whose earlier choices are partly unknown, not tried since their files or download changed."""
        out = []
        tried = self._store.cache.setdefault('__resolve__', {})
        mods_path = self._org.modsPath()
        for mod, arch in list((getattr(self._scanner, 'fomods', {}) or {}).items()):
            if not arch or not os.path.exists(arch):
                continue
            rec = SHARED['records'].get(mod)
            if rec is None:
                meta = engine.read_meta(os.path.join(mods_path, mod))
                rec = (meta.get('choices') or {}).get('rec')
            unknown = {g['group'].lower() for g in getattr(self._scanner, 'prefs', {}).get(mod, [])
                       if g.get('how') == 'unknown'}
            if not rec or not (patcher.has_unsure(rec) or unknown):
                continue
            sig = f'{os.path.basename(arch)}|{os.path.getsize(arch)}|{len(self._scanner._files(mods_path, mod))}'
            if tried.get(mod) == sig:
                continue
            out.append((mod, arch, rec, unknown, sig))
        return out

    def _start_resolve(self):
        if getattr(self, '_resolving', False) or self.scanning():
            return
        todo = self._resolve_candidates()
        if not todo:
            self._start_detect()
            return
        self._resolving = True
        mods_path = self._org.modsPath()
        self._scanner.progress = (0, len(todo), tr('Comparing file contents'), '')
        if self._dialog is not None:
            self._dialog._tick_progress()

        def work():
            out = []
            for k_, (mod, arch, rec, unknown, sig) in enumerate(todo):
                self._scanner.progress = (k_, len(todo), tr('Comparing file contents'), mod)
                try:
                    rec = json.loads(json.dumps(rec))
                    for st in rec.get('steps', []):
                        for g in st.get('groups', []):
                            if (g.get('name') or '').lower() in unknown:
                                g['unsure'] = True
                    res = self._scanner.index_archive(arch)
                    if not res.get('xml') or not res.get('names'):
                        out.append((mod, None, 0, 0, 0, sig))
                        continue
                    new, d, i, still = engine.resolve_unsure(rec, res['xml'], res['names'], arch,
                                                             os.path.join(mods_path, mod), self._scanner.extractors)
                    out.append((mod, new, d, i, still, sig))
                except Exception as e:
                    out.append((mod, None, 0, 0, -1, sig))
            return out
        self.run_bg(work, self._resolve_done)

    def _resolve_done(self, out):
        self._resolving = False
        if self._dialog is not None:
            self._dialog._tick_progress()
        if not out:
            self._start_detect()
            return
        tried = self._store.cache.setdefault('__resolve__', {})
        changed, lines = [], []
        for mod, new, d, i, still, sig in out:
            tried[mod] = sig
            if new is not None and (d or i):
                self._save_record(mod, new)
                changed.append(mod)
                lines.append(tr('{mod}: {d} worked out', mod=mod, d=d) + (tr(', {i} identical options', i=i) if i else '')
                             + (tr(", {still} still can't tell", still=still) if still else ''))
            elif still:
                lines.append(tr("{mod}: {still} still can't tell (use Set my choice in Preferences)", mod=mod, still=still))
        self._scanner._dirty = True
        try:
            self._scanner.save_if_dirty()
        except Exception:
            pass
        if lines:
            self._history.add(tr('Worked out earlier choices by comparing file contents'), lines)
        if changed:
            self._rescan_async(changed=changed)
        else:
            self._start_detect()

    # ------------------------------------------------------------- config files edited outside the plugin
    def _start_detect(self):
        if self.scanning() or not self._on('find_edits'):
            return                                      # the scan starts it again when it's done
        if getattr(self, '_detecting', False):
            self._detect_again = True
            return
        self._detecting = True
        ctx, edits, data = self._context(), self.edits, self._data_dir
        try:
            ow = self._org.overwritePath()
        except Exception:
            ow = None
        self._scanner.progress = (0, 0, tr('Looking for edited config files'), '')
        if self._dialog is not None:
            self._dialog._tick_progress()

        def tracked(r):
            bk = cfg_editor.Backups(data, r['mod'], r['rel'])
            m = bk.master()
            return 'found' if m and m.get('found') else 'yours' if m or bk.mine() else None

        def work():
            rows = self._configs.build(ctx, self._scanner, ow)
            return rows, detect.find(ctx, rows, self._scanner, self._changes, edits, tracked)

        def done(res):
            self._detecting = False
            if res is not None:
                self._config_rows = res[0]
                self._detect_done(edits, data, res[1])
            if self._dialog is not None:
                self._dialog._tick_progress()
            if getattr(self, '_detect_again', False):
                self._detect_again = False
                self._start_detect()
        self.run_bg(work, done)

    def _detect_done(self, edits, data, res):
        if edits is not self.edits:                     # the data folder was moved meanwhile
            return
        lines, mods = [], []
        for x in res['found']:
            r = x['row']
            if detect.key(r['mod'], r['rel']) in edits.not_mine:
                continue
            m = cfg_editor.Backups(data, r['mod'], r['rel']).master()
            if m and not m.get('found'):                # saved in the editor while the scan ran
                continue
            try:
                add, rem = detect.keep(x, data)
            except OSError as e:
                res['errors'].append(f'{r["mod"]}: {r["rel"]} ({e})')
                res['seen'].pop(detect.key(r['mod'], r['rel']), None)
                continue
            mods.append(r['mod'])
            lines.append(tr('{mod}: {rel} (+{add} −{rem} lines, compared with {archive})', mod=r["mod"], rel=r["rel"], add=add, rem=rem, archive=os.path.basename(x["archive"])))
        edits.seen.update(res['seen'])
        if res['seen']:
            edits.save()
            engine.act('write', edits.path, f'Compared {res["checked"]} config files with their downloads')
        if lines:
            self._history.add(tr('Found config files edited outside the plugin'), lines)
            self.refresh_edited(mods)
        if res['many']:
            self._history.add(tr('Not listed as edited: too many files differ from the download'),
                              [tr('{m}: {n} files', m=m, n=n) for m, n in res['many']])
        if res['errors']:
            self._history.add(tr('Couldn\'t compare config files with the download'), res['errors'])
        d = self._dialog
        if d is not None and d.isVisible() and d.tabs.currentIndex() == d.TAB_CONFIGS:
            d._fill_configs()

    # NOTE: Takes a wrongly found file off the list, and remembers that for later scans.
    # More: docs/how-it-was-made/config-files.md#finding-edits-made-in-another-program
    def not_my_edit(self, rows):
        """Take files the scan found off the list for good. The files in the mods stay as they are."""
        from . import memory
        now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
        for r in rows:
            folder = cfg_editor.Backups(self._data_dir, r['mod'], r['rel']).dir
            if os.path.isdir(folder):
                memory._Copies(folder).remove()
            self.edits.not_mine[detect.key(r['mod'], r['rel'])] = {'mod': r['mod'], 'rel': r['rel'], 'time': now}
        self.edits.save()
        self._history.add(tr('Not your edit'), [f'{r["mod"]}: {r["rel"]}' for r in rows])
        self.refresh_edited([r['mod'] for r in rows])

    def _rows_for(self, ctx, mods):
        fomods = getattr(self._scanner, 'fomods', {}) or {}
        bad = {m for m, a, e in self._problems}
        out = []
        for m in mods:
            f = self._facts.get(m)
            if f is None or any(not os.path.exists(x) for x in f['kid_bad']):      # new, or fixed since
                f = self._facts[m] = engine.check_mod_facts(ctx, m)
            out += engine.check_rows_from_facts(ctx, m, f, self._problems)
            if m in fomods and m not in bad and fomods[m]:
                out.append(dict(mod=m, kind='installer', ok=True, data=None, todo='',
                                detail=tr('{fomods} read OK', fomods=os.path.basename(fomods[m]))))
        return out

    def check_all_mods(self, then=None):
        import datetime
        ctx = self._context()
        mods = [m for m in ctx.mods if m in ctx.enabled_mods and not m.endswith('_separator')]

        def done(rows):
            if rows is not None:
                self._finish_check_all(rows, mods)
            if then:
                then()
        self.run_bg(lambda: self._rows_for(ctx, mods), done)

    def _finish_check_all(self, rows, mods):
        import datetime
        self._check_rows = rows
        bad = [r for r in self._check_rows if not r['ok']]
        self._check_label = tr('Last run: all {n} mods, {now:%H:%M}', n=len(mods), now=datetime.datetime.now())
        self._history.add(tr('Checked all {n} mods', n=len(mods)), [f'⚠ {r["mod"]}: {r["detail"]}' for r in bad]
                          or [tr('No problems found')])
        return self._check_rows

    def _initial_scan(self):
        self._need_records = True

        def done(todo):
            self._known_todo = todo
            self._ready = True
            QTimer.singleShot(1500, self._ask_tags)
            QTimer.singleShot(8000, lambda: release.by_itself(self, UI_STATE))
        self._rescan_async(done)

    # ------------------------------------------------------------- tags from the community
    def tag_news(self, then, again=False):
        """then(list): what this version's community tags would change for the mods you have"""
        from . import community
        if not community.shipped():
            return then([])
        path, names = self._org.modsPath(), list(self._org.modList().allModsByProfilePriority())
        rows = [dict(r, auto_tag=STATUS_TAG.get(r.get('auto_status', r['status']))) for r in self._rows]
        tags = self._store.community
        self.run_bg(lambda: tags.news({m: community.page_of(engine.read_meta(os.path.join(path, m))['general']) for m in names}, rows, again),
                    lambda got: then(got or []))

    # NOTE: Once after each update of the plugin, and only if something changed for the mods you have.
    # More: docs/how-it-was-made/wrong-tags.md#tags-from-the-community
    def _ask_tags(self):
        tags, now = self._store.community, '.'.join(map(str, VERSION))
        if not tags.due(now):
            return
        if self._busy or QApplication.activeModalWidget() is not None:      # not on top of an installer
            return QTimer.singleShot(5000, self._ask_tags)

        def show(news):
            tags.seen(now)
            if not news:
                tags.quietly()
                return tags.save()
            self.show_tag_question(news, entry._state['window'])
        self.tag_news(show)

    def show_tag_question(self, news, parent, again=False):
        from . import community, installer
        self._tag_window = community.Question(self, news, {k: v[0] for k, v in installer.TAG_COLOUR.items()}, self.choose_tags, parent, again)
        self._tag_window.show()

    def choose_tags(self, what):
        from . import community
        self._store.community.choose(what)
        self._history.add(tr('Tags from the community'), [f'{community.LABELS[what]}: {community.TIPS[what]}'])
        if self._dialog is not None:
            self._dialog.set_note.setText(tr('✓ Tags from the community: {value}', value=community.LABELS[what]))
            self._dialog._fill_tags()
        self._rescan_async(lambda todo: setattr(self, '_known_todo', todo))

    # ------------------------------------------------------------- events
    def _on_mod_installed(self, mod):
        if self._busy or not self._ready:
            return
        name = mod.name()
        QTimer.singleShot(300, lambda: self._after_install(name))

    def _after_install(self, name):
        try:
            mdir = os.path.join(self._org.modsPath(), name)
            meta = engine.read_meta(mdir)
            ver = meta['general'].get('version', '')
            plugins = sorted(f for f in os.listdir(mdir) if f.lower().endswith(engine.PLUGIN_EXTS))
            lines = [tr('Plugins: {plugins}', plugins=", ".join(plugins) or tr("none"))]
            ctx = self._context()
        except Exception as e:
            self._history.add(tr('Fomod & Config Manager error after installing {name}', name=name), [str(e)])
            return
        self._rescan_async(lambda todo: self._after_install_done(name, ver, lines, ctx, todo), changed=[name])

    def _after_install_done(self, name, ver, lines, ctx, todo):
        try:
            new = todo - self._known_todo
            if self._setting('check_installs'):
                self._checks = engine.check_mod(ctx, name)
                lines += [f'⚠ {msg}' for kind, msg, data in self._checks]
                self._check_rows = self._rows_for(ctx, [name])
                import datetime
                self._check_label = tr('Last run: after installing {name}, {now:%H:%M}', name=name, now=datetime.datetime.now())
            for r in self._rows:
                if (r['installer'], r['group'], r['option']) in new:
                    lines.append(tr('⏳ Patch found → **{installer}** · option "{option}"', installer=r["installer"], option=r["option"]))
            self._known_todo |= new
            last = SHARED.get('last') or {}
            if last.get('mod') == name:
                lines = last.get('lines', []) + lines
            self._history.add(tr('Installed: {name} {ver}', name=name, ver=ver).strip(), lines)
            if (new or self._checks) and self._setting('popup_on_change'):
                self.display(start_tab=0 if new else PatchWatchDialog.TAB_CHECKS,
                             why=self._why_patches(new, name) if new else self._why_problems(name))
        except Exception as e:
            self._history.add(tr('Fomod & Config Manager error after installing {name}', name=name), [str(e)])

    def _on_plugin_state(self, states):
        if self._busy or not self._ready:
            return
        self._pending_plugins.update(states)
        QTimer.singleShot(800, self._flush_plugins)

    def _on_order(self):
        """The order changed, or MO2 read it again. A sort moves hundreds of plugins one by one: wait until it's quiet."""
        if self._dialog is None or getattr(self, '_order_timer', False):
            return
        self._order_timer = True

        def go():
            self._order_timer = False
            if self._dialog is not None and not self._busy:
                self._dialog.load_changed()
        QTimer.singleShot(1200, go)

    def profile_name(self):
        try:
            return self._org.profile().name()
        except Exception:
            return tr('Default')

    def _flush_plugins(self):
        if not self._pending_plugins:
            return
        states, self._pending_plugins = self._pending_plugins, {}
        on = sorted(p for p, s in states.items() if s == mobase.PluginState.ACTIVE)
        off = sorted(p for p, s in states.items() if s != mobase.PluginState.ACTIVE)
        self._rescan_async(lambda todo: self._flush_done(on, off, todo))

    def _flush_done(self, on, off, todo):
        new = todo - self._known_todo
        lines = []
        if on:
            lines.append(tr('Enabled: ') + ', '.join(on))
        if off:
            lines.append(tr('Disabled: ') + ', '.join(off))
        for r in self._rows:
            if (r['installer'], r['group'], r['option']) in new:
                lines.append(tr('⏳ Patch found → **{installer}** · option "{option}"', installer=r["installer"], option=r["option"]))
        if not new:
            lines.append(tr('No new patches.'))
        self._known_todo |= new
        if len(on) + len(off) <= 40:      # skip noise from LOOT/profile switches
            self._history.add(tr('Plugins changed'), lines)
        if new and self._setting('popup_on_change'):
            self.display(start_tab=0, why=self._why_patches(new, plugins=on))

    def _why_patches(self, new, name='', plugins=()):
        """Why the window opened by itself: which mod has a new patch waiting, and where."""
        e, on, by = html.escape, {p.lower() for p in plugins}, {}
        for r in self._rows:
            if (r['installer'], r['group'], r['option']) not in new:
                continue
            who = name
            for d in r.get('deps') or []:
                if not who and d.lower() in on:
                    try:
                        who = self._org.pluginList().origin(d) or d
                    except Exception:
                        who = d
            by.setdefault(who or r['option'], []).append((r['installer'], r['option']))
        lines = []
        for who, ps in by.items():
            where = ', '.join(f'<b>{e(m)}</b> ("{e(o)}")' for m, o in ps[:4]) + (tr(' and {n} more', n=len(ps) - 4) if len(ps) > 4 else '')
            lines.append(tr('<b>{who}</b> has {what} waiting in {where}.', who=e(who), what=tr("a patch") if len(ps) == 1 else tr('{n} patches', n=len(ps)), where=where))
        text = '<br>'.join(lines[:3]) + (tr('<br>…and {n} more mods.', n=len(lines) - 3) if len(lines) > 3 else '')
        first = next((m for ps in by.values() for m, _o in ps), None)
        return {'text': text, 'mod': first, 'new': set(new), 'tab': PatchWatchDialog.TAB_FOMODS} if text else None

    def _why_problems(self, name):
        e = html.escape
        msgs = [m for _k, m, _d in self._checks]
        return {'text': tr('<b>{name}</b> was just installed and has {what}: ', name=e(name), what=tr("a problem") if len(msgs) == 1 else tr('{n} problems', n=len(msgs)))
                        + '; '.join(e(m) for m in msgs[:3]) + ('…' if len(msgs) > 3 else '.'),
                'mod': name, 'new': set(), 'tab': PatchWatchDialog.TAB_CHECKS}

    # ------------------------------------------------------------- reinstall
    # ------------------------------------------------------------- patch-only changes
    def remove_unneeded(self, mod):
        """Take out just the patches whose mod isn't active any more: no reinstall."""
        return self.install_needed(mod, remove=True)

    # NOTE: Works out the file list with and without the patch, and applies only the difference.
    # More: docs/how-it-was-made/patch-only-changes.md#installing-twice-on-paper
    def install_needed(self, mod, remove=False):
        """Add just the needed patches to a mod already installed (or, with remove, take out the ones that
        aren't needed): no reinstall."""
        from .installer import make_env, find_fomod
        parent = self._dialog or self._parentWidget()
        title = tr('Remove unneeded patches') if remove else tr('Install needed patches')
        rows = [r for r in self._rows if r['installer'] == mod and r['status'] ==
                (engine.STATUS_UNNEEDED if remove else engine.STATUS_TODO)]
        if not rows:
            QMessageBox.information(parent, title, tr('{mod} has no {what} patches.', mod=mod, what=tr("unneeded") if remove else tr("needed")))
            return
        stuck = [r for r in rows if remove and r.get('gtype') == 'SelectExactlyOne']
        rows = [r for r in rows if r not in stuck]

        def fallback(why):
            r = QMessageBox.question(parent, title,
                                     tr('{why}\n\nReinstall {mod} through its installer instead?', why=why, mod=mod))
            if r == QMessageBox.StandardButton.Yes:
                self.reinstall(mod)
        mdir = os.path.normpath(os.path.join(self._org.modsPath(), mod))
        meta = engine.read_meta(mdir)
        arch = self._scanner._archive_for(self._context(), meta)
        if not stuck and not rows:
            return
        if not rows:
            return fallback(tr('These patches are in "pick one" groups, so one of them has to stay picked: ')
                            + ', '.join(f'"{r["option"]}"' for r in stuck) + '.')
        if not arch:
            QMessageBox.warning(parent, title,
                                tr('The original download for "{mod}" is not in your downloads folder.', mod=mod))
            return
        rec = SHARED['records'].get(mod) or ((meta.get('choices') or {}).get('rec'))
        if not rec:
            return fallback(tr('Fomod & Config Manager doesn\'t know what you picked last time.'))
        if patcher.has_unsure(rec):
            return fallback(tr('Some of your earlier choices for this mod couldn\'t be told apart from its files, '
                               'so adding files on top could mix versions.'))
        res = self._scanner.index_archive(arch)
        names = [n.replace('\\', '/') for n in (res.get('names') or [])]
        if not res.get('xml') or not names or len(names) >= 20000:
            return fallback(tr('The download\'s file list isn\'t available.'))
        module = fm.parse(res['xml'].encode('utf-8'))
        prefix = find_fomod(names)[0] or ''
        env = make_env(self._org)
        old_map = patcher.plan_map(patcher.session_from_record(module, env, rec), names, prefix)
        new_s = patcher.session_from_record(module, env, (patcher.without_options if remove else
                                                          patcher.with_options)(rec, rows))
        still = patcher.picked_in(new_s, rows)
        got = [r for r in rows if r not in still] if remove else still
        if not got:
            return fallback(tr('The installer wouldn\'t accept ') + (tr('taking these patches out') if remove else
                                                                  tr('these patches')) + tr(' with your other choices.'))
        new_rec = new_s.record(os.path.basename(arch))
        add, rem = patcher.diff(old_map, patcher.plan_map(new_s, names, prefix))
        skipped = [r['option'] for r in rows if r not in got] + [r['option'] for r in stuck]
        msg = (f'{tr("Remove from") if remove else tr("Add to")} {mod}:\n' + '\n'.join(f'  • {r["option"]}' for r in got)
               + (tr('\n\nNot possible with your other choices: {skipped}', skipped=", ".join(skipped)) if skipped and not remove else '')
               + (tr('\n\nCan\'t be taken out this way (a "pick one" group, or your other choices need it): {skipped}. Use Open '
                     'in installer for those.', skipped=", ".join(skipped)) if skipped and remove else '')
               + (tr('\n\n{n} file{s} removed', n=len(rem), s="s" * (len(rem) != 1)) + (tr(', {n} added or updated', n=len(add)) if add else '')
                  if remove else tr('\n\n{n} file{s} added or updated', n=len(add), s="s" * (len(add) != 1))
                  + (tr(', {n} removed', n=len(rem)) if rem else ''))
               + tr('. Nothing else in the mod changes.'))
        answer = self._ask_patch(parent, msg, title)
        if answer == 'open':
            first = got[0]
            SHARED['jump_to'] = (first.get('step') or '', first['group'], first['option'])
            self.reinstall(mod)
            return
        if answer not in ('yes', 'yes, no backup'):
            return
        tmp = {}

        def fetch(srcs):
            folder, out = engine.extract_members(arch, srcs, self._scanner.extractors)
            tmp['dir'] = folder
            return out
        try:
            self.apply_patch_change(mod, add, rem, fetch, rec, new_rec,
                                    (tr('Removed ') if remove else tr('Added ')) + ', '.join(f'"{r["option"]}"' for r in got),
                                    [f'{"➖" if remove else "➕"} "{r["option"]}" ({r["group"]})' for r in got],
                                    len(old_map), keep=answer == 'yes')
        finally:
            if tmp.get('dir'):
                shutil.rmtree(tmp['dir'], ignore_errors=True)
                engine.io_seen('delete', tmp['dir'])

    # ------------------------------------------------------------- Swap / Merge (mod already installed)
    def old_plan(self, mod, rec, archive, module, names, prefix):
        """Files your previous choices installed: from the download the mod was installed from (its file
        list is kept in the index even after the download is deleted). None = can't tell."""
        if not rec or patcher.has_unsure(rec):
            return None
        from .installer import make_env, find_fomod
        try:
            meta = engine.read_meta(os.path.join(self._org.modsPath(), mod))
            old = os.path.basename(meta['general'].get('installationFile', '').strip().strip('"').replace('\\', '/'))
            if old and old.lower() != os.path.basename(archive or '').lower():
                ent = next((v for v in (self._store.cache[k] for k in self._store.cache if k.lower().startswith(old.lower() + '|'))
                            if v.get('xml') and v.get('names')), None)
                if ent is None:
                    return None
                onames = [n.replace('\\', '/') for n in ent['names']]
                omod = fm.parse(ent['xml'].encode('utf-8'))
                return patcher.plan_map(patcher.session_from_record(omod, make_env(self._org), rec), onames,
                                        find_fomod(onames)[0] or '')
            return patcher.plan_map(patcher.session_from_record(module, make_env(self._org), rec), names, prefix)
        except Exception:
            return None

    # NOTE: Files you edited yourself are never replaced silently: you get asked.
    # More: docs/how-it-was-made/patch-only-changes.md#swap-merge-and-rename
    def _edited_files(self, mod):
        """Files of the mod you changed in the config editor (they have editor backups)."""
        base = os.path.join(self._data_dir, cfg_editor.FOLDER, cfg_editor.safe(mod))
        try:
            return {d.replace('__', '/').lower() for d in os.listdir(base)}
        except OSError:
            return set()

    # NOTE: Swap compares contents and writes only what differs. It never removes a file the old version didn't
    # install.
    # More: docs/how-it-was-made/patch-only-changes.md#swap-merge-and-rename
    def swap_or_merge(self, mod, new_map, remove, fetch, prev_rec, new_rec, kind, lines=(), parent=None,
                      archive='', version='', keep=True):
        """Swap: write only files that really differ, delete only what the old version/choices had.
        Merge: write every differing file, delete nothing. Both backed up and revertable."""
        parent = parent or self._dialog or self._parentWidget()
        mdir = os.path.normpath(os.path.join(self._org.modsPath(), mod))
        got = fetch([src for src, _ in new_map.values()])
        add, same = {}, 0
        for k, (src, tgt) in new_map.items():
            lp = got.get(src)
            if not lp:
                continue
            dst = os.path.join(mdir, *tgt.split('/'))
            if os.path.exists(dst) and patcher._same(dst, lp):
                same += 1
                continue
            add[k] = (src, tgt)
        edited = self._edited_files(mod)
        clash = [v[1] for k, v in add.items() if k in edited and os.path.exists(os.path.join(mdir, *v[1].split('/')))]
        clash += [v for k, v in remove.items() if k in edited]
        if clash:
            box = QMessageBox(parent)
            box.setIcon(QMessageBox.Icon.Question)
            box.setWindowTitle(kind)
            box.setText(tr('You edited these files in the config editor, and the new files are different:\n')
                        + '\n'.join(f'  • {c}' for c in clash[:15])
                        + tr('\n\nKeep your versions, or take the new ones?')
                        + (tr(' (What\'s replaced is backed up.)') if keep else '\n\n' + backups.cant()))
            mine = box.addButton(tr('Keep mine'), QMessageBox.ButtonRole.AcceptRole)
            box.addButton(tr('Take the new ones'), QMessageBox.ButtonRole.DestructiveRole)
            box.exec()
            if box.clickedButton() is mine:
                low = {c.lower() for c in clash}
                add = {k: v for k, v in add.items() if k not in low}
                remove = {k: v for k, v in remove.items() if k not in low}
        try:
            change = patcher.apply(mdir, mod, add, remove, lambda srcs: got, self._changes, kind, prev_rec,
                                   new_rec, lines, keep)
        except Exception as e:
            self._history.add(tr('{kind} failed: {mod}', kind=kind, mod=mod), [str(e)])
            QMessageBox.warning(parent, kind, tr("Couldn't {kind}:\n{e}", kind=kind.lower(), e=e))
            return False
        self._save_record(mod, new_rec)
        self._now_from(mod, change, version, archive)
        if change is None:
            self._history.add(f'{kind}: {mod}', list(lines) + [tr('Nothing to change: all {same} files already match.', same=same)])
            QMessageBox.information(parent, kind, tr('{mod} already has these exact files. Nothing changed.', mod=mod))
            self._after_patch(mod, [], on=True)
            return True

        def listing(sign, items):
            return [f'{sign} {x}' for x in items]
        self._history.add(f'{kind}: {mod}' + (f' {version}' if version else ''), list(lines) + [
            (tr('{n} added, {n2} updated (old copies backed up), {n3} removed (backed up), {same} unchanged and left alone. No reinstall.', n=len(change["added"]), n2=len(change["replaced"]), n3=len(change["removed"]), same=same) if keep else
             tr('{n} added, {n2} updated, {n3} removed, {same} unchanged and left alone. No reinstall.', n=len(change["added"]), n2=len(change["replaced"]), n3=len(change["removed"]), same=same))]
            + listing('➕', change['added']) + listing('↺', change['replaced']) + listing('➖', change['removed'])
            + ([tr('Plugins switched on: {plugins}', plugins=", ".join(change["plugins"]))] if change['plugins'] else [])
            + [tr('Undo: FOMODs tab → Changes to this mod → Revert change.') if keep else tr('No backup, as you chose')])
        self._after_patch(mod, change.get('plugins', []), on=True)
        return True

    @staticmethod
    def _ask_patch(parent, msg, title=tr('Install needed patches')):
        """Yes / Open in installer / No -> 'yes' | 'yes, no backup' | 'open' | 'no'."""
        box = QMessageBox(parent)
        box.setIcon(QMessageBox.Icon.Question)
        box.setWindowTitle(title)
        yes = box.addButton(QMessageBox.StandardButton.Yes)
        keep = backups.ask(box, msg, tr('↩ You can undo this. The old files are backed up, and Revert change puts them back.'),
                           tr('Change just these files in the mod now (no reinstall).'))
        op = box.addButton(tr('Open in installer'), QMessageBox.ButtonRole.ActionRole)
        op.setToolTip(tr('Open the mod\'s installer on the page with this patch, to look or change more first.\n'
                         'Finish there with Install → Swap to put in just the change.'))
        no = box.addButton(QMessageBox.StandardButton.No)
        no.setToolTip(tr('Change nothing'))
        box.setDefaultButton(yes)
        box.exec()
        c = box.clickedButton()
        return ('yes' if keep.isChecked() else 'yes, no backup') if c is yes else 'open' if c is op else 'no'

    def apply_patch_change(self, mod, add, remove, fetch, prev_rec, new_rec, label, lines=(), old_size=0,
                           parent=None, keep=True):
        """Copy/remove just these files in the mod folder. Returns False if the user would rather do a
        full reinstall (the change is too big), True when handled."""
        parent = parent or self._dialog or self._parentWidget()
        n = len(add) + len(remove)
        if n == 0:
            QMessageBox.information(parent, tr('Apply changes'), tr('Nothing to change: the mod already has these files.'))
            return True
        if n > max(patcher.TOO_BIG_MIN, patcher.TOO_BIG * old_size):
            r = QMessageBox.question(parent, tr('Apply changes'),
                                     tr("This changes {n} of the mod's {old_size} files. A full reinstall is cleaner for a change this "
                                        'big.\n\nApply only the changes anyway?', n=n, old_size=old_size))
            if r != QMessageBox.StandardButton.Yes:
                return False
        mdir = os.path.normpath(os.path.join(self._org.modsPath(), mod))
        try:
            change = patcher.apply(mdir, mod, add, remove, fetch, self._changes, label, prev_rec, new_rec, lines, keep)
        except Exception as e:
            self._history.add(tr('Patch-only change failed: {mod}', mod=mod), [str(e)])
            QMessageBox.warning(parent, tr('Apply changes'), tr("Couldn't apply the change:\n{e}", e=e))
            return True
        if change is None:
            QMessageBox.information(parent, tr('Apply changes'), tr('Nothing to change: the mod already has these files.'))
            return True
        self._save_record(mod, new_rec)
        self._history.add(tr('Patch-only change: {mod}', mod=mod), list(lines) + [
            (tr('{n} added, {n2} replaced (backed up), {n3} removed (backed up). No reinstall.', n=len(change["added"]), n2=len(change["replaced"]), n3=len(change["removed"])) if keep else
             tr('{n} added, {n2} replaced, {n3} removed. No reinstall.', n=len(change["added"]), n2=len(change["replaced"]), n3=len(change["removed"])))]
            + [f'➕ {x}' for x in change['added']] + [f'↺ {x}' for x in change['replaced']] + [f'➖ {x}' for x in change['removed']]
            + ([tr('Plugins switched on: {plugins}', plugins=", ".join(change["plugins"]))] if change['plugins'] else [])
            + [tr('Undo: FOMODs tab → Changes to this mod → Revert change.') if keep else tr('No backup, as you chose')])
        self._after_patch(mod, change.get('plugins', []), on=True)
        return True

    def _save_record(self, mod, rec):
        try:
            m = self._org.modList().getMod(mod)
            if m is not None and rec:
                m.setPluginSetting(engine.KEY, 'choices', json.dumps(rec, ensure_ascii=False))
                engine.act('write', os.path.join(self._org.modsPath(), mod, 'meta.ini'),
                           f'Saved choices ([Plugins] {engine.KEY}\\choices, patch-only change)')
        except Exception:
            pass
        if rec:
            SHARED['records'][mod] = rec
        else:
            SHARED['records'].pop(mod, None)

    def _after_patch(self, mod, plugins, on):
        """Let MO2 see the new files, switch the patch plugins on (or off), and rescan."""
        def states():
            pl = self._org.pluginList()
            for p in plugins:
                try:
                    pl.setState(p, mobase.PluginState.ACTIVE if on else mobase.PluginState.INACTIVE)
                except Exception:
                    pass
            try:
                loadorder.save_list(self._org)          # setState only changes MO2's memory
            except Exception:
                pass
        if plugins and on:
            try:
                self._org.onNextRefresh(states, True)
            except Exception:
                QTimer.singleShot(2000, states)
        elif plugins:
            states()
        try:
            self._org.refresh(True)
        except Exception:
            pass
        self._scanner.forget(mod)
        if self._dialog is not None:
            self._dialog.mark_mod(mod, 'done')
        self._rescan_async(changed=[mod])

    # NOTE: Puts an update into the mod: the files that are different, and the new version number. The old number is kept with
    # the backup, so undoing brings it back too.
    # More: docs/how-it-was-made/updating.md#doing-it-and-undoing-it
    def update_files(self, info, add, remove, fetch, same, archive, parent, label, lines=(), keep=True):
        mod = info['mod']
        mdir = os.path.normpath(os.path.join(self._org.modsPath(), mod))
        rec = SHARED['records'].get(mod)
        lines = [f'{info["before"] or "?"} → {info["version"] or "?"}'] + list(lines)
        try:
            change = patcher.apply(mdir, mod, add, remove, fetch, self._changes, label, rec, rec, lines, keep)
        except Exception as e:
            self._history.add(tr('{kind} failed: {mod}', kind=label, mod=mod), [str(e)])
            QMessageBox.warning(parent, label, tr("Couldn't {kind}:\n{e}", kind=label.lower(), e=e))
            return False
        if change is not None:
            items = self._changes.list(mod)
            items[-1]['meta'] = {'version': info['before'], 'file': info['old'], 'to': info['version']}
            self._changes.save(mod, items)
        self._now_from(mod, change, info['version'], archive)
        change = change or {'added': [], 'replaced': [], 'removed': [], 'plugins': []}

        def listing(sign, items):
            return [f'{sign} {x}' for x in items]
        self._history.add(f'{label}: {mod}', lines + [
            (tr('{n} added, {n2} updated (old copies backed up), {n3} removed (backed up), {same} unchanged and left alone. No reinstall.', n=len(change['added']), n2=len(change['replaced']), n3=len(change['removed']), same=same) if keep else
             tr('{n} added, {n2} updated, {n3} removed, {same} unchanged and left alone. No reinstall.', n=len(change['added']), n2=len(change['replaced']), n3=len(change['removed']), same=same))]
            + listing('➕', change['added']) + listing('↺', change['replaced']) + listing('➖', change['removed'])
            + [tr('Undo: Updates page → select the mod → Undo update.') if keep else tr('No backup, as you chose')])
        self._after_patch(mod, change['plugins'], on=True)
        return True

    def check_changes(self, mod, version, results):
        """After "Update + my changes": what went in, with the editor one click away."""
        from . import updating
        parent = self._dialog if self._dialog is not None and self._dialog.isVisible() else entry._state['window'] or self._parentWidget()
        self._check_window = updating.CheckDialog(parent, self, mod, version, results)
        self._check_window.show()
        self.refresh_edited([mod])

    def _now_from(self, mod, change, version, archive):
        """The mod's files come from this download now. What MO2 knew before is kept with the change, for undoing it."""
        if not archive:
            return
        if change is not None:
            items = self._changes.list(mod)
            if items and items[-1].get('id') == change['id']:
                items[-1]['notes'] = modnotes.read(self._org, mod)
                self._changes.save(mod, items)
        modnotes.set_file(self._org, mod, version, archive)

    # NOTE: The mod has the new version, but MO2's note still names the old download. Then the note is set right.
    # More: docs/how-it-was-made/updating.md#mod-organizers-own-notes
    def fix_notes(self, rows):
        """True if a note was wrong and is right now, so the rows have to be read again."""
        fixed = []
        for r in rows:
            c = next((c for c in reversed(self._changes.list(r['mod'])) if c.get('meta')), None) if r['got'] and r['mod'] not in self._fixed_notes else None
            if c and not c.get('reverted') and c['meta']['file'].lower() == r['file'].lower() and c['meta'].get('to') and \
                    updates._plain(c['meta']['to']) == updates._plain(r['version']) == updates._plain(r['got']['version']):
                self._fixed_notes.add(r['mod'])
                if modnotes.set_file(self._org, r['mod'], r['version'], os.path.join(self._org.downloadsPath(), r['got']['file'])):
                    fixed.append(r['mod'])
        if fixed:
            self._org.refresh(True)
        return bool(fixed)

    def last_update(self, mod, undo=True):
        """The change that Undo update would undo, or None. Without `undo`: the last update, also if it can't be undone."""
        items = self._changes.list(mod)
        for i in range(len(items) - 1, -1, -1):
            if items[i].get('kind') == 'full' or items[i].get('nobackup') and undo:
                return None
            if items[i].get('meta') and not items[i].get('reverted'):
                return items[i]
        return None

    # NOTE: Puts one change back. If something else touched those files since, you're told first.
    # More: docs/how-it-was-made/patch-only-changes.md#undo
    def revert_change(self, mod, change):
        parent = self._dialog or self._parentWidget()
        items = self._changes.list(mod)
        ids = [c.get('id') for c in items]
        if change.get('id') not in ids or change.get('kind') != 'patch' or change.get('reverted'):
            return
        later = items[ids.index(change['id']) + 1:]
        if any(c.get('kind') == 'full' for c in later):
            QMessageBox.information(parent, tr('Revert change'),
                                    tr('The mod was fully reinstalled after this change, which rewrote its files, '
                                       'so this change can\'t be reverted any more.'))
            return
        if change.get('nobackup') or any(c.get('nobackup') for c in later):
            QMessageBox.information(parent, tr('Revert change'),
                                    tr('You released the backup of this change on {date}, so it can\'t be undone.', date=change['released']) if change.get('released') else
                                    tr('This change was made without a backup, so it can\'t be undone.') if change.get('nobackup') else
                                    tr('A later change to this mod was made without a backup, so this one can\'t be undone any more.'))
            return
        newer = [c for c in later if c.get('kind') == 'patch' and not c.get('reverted')]
        if newer:
            r = QMessageBox.question(parent, tr('Revert change'),
                                     tr('{n} newer change{s} must be reverted first:\n', n=len(newer), s="s" * (len(newer) != 1))
                                     + '\n'.join(f'  • {c["time"]}: {c["label"]}' for c in reversed(newer))
                                     + tr('\n\nRevert them all, newest first?'))
            if r != QMessageBox.StandardButton.Yes:
                return
        mdir = os.path.normpath(os.path.join(self._org.modsPath(), mod))
        todo = list(reversed(newer)) + [change]
        touched = [t for c in todo for t in patcher.modified_since(mdir, c)]
        if touched:
            r = QMessageBox.question(parent, tr('Revert change'),
                                     tr('These files were changed after the patch went in (e.g. in the config editor):\n')
                                     + '\n'.join(f'  • {t}' for t in touched[:12])
                                     + tr('\n\nRevert anyway? Your later edits to them are lost.'))
            if r != QMessageBox.StandardButton.Yes:
                return
        elif not newer and QMessageBox.question(
                parent, tr('Revert change'), tr('Undo "{label}" ({time}) in {mod}?\n\nRemoves {n} added file(s), restores {n2} backed-up file(s) and your '
                                            'earlier choices.', label=change["label"], time=change["time"], mod=mod, n=len(change.get("added", [])), n2=len(change.get("replaced", [])) + len(change.get("removed", [])))) != QMessageBox.StandardButton.Yes:
            return
        plugins, rec = [], None
        try:
            for c in todo:
                rec = patcher.revert(mdir, mod, c, self._changes)
                plugins += c.get('plugins', [])
        except Exception as e:
            self._history.add(tr('Revert failed: {mod}', mod=mod), [str(e)])
            QMessageBox.warning(parent, tr('Revert change'), tr("Couldn't revert:\n{e}", e=e))
            return
        self._save_record(mod, rec)
        for c in todo:
            if c.get('notes'):
                modnotes.put_back(self._org, mod, c['notes'])
            elif c.get('meta'):                         # from before the notes were kept
                old = os.path.join(self._org.downloadsPath(), c['meta']['file'])
                modnotes.set_file(self._org, mod, c['meta']['version'], old if os.path.exists(old) else c['meta']['file'])
            for t in [rel for _t, rel in next(iter(self.edited_files(mod).values()), [])] if c.get('meta') else []:
                bk = cfg_editor.Backups(self._data_dir, mod, t)
                if any(e.get('note', '').startswith(cfg_editor.UPDATE) for e in bk.index()):
                    bk.undone(os.path.join(mdir, *t.split('/')), mod, t)
        self._history.add(tr('Reverted: {mod}', mod=mod), [tr('↩ {time}: {label} (removed {n} added file(s), restored {n2} from backup)', time=c["time"], label=c["label"], n=len(c.get("added", [])), n2=len(c.get("replaced", [])) + len(c.get("removed", []))) for c in todo]
                          + [tr('Your choices from before the change were restored.')])
        self._after_patch(mod, plugins, on=False)
        if any(c.get('meta') or c.get('notes') for c in todo):
            self._new_downloads()                       # the Updates page shows the old version again

    def reinstall(self, installer, prefs=False):
        mdir = os.path.join(self._org.modsPath(), installer)
        meta = engine.read_meta(mdir)
        arch = self._scanner._archive_for(self._context(), meta)
        if not arch:
            QMessageBox.warning(self._parentWidget(), 'Fomod & Config Manager',
                                tr('The original download for "{installer}" is not in your downloads folder.\nDownload it again, then press '
                                   'Rescan.', installer=installer))
            return
        targets = [r for r in self._rows if r['installer'] == installer and r['status'] == engine.STATUS_TODO]
        rec0 = SHARED['records'].get(installer)
        before = engine.parse_record(rec0) if rec0 else meta['choices']
        prefs_before = {g['group']: list(g['picked'])
                        for g in getattr(self._scanner, 'prefs', {}).get(installer, [])}
        SHARED['last'] = None
        self._busy = True
        if self._dialog is not None:
            self._dialog.mark_mod(installer, 'busy')
        try:
            result = self._org.installMod(arch, installer)
        finally:
            self._busy = False
        if result is None and SHARED.pop('applied', None) == installer:
            if self._dialog is not None:
                self._dialog.mark_mod(installer, 'done')
            return                         # Swap or Merge: already done, logged and rescanned
        if result is None:
            # cancelled or failed: nothing changed, so leave the lists exactly as they are
            self._history.add(tr('Reinstall cancelled: {installer}', installer=installer), [tr('Nothing changed.')])
            if self._dialog is not None:
                self._dialog.mark_mod(installer, None)
            return
        last = SHARED.get('last') or {}
        rec1 = SHARED['records'].get(installer)
        after = engine.parse_record(rec1) if rec1 else engine.read_meta(mdir)['choices']
        added, removed = engine.diff_choices(before, after) if after else ([], [])
        self._rescan_async(changed=[installer], then=lambda todo: self._reinstall_done(installer, mdir, result, last, before, after,
                                                             added, removed, prefs_before, targets))

    def _reinstall_done(self, installer, mdir, result, last, before, after, added, removed, prefs_before, targets):
        lines = []
        if result is None:
            lines.append(tr('Cancelled or failed - nothing changed.'))
        else:
            lines += last.get('lines', [])
            if before and not any(l.startswith('🎨') for l in lines):
                for g in getattr(self._scanner, 'prefs', {}).get(installer, []):
                    old = prefs_before.get(g['group'])
                    if old is not None and sorted(old) != sorted(g['picked']):
                        lines.append(f'🎨 {g["group"]}: {", ".join(old) or tr("(none)")} → {", ".join(g["picked"]) or tr("(none)")}')
            if before and before.get('source') == 'installer':
                lines += [tr('➕ Added: "{o}" ({g})', o=o, g=g) for g, o in added]
                lines += [tr('➖ Removed: "{o}" ({g})', o=o, g=g) for g, o in removed]
            for t in targets:
                now = next((r for r in self._rows if r['installer'] == installer
                            and r['group'] == t['group'] and r['option'] == t['option']), None)
                ok = now is not None and now['status'] == engine.STATUS_DONE
                lines.append(f'{"✅" if ok else "⚠"} "{t["option"]}" '
                             f'{tr("installed") if ok else tr("still not installed")}')
        ver = engine.read_meta(mdir)['general'].get('version', '')
        self._history.add(tr('Reinstalled: {installer} {ver}', installer=installer, ver=ver).strip(), lines)
        if result is not None:
            try:
                self._changes.add_full(installer, lines)
            except Exception:
                pass
        if self._dialog is not None:
            self._dialog.mark_mod(installer, 'done')
        self._known_todo = {(r['installer'], r['group'], r['option']) for r in self._rows
                            if r['status'] == engine.STATUS_TODO}
        if self._dialog:
            self._dialog.refresh()

    # ------------------------------------------------------------- choice records for existing mods
    def _compute_records(self, ctx):
        """(background thread) Work out choices for FOMOD mods that have no saved record yet."""
        out, skipped = [], []
        fpdb = None
        items = list((getattr(self._scanner, 'fomods', {}) or {}).items())
        for k_, (mod, arch) in enumerate(items):
            self._scanner.progress = (k_, len(items), tr('Saving earlier choices'), mod)
            meta = engine.read_meta(os.path.join(ctx.mods_path, mod))
            have = SHARED['records'].get(mod) or (meta.get('choices') or {}).get('rec')
            if not have or have.get('source') not in engine.TRUSTED_SOURCES:
                # choices FOMOD Plus saved for this mod: better than working them out from the files
                rec = engine.record_from_fomodplus_meta(meta['fomodplus_raw']) if meta.get('fomodplus_raw') else None
                if rec is None:
                    if fpdb is None:
                        fpdb = engine.load_fomodplus_db(self._org.basePath())
                    mid = str(meta['general'].get('modid', '')).strip().strip('"')
                    rec = fpdb.get('name:' + mod.strip().lower()) or (fpdb.get('id:' + mid) if mid not in ('', '0', '-1') else None)
                if rec is not None:
                    rec = json.loads(json.dumps(rec))
                    rec['archive'] = os.path.basename(arch) if arch else ''
                    out.append((mod, rec, 0, 'imported'))
                    continue
            if mod in SHARED['records'] or not arch:
                continue
            if meta.get('old_choices') and not meta.get('choices_raw'):
                out.append((mod, meta['old_choices']['rec'], 0, 'copied'))      # saved under the old name
                continue
            if meta['choices']:
                continue
            try:
                res = self._scanner.index_archive(arch)
                if not res.get('xml') or not res.get('names'):
                    skipped.append(mod)
                    continue
                files = self._scanner._files(ctx.mods_path, mod)
                rec, unsure = engine.infer_record(res['xml'], res['names'], files)
                rec['archive'] = os.path.basename(arch)
                out.append((mod, rec, unsure, tr('worked out')))
            except Exception as e:
                skipped.append(f'{mod}: {e}')
        return out, skipped

    def _write_records(self, recs):
        """(UI thread) Save worked-out choices into each mod's meta.ini through MO2."""
        out, skipped = recs
        ml = self._org.modList()
        done, unsure_mods, copied, imported = [], [], [], []
        for mod, rec, unsure, how in out:
            m = ml.getMod(mod)
            if m is None:
                continue
            m.setPluginSetting(engine.KEY, 'choices', json.dumps(rec, ensure_ascii=False))
            engine.act('write', os.path.join(self._org.modsPath(), mod, 'meta.ini'),
                       f'Saved choices ([Plugins] {engine.KEY}\\choices, {how})')
            SHARED['records'][mod] = rec
            if how == 'copied':
                copied.append(mod)
                continue
            if how == 'imported':
                imported.append(mod)
                continue
            done.append(mod)
            if unsure:
                unsure_mods.append(f'{mod} ({unsure})')
        if imported:
            self._history.add(tr('Imported choices from FOMOD Plus'),
                              [tr('{n} mods: ', n=len(imported)) + ', '.join(imported),
                               tr('Read from FOMOD Plus\'s saved data (fomod.db / meta.ini); nothing of theirs was changed')])
        if copied:
            self._history.add(tr('Copied saved choices to the new name'),
                              [tr('{n} mods: choices saved under an older name → [Plugins] {key}\\choices (the old entry is left in place, '
                                  'unused)', n=len(copied), key=engine.KEY)])
        if done or skipped:
            lines = [tr('Recorded choices for {n} mods, worked out from their installed files', n=len(done))]
            if unsure_mods:
                lines.append(tr('Some pick-one groups couldn\'t be told apart (installer defaults will be used): ')
                             + ', '.join(unsure_mods))
            if skipped:
                lines.append(tr('Not recorded yet (download not readable / too large) — recorded on next reinstall: ')
                             + ', '.join(skipped))
            if done or lines[-1] not in self._history.read():       # not the same "0 mods" note at every start
                self._history.add(tr('Saved FOMOD choices for existing mods'), lines)
        return done

    # ------------------------------------------------------------- UI
    def display(self, start_tab=0, why=None):
        """why: set when the window opens by itself, and shown at the top."""
        if self._dialog is None:
            self._dialog = PatchWatchDialog(self, self._parentWidget())
        if not self._rows and not self.scanning():
            self._rescan_async()
        self._dialog.show_scanning(self.scanning())
        self._dialog.refresh()
        self._dialog.tabs.setCurrentIndex(start_tab)
        self._dialog.show_why(why)
        if self._dialog.isMinimized():
            self._dialog.showNormal()
        self._dialog.show()
        self._dialog.raise_()
        self._dialog.activateWindow()

    def show_mod(self, mod):
        """Open the window at this mod (its F badge was clicked in MO2's mod list)."""
        self.display(PatchWatchDialog.TAB_FOMODS)
        self._dialog.pick_fomod(mod)

    # ---- config files you edited, per mod
    def edited_files(self, mod=None):
        """{mod folder (lower): [(time, path in the mod or '')]}, newest first. Only from this MO2 instance."""
        base, out = os.path.join(self._data_dir, cfg_editor.FOLDER), {}
        try:
            mods = [m for m in os.listdir(base) if mod is None or m.lower() == cfg_editor.safe(mod).lower()]
        except OSError:
            return out
        for m in mods:
            for f in os.listdir(os.path.join(base, m)) if os.path.isdir(os.path.join(base, m)) else []:
                try:
                    bk = cfg_editor.Backups.at(os.path.join(base, m, f))
                    info, idx = bk.master(), bk.mine()
                except OSError:
                    continue
                rel = (info or {}).get('rel') or f.replace('__', '/')
                if (info or idx) and rel.lower().endswith(engine.CONFIG_EXTS):
                    out.setdefault(m.lower(), []).append(((info or idx[-1])['time'], rel))
        return {m: sorted(v, reverse=True) for m, v in out.items()}

    def edited_mods(self):
        return set(self.edited_files())

    def refresh_edited(self, mods):
        """The pencil in MO2's Content column appears or goes when a mod gets its first edited file or loses its last."""
        c = getattr(self, '_content', None)
        if c is None or c._fomod is None:
            return
        for mod in dict.fromkeys(mods):
            now = bool(self.edited_files(mod))
            if now == (mod.lower() in c._edited):
                continue
            (c._edited.add if now else c._edited.discard)(mod.lower())
            try:
                ml = self._org.modList()
                real = next((m for m in ml.allModsByProfilePriority() if m.lower() == mod.lower()), mod)
                mi = ml.getMod(real)
                if mi is not None:
                    self._org.modDataChanged(mi)
            except Exception:
                pass

    def catch_crashes(self, on):
        if on:
            crashcatch.start(self._data_dir, self._paths()[2])
        else:
            crashcatch.stop(remove=True)

    def open_edited(self, mod):
        """The pencil was clicked: Config files at the file you edited last, with that file open in the editor."""
        got = self.edited_files(mod).get(cfg_editor.safe(mod).lower())
        self.display(PatchWatchDialog.TAB_CONFIGS)
        self._dialog.open_edited(mod, got[0][1] if got else '')

    def _on(self, key):
        v = self._setting(key)
        return True if v in (None, '') else v if isinstance(v, bool) else str(v).lower() not in ('false', '0')


CHIP_ROLE = Qt.ItemDataRole.UserRole + 5
KEY_ROLE = Qt.ItemDataRole.UserRole
GROUP_ROLE = Qt.ItemDataRole.UserRole + 1
MOD_ROLE = Qt.ItemDataRole.UserRole + 2
LOCK_ROLE = Qt.ItemDataRole.UserRole + 79
PATCH_ORDER = [s for s in STATUS_ORDER if s != engine.STATUS_CHOICE]
PREF_STYLE = {
    'active': (tr('Active'), '#3c9a4a', '#ffffff', tr('Your pick is what loads in game.')),
    'overridden': (tr('Overridden'), '#e07b1a', '#ffffff', tr('Another mod later in your list replaces your pick.')),
    'notchosen': (tr('Not chosen'), '#6b6b6b', '#ffffff', tr('An optional extra you didn\'t install.')),
    'unknown': (tr('Can\'t tell'), '#8e5cc4', '#ffffff',
                tr('Not worked out yet: the installed files didn\'t settle which option you picked (the contents\n'
                   'check runs in the background). Set my choice tells the plugin yourself.')),
    'either': (tr('Either (identical)'), '#3a8f8f', '#ffffff',
               tr('These options install byte-for-byte identical files, so it makes no difference which one you picked.')),
    'expected': (tr('Replaced (expected)'), '#6b6b6b', '#ffffff',
                 tr('A tool output mod (BodySlide Output, Pandora…) replaces these files - that\'s its job.')),
    'physics': (tr('Physics'), '#c2559a', '#ffffff', tr('A physics preset (CBPC / SMP). Hover for what was picked.')),
    'physics_over': (tr('Physics · overridden'), '#e07b1a', '#ffffff',
                     tr('A physics preset that another mod later in your list replaces.')),
}
USED_BY_STYLE = {
    'BodySlide': ('BodySlide', '#3d7bd9', '#ffffff', tr('Files BodySlide uses (CalienteTools\\BodySlide\\): '
                     'slider projects, presets, groups. Build them in BodySlide.')),
    'CBPC physics': (tr('CBPC physics'), '#c2559a', '#ffffff', tr('CBPC physics config (text file read by CBPC).')),
    'SMP physics': (tr('SMP physics'), '#9b4fb3', '#ffffff', tr('SMP / FSMP physics .xml (read by HDT-SMP / FSMP).')),
    'Skeleton': (tr('Skeleton'), '#6d7f3a', '#ffffff', tr('A skeleton (.nif / .hkx) that every animated body loads.')),
    'Animations': (tr('Animations'), '#2f8a7a', '#ffffff', tr('Animation files (.hkx), read through the animation engine.')),
}
EDITED_BLUE = QColor(58, 134, 224, 90)       # config files you edited, and the mods they're in
EDITED_ROLE = Qt.ItemDataRole.UserRole + 78
COPY_CHIP = {'same': (tr('In use'), '#3c9a4a', '#ffffff', tr('Your version is the one in the mod. The plugin keeps its own copy too.')),
             'found': (tr('Edited outside'), '#2f6fb0', '#ffffff', tr('This file was edited outside the plugin. A scan found it by '
                          'comparing it with the mod\'s download.\nNot you? Click "Not my edit" in Current projects.')),
             'changed': (tr('Replaced'), '#c0392b', '#ffffff', tr('The file isn\'t your version any more (a mod update or another '
                            'program changed it).\nThe plugin still has your copy: "Put my copy back".')),
             'missing': (tr('Missing'), '#7a7a7a', '#ffffff', tr('The file is gone from the mod.\nThe plugin still has your copy: '
                            '"Put my copy back".')),
             'none': (tr('No copy'), '#7a7a7a', '#ffffff', tr('No copy of your version is kept for this file.'))}
FORM_CHIP = {
    'convert': (tr('Can be converted'), '#d4a017', '#1a1400', tr('Made for the 2011 Skyrim. Select it to read what converting would change.')),
    'weapons': (tr('Needs repair'), '#d4a017', '#1a1400', tr('It says it\'s for Special Edition, but its weapons or ammo still have the old '
                   'layout.')),
    'stop': (tr('Won\'t convert'), '#e07b1a', '#ffffff', tr('Something in it isn\'t laid out the way this converter knows, so it won\'t touch the '
                'file. Select it to see what.')),
    'converted': (tr('Converted'), '#3c9a4a', '#ffffff', tr('You converted it here. The original is kept.')),
    'back': (tr('Original is back'), '#6a7f94', '#ffffff', tr('You converted it before, but the mod has the original again.')),
    'changed': (tr('Changed since'), '#e07b1a', '#ffffff', tr('You converted it, and something changed the file afterwards (a mod update or '
                   'another tool).')),
    'missing': (tr('File is gone'), '#7a7a7a', '#ffffff', tr('You converted it, but the plugin isn\'t in the mod any more.')),
    'ok': (tr('Fine'), '#7d7d7d', '#ffffff', tr('Made for Special Edition. Nothing to do.'))}
LOAD_CHIP = {
    'missing': (tr('Missing a master'), '#c0392b', '#ffffff', tr('It needs a plugin you don\'t have, or that\'s turned off. The game can crash when it starts.')),
    'early': (tr('Loads too early'), '#c0392b', '#ffffff', tr('It needs a plugin that loads after it. The game can crash when it starts.')),
    'loot': (tr('Better lower'), '#d4a017', '#1a1400', tr('LOOT\'s list says it should load after a plugin that\'s below it.')),
    'ok': ('OK', '#3c9a4a', '#ffffff', tr('Everything it needs loads before it.')),
    'off': (tr('Turned off'), '#6b6b6b', '#ffffff', tr('Not active, so its place doesn\'t matter.'))}
# state -> (what to do, color, what it means)
UPDATE_DO = {
    'done': (tr('Updated'), '#7ddc8a', tr('You updated this one in the last week.')),
    'old': (tr('Update'), '#f0c04a', tr('Nexus lists your file under Old files. There\'s a newer one.')),
    'gone': (tr('Not on Nexus any more'), '#ff8a80', tr('Your file was removed or archived. The page may say why.')),
    'got': (tr('Ready to install'), '#7db8ff', tr('A newer file of this mod is in your downloads, but isn\'t installed.')),
    'maybe': (tr('Have a look'), '#c9a3f0', tr('The mod\'s page has a higher version, but your file is still listed as current. Often it\'s for another file on that page.')),
    'other': (tr('Not for your game'), '#a4a7ad', tr('There\'s a newer version, but it\'s not for your game version. Yours is the right one.')),
    'ok': (tr('Up to date'), '#7ddc8a', tr('Your file is still a current one on Nexus.')),
    'unchecked': (tr('Not checked yet'), '', tr('Nexus wasn\'t asked about this file yet.')),
    'cant': (tr('Can\'t check'), '', tr('Mod Organizer didn\'t save which file this came from.')),
    'skse': (tr('Leave it'), '', tr('SKSE has to match your game version exactly, so a newer one isn\'t better.')),
    'skipped': (tr('Left as it is'), '', tr('You chose to leave this one. It comes back when something newer is out.'))}
CHECK_OK = ('OK', '#3c9a4a', '#ffffff', tr('Check passed.'))
CHECK_BAD = (tr('Problem'), '#c0392b', '#ffffff', tr('Check failed. See "What to do".'))


class ChipDelegate(QStyledItemDelegate):
    """Paints a coloured status block in a tree/table cell (fast, theme-proof)."""

    def paint(self, painter, option, index):
        chip = index.data(CHIP_ROLE)
        if not chip:
            return super().paint(painter, option, index)
        o = QStyleOptionViewItem(option)
        self.initStyleOption(o, index)
        o.text = ''
        style = o.widget.style() if o.widget else QApplication.style()
        style.drawControl(QStyle.ControlElement.CE_ItemViewItem, o, painter, o.widget)
        label, bg, fg = chip[0], chip[1], chip[2]
        r = option.rect.adjusted(3, 2, -3, -2)
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(bg))
        painter.drawRoundedRect(QRectF(r), 3, 3)
        f = QFont(option.font)
        f.setBold(True)
        painter.setFont(f)
        painter.setPen(QColor(fg))
        painter.drawText(r, Qt.AlignmentFlag.AlignCenter, label)
        painter.restore()

    def sizeHint(self, option, index):
        s = super().sizeHint(option, index)
        chip = index.data(CHIP_ROLE)
        if chip:
            fm = getattr(self, '_fm', None)
            if fm is None:
                f = QFont(option.font)
                f.setBold(True)
                fm = self._fm = QFontMetrics(f)
                self._w = {}
            w = self._w.get(chip[0])
            if w is None:
                w = self._w[chip[0]] = fm.horizontalAdvance(chip[0]) + 26
            s.setWidth(max(s.width(), w))
            s.setHeight(max(s.height(), fm.height() + 8))
        return s


class TallRow(QStyledItemDelegate):
    """Rows as tall as a row with a status block, so two lists side by side always line up."""

    def sizeHint(self, option, index):
        s = super().sizeHint(option, index)
        f = QFont(option.font)
        f.setBold(True)
        s.setHeight(max(s.height(), QFontMetrics(f).height() + 8))
        return s


class FirstColumn(QTreeView):
    """A table's first column in its own panel: same rows, same selection, and it follows the table up and down.
    The mouse wheel here goes sideways, to read long names; over the table it goes up and down."""

    def __init__(self, t):
        super().__init__()
        self.t = t
        self.setRootIsDecorated(False)
        self.setUniformRowHeights(True)
        self.setSelectionMode(t.selectionMode())
        self.setModel(t.model())
        self.setSelectionModel(t.selectionModel())
        for c in range(t.columnCount()):
            self.setColumnHidden(c, c != 0)
        self.header().setStretchLastSection(False)
        self.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.setTextElideMode(Qt.TextElideMode.ElideNone)
        self.setAutoScroll(False)                       # clicking a long name doesn't shove the list sideways
        t.setColumnHidden(0, True)
        self.header().setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.header().customContextMenuRequested.connect(
            lambda pos: column_menu(t, self.header().viewport().mapToGlobal(pos)))
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setItemDelegate(TallRow(self))
        t.setItemDelegate(TallRow(t))
        a, b = self.verticalScrollBar(), t.verticalScrollBar()
        a.valueChanged.connect(b.setValue)
        b.valueChanged.connect(a.setValue)
        b.rangeChanged.connect(lambda *_: a.setValue(b.value()))
        # the sideways bar sits under the panel, with an equal gap under the table, so the rows stay level
        self.bar, self.gap = QScrollBar(Qt.Orientation.Horizontal), QWidget()
        self.gap.setFixedHeight(self.bar.sizeHint().height())
        h = self.horizontalScrollBar()
        h.valueChanged.connect(self.bar.setValue)
        self.bar.valueChanged.connect(h.setValue)
        h.rangeChanged.connect(self._range)
        for w in (self.bar, self.gap):
            w.hide()
        self._fit_timer = QTimer(self)
        self._fit_timer.setSingleShot(True)
        self._fit_timer.timeout.connect(self._fit)
        a.valueChanged.connect(lambda _: self._fit_timer.start(0))
        for sig in (self.model().rowsInserted, self.model().rowsRemoved, self.model().modelReset, self.model().dataChanged):
            sig.connect(lambda *_: self._fit_timer.start(0))

    def panels(self):
        """The two halves to put side by side."""
        out = []
        for top, under in ((self, self.bar), (self.t, self.gap)):
            w = QWidget()
            l = QVBoxLayout(w)
            l.setContentsMargins(0, 0, 0, 0)
            l.setSpacing(0)
            l.addWidget(top, 1)
            l.addWidget(under)
            out.append(w)
        self.panel, self.want = out[0], 260             # want = the width you gave it with the divider
        self.panel.setMinimumWidth(80)
        return out

    def _panel_width(self, longest):
        """The panel is never wider than its longest name. A shorter list makes it narrower, a longer one gives it back
        the width you chose."""
        sp = self.panel.parentWidget()
        if not isinstance(sp, QSplitter):
            return
        if not getattr(self, '_split', False):
            self._split = True
            sp.splitterMoved.connect(self._dragged)
        self.panel.setMaximumWidth(max(80, longest))
        i, sizes = sp.indexOf(self.panel), sp.sizes()
        new = min(max(80, longest), self.want)
        if sizes[i] and sizes[i] != new and i + 1 < len(sizes):
            sizes[i + 1] += sizes[i] - new
            sizes[i] = new
            sp.setSizes(sizes)

    def _dragged(self, *_):
        w = self.panel.width()
        if w < self.panel.maximumWidth() or w > self.want:
            self.want = w

    def updateGeometries(self):
        super().updateGeometries()                      # Qt still counts the hidden columns: count only this one
        self.horizontalScrollBar().setRange(0, max(0, self.header().sectionSize(0) - self.viewport().width()))

    def _range(self, lo, hi):
        self.bar.setRange(lo, hi)
        self.bar.setPageStep(max(1, self.viewport().width()))
        self.bar.setSingleStep(20)
        self.bar.setEnabled(hi > lo)

    def _fit(self):
        """Sideways, you can go as far as the longest name you can see right now, no further."""
        f = QFont(self.font())
        f.setBold(True)
        fm, m = QFontMetrics(f), self.model()
        for c in range(1, m.columnCount()):             # refilling the list brings the other columns back
            if not self.isColumnHidden(c):
                self.setColumnHidden(c, True)

        def widest(rows):
            return max((fm.horizontalAdvance(str(m.index(r, 0).data() or '')) for r in rows), default=0) + 20
        n = m.rowCount()
        self._panel_width(max(widest(range(n)), fm.horizontalAdvance(tr('File')) + 60) + 2 * self.frameWidth())
        room = self.viewport().width()
        # the bar's place is kept while any name in the list is too long, so the rows don't jump as you scroll
        for w in (self.bar, self.gap):
            w.setVisible(widest(range(n)) > room)
        top = self.indexAt(self.viewport().rect().topLeft()).row()
        end = self.indexAt(self.viewport().rect().bottomLeft()).row()
        seen = range(max(0, top), (end if end >= 0 else n - 1) + 1)
        self.header().resizeSection(0, max(widest(seen), room))
        self.updateGeometries()

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        self._fit_timer.start(0)

    def wheelEvent(self, ev):
        d = ev.angleDelta()
        step = d.x() or d.y()
        h = self.horizontalScrollBar()
        self._left = getattr(self, '_left', 0) - step * 20 / 120       # small steps: 20 pixels a notch
        move = int(self._left)
        self._left -= move                              # touchpads send tiny amounts: keep what's left over
        h.setValue(h.value() + move)
        ev.accept()                                     # never on to the page or the table


def _item_key(it):
    """A stable name for a row, so we can find it again after the list is rebuilt."""
    g = it.data(0, Qt.ItemDataRole.UserRole + 1)
    if g:
        return ('g',) + tuple(g) if isinstance(g, (tuple, list)) else ('g', g)
    k = it.data(0, Qt.ItemDataRole.UserRole)
    if isinstance(k, (tuple, list)):
        return ('k',) + tuple(k)
    m = it.data(0, Qt.ItemDataRole.UserRole + 2)
    if isinstance(m, str):
        return ('m', m, it.text(0))
    return ('t', it.text(0))


def _walk_items(t):
    stack = [(t.topLevelItem(i), ()) for i in range(t.topLevelItemCount())]
    while stack:
        it, parent = stack.pop()
        path = parent + (_item_key(it),)
        yield it, path
        stack.extend((it.child(j), path) for j in range(it.childCount()))


class bulk:
    """Fill a big tree fast: no auto column sizing or painting while adding rows, size columns once after.
    Keeps your place: scroll position, open/closed groups and the selected row survive the rebuild."""

    def __init__(self, tree, keep_current=True):
        self.t = tree
        self.keep_current = keep_current

    def __enter__(self):
        t = self.t
        self.scroll = t.verticalScrollBar().value()
        flat = not any(t.topLevelItem(i).childCount() for i in range(t.topLevelItemCount()))      # a long flat list: nothing to remember
        self.state = {} if flat else {path: it.isExpanded() for it, path in _walk_items(t) if it.childCount()}
        cur = t.currentItem() if self.keep_current else None
        self.cur = None
        if cur is not None:
            for it, path in _walk_items(t):
                if it is cur:
                    self.cur = path
                    break
        h = self.t.header()
        self.modes = [h.sectionResizeMode(i) for i in range(h.count())]
        for i, m in enumerate(self.modes):
            if m == QHeaderView.ResizeMode.ResizeToContents:
                h.setSectionResizeMode(i, QHeaderView.ResizeMode.Interactive)
        self.t.setUpdatesEnabled(False)
        return self.t

    def __exit__(self, *a):
        t = self.t
        if self.state or self.cur:
            for it, path in _walk_items(t):
                if path in self.state:
                    it.setExpanded(self.state[path])
                if path == self.cur and self.keep_current:
                    t.setCurrentItem(it)
        h = self.t.header()
        for i, m in enumerate(self.modes):
            if m == QHeaderView.ResizeMode.ResizeToContents:
                h.setSectionResizeMode(i, m)
        self.t.setUpdatesEnabled(True)
        sv = self.scroll
        QTimer.singleShot(0, lambda: t.verticalScrollBar().setValue(sv))
        if getattr(self.t, '_pw_name', None) and not getattr(self.t, '_pw_sized', False):
            QTimer.singleShot(0, lambda t=self.t: size_columns(t))     # once the window has its real size
        return False


HEADER_TIPS = {'updates': [tr('The mod in MO2'), tr('The version you have, and the one to get'), tr('What makes sense for this mod. Select it to read more')], 'load_order': [tr('Its place, as in MO2\'s plugin list'), tr('Click a padlock to lock a plugin: LOOT can\'t change what it wins or loses against then'), tr('The plugin file'), tr('The mod it comes from'), tr('Whether it loads in the right place'), tr('In a few words. Select the plugin to read more')], 'load_moves': [tr('The plugin that moved'), tr('Its place before and after'), tr('How far, and which way'), tr('Why LOOT moved it, if that can be known')], 'forms': [tr('The plugin file'), tr('The mod it belongs to'), tr('Which game it was made for: 43 is the 2011 Skyrim, 44 is Special Edition. An arrow means you converted it'), tr('How many entries (weapons, places, quests…) are in it'), tr('Whether it needs converting, and what happened to it'), tr('When you converted it'), tr('In a few words. Select the plugin to read everything')], 'mem_left': [tr('What is remembered. Tick it to clear it. Hover a line to see what it means'), tr('When it last changed'), tr('Its size on disk')], 'bk_list': [tr('The mod, file or plugin. Tick it to clear its backup'), tr('What was done'), tr('When it was done'), tr('Its size on disk. — means no files had to be kept for it'), tr('What you can do with it')], 'fom_left': [tr("Favourite: click a row's ☆ to pin that mod at the top of the list"), tr('The mod (installed with a FOMOD installer)'), tr('Whether any of its patches are still needed')], 'fom_right': [tr('The installer option'), tr('Where it is in the installer: page → group'), tr('The mod this option patches'), tr('Needed (you have the mod it patches but not this patch), done, not needed yet, unclear or a choice'), tr('Why it has that status')], 'fom_changes': [tr('When the change was made'), tr('What changed (patch added, swap, merge…)'), tr('How many files it added, replaced or removed'), tr('Active, or reverted')], 'all_left': [tr("Favourite: click a row's ☆ to pin that mod at the top of the list"), tr('Grouped by the mod patched or by installer (set above)'), tr('How many patch options are in this group'), tr("How many of them you need but haven't installed")], 'all_right': [tr('The mod whose installer has this option'), tr('The installer option'), tr('The mod this option patches'), tr('Needed, done, not needed yet, unclear or a choice'), tr('Why it has that status')], 'pref_left': [tr("Favourite: click a row's ☆ to pin that mod at the top of the list"), tr('The mod (or category)'), tr('How many non-patch choices it has'), tr('How many of its picks another mod overrides')], 'pref_right': [tr('Where it is in the installer: page → group'), tr('The option you picked (italic: worked out from the files)'), tr("The options you didn't pick"), tr('What reads these files, and which mods in your list do'), tr("Active, overridden, expected, physics, identical, not chosen or can't tell"), tr('The copy the game actually loads')], 'pref_files': [tr('A file of the selected choice that another mod replaces'), tr('Your copy (not used by the game)'), tr('The copy the game uses, and the mod it comes from')], 'cfg_mods2': [tr("Favourite: click a row's ☆ to pin that mod at the top of the list"), tr('The mod (source mod or affected mod, set above)'), tr('How many config files are listed for it'), tr('⚠ one of its files loses a conflict · ✓ one of its files wins')], 'cfg_files': [tr('The config file'), tr('Its folder inside the mod'), tr('What kind of settings file it is'), tr('Whether another mod has the same file: wins over / loses to (click to jump to the other copy)'), tr('The mods or DLLs this file changes'), tr('The mod the file comes from'), tr('When you last edited it. Files you edited are highlighted in blue (✎), at the top, and listed under Current projects'), tr('The plugin keeps its own copy of every file you edit: In use, or Replaced / Missing when something else changed the file')], 'chk_left': [tr("Favourite: click a row's ☆ to pin that mod at the top of the list"), tr('The mod'), tr('How many checks found a problem')], 'chk_right': [tr('What was checked'), tr('OK or Problem'), tr('What was found'), tr('How to fix it')], 'sto_left': [tr('A file the plugin keeps'), tr('When the plugin last read it'), tr('When the plugin last wrote it'), tr('Its size on disk')], 'sto_right': [tr('When it happened'), tr('Read, write, delete, rename…'), tr('The file or folder'), tr('More about it')], 'conflicts': [tr("The file, then every mod's copy of it (★ = yours)"), tr('The mod the copy comes from'), tr('Its place in your mod list (higher loads later and wins)'), tr('Loads, loses or hidden')]}


# column widths you set by dragging are remembered (saved to "ui - <instance>.json" in the data folder)
UI_STATE = {'columns': {}}
UI_SAVE = [None]          # set by the plugin: function that writes UI_STATE


def _col_min(t, i):
    """A column never gets narrower than its own name. (The per-table widths given to make_tree are only
    the starting widths for status blocks; you can drag those narrower too.)"""
    if t.isColumnHidden(i):
        return 0
    h = t.header()
    name = t.headerItem().text(i) if t.headerItem() is not None else ''
    return max(h.minimumSectionSize(), h.fontMetrics().horizontalAdvance(name) + 18)


def _share(t, widths, cols, delta):
    """Give (delta > 0) or take (delta < 0) space across `cols`, each in proportion to its width,
    never below its minimum. Returns what couldn't be placed."""
    left = delta
    for _ in range(6):                                   # a column that hits its minimum drops out
        if not left:
            break
        live = [c for c in cols if left > 0 or widths[c] > _col_min(t, c)]
        tot = sum(widths[c] for c in live)
        if not live or tot <= 0:
            break
        done = 0
        for c in live:
            share = int(left * widths[c] / tot)
            nw = max(_col_min(t, c), widths[c] + share)
            done += nw - widths[c]
            widths[c] = nw
        if done == 0:                                    # rounding: hand out single pixels
            step = 1 if left > 0 else -1
            for c in live:
                if left == 0:
                    break
                if step > 0 or widths[c] > _col_min(t, c):
                    widths[c] += step
                    left -= step
            continue
        left -= done
    return left


def _push(t, widths, cols, room):
    """Take `room` pixels from `cols` one after another: the first one down to its name, then the next.
    Returns what couldn't be taken."""
    for c in cols:
        give = min(room, max(0, widths[c] - _col_min(t, c)))
        widths[c] -= give
        room -= give
        if room <= 0:
            break
    return room


def _apply(t, widths):
    """Set all widths so they add up exactly to the visible width (right edge anchored)."""
    h = t.header()
    total = t.viewport().width()
    n = len(widths)
    widths = [0 if t.isColumnHidden(i) else max(_col_min(t, i), int(w)) for i, w in enumerate(widths)]
    diff = total - sum(widths)
    if diff:
        seen = [i for i in range(n) if not t.isColumnHidden(i)]
        rest = _share(t, widths, [i for i in t._pw_stretch if i in seen] or seen[-1:], diff)
        if rest:                                         # wide columns at their minimum: everyone gives a little
            _share(t, widths, seen, rest)
    t._pw_sizing = True
    try:
        for i, w in enumerate(widths):
            h.resizeSection(i, w)
    finally:
        t._pw_sizing = False


def size_columns(t, fit=False):
    """First time: your saved proportions, else fit to contents and give the rest to the wide columns."""
    h = t.header()
    n = h.count()
    total = t.viewport().width()
    if total < 200:
        QTimer.singleShot(50, lambda: size_columns(t, fit))
        return
    saved = UI_STATE['columns'].get(t._pw_name)
    if saved and len(saved) == n and not fit and all(isinstance(x, float) and x <= 1 for x in saved):
        fit_ = getattr(t, '_pw_fit', ())
        widths = [max(x * total, t._pw_min.get(i, 0)) if i in fit_ else x * total for i, x in enumerate(saved)]
    else:
        t._pw_sizing = True
        try:
            widths = []
            for i in range(n):
                if i in t._pw_stretch or t.isColumnHidden(i):
                    widths.append(0)
                elif i in t._pw_min:
                    widths.append(t._pw_min[i])          # status blocks / buttons: exactly what they need
                else:
                    t.resizeColumnToContents(i)
                    widths.append(min(h.sectionSize(i), total // 5))
        finally:
            t._pw_sizing = False
        room = max(0, total - sum(widths))
        for i in t._pw_stretch:
            widths[i] = max(120, room // max(1, len(t._pw_stretch)))
        if fit:
            UI_STATE['columns'].pop(t._pw_name, None)
            if UI_SAVE[0]:
                UI_SAVE[0]()
    _apply(t, widths)
    t._pw_sized = True


def _save_props(t):
    h = t.header()
    total = sum(h.sectionSize(i) for i in range(h.count())) or 1
    UI_STATE['columns'][t._pw_name] = [h.sectionSize(i) / total for i in range(h.count())]
    if UI_SAVE[0]:
        UI_SAVE[0]()


# NOTE: Moves a column edge with the mouse. The columns give way from the far end, so the one you're reading
# shrinks last.
# More: docs/how-it-was-made/window.md#dragging-a-column
def _col_moved(t, i, old, new):
    """Drag an edge and it pushes the columns on that side together, starting at the far end: the last one shrinks
    down to its own name, then the next one in, and so on. The table's right edge stays put.
    Worked out from the widths when the drag started (Qt reports start width + mouse distance), so
    each step is exactly as far as the mouse moved."""
    if getattr(t, '_pw_sizing', False) or not getattr(t, '_pw_sized', False):
        return
    h = t.header()
    n = h.count()
    t._pw_sizing = True
    try:
        after = next((c for c in range(i + 1, n) if not t.isColumnHidden(c)), None)
        if after is None:
            h.resizeSection(i, old)                 # the right border doesn't move
            return
        cur = [h.sectionSize(c) for c in range(n)]
        cur[i] = old
        drag = getattr(t, '_pw_drag', None)
        if getattr(t, '_pw_pressed', False):
            if drag is None or drag[0] != i:
                drag = t._pw_drag = (i, list(cur))
            base = list(drag[1])
        else:
            base = cur                               # resized from code: step from where it is now
        widths = list(base)
        d = new - base[i]
        if d >= 0:
            # dragged right: this column grows, the right-most column makes room first
            widths[i] = base[i] + d - _push(t, widths, range(n - 1, i, -1), d)
        else:
            # dragged left: the left-most column makes room first, the one right of the edge gets it
            widths[after] += -d - _push(t, widths, range(0, i + 1), -d)
        for c in range(n):
            if h.sectionSize(c) != widths[c]:
                h.resizeSection(c, widths[c])
    finally:
        t._pw_sizing = False
    _save_props(t)


class _HeaderPress(QObject):
    """Knows when a column edge is being dragged, so a drag is measured from where it started."""

    def __init__(self, t):
        super().__init__(t)
        self.t = t

    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Type.MouseButtonPress:
            self.t._pw_pressed, self.t._pw_drag = True, None
        elif ev.type() == QEvent.Type.MouseButtonRelease:
            self.t._pw_pressed, self.t._pw_drag = False, None
        return False


class _ViewportWatch(QObject):
    """When the window is resized, the wide columns grow/shrink so the table always fits exactly."""

    def __init__(self, t):
        super().__init__(t)
        self.t = t

    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Type.Resize and getattr(self.t, '_pw_sized', False):
            h = self.t.header()
            _apply(self.t, [h.sectionSize(i) for i in range(h.count())])
        return False


def column_label(t, c):
    name = t.headerItem().text(c)
    return {'☆': tr('☆ Favourite'), '⚠': tr('⚠ Overridden'), '': tr('⚠ Conflict mark')}.get(name, name)


def show_column(t, c, on):
    """Show or hide a column. The others share its room; it gets a fair width back when it returns."""
    if on == (not t.isColumnHidden(c)) or c in t._pw_locked:
        return
    h = t.header()
    n = h.count()
    widths = [0 if t.isColumnHidden(i) else h.sectionSize(i) for i in range(n)]
    kept = t.__dict__.setdefault('_pw_last', {})
    if not on:
        kept[c] = widths[c]
        widths[c] = 0
    else:
        widths[c] = kept.get(c) or t._pw_min.get(c) or 130
    t._pw_sizing = True                                 # not a drag
    try:
        t.setColumnHidden(c, not on)
    finally:
        t._pw_sizing = False
    if on:                                              # everyone makes room for it, in proportion
        others = [i for i in range(n) if i != c and not t.isColumnHidden(i)]
        _share(t, widths, others, t.viewport().width() - sum(widths))
    _apply(t, widths)
    names = [lang.english(t.headerItem().text(i)) for i in range(n) if i not in t._pw_locked and t.isColumnHidden(i)]
    UI_STATE.setdefault('hidden', {})[t._pw_name] = names
    if not names:
        UI_STATE['hidden'].pop(t._pw_name)
    _save_props(t)
    t._pw_dots.place()


def show_all_columns(t):
    for c in range(t.columnCount()):
        show_column(t, c, True)


def column_menu(t, at, clicked=-1):
    """Right-click on the column names."""
    m = QMenu(t)
    can = [c for c in range(t.columnCount()) if c not in t._pw_locked]
    hide = None
    if clicked in can and not t.isColumnHidden(clicked):
        hide = m.addAction(tr('Hide "{column_label}"', column_label=column_label(t, clicked)))
        m.addSeparator()
    ticks = {}
    for c in range(t.columnCount()):
        a = m.addAction(column_label(t, c))
        a.setCheckable(True)
        a.setChecked(c in t._pw_locked or not t.isColumnHidden(c))
        a.setEnabled(c in can)                          # greyed out: always shown
        ticks[a] = c
    m.addSeparator()
    every = m.addAction(tr('Show all columns'))
    every.setEnabled(any(t.isColumnHidden(c) for c in can))
    fit = m.addAction(tr('Fit columns to contents'))
    got = m.exec(at)
    if got is None:
        return
    if got is hide:
        show_column(t, clicked, False)
    elif got in ticks:
        show_column(t, ticks[got], t.isColumnHidden(ticks[got]))
    elif got is every:
        show_all_columns(t)
    elif got is fit:
        size_columns(t, fit=True)


class _Dot(QWidget):
    """The mark above the column names where one or more columns are hidden."""

    def __init__(self, t, cols, parent):
        super().__init__(parent)
        self.t, self.cols = t, cols
        self.setFixedSize(14, 12)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip('\n'.join(tr('{column_label}: hidden', column_label=column_label(t, c)) for c in cols)
                        + tr('\n\nClick to show all hidden columns again'))

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor('#ffb000'))
        p.drawEllipse(QRectF(3, 2, 8, 8))
        p.end()

    def mouseReleaseEvent(self, ev):
        t = self.t
        if ev.button() == Qt.MouseButton.LeftButton:
            QTimer.singleShot(0, lambda: show_all_columns(t))       # after this: it removes the dot itself


# NOTE: A yellow dot where a column is hidden, so you don't forget about it.
# More: docs/how-it-was-made/window.md#hiding-a-column
class HiddenDots(QObject):
    """Keeps a dot above the names at every place where columns of this table are hidden."""

    def __init__(self, t):
        super().__init__(t)
        self.t, self.dots, self.watched = t, [], []
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.place)
        t.header().sectionResized.connect(lambda *_: self.timer.start(0))
        t.installEventFilter(self)

    def eventFilter(self, obj, ev):
        if ev.type() in (QEvent.Type.Resize, QEvent.Type.Move, QEvent.Type.Show, QEvent.Type.Hide):
            self.timer.start(0)
        return False

    def _page(self):
        """What the dots are drawn on: the tab page (or window) the table is in, so they can sit above the table."""
        w = self.t.parentWidget()
        while w is not None and not w.isWindow() and not isinstance(w.parentWidget(), QStackedWidget):
            if w not in self.watched:                   # a divider moving it counts too
                self.watched.append(w)
                w.installEventFilter(self)
            w = w.parentWidget()
        return w

    def place(self):
        t = self.t
        for d in self.dots:
            d.hide()
            d.deleteLater()
        self.dots = []
        page = self._page()
        if page is None or not t.isVisible():
            return
        h, n = t.header(), t.columnCount()
        gaps, run = [], []
        for c in range(n):
            if t.isColumnHidden(c):
                if c not in t._pw_locked:
                    run.append(c)
            else:
                if run:
                    gaps.append((run, h.sectionViewportPosition(c)))
                run = []
        if run:
            gaps.append((run, t.viewport().width()))
        for cols, x in gaps:
            d = _Dot(t, cols, page)
            at = h.viewport().mapTo(page, QPoint(x, 0))
            d.move(max(0, at.x() - d.width() // 2), max(0, at.y() - d.height() - 1))
            d.show()
            d.raise_()
            self.dots.append(d)


def set_chip(item, col, style, tip=None):
    item.setData(col, CHIP_ROLE, tuple(style[:3]))
    item.setToolTip(col, tip if tip is not None else style[3])


def make_tree(headers, chip_cols=(), stretch=(), name=None, mins=None, tree=None):
    t = tree or QTreeWidget()
    t.setColumnCount(len(headers))
    t.setHeaderLabels(headers)
    t.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
    t.setUniformRowHeights(True)
    h = t.header()
    h.setStretchLastSection(False)
    t._pw_name = name or '/'.join(headers)
    t._pw_stretch = tuple(stretch)
    t._pw_min = dict(mins or {})          # column -> minimum width (status blocks, buttons)
    t._pw_sized = False
    for i in range(len(headers)):
        h.setSectionResizeMode(i, QHeaderView.ResizeMode.Interactive)      # drag the edges to resize
    h.setMinimumSectionSize(30)
    h.sectionResized.connect(lambda i, o, n_, t=t: _col_moved(t, i, o, n_))
    t.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    t._pw_watch = _ViewportWatch(t)
    t._pw_press = _HeaderPress(t)
    h.viewport().installEventFilter(t._pw_press)
    t.viewport().installEventFilter(t._pw_watch)
    # the names stay: without them you can't tell the rows apart (and the group rows live in the ☆ column)
    t._pw_locked = {0, 1} if headers[0] == '☆' else {0}
    t._pw_dots = HiddenDots(t)
    for c in range(len(headers)):
        if c not in t._pw_locked and lang.english(headers[c]) in UI_STATE.get('hidden', {}).get(t._pw_name, []):
            t.setColumnHidden(c, True)
    h.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
    h.customContextMenuRequested.connect(lambda pos, t=t: column_menu(t, t.header().viewport().mapToGlobal(pos),
                                                                         t.header().logicalIndexAt(pos)))
    for i, tip in enumerate(HEADER_TIPS.get(t._pw_name, [])):
        if i < len(headers) and tip:
            t.headerItem().setToolTip(i, tip)
    for c in chip_cols:
        t.setItemDelegateForColumn(c, ChipDelegate(t))
    return t


def small_button(label, tip=''):
    """Compact button for table rows."""
    b = QPushButton(label)
    b.setToolTip(tip)
    b.setStyleSheet('QPushButton { padding: 0px 6px; margin: 0px; font-size: 8pt; min-height: 0px; }')
    b.setFixedHeight(18)
    b.setSizePolicy(b.sizePolicy().horizontalPolicy(), b.sizePolicy().verticalPolicy())
    return b


def cell(*buttons):
    """Buttons sized to their text, right-aligned in a table cell."""
    box = QWidget()
    l = QHBoxLayout(box)
    l.setContentsMargins(0, 0, 2, 0)
    l.setSpacing(2)
    l.addStretch(1)
    for b in buttons:
        l.addWidget(b)
    return box


def header_item(text, tint=None, cols=4):
    g = QTreeWidgetItem([text])
    g.setFlags(Qt.ItemFlag.ItemIsEnabled)
    f = QFont(g.font(0))
    f.setBold(True)
    g.setFont(0, f)
    if tint:
        for c in range(cols):
            g.setBackground(c, QBrush(QColor(tint)))
    return g


def toggle_row(labels, on_change, start=0, tips=()):
    box = QHBoxLayout()
    grp = QButtonGroup(box)
    grp.setExclusive(True)
    for i, lab in enumerate(labels):
        b = QPushButton(lab)
        if i < len(tips) and tips[i]:
            b.setToolTip(tips[i])
        b.setCheckable(True)
        b.setChecked(i == start)
        grp.addButton(b, i)
        box.addWidget(b)
    grp.idClicked.connect(lambda i: on_change(i))
    box.grp = grp
    return box


class DayPicker(QWidget):
    """◀ [date ▾] ▶ : one page per day. extra: [(key, label)] entries above the dates; the key 'all' = every day."""

    def __init__(self, on_change, extra=(('all', tr('All days')),)):
        super().__init__()
        self.extra, self.on_change, self.days = list(extra), on_change, []
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        self.newer, self.older = QPushButton('◀'), QPushButton('▶')
        self.newer.setToolTip(tr('Newer day'))
        self.older.setToolTip(tr('Older day'))
        self.box = QComboBox()
        self.box.setMinimumWidth(230)
        self.box.setMaxVisibleItems(20)
        self.box.setToolTip(tr('Pick a day'))
        for b in (self.newer, self.older):
            b.setFixedWidth(34)
        self.newer.clicked.connect(lambda: self.step(-1))
        self.older.clicked.connect(lambda: self.step(1))
        self.box.activated.connect(lambda _i: (self._buttons(), self.on_change()))
        for w in (self.newer, self.box, self.older):
            row.addWidget(w)
        self.set_days([])
        self.box.setCurrentIndex(-1)            # nothing picked yet: the first real fill starts on the newest day

    def day(self):
        return self.box.currentData()

    def set_days(self, days, unit=lambda n: tr('{n} entr{y}', n=n, y='y' if n == 1 else 'ies')):
        """days: [(day, count)], newest first. Keeps the picked day; starts on the newest."""
        cur = self.day()
        self.days = [d for d, _n in days]
        self.box.blockSignals(True)
        self.box.clear()
        for k, label in self.extra:
            self.box.addItem(label, k)
        if self.extra and days:
            self.box.insertSeparator(self.box.count())
        for d, n in days:
            self.box.addItem(f'{engine.day_name(d, True)}  ({unit(n)})', d)
        keys = [k for k, _l in self.extra]
        self.box.blockSignals(False)
        self.pick(cur if cur in self.days or cur in keys else (self.days[0] if self.days else (keys or [None])[0]))

    def pick(self, key):
        i = self.box.findData(key)
        if i >= 0:
            self.box.setCurrentIndex(i)
        self._buttons()

    def step(self, by):
        d = self.day()
        i = self.days.index(d) + by if d in self.days else 0
        if 0 <= i < len(self.days):
            self.pick(self.days[i])
            self.on_change()

    def _buttons(self):
        d = self.day()
        i = self.days.index(d) if d in self.days else None
        self.newer.setEnabled(i is not None and i > 0)
        self.older.setEnabled(bool(self.days) if i is None else i < len(self.days) - 1)


def named(plugin):
    """'Cloaks.esp' -> 'Cloaks of Skyrim (Cloaks.esp)' when the mod is known."""
    from .installer import find_mod
    who = find_mod('label', plugin)
    return f'{who} ({plugin})' if who and who != plugin else plugin


def why_text(r):
    st = r['status']
    if st == engine.STATUS_TODO:
        return tr('You have {triggers}; patch not installed', triggers=", ".join(r["triggers"]) or tr("what it needs"))
    if st == engine.STATUS_WAIT:
        miss = r.get('missing') or r['deps']
        return tr('Needs {named}: not installed or not enabled', named=", ".join(named(d) for d in miss))
    if st == engine.STATUS_DONE:
        return tr('Patch installed')
    if st == engine.STATUS_UNNEEDED:
        return r.get('reason') or tr('Installed, but the mod it patches isn\'t active')
    if st == engine.STATUS_ALT and r.get('covered_how') == 'files':
        return tr('Already installed: "{covered_by}" put this patch\'s files in', covered_by=r["covered_by"])
    if st == engine.STATUS_ALT and r.get('covered_how') == 'hidden':
        return tr('Covered by "{covered_by}", which you picked: the installer leaves this page out because of it', covered_by=r["covered_by"])
    if st == engine.STATUS_ALT and r.get('covered_by'):
        return (tr('Covered by "{covered_by}", which you installed: it patches the same mods ({triggers}) and more', covered_by=r["covered_by"], triggers=", ".join(r.get("triggers") or [])))
    if st == engine.STATUS_ALT:
        return (tr('You picked "{picked}" in this group', picked=", ".join(r["picked"])) if r.get('picked')
                else tr('You picked another option in this group'))
    if st == engine.STATUS_IGNORED:
        return tr('On your ignore list: {reason}', reason=r.get("reason") or tr("no reason given"))
    if st == engine.STATUS_INFO:
        return r.get('reason') or tr('The installer doesn\'t say which mod this is for')
    if st == engine.STATUS_SETTING:
        return r.get('reason') or STATUS_STYLE[st][3]
    if st == engine.STATUS_CHOICE and r.get('reason'):
        return r['reason']
    if st == engine.STATUS_CHOICE:
        return tr('A look you can pick (uses another mod), not a patch: see Preferences')
    return STATUS_STYLE.get(st, ('', '', '', ''))[3]


class PatchWatchDialog(QDialog):
    TAB_FOMODS, TAB_ALL, TAB_PREFS, TAB_CONFIGS, TAB_CHECKS, TAB_LOAD, TAB_UPDATES, TAB_FORMS, TAB_STORAGE, TAB_PATHS, \
        TAB_HIST, TAB_SETTINGS, TAB_MEMORY = range(13)

    def __init__(self, plugin, parent):
        super().__init__(parent)
        self.p = plugin
        self.setWindowTitle('Fomod & Config Manager')
        self.setWindowIcon(entry.icon())
        self.resize(1250, 740)
        self._open = {}            # remembered open/closed groups: key -> bool
        self._stale = set()
        self._overrides_done = False
        favs = UI_STATE.setdefault('favorites', [])
        for m in UI_STATE.pop('cfg_favorites', []) or []:      # older single-tab favourites
            if m not in favs:
                favs.append(m)
        lay = QVBoxLayout(self)
        lay.addWidget(self._build_why())
        self.tabs = look.Tabs()
        self._middle = QHBoxLayout()                    # the menu goes in front once all pages are there
        self._middle.setSpacing(8)
        self._middle.addWidget(self.tabs, 1)
        lay.addLayout(self._middle, 1)

        # ---- FOMODs ------------------------------------------------------------
        fw = QWidget()
        fl = QVBoxLayout(fw)
        fl.addWidget(self._intro(tr('Every mod installed with a FOMOD. Pick a mod on the left to see its patch options '
                                    'on the right. Mods that need a patch are in <b>Mods to patch</b>.')))
        row = QHBoxLayout()
        row.addLayout(self._legend())
        row.addWidget(QLabel(tr('Search:')))
        self.fsearch = self._search(lambda: self._fill_fomods(), tr('mod or option…'))
        row.addWidget(self.fsearch, 1)
        fl.addLayout(row)
        self.fmods = self._left(['☆', tr('Mod'), tr('Status')], 'fom_left', chip_cols=(2,), mins={0: 26, 2: 150})
        self.fopts = make_tree([tr('Option'), tr('Page → group'), tr('Patch for'), tr('Status'), tr('Why')], chip_cols=(3,),
                               stretch=(0, 1, 2, 4), name='fom_right', mins={3: 150})
        self.fopts.setRootIsDecorated(False)
        self.fopts.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.fopts.customContextMenuRequested.connect(lambda pos: self._opt_row_menu(self.fopts, pos))
        self.fmods.currentItemChanged.connect(lambda c, p_: self._fill_fom_opts())
        self.fopts.currentItemChanged.connect(lambda c, p_: self._fom_buttons())
        self.fopts.itemDoubleClicked.connect(lambda it, c: self._show_option(it.data(0, MOD_ROLE)))
        self.fchanges = make_tree([tr('When'), tr('Change'), tr('Files'), tr('Status')], stretch=(1,), name='fom_changes',
                                  mins={0: 165, 2: 190, 3: 150})
        self.fchanges.setRootIsDecorated(True)
        self.fchanges.setToolTip(tr('Changes this plugin made to the mod. Click the arrow to see every file that was '
                                    'added, replaced or removed.'))
        self.fchanges.currentItemChanged.connect(lambda c, p_: self._fom_buttons())
        fl.addWidget(self._pane(self.fmods, self.fopts, self.fchanges), 1)
        self.f_note = QLabel()
        self.f_patch = QPushButton(tr('Install needed patches'))
        self.f_patch.setToolTip(tr('Add only the needed patches to this mod: no reinstall, no Merge/Replace question.\n'
                                   'Anything it overwrites is backed up, and Revert change undoes it.'))
        self.f_patch.clicked.connect(lambda: self._sel(self.fmods) and self.p.install_needed(self._sel(self.fmods)))
        self.f_unpatch = QPushButton(tr('Remove unneeded patches'))
        self.f_unpatch.setToolTip(tr('Take out only the patches tagged "Not needed" (their mod isn\'t active): no '
                                     'reinstall.\nRemoved files are backed up, and Revert change puts them back.'))
        self.f_unpatch.clicked.connect(lambda: self._sel(self.fmods) and self.p.remove_unneeded(self._sel(self.fmods)))
        self.f_revert = QPushButton(tr('Revert change'))
        self.f_revert.setToolTip(tr('Undo the selected change below: puts the mod\'s files and choices back as they were'))
        self.f_revert.clicked.connect(self._revert_selected)
        self.f_reinstall = QPushButton(tr('Reinstall mod'))
        self.f_reinstall.setToolTip(tr('Open this mod\'s installer with your previous choices restored.'))
        self.f_reinstall.clicked.connect(lambda: self._sel(self.fmods) and self.p.reinstall(self._sel(self.fmods)))
        self.f_skip = QPushButton(tr('Skip option…'))
        self.f_skip.setToolTip(tr('Stop flagging the selected option(s).'))
        self.f_skip.clicked.connect(lambda: self._skip_from(self.fopts))
        self.f_cfg = QPushButton(tr('Config files'))
        self.f_cfg.setToolTip(tr('Show this mod\'s config files in the Config files tab.'))
        self.f_cfg.clicked.connect(lambda: self._sel(self.fmods) and self.show_configs_for(self._sel(self.fmods)))
        fl.addLayout(self._bar(self.f_note, self.f_patch, self.f_unpatch, self.f_revert, self.f_reinstall, self.f_skip, self.f_cfg))
        self.tabs.addTab(fw, 'FOMODs')

        # ---- All patch options ---------------------------------------------------
        aw = QWidget()
        al = QVBoxLayout(aw)
        al.addWidget(self._intro(tr('Every <b>patch option</b> inside every FOMOD you\'ve installed. Pick a group on the '
                                    'left; select an option for details (page, requirements, files).')))
        row = QHBoxLayout()
        row.addWidget(QLabel(tr('Search:')))
        self.search = self._search(lambda: self._fill_all(), tr('mod or option…'))
        row.addWidget(self.search, 2)
        row.addWidget(QLabel(tr('  Show:')))
        self.filter = QComboBox()
        self.filter.addItems([tr('All')] + [STATUS_TEXT[k] for k in PATCH_ORDER])
        self.filter.currentIndexChanged.connect(lambda _: self._fill_all())
        row.addWidget(self.filter)
        row.addWidget(QLabel(tr('  Group by:')))
        self.group_by = toggle_row([tr('Patch for'), tr('Installer')], lambda i: self._fill_all(),
                                   tips=(tr('Group patch options by the mod they patch.'), tr('Group patch options by the installer (FOMOD) they come from.')))
        row.addLayout(self.group_by)
        row.addStretch(1)
        al.addLayout(row)
        self.counts = QHBoxLayout()
        al.addLayout(self.counts)
        self.agroups = self._left(['☆', tr('Group'), tr('Patches'), tr('Needed')], 'all_left', mins={0: 26, 2: 60, 3: 60})
        self.all = make_tree([tr('Installer'), tr('Option'), tr('Patch for'), tr('Status'), tr('Why')], chip_cols=(3,), stretch=(0, 1, 2, 4),
                             name='all_right', mins={3: 150})
        self.all.setRootIsDecorated(False)
        self.all.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.all.customContextMenuRequested.connect(lambda pos: self._opt_row_menu(self.all, pos))
        self.agroups.currentItemChanged.connect(lambda c, p_: self._fill_all_opts())
        self.all.currentItemChanged.connect(lambda cur, prev: self._details(cur))
        self.detail = QTextBrowser()
        al.addWidget(self._pane(self.agroups, self.all, self.detail), 1)
        self.a_note = QLabel()
        self.d_reinstall = QPushButton(tr('Reinstall mod'))
        self.d_reinstall.setToolTip(tr('Open the selected option\'s installer with your previous choices restored.'))
        self.d_reinstall.clicked.connect(lambda: self._cur_row and self.p.reinstall(self._cur_row['installer']))
        self.d_skip = QPushButton(tr('Skip option…'))
        self.d_skip.setToolTip(tr('Stop flagging the selected option(s).'))
        self.d_skip.clicked.connect(lambda: self._skip_from(self.all))
        al.addLayout(self._bar(self.a_note, self.d_reinstall, self.d_skip))
        self._cur_row = None
        self.tabs.addTab(aw, tr('All patch options'))

        # ---- Preferences -----------------------------------------------------------
        pw = QWidget()
        pl = QVBoxLayout(pw)
        pl.addWidget(self._intro(tr('The choices you made that <b>aren\'t patches</b>: armor replacers, body, texture size, '
                                    'physics presets… Pick a mod on the left; select a choice to see its files below. '
                                    '<b>Overridden</b> = a mod later in your list replaces your pick.')))
        row = QHBoxLayout()
        row.addWidget(QLabel(tr('Search:')))
        self.psearch = self._search(lambda: self._fill_prefs(), tr('mod, group or option…'))
        row.addWidget(self.psearch, 2)
        row.addWidget(QLabel(tr('  Show:')))
        self.pshow = toggle_row([tr('All'), tr('Overridden only')], lambda i: self._fill_prefs(),
                                 tips=(tr('Show every preference choice.'), tr('Show only choices that a mod lower in your list replaces.')))
        row.addLayout(self.pshow)
        row.addWidget(QLabel(tr('  List by:')))
        self.pgroup = toggle_row([tr('Mod'), tr('Category')], lambda i: self._fill_prefs(),
                                  tips=(tr('List by the mod the choice belongs to.'), tr('List by kind of choice: armor, body, textures, physics…')))
        row.addLayout(self.pgroup)
        row.addStretch(1)
        pl.addLayout(row)
        leg = QHBoxLayout()
        leg.addWidget(QLabel(tr('Legend:')))
        for k in ('active', 'overridden', 'expected', 'physics', 'either', 'notchosen', 'unknown'):
            leg.addWidget(status_chip(None, style=PREF_STYLE[k]))
        leg.addStretch()
        pl.addLayout(leg)
        self.pmods = self._left(['☆', tr('Mod'), tr('Choices'), '⚠'], 'pref_left', mins={0: 26, 2: 60, 3: 40})
        self.prefs = make_tree([tr('Page → group'), tr('You picked'), tr('Other options'), tr('Used by'), tr('Status'), tr('Actual file')],
                               chip_cols=(3, 4), stretch=(0, 1, 2, 5), name='pref_right', mins={3: 115, 4: 175})
        self.prefs.setRootIsDecorated(False)
        self.pfiles = make_tree([tr('File'), tr('Yours (loses)'), tr('Actual (loads in game)')], stretch=(0, 1, 2), name='pref_files')
        self.pfiles.setRootIsDecorated(False)
        self.pmods.currentItemChanged.connect(lambda c, p_: self._fill_pref_choices())
        self.prefs.currentItemChanged.connect(lambda c, p_: self._fill_pref_files())
        self.pfiles.currentItemChanged.connect(lambda c, p_: self._pref_buttons())
        pl.addWidget(self._pane(self.pmods, self.prefs, self.pfiles), 1)
        self.p_note = QLabel()
        self.pb_view = QPushButton(tr('View yours'))
        self.pb_view.setToolTip(tr('Your copy of the selected file (the one that loses), read-only'))
        self.pb_view.clicked.connect(lambda: self._pf() and self.view_file(self._pf()['mine'], self._pf()['w']['mine']))
        self.pb_edit = QPushButton(tr('Edit actual'))
        self.pb_edit.setToolTip(tr('Edit the copy that actually loads (backed up first)'))
        self.pb_edit.clicked.connect(lambda: self._pf() and self._edit_path(self._pf()['actual']))
        self.pb_cmp = QPushButton(tr('Compare'))
        self.pb_cmp.setToolTip(tr('Show your copy and the copy that loads side by side, with the differences marked'))
        self.pb_cmp.clicked.connect(lambda: self._pf() and self.compare_files(self._pf()['mine'], self._pf()['actual'],
                                                                              self._pf()['w']))
        self.pb_folder = QPushButton(tr('Open folder'))
        self.pb_folder.setToolTip(tr('Open the folder of the copy that loads in Explorer'))
        self.pb_folder.clicked.connect(lambda: self._pf() and self._open_path(self._pf()['actual'], folder=True))
        self.pb_body = QPushButton(tr('Open BodySlide'))
        self.pb_body.setToolTip(tr('Start BodySlide through MO2; the option name is copied to the clipboard'))
        self.pb_body.clicked.connect(self._pref_bodyslide)
        self.pb_cfg = QPushButton(tr('Edit config'))
        self.pb_cfg.setToolTip(tr('Open the physics/config file the game uses'))
        self.pb_cfg.clicked.connect(self._pref_edit_config)
        self.pb_conf = QPushButton(tr('Conflicts…'))
        self.pb_conf.setToolTip(tr('Every copy of this choice\'s files, which one loads, and ways to resolve it'))
        self.pb_conf.clicked.connect(self._pref_conflicts)
        self.pb_set = QPushButton(tr('Set my choice…'))
        self.pb_set.setToolTip(tr('Tell the plugin which option you picked when it can\'t work it out. '
                                  'Only the saved record changes; no files are touched.'))
        self.pb_set.clicked.connect(self._pref_set_choice)
        self.prefs.itemDoubleClicked.connect(lambda it, c: self._pref_conflicts())
        self.pb_change = QPushButton(tr('Change choices'))
        self.pb_change.setToolTip(tr('Reopen this mod\'s installer with your choices restored'))
        self.pb_change.clicked.connect(lambda: self._pref_mod() and self.p.reinstall(self._pref_mod(), prefs=True))
        pl.addLayout(self._bar(self.p_note, self.pb_view, self.pb_edit, self.pb_cmp, self.pb_folder,
                               self.pb_body, self.pb_cfg, self.pb_conf, self.pb_set, self.pb_change))
        self.tabs.addTab(pw, tr('Preferences'))

        # ---- Config files (pick a mod on the left, its files on the right)
        cfw = QWidget()
        cfl = QVBoxLayout(cfw)
        cfl.addWidget(self._intro(tr('Pick a mod on the left to see its <b>settings files</b> on the right. Rows in '
                                     '<span style="color:#3c9a4a"><b>green</b></span> win a conflict (the game uses them), '
                                     '<span style="color:#e07b1a"><b>orange</b></span> lose (another mod\'s copy replaces '
                                     'them): the <b>Conflict</b> column names the other half. Double-click a file to edit '
                                     'it: the original is backed up first and every version is kept. Files you edited are '
                                     '<span style="color:#5a9ae6"><b>blue</b></span>, at the top, and gathered under <b>Current '
                                     'projects</b>.')))
        row = QHBoxLayout()
        row.addWidget(QLabel(tr('Search:')))
        self.csearch = QLineEdit()
        self.csearch.setClearButtonEnabled(True)
        self.csearch.setPlaceholderText(tr('mod or file name…'))
        self.csearch.textChanged.connect(lambda _: self._fill_configs())
        row.addWidget(self.csearch, 2)
        row.addWidget(QLabel(tr('  List mods by:')))
        self.cgroup = toggle_row([tr('Source mod'), tr('Affected mod')], lambda i: self._fill_configs(),
                                  tips=(tr('List by the mod that contains the config file.'), tr('List by the mod or DLL the config file changes.')))
        row.addLayout(self.cgroup)
        row.addWidget(QLabel(tr('  Show:')))
        self.c_set = QCheckBox(tr('Settings'))
        self.c_dist = QCheckBox(tr('Distributor rules'))
        self.cother = QCheckBox(tr('Other files'))
        self.c_set.setChecked(True)
        self.c_dist.setChecked(True)
        self.c_set.setToolTip(tr('.ini / .toml / .yaml / .cfg and CBPC physics configs'))
        self.c_dist.setToolTip(tr('KID / SPID / FLM / _DISTR rule files'))
        self.cother.setToolTip(tr('Data files most people never edit: translations, JSON/XML data, presets, Nemesis lists'))
        for c in (self.c_set, self.c_dist, self.cother):
            c.toggled.connect(lambda _: self._fill_configs())
            row.addWidget(c)
        row.addStretch(1)
        cfl.addLayout(row)
        trow = QHBoxLayout()
        trow.addWidget(QLabel(tr('File types:')))
        self.c_types = {}
        for ext in ('.ini', '.toml', '.yaml', '.yml', '.cfg', '.json', '.txt', '.xml', '.jslot'):
            c = QCheckBox(ext)
            c.setChecked(ext not in UI_STATE.get('cfg_types_off', []))
            c.setToolTip(tr('Show {ext} files', ext=ext))
            c.toggled.connect(lambda on, e=ext: self._type_toggled(e, on))
            trow.addWidget(c)
            self.c_types[ext] = c
        b_all = small_button(tr('All'), tr('Tick every file type'))
        b_all.clicked.connect(lambda: self._set_types(True))
        b_none = small_button(tr('None'), tr('Untick every file type'))
        b_none.clicked.connect(lambda: self._set_types(False))
        trow.addWidget(b_all)
        trow.addWidget(b_none)
        trow.addStretch(1)
        cfl.addLayout(trow)
        csplit = QSplitter(Qt.Orientation.Horizontal)
        self.cmods = make_tree(['☆', tr('Mod'), tr('Files'), ''], stretch=(1,), name='cfg_mods2', mins={0: 26, 2: 45, 3: 24})
        self.cmods.itemClicked.connect(lambda it, col: col == 0 and self._toggle_fav(it))
        self.cmods.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.cmods.customContextMenuRequested.connect(lambda pos: self._mod_menu(self.cmods, pos))
        self.cmods.setRootIsDecorated(False)
        self.cmods.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.cmods.currentItemChanged.connect(lambda cur, prev: self._fill_cfg_files())
        csplit.addWidget(self.cmods)
        self.configs = make_tree([tr('File'), tr('Location'), tr('Type'), tr('Conflict'), tr('Affects'), tr('In mod'), tr('Last edited'),
                                  tr('Your copy')], chip_cols=(7,),
                                 stretch=(1, 3, 4), name='cfg_files', mins={2: 150, 5: 130, 6: 110, 7: 118})
        self.configs._pw_fit = (7,)                         # "Edited outside" has to fit, whatever was saved before
        self.configs.setRootIsDecorated(False)
        self.configs.itemDoubleClicked.connect(self._cfg_double)
        self.configs.itemClicked.connect(self._cfg_clicked)
        self.configs.currentItemChanged.connect(lambda cur, prev: self._cfg_buttons())
        self.configs.itemSelectionChanged.connect(self._cfg_buttons)
        self.configs.setMouseTracking(True)
        self.configs.itemEntered.connect(self._cfg_hover)
        self.cfiles = FirstColumn(self.configs)             # the File column, in its own panel
        self.cfiles.doubleClicked.connect(lambda ix: self._cfg_double(self.configs.itemFromIndex(ix), 0))
        self.cfsplit = QSplitter(Qt.Orientation.Horizontal)  # its own splitter: the mod list keeps its width
        for w in self.cfiles.panels():
            self.cfsplit.addWidget(w)
        self.cfsplit.setStretchFactor(0, 0)
        self.cfsplit.setStretchFactor(1, 1)
        self.cfsplit.setSizes([260, 760])
        csplit.addWidget(self.cfsplit)
        csplit.setSizes([280, 1020])
        self.cview = QTabBar()
        self.cview.setDrawBase(False)
        self.cview.setExpanding(False)
        self.cview.addTab(tr('All files'))
        self.cview.setTabToolTip(0, tr('Every config file, listed by mod'))
        self.cview.addTab(tr('Current projects'))
        self.cview.setTabToolTip(1, tr('Only the files you\'ve edited, here or in another program, from every mod together. The last one you worked on '
                                    'comes first. The search works here; the Show and File types ticks don\'t apply.'))
        self.cview.currentChanged.connect(self._cfg_view)
        cfl.addWidget(self.cview)
        cfl.addWidget(csplit, 1)
        cb = QHBoxLayout()
        self.cf_note = QLabel()
        cb.addWidget(self.cf_note, 1)
        self.cf_edit = QPushButton(tr('Edit'))
        self.cf_edit.setToolTip(tr('Open the selected file in the editor (a backup is saved before any change)'))
        self.cf_edit.clicked.connect(lambda: self._edit_item(self.configs.currentItem()))
        self.cf_cmp = QPushButton(tr('Compare'))
        self.cf_cmp.setToolTip(tr('This copy vs the other half of its conflict'))
        self.cf_cmp.clicked.connect(self._cfg_compare)
        self.cf_open = QPushButton(tr('Open folder'))
        self.cf_open.setToolTip(tr('Open the selected file\'s folder in Explorer'))
        self.cf_open.clicked.connect(lambda: self._cfg_current() and self._open_path(self._cfg_current()['path'],
                                                                                         folder=True))
        self.cf_back = QPushButton(tr('Put my copy back'))
        self.cf_back.setToolTip(tr('Replace the selected file(s) with your own version. The plugin keeps its copy, and '
                                   'backs up the file it replaces.'))
        self.cf_back.clicked.connect(self._cfg_put_back)
        self.cf_mine = QPushButton(tr('Make this my copy'))
        self.cf_mine.setToolTip(tr('Keep the file as it is now, and make it your copy from here on. Your earlier copy goes '
                                   'to the file\'s history in the editor.'))
        self.cf_mine.clicked.connect(self._cfg_take)
        self.cf_cmpm = QPushButton(tr('Compare with my copy'))
        self.cf_cmpm.setToolTip(tr('Your copy next to the file as it is now'))
        self.cf_cmpm.clicked.connect(self._cfg_compare_mine)
        self.cf_notm = QPushButton(tr('Not my edit'))
        self.cf_notm.setToolTip(tr('For files marked "Edited outside" that you didn\'t change (some mods rewrite their own '
                                   'settings).\nTakes the selected file(s) off this list for good. The file in the mod stays as '
                                   'it is.\nUndo: Memory and Backups → Files that aren\'t your edit.'))
        self.cf_notm.clicked.connect(self._cfg_not_mine)
        for b in (self.cf_back, self.cf_mine, self.cf_cmpm, self.cf_notm):
            b.hide()                                        # shown in Current projects
        for b in (self.cf_notm, self.cf_back, self.cf_mine, self.cf_cmpm, self.cf_edit, self.cf_cmp, self.cf_open):
            cb.addWidget(b)
        cfl.addLayout(cb)
        self.tabs.addTab(cfw, tr('Config files'))

        # ---- Mod checks ---------------------------------------------------------------
        cw = QWidget()
        cl = QVBoxLayout(cw)
        cl.addWidget(self._intro(tr('Checks that catch common <b>crash</b> and <b>"mod doesn\'t work"</b> causes. They run '
                                    'automatically after each install; <b>Check all mods now</b> runs them on everything.')))
        expl = '<table cellspacing=2>' + ''.join(
            f'<tr><td><b>{n}</b>&nbsp;&nbsp;</td><td>{d}</td></tr>' for n, d in engine.CHECK_INFO.values()) + '</table>'
        cl.addWidget(self._intro(expl))
        row = QHBoxLayout()
        self.cshow = toggle_row([tr('Problems only'), tr('All results')], lambda i: self._fill_checks(),
                                  tips=(tr('Show only mods with a failed check.'), tr('Show every mod that was checked, including the ones that passed.')))
        row.addLayout(self.cshow)
        row.addWidget(QLabel(tr('  Search:')))
        self.ksearch = self._search(lambda: self._fill_checks(), tr('mod…'))
        row.addWidget(self.ksearch, 1)
        self.clast = QLabel()
        row.addWidget(self.clast, 1)
        cl.addLayout(row)
        self.kmods = self._left(['☆', tr('Mod'), tr('Problems')], 'chk_left', mins={0: 26, 2: 70})
        self.checks = make_tree([tr('Check'), tr('Result'), tr('Details'), tr('What to do')], chip_cols=(1,), stretch=(2, 3),
                                name='chk_right', mins={1: 90})
        self.checks.setRootIsDecorated(False)
        self.kmods.currentItemChanged.connect(lambda c, p_: self._fill_check_rows())
        self.checks.currentItemChanged.connect(lambda c, p_: self._chk_buttons())
        self.checks.itemDoubleClicked.connect(lambda it, c: self._edit_path((it.data(0, MOD_ROLE) or {}).get('data')))
        cl.addWidget(self._pane(self.kmods, self.checks), 1)
        self.k_note = QLabel()
        self.k_fix = QPushButton(tr('Fix'))
        self.k_fix.setToolTip(tr('Move the selected KID file into KeywordItemDistributor\\, then list what was changed'))
        self.k_fix.clicked.connect(lambda: self._kr() and self._fix_one(self._kr()))
        self.cfixall = QPushButton(tr('Fix all KID files'))
        self.cfixall.setToolTip(tr('Move every misplaced _KID.ini into KeywordItemDistributor\\, then list what was changed'))
        self.cfixall.clicked.connect(self._fix_kid)
        self.k_find = QPushButton(tr('Find the mod…'))
        self.k_find.setToolTip(tr('Open the page of the mod this plugin needs (or a web search when its page isn\'t known)'))
        self.k_find.clicked.connect(self._find_missing)
        self.k_edit = QPushButton(tr('Edit file'))
        self.k_edit.setToolTip(tr('Open the file behind the selected check in the editor'))
        self.k_edit.clicked.connect(lambda: self._kr() and self._edit_path(self._kr().get('data')))
        self.b_checkall = QPushButton(tr('Check all mods now'))
        self.b_checkall.setToolTip(tr('Run every check on every mod (in the background)'))
        self.b_checkall.clicked.connect(self._check_all)
        cl.addLayout(self._bar(self.k_note, self.k_find, self.k_fix, self.cfixall, self.k_edit, self.b_checkall))
        self.tabs.addTab(cw, tr('Mod checks'))

        self.tabs.addTab(self._build_load(), tr('Load order'))

        self.tabs.addTab(self._build_updates(), tr('Updates'))

        # ---- Forms --------------------------------------------------------------------
        ow = QWidget()
        ol = QVBoxLayout(ow)
        ol.addWidget(self._intro(
            tr('<b><span style="color:#e07b1a">EXPERIMENTAL</span> · Plugins made for the 2011 Skyrim.</b> A plugin\'s <b>form</b> '
               'number says which game it was written for: <b>43</b> is the 2011 game, <b>44</b> is Special Edition. Most old plugins work '
               'as they are, but weapons can lose their critical hit effect. Converting fixes that and the number.<br>'
               '<b>Select a plugin to read exactly what would change.</b> Nothing is written until you press Convert and confirm. The '
               'original is always kept, and plugins you convert stay in this list.')))
        row = QHBoxLayout()
        self.oshow = toggle_row([tr('Old and converted'), tr('All plugins')], lambda i: self._fill_forms(),
                                tips=(tr('Plugins that need converting, and every one you converted.'),
                                      tr('Every plugin in your mods, including the ones that are fine.')))
        row.addLayout(self.oshow)
        row.addWidget(QLabel(tr('  Search:')))
        self.osearch = self._search(lambda: self._fill_forms(), tr('plugin or mod…'))
        row.addWidget(self.osearch, 1)
        ol.addLayout(row)
        self.forms = make_tree([tr('Plugin'), tr('Mod'), tr('Form'), tr('Entries'), tr('Status'), tr('Converted'), tr('In short')], chip_cols=(4,),
                               stretch=(0, 1, 6), name='forms', mins={2: 70, 3: 70, 4: 140, 5: 130})
        self.forms.setRootIsDecorated(False)
        self.forms.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.forms.currentItemChanged.connect(lambda c, p_: self._form_details())
        self.o_text = QTextBrowser()
        self.o_text.setOpenLinks(False)
        ov = QSplitter(Qt.Orientation.Vertical)
        ov.addWidget(self.forms)
        ov.addWidget(self.o_text)
        ov.setSizes([200, 330])
        ol.addWidget(ov, 1)
        self.o_note = QLabel()
        self.o_note.setWordWrap(True)                     # a long message never squeezes the buttons
        self.o_conv = QPushButton(tr('Convert…'))
        self.o_conv.setToolTip(tr('Shows everything it will change and asks first. The original is kept.'))
        self.o_conv.clicked.connect(self._form_convert)
        self.o_back = QPushButton(tr('Put original back…'))
        self.o_back.setToolTip(tr('Replace the converted plugin with the exact file you had before. It stays in this list.'))
        self.o_back.clicked.connect(self._form_back)
        self.o_send = QPushButton(tr('Report it…'))
        self.o_send.setToolTip(tr('For plugins marked "Won\'t convert". Opens a GitHub issue, filled in with what the converter didn\'t '
                                  'recognize, so it can be taught that layout.\nIt has the mod\'s name, the plugin\'s name, and the '
                                  'kinds and sizes of the fields. Nothing is sent until you submit it there.'))
        self.o_send.clicked.connect(self._form_report)
        self.o_rep = QPushButton(tr('Open report'))
        self.o_rep.setToolTip(tr('The written report of the conversion (a text file next to the kept original)'))
        self.o_rep.clicked.connect(lambda: self._form_open('report.txt'))
        self.o_dir = QPushButton(tr('Open folder'))
        self.o_dir.setToolTip(tr('The mod\'s folder, with the plugin in it'))
        self.o_dir.clicked.connect(lambda: self._form_cur() and self._open_path(self._form_cur()['path'], folder=True))
        ol.addLayout(self._bar(self.o_note, self.o_send, self.o_conv, self.o_back, self.o_rep, self.o_dir))
        self.tabs.addTab(ow, tr('Form 43 converter'))

        # ---- Storage -----------------------------------------------------------------
        sw = QWidget()
        sl = QVBoxLayout(sw)
        sl.addWidget(self._intro(tr('<b>Every file and folder Fomod & Config Manager reads or writes.</b> Pick one on the left to see '
                                    'what was done to it, or <i>All activity</i> for everything.')))
        row = QHBoxLayout()
        self.aday = DayPicker(self._fill_activity, (('session', tr('This session (since MO2 started)')), ('all', tr('All days'))))
        self.aday.pick('session')
        row.addWidget(self.aday)
        row.addWidget(QLabel(tr('  Search:')))
        self.asearch = self._search(lambda: self._fill_activity(), tr('file or action…'))
        row.addWidget(self.asearch, 1)
        sl.addLayout(row)
        self.storage = make_tree([tr('What'), tr('Last read'), tr('Last write'), tr('Size')], stretch=(0,), name='sto_left')
        self.storage.setRootIsDecorated(False)
        self.storage.currentItemChanged.connect(lambda c, p_: self._fill_activity())
        self.activity = make_tree([tr('Time'), tr('Action'), tr('Target'), tr('Detail')], stretch=(2, 3), name='sto_right')
        self.activity.setRootIsDecorated(False)
        self.activity.itemDoubleClicked.connect(lambda it, c: self._open_path(it.text(2), folder=True))
        sl.addWidget(self._pane(self.storage, self.activity), 1)
        self.s_note = QLabel()
        b1 = QPushButton(tr('Open file'))
        b1.setToolTip(tr('Open the selected file'))
        b1.clicked.connect(lambda: self._storage_loc() and self._open_path(self._storage_loc()))
        b2 = QPushButton(tr('Open folder'))
        b2.setToolTip(tr('Open the selected file\'s folder in Explorer'))
        b2.clicked.connect(lambda: self._storage_loc() and self._open_path(self._storage_loc(), folder=True))
        sl.addLayout(self._bar(self.s_note, b1, b2))
        self.tabs.addTab(sw, tr('Storage'))

        # ---- Paths -------------------------------------------------------------------
        self.tabs.addTab(self._build_paths(), tr('Paths'))

        # ---- History
        hw = QWidget()
        hl = QVBoxLayout(hw)
        hl.addWidget(self._intro(tr('<b>What was installed, changed and fixed, one page per day.</b> Searching looks through '
                                    'every day; pick a day to search only that one.')))
        row = QHBoxLayout()
        self.hday = DayPicker(self._fill_history)
        row.addWidget(self.hday)
        row.addWidget(QLabel(tr('  Search:')))
        self.hsearch = self._search(self._hist_search, tr('mod, file, plugin…'))
        row.addWidget(self.hsearch, 1)
        self.h_note = QLabel()
        row.addWidget(self.h_note)
        hl.addLayout(row)
        self.hist = QTextBrowser()
        self.hist.setOpenLinks(False)
        self.hist.anchorClicked.connect(self._hist_click)
        self._hist_open = {}                            # {list: opened or closed by you}
        hl.addWidget(self.hist, 1)
        self.tabs.addTab(hw, tr('History'))

        # ---- Settings
        self.tabs.addTab(self._build_settings(), tr('Settings'))

        # ---- Memory and Backups
        self.memory = memorypage.MemoryPage(self)
        self.tabs.addTab(self.memory, tr('Memory and Backups'))
        self.tabs.currentChanged.connect(self._tab_changed)
        self.menu = look.Menu(self.tabs, (self.TAB_FOMODS, self.TAB_ALL, self.TAB_PREFS, self.TAB_CONFIGS, self.TAB_CHECKS, self.TAB_LOAD,
                                          self.TAB_UPDATES, self.TAB_FORMS),
                              (self.TAB_MEMORY, self.TAB_STORAGE, self.TAB_PATHS, self.TAB_HIST, self.TAB_SETTINGS),
                              (self.TAB_FOMODS, self.TAB_UPDATES), entry.icon(), {self.TAB_FORMS: tr('(experimental)')})
        self._middle.insertWidget(0, self.menu)
        self._theme = QApplication.instance().styleSheet()
        self.setStyleSheet(look.sheet(look.accent()))

        btns, seldom = QHBoxLayout(), []
        b = QPushButton(tr('Full rescan'))
        b.setToolTip(tr('Re-read every mod\'s files and every installer from scratch (runs in the background).\n'
                        'Use it after changing mod files outside MO2. Installs, reinstalls and removals\n'
                        'through MO2 are picked up automatically.'))
        b.clicked.connect(lambda: self.refresh(rescan=True))
        btns.addWidget(b)
        b = QPushButton(tr('Ignore selected…'))
        b.setToolTip(tr('Skip the selected patch option(s) from now on (FOMODs or All patch options tab).'))
        b.clicked.connect(self._ignore)
        seldom.append(b)
        b = QPushButton(tr('Report an issue…'))
        b.setToolTip(tr('Open a new issue on GitHub with the current tab and selection filled in (also copied to the '
                        'clipboard). For a wrong patch tag, right-click the option instead.'))
        b.clicked.connect(self._report_issue)
        btns.addWidget(b)
        b = QPushButton(tr('Open crash log'))
        b.setToolTip(tr('Open the list of errors this plugin ran into, newest first. "Report an issue…" adds the '
                        'newest one by itself if it just happened. Your Windows user name is left out.'))
        b.clicked.connect(self._open_crash_log)
        seldom.append(b)
        b = QPushButton(tr('Open history file'))
        b.setToolTip(tr('Open the history file: a log of every install, reinstall and choice change'))
        b.clicked.connect(lambda: os.startfile(self.p._history.path) if os.path.exists(self.p._history.path) else None)
        seldom.append(b)
        more, menu = QPushButton(tr('More')), QMenu(self)
        more.setToolTip(tr('Ignore an option, or open the crash log or the history file'))
        menu.setToolTipsVisible(True)
        for x in seldom:                                # the buttons stay, the menu presses them
            x.setParent(self)
            x.hide()
            menu.addAction(x.text(), x.click).setToolTip(x.toolTip())
        more.setMenu(menu)
        btns.addWidget(more)
        btns.addStretch()
        self.status = QLabel()
        btns.addWidget(self.status)
        from PyQt6.QtWidgets import QProgressBar
        self.progress = QProgressBar()
        self.progress.setFixedWidth(220)
        self.progress.setTextVisible(True)
        self.progress.setToolTip(tr('Background scan progress (MO2 stays usable)'))
        self.progress.hide()
        btns.addWidget(self.progress)
        self._prog_timer = QTimer(self)
        self._prog_timer.timeout.connect(self._tick_progress)
        b = QPushButton(tr('Close'))
        b.setToolTip(tr('Close this window (scans keep running in the background)'))
        b.clicked.connect(self.hide)
        btns.addWidget(b)
        lay.addLayout(btns)
        engine.fill_missing_tips(self)
        crashcatch.watch(self, tr('the main window'))
        wrap_tips(self)
        self.tabs.tabBarClicked.connect(lambda i: crashcatch.step(f'Clicked the {self.tabs.tabText(i)} tab'))


    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == QEvent.Type.StyleChange and hasattr(self, 'menu') and self._theme != QApplication.instance().styleSheet():
            self._theme = QApplication.instance().styleSheet()      # another MO2 theme: its colors
            QTimer.singleShot(0, self._new_theme)

    def _new_theme(self):
        self.setStyleSheet(look.sheet(look.accent()))
        self.menu.recolor()

    # ================================================================ shared layout helpers
    def _search(self, fn, placeholder):
        e = QLineEdit()
        e.setClearButtonEnabled(True)
        e.setPlaceholderText(placeholder)
        e.textChanged.connect(lambda _: fn())
        return e

    def _left(self, headers, name, chip_cols=(), mins=None):
        """Left list: ☆ favourites column + name + counts. Click ☆ to pin a mod."""
        t = make_tree(headers, chip_cols=chip_cols, stretch=(1,), name=name, mins=mins)
        t.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        t.itemClicked.connect(lambda it, col: col == 0 and self._toggle_fav(it))
        t.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        t.customContextMenuRequested.connect(lambda pos, t=t: self._mod_menu(t, pos))
        return t

    def _pane(self, left, right, below=None):
        sp = QSplitter(Qt.Orientation.Horizontal)
        sp.addWidget(left)
        if below is not None:
            v = QSplitter(Qt.Orientation.Vertical)
            v.addWidget(right)
            v.addWidget(below)
            v.setSizes([420, 160])
            sp.addWidget(v)
        else:
            sp.addWidget(right)
        sp.setSizes([320, 900])
        return sp

    def _bar(self, note, *buttons):
        row = QHBoxLayout()
        row.addWidget(note, 1)
        for b in buttons:
            row.addWidget(b)
        return row

    def _sel(self, tree):
        it = tree.currentItem()
        v = it.data(0, MOD_ROLE) if it is not None else None
        return v if isinstance(v, str) else None

    def _fill_left(self, t, entries, sections=None):
        """entries: dicts(key, cols, chips{col: style}, tips{col: text}, section, colors{col: QColor}).
        Favourites first (★ section), then the sections in order (or one flat list)."""
        favs = set(UI_STATE.get('favorites', []))
        keep = self._sel(t)
        with bulk(t):
            t.clear()
            fav_e = [e for e in entries if e['key'] in favs]
            rest = [e for e in entries if e['key'] not in favs]
            blocks = []
            if fav_e:
                blocks.append((('sec', t._pw_name, 'fav'), tr('★ Favourites ({n})', n=len(fav_e)), fav_e, '#30d4a017'))
            if sections:
                for sec, title, tint in sections:
                    es = [e for e in rest if e.get('section') == sec]
                    blocks.append((('sec', t._pw_name, sec), f'{title} ({len(es)})', es, tint))
            else:
                blocks.append((None, None, rest, None))
            t.setRootIsDecorated(bool(sections) or bool(fav_e))
            pick = None
            for key, title, es, tint in blocks:
                if title and not es:
                    continue                      # no empty section headers
                parent = None
                if title:
                    parent = header_item(title, tint, cols=t.columnCount())
                    parent.setData(0, GROUP_ROLE, key)
                    t.addTopLevelItem(parent)
                    parent.setFirstColumnSpanned(True)
                items = []
                for e in es:
                    fav = e['key'] in favs
                    it = QTreeWidgetItem(['★' if fav else '☆'] + list(e['cols']))
                    it.setData(0, MOD_ROLE, e['key'])
                    it.setTextAlignment(0, Qt.AlignmentFlag.AlignCenter)
                    it.setToolTip(0, tr('Favourite: click to unpin') if fav else tr('Click to pin as a favourite'))
                    it.setToolTip(1, e.get('tip') or e['key'])
                    if fav:
                        it.setForeground(0, QBrush(QColor('#d4a017')))
                    for c, st in (e.get('chips') or {}).items():
                        set_chip(it, c, st)
                    for c, col in (e.get('colors') or {}).items():
                        it.setForeground(c, QBrush(col))
                    for c, tip in (e.get('tips') or {}).items():
                        it.setToolTip(c, tip)
                    items.append(it)
                    if e['key'] == keep and pick is None:
                        pick = it
                if parent is not None:
                    parent.addChildren(items)
                    parent.setExpanded(self._open.get(key, True))
                else:
                    t.addTopLevelItems(items)
            if pick is None:
                for it, path in _walk_items(t):
                    if isinstance(it.data(0, MOD_ROLE), str):
                        pick = it
                        break
            if pick is not None:
                t.setCurrentItem(pick)
        self._apply_mark()

    def _toggle_fav(self, item):
        mod = item.data(0, MOD_ROLE) if item is not None else None
        if not isinstance(mod, str):
            return
        favs = UI_STATE.setdefault('favorites', [])
        if mod in favs:
            favs.remove(mod)
        else:
            favs.append(mod)
        if UI_SAVE[0]:
            UI_SAVE[0]()
        engine.act('write', self.p._ui_path, f'{"Added" if mod in favs else "Removed"} favourite: {mod}')
        self._stale = {self.TAB_FOMODS, self.TAB_ALL, self.TAB_PREFS, self.TAB_CONFIGS, self.TAB_CHECKS, self.TAB_LOAD, self.TAB_UPDATES, self.TAB_FORMS}
        self._fill_tab(self.tabs.currentIndex())

    def _mod_menu(self, tree, pos):
        it = tree.itemAt(pos)
        mod = it.data(0, MOD_ROLE) if it is not None else None
        if not isinstance(mod, str):
            return
        m = look.NoteMenu(self)
        fav = mod in UI_STATE.get('favorites', [])
        a_fav = m.addAction(tr('Remove from favourites') if fav else tr('Add to favourites'))
        is_mod = os.path.isdir(os.path.join(self.p._org.modsPath(), mod))
        a_re = m.addAction(tr('Reinstall mod')) if is_mod else None
        a_cfg = m.addAction(tr('Show config files')) if is_mod else None
        a_dir = m.addAction(tr('Open mod folder')) if is_mod else None
        m.addSeparator()
        a_mk = m.add_noted(tr('Make a FOMOD from this mod…'), tr('(experimental)')) if is_mod else None
        a_mk2 = m.add_noted(tr('Make a FOMOD from another mod…'), tr('(experimental)'))
        a = m.exec(tree.viewport().mapToGlobal(pos))
        if a is None:
            return
        if a == a_fav:
            self._toggle_fav(it)
        elif a == a_re:
            self.p.reinstall(mod)
        elif a == a_cfg:
            self.show_configs_for(mod)
        elif a == a_dir:
            self._open_path(os.path.join(self.p._org.modsPath(), mod))
        elif a == a_mk:
            self.make_fomod(mod)
        elif a == a_mk2:
            self.make_fomod(None)

    def make_fomod(self, mod=None):
        """Open the FOMOD creator for a mod (asks which one when mod is None)."""
        mods_path = self.p._org.modsPath()
        if mod is None:
            try:
                names = [m for m in self.p._org.modList().allModsByProfilePriority()
                         if not m.endswith('_separator') and os.path.isdir(os.path.join(mods_path, m))]
            except Exception:
                names = sorted(x for x in os.listdir(mods_path) if os.path.isdir(os.path.join(mods_path, x)))
            names = sorted(names, key=str.lower)
            if not names:
                return
            mod, ok = QInputDialog.getItem(self, tr('Make a FOMOD'), tr('Make a FOMOD from which mod? (start typing to search)'),
                                           names, 0, True)
            if not ok or mod not in names:
                return
        from .creator import CreatorDialog
        dlg = CreatorDialog(self.p, mod, self)
        dlg.exec()

    def _open_crash_log(self):
        f = crashlog.path()
        if f and os.path.exists(f):
            os.startfile(f)
        else:
            self.status.setText(tr('No crash log yet: the plugin hasn\'t run into any errors.'))

    def _report_issue(self):
        """A GitHub issue about the tab you're on: the kind of problem comes from the row you selected."""
        from . import report
        k = self.tabs.currentIndex()
        tab = re.split(r' \(| ·', lang.english(self.tabs.tabText(k)))[0].strip()
        page = self.tabs.currentWidget()

        def row(t):
            it = t.currentItem()
            if it is None or not t.isVisible():
                return None
            return [str((it.data(c, CHIP_ROLE) or (it.text(c),))[0]).strip() for c in range(t.columnCount())]
        sel = [' | '.join(x for x in r[:5] if x) for r in map(row, page.findChildren(QTreeWidget)) if r]
        if k == self.TAB_FORMS and (self._form_cur() or {}).get('stop'):
            return self._form_report()
        kind, subject = tab, ''
        if k == self.TAB_FOMODS:
            r, left, ch = row(self.fopts), row(self.fmods), row(self.fchanges)
            subject = left[1] if left else ''
            if ch and (self.fchanges.hasFocus() or not r):
                kind = 'Changes to a mod / Revert change'
            elif r and r[3]:
                kind = f'Patch status "{r[3]}"'
            else:
                kind = 'FOMOD list'
        elif k == self.TAB_LOAD:
            r = row(self.load)
            kind, subject = 'Load order' + (f' ({r[4]})' if r else ''), r[2] if r else ''
        elif k == self.TAB_FORMS:
            r = row(self.forms)
            kind, subject = 'Forms' + (f' ({r[4]})' if r else ''), r[0] if r else ''
        elif k == self.TAB_ALL:
            r = row(self.all)
            kind = f'Patch status "{r[3]}"' if r and r[3] else 'Patch list'
            subject = r[0] if r else ''
        elif k == self.TAB_PREFS:
            r, left = row(self.prefs), row(self.pmods)
            kind = f'Installer choice "{r[4]}"' if r and r[4] else 'Installer choices list'
            subject = left[1] if left else ''
        elif k == self.TAB_CONFIGS:
            r = row(self.configs)
            kind = 'Config file conflict' if r and r[3] not in ('', '—') else 'Config file list'
            subject = r[0].lstrip('✎ ') if r else ''
        elif k == self.TAB_CHECKS:
            r, left = row(self.checks), row(self.kmods)
            kind = f'Mod check "{r[0]}" says {r[1]}' if r and r[1] else 'Mod checks list'
            subject = left[1] if left else ''
        kind = report.open_issue(self.p._org, tab, kind, subject, [('Selected', sel or '(nothing)')])
        self.status.setText(report.done_text(kind))

    def _opt_row_menu(self, tree, pos):
        """Right-click a patch option row: pick the tag it should have. Remembered, and listed on the next
        installer summary page so all your tag changes can be reported on GitHub in one issue."""
        from . import installer as ins
        it = tree.itemAt(pos)
        key = it.data(0, KEY_ROLE) if it is not None else None
        if not key:
            return
        mod, group, option = key
        r = next((x for x in self.p._rows if (x['installer'], x['group'], x['option']) == key), None)
        if r is None:
            return
        from . import community
        page = community.page_of(engine.read_meta(os.path.join(self.p._org.modsPath(), mod))['general'])
        got, by = self.p._store.community.get(mod, group, option, page)
        mine = got if by == 'you' else None
        auto = STATUS_TAG.get(r.get('auto_status', r['status']), 'notpatch')
        if r.get('auto_status', r['status']) == engine.STATUS_ALT and r.get('covered_by'):
            auto = 'covered'
        auto = self.p._store.community.community(page, group, option) or auto
        cur = got if got else auto
        if cur == 'patch' and r['status'] == engine.STATUS_TODO:
            cur = 'need'
        m = QMenu(self)
        finds = ins.add_find_actions(m, r.get('missing') or [])
        acts = ins.fill_tag_menu(m, cur, auto, bool(mine))
        m.addSeparator()
        a_auto = m.addAction(tr('Let the plugin decide again'))
        a_auto.setEnabled(bool(mine))
        a = m.exec(tree.viewport().mapToGlobal(pos))
        if a in finds:
            ins.open_find(finds[a])
            return
        if a is None or (a in acts and acts[a] == cur):
            return
        val = None if a == a_auto else acts[a]
        if val == auto and not mine:
            return
        self.p._store.set_override(mod, group, option, val)
        self.p._store.queue_report({'mod': mod, 'step': r.get('step', ''), 'group': group, 'option': option,
                                    'auto': auto, 'yours': val, 'page': page, 'needs': r.get('deps') or [],
                                    'desc': ' '.join((r.get('desc') or '').split())[:500]})
        self.p._history.add(tr('You changed a tag'), [f'{mod} → {group} → {option}: ' + (
            f'{engine.TAG_NAMES.get(auto, auto)} → {engine.TAG_NAMES.get(val, val)}' if val else tr('back to the plugin\'s pick'))])
        self.status.setText(tr('Tag changed. Your tag changes are listed on the next installer summary page, '
                               'where you can report them on GitHub in one go.'))
        self.p._rescan_async(changed=[mod])

    def _skip_from(self, tree):
        keys = {it.data(0, KEY_ROLE) for it in tree.selectedItems()}
        keys.discard(None)
        if not keys:
            QMessageBox.information(self, 'Fomod & Config Manager', tr('Select the option(s) to skip in the table first.'))
            return
        self._ignore_keys(keys)

    # ================================================================ FOMODs
    def _fill_fomods(self):
        q = self.fsearch.text().strip().lower()
        by_mod = {}
        for r in self._patch_rows():
            by_mod.setdefault(r['installer'], []).append(r)
        mods = set(getattr(self.p._scanner, 'fomods', {}) or {}) | set(by_mod)
        entries = []
        n_need = 0
        for m in mods:
            rows = by_mod.get(m, [])
            if q and q not in m.lower() and not any(q in r['option'].lower() for r in rows):
                continue
            n = sum(r['status'] == engine.STATUS_TODO for r in rows)
            if n:
                lab, bg, fg, tip = STATUS_STYLE[engine.STATUS_TODO]
                st = (f'{lab} · {n}', bg, fg, tip)
                n_need += 1
            elif any(r['status'] == engine.STATUS_UNNEEDED for r in rows):
                k = sum(r['status'] == engine.STATUS_UNNEEDED for r in rows)
                lab, bg, fg, tip = STATUS_STYLE[engine.STATUS_UNNEEDED]
                st = (f'{lab} · {k}', bg, fg, tip)
                n += k
                n_need += 1
            else:
                st = MOD_UPTODATE if rows else MOD_NOPATCH
            pf = sorted({x for r in rows if r['status'] == engine.STATUS_TODO for x in r['triggers']})
            entries.append({'key': m, 'cols': [m, ''], 'chips': {2: st}, 'section': 'need' if n else 'rest',
                            'tip': m + (tr('\n\nNeeded patches are for:\n') + '\n'.join(f'• {x}' for x in pf) if pf else '')})
        entries.sort(key=lambda e: e['key'].lower())
        self._fill_left(self.fmods, entries, [('need', tr('Mods to patch'), '#40d4a017'),
                                              ('rest', tr('Everything else (A–Z)'), None)])
        self._fill_fom_opts()
        self.tabs.setTabText(self.TAB_FOMODS, tr('FOMODs ({n})', n=len(mods)) + (tr(' · {n_need} need patch', n_need=n_need) if n_need else ''))
        want = getattr(self, '_want_mod', None)
        if want and want in mods and not q:
            QTimer.singleShot(0, lambda: self.pick_fomod(want))
        return len(mods), n_need

    def pick_fomod(self, mod):
        """Select a mod in the FOMODs list. If the first scan isn't done yet, it's picked when the list fills."""
        self._want_mod = None
        if self.fsearch.text():
            self.fsearch.clear()
        for it, _path in _walk_items(self.fmods):
            if it.data(0, MOD_ROLE) == mod:
                if it.parent() is not None:
                    it.parent().setExpanded(True)
                self.fmods.setCurrentItem(it)
                self.fmods.scrollToItem(it, QAbstractItemView.ScrollHint.PositionAtCenter)
                return True
        self._want_mod = mod
        self.status.setText(tr('Looking for {mod}…', mod=mod) if self.p.scanning() else
                            tr("{mod} isn't in the list yet: press Full rescan to look again.", mod=mod))
        return False

    def _fill_fom_opts(self):
        mod = self._sel(self.fmods)
        rows = [r for r in self._patch_rows() if r['installer'] == mod] if mod else []
        rows.sort(key=lambda r: (STATUS_ORDER.index(shown_status(r)) if shown_status(r) in STATUS_ORDER else 99,
                                 r['option'].lower()))
        with bulk(self.fopts):
            t = self.fopts
            t.clear()
            for r in rows:
                pg = f'{r["step"]} → {r["group"]}' if r['step'] and r['step'] != r['group'] else r['group']
                it = QTreeWidgetItem([r['option'], pg, ', '.join(r['triggers']) or '—', '', why_text(r)])
                it.setData(0, KEY_ROLE, (r['installer'], r['group'], r['option']))
                it.setData(0, MOD_ROLE, r)
                set_chip(it, 3, STATUS_STYLE[shown_status(r)],
                         STATUS_STYLE[shown_status(r)][3] + (tr('\nYour reason: {reason}', reason=r["reason"]) if r.get('reason') else ''))
                if r['triggers']:
                    it.setToolTip(2, tr('Patch for:\n') + '\n'.join(f'• {x}' for x in r['triggers']))
                it.setToolTip(4, why_text(r))
                it.setToolTip(0, tr('Group: {group}\nStep: {step}\nNeeds: {deps}', group=r["group"], step=r["step"], deps=", ".join(r["deps"]) or "—"))
                t.addTopLevelItem(it)
        if mod and not rows:
            self.f_note.setText(tr('{mod}: a FOMOD with only regular choices (see Preferences) — no patch options.', mod=mod))
        elif mod:
            n = sum(r['status'] == engine.STATUS_TODO for r in rows)
            self.f_note.setText(tr('{mod}: {n} patch option{s}', mod=mod, n=len(rows), s="s" * (len(rows) != 1))
                                + (tr(', {n} needed', n=n) if n else ''))
        else:
            self.f_note.setText('')
        self._fill_fom_changes()
        self._fom_buttons()

    def _fill_fom_changes(self):
        mod = self._sel(self.fmods)
        t = self.fchanges
        with bulk(t):
            t.clear()
            if mod:
                self._add_changes(t, mod)

    def _add_changes(self, t, mod):
        for c in reversed(self.p._changes.list(mod)):
            if c.get('kind') == 'full':
                files, status = '—', tr('Full reinstall: can\'t revert')
            else:
                files = ' · '.join(f'{len(c.get(k) or [])} {k}' for k in ('added', 'replaced', 'removed', 'moved')
                                   if c.get(k)) or tr('no files changed')
                status = tr('Reverted {reverted}', reverted=c["reverted"]) if c.get('reverted') else \
                    tr('Fixed: nothing to revert') if c.get('kind') == 'move' else tr('Backup released: can\'t revert') if c.get('released') else tr('No backup: can\'t revert') if c.get('nobackup') else ''
            it = QTreeWidgetItem([c.get('time', ''), c.get('label', ''), files, status])
            it.setData(0, MOD_ROLE, c.get('id'))
            tip = '\n'.join(c.get('lines', [])[:15])
            if c.get('kind') != 'full':
                tip = (tip + '\n\n' if tip else '') + '\n'.join(
                    [f'+ {x}' for x in c.get('added', [])[:10]] + [f'↺ {x}' for x in c.get('replaced', [])[:10]] +
                    [f'− {x}' for x in c.get('removed', [])[:10]] +
                    [f'{a} → {b}' for a, b in c.get('moved', [])[:10] if not c.get('lines')]).rstrip()
            for col in range(4):
                it.setToolTip(col, tip)
            if c.get('reverted'):
                for col in range(4):
                    it.setForeground(col, QBrush(QColor('#888888')))
            t.addTopLevelItem(it)
            self._add_change_files(it, c, first=t.topLevelItemCount() == 1)

    @staticmethod
    def _add_change_files(it, c, first):
        """Under a change: every file it added, replaced or removed, by group. The newest change starts open."""
        if c.get('kind') == 'full':
            return
        if c.get('moved'):
            g = QTreeWidgetItem(['', tr('→ Moved'), tr('{n} file{s}', n=len(c["moved"]), s="s" * (len(c["moved"]) != 1)), ''])
            g.setForeground(1, QBrush(QColor('#4a90d9')))
            it.addChild(g)
            for a, b in c['moved']:
                f = QTreeWidgetItem(['', f'{a}  →  {b}', '', ''])
                f.setToolTip(1, tr("Moved from {a}\nto {b}\n(inside the mod's folder)", a=a, b=b))
                g.addChild(f)
            g.setExpanded(first)
        for key, sign, title, colour in (('replaced', '↺', tr('Replaced'), '#d4a017'), ('removed', '−', tr('Removed'), '#ff7b72'),
                                         ('added', '✚', tr('Added'), '#5fd47a')):
            names = sorted((x.replace('\\', '/') for x in c.get(key) or []), key=str.lower)
            if not names:
                continue
            g = QTreeWidgetItem(['', f'{sign} {title}', tr('{n} file{s}', n=len(names), s="s" * (len(names) != 1)), ''])
            g.setForeground(1, QBrush(QColor(colour)))
            it.addChild(g)
            tip = {'replaced': tr('The file was already in the mod and was overwritten with a different one '
                                  '(the old copy is backed up)') if not c.get('nobackup') else tr('The file was already in the mod and was overwritten with a different one'),
                   'removed': tr('The file was taken out of the mod (backed up)') if not c.get('nobackup') else tr('The file was taken out of the mod'),
                   'added': tr('The file wasn\'t in the mod before')}[key]
            g.setToolTip(1, tip)
            for x in names:
                f = QTreeWidgetItem(['', x, '', ''])
                f.setToolTip(1, f'{x}\n{tip}')
                g.addChild(f)
            g.setExpanded(first and (key != 'added' or len(names) <= 12))
        it.setExpanded(first)

    def _sel_change(self):
        mod = self._sel(self.fmods)
        it = self.fchanges.currentItem()
        if not mod or it is None:
            return mod, None
        while it.parent() is not None:          # a file or group row belongs to the change above it
            it = it.parent()
        cid = it.data(0, MOD_ROLE)
        return mod, next((c for c in self.p._changes.list(mod) if c.get('id') == cid), None)

    def _revert_selected(self):
        mod, c = self._sel_change()
        if c is not None:
            self.p.revert_change(mod, c)

    def _fom_buttons(self):
        mod = self._sel(self.fmods)
        need = bool(mod) and any(r['installer'] == mod and r['status'] == engine.STATUS_TODO for r in self.p._rows)
        self.f_patch.setEnabled(need)
        self.f_unpatch.setEnabled(bool(mod) and any(r['installer'] == mod and r['status'] == engine.STATUS_UNNEEDED
                                                    for r in self.p._rows))
        _m, c = self._sel_change()
        self.f_revert.setEnabled(bool(c) and c.get('kind') == 'patch' and not c.get('reverted') and not c.get('nobackup'))
        self.f_reinstall.setEnabled(bool(mod))
        self.f_cfg.setEnabled(bool(mod))
        self.f_skip.setEnabled(any(it.data(0, KEY_ROLE) for it in self.fopts.selectedItems()))

    def _show_option(self, r):
        if not isinstance(r, dict):
            return
        self.tabs.setCurrentIndex(self.TAB_ALL)
        self.search.setText(r['option'])

    # NOTE: The same scan results, turned around: who has a patch for this mod?
    # More: docs/how-it-was-made/fomods-tab.md#all-patch-options
    # ================================================================ All patch options
    def _fill_all(self):
        q = self.search.text().strip().lower()
        i = self.filter.currentIndex()
        want = None if i <= 0 else PATCH_ORDER[i - 1]
        base = [r for r in self._patch_rows()
                if not q or q in r['installer'].lower() or q in r['option'].lower()
                or any(q in x.lower() for x in r['triggers'])]
        rows = [r for r in base if want is None or shown_status(r) == want]
        while self.counts.count():
            w = self.counts.takeAt(0).widget()
            if w:
                w.deleteLater()
        self.counts.addWidget(QLabel(tr('{n} options{what} ·', n=len(base), what=tr(" matching") if q else "")))
        for k in PATCH_ORDER:
            n = sum(shown_status(r) == k for r in base)
            lab, bg, fg, tip = STATUS_STYLE[k]
            c = status_chip(None, button=True, style=(f'{n} {lab}', bg, fg, tip + tr('\n\nClick to show only these.')))
            c.setCursor(Qt.CursorShape.PointingHandCursor)
            c.clicked.connect(lambda _, k=k: self.filter.setCurrentIndex(
                0 if self.filter.currentIndex() == PATCH_ORDER.index(k) + 1 else PATCH_ORDER.index(k) + 1))
            self.counts.addWidget(c)
        self.counts.addStretch()
        by_inst = self.group_by.grp.checkedId() == 1
        groups = {}
        for r in rows:
            keys = [r['installer']] if by_inst else (r['triggers'] or [tr('No requirement listed')])
            for k in keys:
                groups.setdefault(k, []).append(r)
        self._all_groups = groups
        entries = []
        for k, rs in groups.items():
            n = sum(r['status'] == engine.STATUS_TODO for r in rs)
            entries.append({'key': k, 'cols': [k, str(len(rs)), str(n) if n else ''],
                            'colors': {3: QColor('#d4a017')} if n else {}, 'section': 'need' if n else 'rest'})
        entries.sort(key=lambda e: (e['key'] == tr('No requirement listed'), e['key'].lower()))
        self._fill_left(self.agroups, entries, [('need', tr('Has needed patches'), '#40d4a017'), ('rest', tr('Everything else'), None)])
        self._fill_all_opts()

    def _fill_all_opts(self):
        k = self._sel(self.agroups)
        rows = getattr(self, '_all_groups', {}).get(k, []) if k else []
        rank = lambda r: (PATCH_ORDER.index(shown_status(r)) if shown_status(r) in PATCH_ORDER else 99,
                          r['installer'].lower(), r['option'].lower())
        with bulk(self.all):
            t = self.all
            t.clear()
            for r in sorted(rows, key=rank):
                it = QTreeWidgetItem([r['installer'], r['option'], ', '.join(r['triggers']) or '—', '', why_text(r)])
                it.setData(0, KEY_ROLE, (r['installer'], r['group'], r['option']))
                it.setData(0, MOD_ROLE, r)
                set_chip(it, 3, STATUS_STYLE[shown_status(r)])
                if r['triggers']:
                    it.setToolTip(2, tr('Patch for:\n') + '\n'.join(f'• {x}' for x in r['triggers']))
                it.setToolTip(4, why_text(r))
                t.addTopLevelItem(it)
            if t.currentItem() is None and rows:
                t.setCurrentItem(t.topLevelItem(0))
        self.a_note.setText(tr('{k}: {n} option{s}', k=k, n=len(rows), s="s" * (len(rows) != 1)) if k else '')
        self._details(self.all.currentItem())

    def _details(self, item):
        r = item.data(0, MOD_ROLE) if item is not None else None
        if not isinstance(r, dict):
            self._cur_row = None
            self.detail.setHtml(tr('<i>Select an option to see where it is in the installer, what it needs '
                                   'and what it installs.</i>'))
            self.d_reinstall.setEnabled(False)
            self.d_skip.setEnabled(False)
            return
        self._cur_row = r
        ctx = getattr(self.p._scanner, '_ctx', None)
        need = ''.join(f'{"✔" if ctx and ctx.is_active(d) else "✘"} {html.escape(d)}'
                       f'{"" if ctx and ctx.is_active(d) else tr(" (not active)")}<br>' for d in r['deps']) or '—<br>'
        gt = engine.GROUP_TYPES.get(r.get('gtype', ''), r.get('gtype', '') or '?')
        files = ', '.join(html.escape(f) for f in r.get('dests', [])[:8]) or '—'
        lab, bg, fg, tip = STATUS_STYLE[shown_status(r)]
        desc = html.escape(r.get('desc') or '')
        self.detail.setHtml(
            f'<b>{html.escape(r["installer"])}</b> → <b>{html.escape(r["option"])}</b> '
            f'<span style="background:{bg};color:{fg};"> {lab} </span> {html.escape(why_text(r))}<br>'
            + tr('Installer page: "{page}" → group "{group}" ({pick})', page=html.escape(r["step"]), group=html.escape(r["group"]), pick=gt) +
            f'{tr(" — on a page that only shows for certain choices") if r.get("hidden_step") else ""}<br>'
            + tr('<b>Requires:</b><br>{need}<b>Installs:</b> {files}', need=need, files=files)
            + (tr('<br><b>Description:</b> {desc}', desc=desc) if desc else ''))
        self.d_reinstall.setEnabled(True)
        self.d_skip.setEnabled(r['status'] != engine.STATUS_IGNORED)

    # ================================================================ Preferences
    def _pref_status(self, g):
        physics = (g.get('used_by') or '').endswith('physics')
        if not g['picked']:
            base = 'unknown' if (g['gtype'] in engine.SINGLE and g['how'] != 'record') else 'notchosen'
            return 'physics' if physics and base == 'unknown' else base
        if g.get('overridden'):
            return 'physics_over' if physics else 'overridden'
        if physics:
            return 'physics'
        if g.get('expected'):
            return 'expected'
        return 'either' if g.get('identical') else 'active'

    def _fill_prefs(self, check=False):
        sc = self.p._scanner
        if (check or not self._overrides_done) and self.p._scanner._ctx is not None and not self.p.scanning() and not getattr(self, '_ov_running', False):
            self._ov_running = True
            self.tabs.setTabText(self.TAB_PREFS, tr('Preferences (⏳ checking overrides…)'))

            def done(_):
                self._ov_running = False
                self._overrides_done = True
                self._fill_prefs()
            self.p.run_bg(sc.check_overrides, done)
        prefs = getattr(sc, 'prefs', {}) or {}
        q = self.psearch.text().strip().lower()
        only_over = self.pshow.grp.checkedId() == 1
        by_cat = self.pgroup.grp.checkedId() == 1
        OVER = ('overridden', 'physics_over')
        groups = {}
        for mod, gs in prefs.items():
            for g in gs:
                st = self._pref_status(g)
                if only_over and st not in OVER:
                    continue
                hay = ' '.join([mod, g['group'], g['step'], g.get('used_by') or '']
                               + [c['option'] for c in g['choices']]).lower()
                if q and q not in hay:
                    continue
                groups.setdefault(tr(g['category']) if by_cat else mod, []).append((mod, g, st))
        self._pref_groups = groups
        entries = []
        for k, items in groups.items():
            n_over = sum(st in OVER for _, _, st in items)
            entries.append({'key': k, 'cols': [k, str(len(items)), str(n_over) if n_over else ''],
                            'colors': {3: QColor('#e07b1a')} if n_over else {},
                            'tips': {3: tr('{n_over} overridden', n_over=n_over)} if n_over else {},
                            'section': 'over' if n_over else 'rest'})
        entries.sort(key=lambda e: e['key'].lower())
        self._fill_left(self.pmods, entries, [('over', tr('Has overridden choices'), '#40e07b1a'),
                                              ('rest', tr('Everything else'), None)])
        self._fill_pref_choices()
        n = sum(len(g) for g in prefs.values())
        n_over = sum(1 for gs in prefs.values() for g in gs if g.get('overridden') and g['picked'])
        if not getattr(self, '_ov_running', False):
            self.tabs.setTabText(self.TAB_PREFS, tr('Preferences ({n})', n=n) + (tr(' · {n_over} overridden', n_over=n_over) if n_over else ''))

    def _pref_mod(self):
        r = self._pref_cur()
        if r:
            return r['mod']
        if self.pgroup.grp.checkedId() == 0:
            return self._sel(self.pmods)
        return None

    def _pref_cur(self):
        it = self.prefs.currentItem()
        r = it.data(0, MOD_ROLE) if it is not None else None
        return r if isinstance(r, dict) else None

    def _fill_pref_choices(self):
        k = self._sel(self.pmods)
        items = getattr(self, '_pref_groups', {}).get(k, []) if k else []
        by_cat = self.pgroup.grp.checkedId() == 1
        OVER = ('overridden', 'physics_over')
        with bulk(self.prefs):
            t = self.prefs
            t.clear()
            for mod, g, st in sorted(items, key=lambda e: (e[2] not in OVER, e[0].lower(), e[1]['step'].lower(),
                                                           e[1]['group'].lower())):
                gname = f'{g["step"]} → {g["group"]}' if g['step'] and g['step'] != g['group'] else g['group']
                if by_cat:
                    gname = f'{mod}: {gname}'
                others = [c['option'] for c in g['choices'] if c['option'] not in g['picked']]
                picked = ', '.join(g['picked']) or (tr('(none)') if st == 'notchosen' else '?')
                wins = g.get('winners') or []
                real = [w for w in wins if not w['expected']]
                if wins:
                    by = {}
                    for w in wins:
                        by[w['winner']] = by.get(w['winner'], 0) + 1
                    actual = '; '.join(tr('{n} file{s} from {m}', n=n, s="s" * (n != 1), m=m) for m, n in by.items())
                    if not real:
                        actual += tr(' (expected)')
                elif g['picked']:
                    actual = tr('yours loads')
                else:
                    actual = '—'
                it = QTreeWidgetItem([gname, ('● ' if g['picked'] else '') + picked,
                                      ', '.join('○ ' + o for o in others), '', '', actual])
                it.setData(0, MOD_ROLE, {'mod': mod, 'g': g, 'st': st})
                if g['how'] in ('files', 'size') and g['picked']:
                    f = QFont(it.font(1))
                    f.setItalic(True)
                    it.setFont(1, f)
                    it.setToolTip(1, tr('No saved choices for this mod: worked out from ')
                                  + (tr('the sizes of the files it installed.') if g['how'] == 'size'
                                     else tr('the files it installed.')))
                descs = {c['option']: c.get('desc') for c in g['choices']}
                pd = '\n\n'.join(f'{o}: {descs[o]}' for o in g['picked'] if descs.get(o))
                if pd and g['how'] == 'record':
                    it.setToolTip(1, pd[:800])
                od = '\n\n'.join(f'{o}: {descs[o]}' for o in others if descs.get(o))
                it.setToolTip(2, od[:800] or ', '.join(others))
                it.setToolTip(0, tr('Mod: {mod}\nInstaller page: {step}\nGroup: {group} ({get})\nCategory: {category}', mod=mod, step=g["step"], group=g["group"], get=engine.GROUP_TYPES.get(g["gtype"], g["gtype"]), category=tr(g["category"])))
                ub = g.get('used_by')
                users = g.get('used_mods') or []
                if ub or users:
                    base = USED_BY_STYLE.get(ub) or (tr('Needs'), '#5a6b7d', '#ffffff', '')
                    why = engine.FRAMEWORK_NEEDS.get(ub, '')
                    if g.get('used_missing'):
                        set_chip(it, 3, (tr('{base} · not installed!', base=base[0]), '#c0392b', '#ffffff'),
                                 tr('{base}\n\nNothing in your load order reads these files: install {why}.', base=base[3], why=why))
                    else:
                        label = base[0] + (' · ' + users[0] + (f' +{len(users) - 1}' if len(users) > 1 else '')
                                           if users else '')
                        tip = (base[3] + '\n\n' if base[3] else '') + (tr('Read by:\n') + '\n'.join(
                            f'• {u}' for u in users) if users else tr('Read by: (not checked yet)'))
                        if ub == 'Skeleton':
                            tip += tr('\n\nA skeleton is used by everything animated; the animation engine rebuilds ' \
                                      'behaviours against it.')
                        set_chip(it, 3, (label, base[1], base[2]), tip)
                tip = PREF_STYLE[st][3]
                if st in OVER:
                    tip = tr('Your pick is being replaced by:\n') + '\n'.join(
                        tr('• {m} (loads later): {fs}{what}', m=m, fs=", ".join(fs[:3]), what="…" if len(fs) > 3 else "")
                        for m, fs in g['overridden'].items())
                elif st == 'expected':
                    tip = PREF_STYLE[st][3] + '\n' + '\n'.join(f'• {m}' for m in g['expected'])
                if st.startswith('physics'):
                    tip = (tr('Picked: ') + (', '.join(g['picked']) if g['picked'] else
                                         tr('can\'t tell from the files'))) + '\n\n' + tip
                set_chip(it, 4, PREF_STYLE[st], tip)
                if wins:
                    it.setToolTip(5, '\n'.join(tr('{real}: {winner} wins', real=w["real"], winner=w["winner"])
                                               + (tr(' (expected)') if w['expected'] else '') for w in wins[:12])
                                  + tr('\n\nDouble-click (or Conflicts…) for every copy and ways to resolve it.'))
                elif g['picked']:
                    it.setToolTip(5, tr('Double-click (or Conflicts…) to see every copy of these files.'))
                t.addTopLevelItem(it)
            if t.currentItem() is None and items:
                t.setCurrentItem(t.topLevelItem(0))
        self.p_note.setText(tr('{k}: {n} choice{s}', k=k, n=len(items), s="s" * (len(items) != 1)) if k else '')
        self._fill_pref_files()

    def _fill_pref_files(self):
        r = self._pref_cur()
        wins = (r['g'].get('winners') or []) if r else []
        mods_path = self.p._org.modsPath()
        with bulk(self.pfiles):
            t = self.pfiles
            t.clear()
            for w in wins:
                mine = os.path.join(mods_path, w['mine'], *w['mine_real'].split('/'))
                act_ = os.path.join(mods_path, w['winner'], *w['real'].split('/'))
                it = QTreeWidgetItem([w['real'], f'{w["mine"]}  ✗', f'{w["winner"]}  ✓'
                                      + (tr('  (expected)') if w['expected'] else '')])
                it.setData(0, MOD_ROLE, {'mine': mine, 'actual': act_, 'w': w, 'used': r['g'].get('used_by')})
                it.setToolTip(1, mine)
                it.setToolTip(2, act_)
                it.setForeground(1, QBrush(QColor('#e07b1a')))
                it.setForeground(2, QBrush(QColor('#888888' if w['expected'] else '#3c9a4a')))
                t.addTopLevelItem(it)
            if not wins:
                e = QTreeWidgetItem([tr('No other mod replaces this choice\'s files.') if r else
                                     tr('Select a choice above to see its files.')])
                e.setFlags(Qt.ItemFlag.NoItemFlags)
                t.addTopLevelItem(e)
                e.setFirstColumnSpanned(True)
            elif t.currentItem() is None:
                t.setCurrentItem(t.topLevelItem(0))
        self._pref_buttons()

    def _pf(self):
        it = self.pfiles.currentItem()
        d = it.data(0, MOD_ROLE) if it is not None else None
        return d if isinstance(d, dict) else None

    def _pref_buttons(self):
        r, f = self._pref_cur(), self._pf()
        text = bool(f and f['actual'].lower().endswith(engine.CONFIG_EXTS))
        self.pb_view.setEnabled(text)
        self.pb_edit.setEnabled(text)
        self.pb_cmp.setEnabled(bool(f))
        self.pb_folder.setEnabled(bool(f))
        ub = r['g'].get('used_by') if r else None
        self.pb_body.setEnabled(ub == 'BodySlide')
        self.pb_cfg.setEnabled(bool(ub and ub.endswith('physics')))
        self.pb_change.setEnabled(bool(self._pref_mod()))
        self.pb_conf.setEnabled(bool(r and r['g']['picked']))
        self.pb_set.setEnabled(bool(r and r['g']['gtype'] in engine.SINGLE and len(r['g']['choices']) > 1))
        if r and r['st'] == 'unknown':
            self.pb_set.setText(tr('Set my choice… ⚠'))
        else:
            self.pb_set.setText(tr('Set my choice…'))

    def _pref_conflicts(self):
        r = self._pref_cur()
        if not r or not r['g']['picked']:
            return
        dlg = ConflictsDialog(self, r['mod'], r['g'])
        dlg.exec()
        self._fill_prefs(check=True)

    def _pref_set_choice(self):
        r = self._pref_cur()
        if not r:
            return
        mod, g = r['mod'], r['g']
        opts = [c['option'] for c in g['choices']]
        cur = g['picked'][0] if g['picked'] else opts[0]
        v, ok = QInputDialog.getItem(self, tr('Set my choice'),
                                     tr('{mod}\n{step} → {group}\n\nWhich option did you pick?\n(Only the saved record changes. No files are '
                                        'touched.)', mod=mod, step=g["step"], group=g["group"]),
                                     opts, opts.index(cur) if cur in opts else 0, False)
        if not ok or not v:
            return
        p = self.p
        rec = SHARED['records'].get(mod)
        if rec is None:
            rec = (engine.read_meta(os.path.join(p._org.modsPath(), mod)).get('choices') or {}).get('rec')
        rec = json.loads(json.dumps(rec)) if rec else {'v': 1, 'steps': []}
        st = next((x for x in rec.setdefault('steps', []) if (x.get('name') or '').lower() == g['step'].lower()), None)
        if st is None:
            st = {'name': g['step'], 'groups': []}
            rec['steps'].append(st)
        gr = next((x for x in st.setdefault('groups', []) if (x.get('name') or '').lower() == g['group'].lower()), None)
        if gr is None:
            gr = {'name': g['group']}
            st['groups'].append(gr)
        old = gr.get('selected') or []
        gr['selected'] = [v]
        gr.pop('unsure', None)
        gr.pop('identical', None)
        gr['set_by_user'] = True
        if rec.get('source') != 'installer':
            rec['source'] = 'resolved'
        p._save_record(mod, rec)
        p._history.add(tr('Set a choice by hand'), [tr('{mod}: {step} → {group}: {old} → {v} (record only, no files changed)', mod=mod, step=g["step"], group=g["group"], old=", ".join(old) or tr("unknown"), v=v)])
        p._rescan_async(changed=[mod])

    def _pref_bodyslide(self):
        r = self._pref_cur()
        if r:
            self.p.open_bodyslide(', '.join(r['g']['picked']) or r['g']['group'])

    def _pref_edit_config(self):
        r = self._pref_cur()
        if not r:
            return
        path = self._config_path_for(r['mod'], r['g'], r['g'].get('winners') or [])
        if path:
            self._edit_path(path)
        else:
            QMessageBox.information(self, 'Fomod & Config Manager', tr('No config file found for this choice in the mod folder.'))

    # ================================================================ Mod checks
    def _fill_checks(self):
        rows = self.p._check_rows
        problems_only = self.cshow.grp.checkedId() == 0
        q = self.ksearch.text().strip().lower()
        by = {}
        for r in rows:
            if problems_only and r['ok']:
                continue
            if q and q not in r['mod'].lower():
                continue
            by.setdefault(r['mod'], []).append(r)
        self._chk_groups = by
        entries = []
        for m, rs in by.items():
            bad = sum(not r['ok'] for r in rs)
            entries.append({'key': m, 'cols': [m, str(bad) if bad else '✓'],
                            'colors': {2: QColor('#e07b1a' if bad else '#3c9a4a')},
                            'section': 'bad' if bad else 'ok'})
        entries.sort(key=lambda e: e['key'].lower())
        self._fill_left(self.kmods, entries, [('bad', tr('Problems'), '#40c0392b'), ('ok', 'OK', None)])
        self._fill_check_rows()
        bad = sum(not r['ok'] for r in rows)
        self.clast.setText(f'  {self.p._check_label}' + (tr(' · {bad} problem{s}', bad=bad, s="s" * (bad != 1)) if rows else ''))
        self.cfixall.setVisible(sum(r['kind'] == 'kid' and not r['ok'] for r in rows) > 1)
        self.tabs.setTabText(self.TAB_CHECKS, tr('Mod checks') + (f' ({bad} ⚠)' if bad else ''))

    def _fill_check_rows(self):
        m = self._sel(self.kmods)
        rows = getattr(self, '_chk_groups', {}).get(m, []) if m else []
        with bulk(self.checks):
            t = self.checks
            t.clear()
            for r in sorted(rows, key=lambda r: (r['ok'], r['kind'])):
                name = engine.CHECK_INFO[r['kind']][0]
                todo = r['todo']
                if r.get('miss'):
                    who = ', '.join(named(d) for d in r['miss'])
                    todo = tr('Install {who}, or turn off {data}', who=who, data=os.path.basename(r["data"]))
                it = QTreeWidgetItem([name, '', r['detail'], todo or '—'])
                it.setData(0, MOD_ROLE, r)
                it.setToolTip(0, engine.CHECK_INFO[r['kind']][1])
                it.setToolTip(2, r['detail'])
                it.setToolTip(3, todo)
                set_chip(it, 1, CHECK_OK if r['ok'] else CHECK_BAD)
                t.addTopLevelItem(it)
            if t.currentItem() is None and rows:
                t.setCurrentItem(t.topLevelItem(0))
            if not self.p._check_rows:
                e = QTreeWidgetItem([tr('Nothing checked yet. Checks run after each install, or press "Check all mods now".')])
                e.setFlags(Qt.ItemFlag.NoItemFlags)
                t.addTopLevelItem(e)
                e.setFirstColumnSpanned(True)
        self.k_note.setText(tr('{m}: {n} check{s}', m=m, n=len(rows), s="s" * (len(rows) != 1)) if m else '')
        self._chk_buttons()

    def _kr(self):
        it = self.checks.currentItem()
        r = it.data(0, MOD_ROLE) if it is not None else None
        return r if isinstance(r, dict) else None

    # NOTE: Gives a missing file a name: which mod it's from, and where to get it.
    # More: docs/how-it-was-made/mod-checks.md#details
    def _find_missing(self):
        from .installer import open_find
        for d in (self._kr() or {}).get('miss', [])[:3]:
            open_find(d)

    def _chk_buttons(self):
        r = self._kr()
        self.k_find.setEnabled(bool(r and r.get('miss')))
        self.k_fix.setEnabled(bool(r and r['kind'] == 'kid' and not r['ok'] and r.get('data')))
        self.k_edit.setEnabled(bool(r and r.get('data') and str(r['data']).lower().endswith(engine.CONFIG_EXTS)))

    # ================================================================ Storage
    def _fill_storage(self):
        rows = self.p.storage_rows()
        keep = self.storage.currentItem().text(0) if self.storage.currentItem() is not None else tr('All activity')
        with bulk(self.storage):
            self.storage.clear()
            top = QTreeWidgetItem([tr('All activity'), '', '', ''])
            f = QFont(top.font(0))
            f.setBold(True)
            top.setFont(0, f)
            top.setData(0, Qt.ItemDataRole.UserRole, None)
            self.storage.addTopLevelItem(top)
            pick = top
            for what, loc, access, r, w, size, why, probe in rows:
                it = QTreeWidgetItem([what, r, w, size])
                it.setToolTip(0, tr('{why}\n\n{loc}\nAccess: {access}', why=why, loc=loc, access=tr(access)))
                it.setData(0, Qt.ItemDataRole.UserRole, probe)
                it.setData(0, Qt.ItemDataRole.UserRole + 3, loc)
                self.storage.addTopLevelItem(it)
                if what == keep:
                    pick = it
            self.storage.setCurrentItem(pick)
        self._fill_activity()

    def _storage_loc(self):
        it = self.storage.currentItem()
        return it.data(0, Qt.ItemDataRole.UserRole) if it is not None else None

    def _fill_activity(self):
        loc = self._storage_loc()
        days = self.p._activity.by_day()
        self.aday.set_days([(d, len(es)) for d, es in days])
        day = self.aday.day()
        if day == 'session':
            ents = list(self.p._activity.entries)
        else:
            ents = [e for d, es in reversed(days) if day in ('all', d) for e in es]
        q = self.asearch.text().strip().lower()
        if loc:
            nl = os.path.normcase(os.path.normpath(loc))
            ents = [e for e in ents if os.path.normcase(os.path.normpath(e[2].split(' → ')[0])).startswith(nl)]
        if q:
            ents = [e for e in ents if q in ' '.join(e).lower()]
        with bulk(self.activity):
            self.activity.clear()
            items = []
            for e in reversed(ents[-3000:]):
                it = QTreeWidgetItem(list(e))
                it.setToolTip(2, e[2])
                it.setToolTip(3, e[3])
                items.append(it)
            self.activity.addTopLevelItems(items)
        cur = self.storage.currentItem()
        self.s_note.setText((f'{cur.data(0, Qt.ItemDataRole.UserRole + 3)} · ' if cur is not None and loc else '')
                            + tr('{n} entr{y}', n=len(ents), y="ies" if len(ents) != 1 else "y")
                            + (tr(' (newest 3000 shown)') if len(ents) > 3000 else ''))

    # ------------------------------------------------------------- History tab
    def _hist_search(self):
        """Starting a search looks through every day; clearing it goes back to the day you were on."""
        q = self.hsearch.text().strip()
        if q and not getattr(self, '_hist_q', ''):
            self._hist_day = self.hday.day()
            self.hday.pick('all')
        elif not q and getattr(self, '_hist_q', '') and self.hday.day() == 'all':
            self._hist_q = q
            self._fill_history()                    # every day is back in the list
            self.hday.pick(getattr(self, '_hist_day', None))
        self._hist_q = q
        self._fill_history()

    def _hist_days(self):
        return [(d, [(t, histview.filled(b, self.p._changes)) for t, b in es]) for d, es in engine.history_days(self.p._history.read())]

    def _hist_click(self, url):
        t = url.toString()
        if not t.startswith(histview.FOLD):
            QDesktopServices.openUrl(url)
            return
        k = t[len(histview.FOLD):]
        self._hist_open[k] = not self._hist_now.get(k, False)
        self._fill_history(keep=True)

    # NOTE: Every file is in the history. A long list stops with "… and 2 more", and a click shows the rest.
    # More: docs/how-it-was-made/storage.md#history
    def _fill_history(self, *_, keep=False):
        words = self.hsearch.text().lower().split()
        days = [(d, [e for e in es if all(w in f'{d} {e[0]} {e[1]}'.lower() for w in words)])
                for d, es in self._hist_days()]
        self.hday.set_days([(d, len(es)) for d, es in days if es or not words or d == self.hday.day()],
                           *((lambda n: tr('{n} match{es}', n=n, es='es' * (n != 1)),) if words else ()))
        day = self.hday.day()
        show = [(d, es) for d, es in days if es and day in ('all', d)]
        total, out, left = sum(len(es) for _d, es in show), [], 400
        self._hist_now = {}

        def is_open(k, found):                          # found = it has a word you search for
            self._hist_now[k] = self._hist_open.get(k, found)
            return self._hist_now[k]
        for d, es in show:
            if left <= 0:
                break
            out.append(f'# {engine.day_name(d)}\n')
            for t, body in es[:left]:
                # a heading that ends in a folder ("...Distributor\\") would otherwise swallow its closing **
                body = histview.entry(d, t, body, is_open, words)
                out.append(f'### {t}\n' + re.sub(r'\\(\*\*)$', r'\\\\\1', body, flags=re.M) + '\n')
            left -= len(es)
        if left < 0:
            out.append(tr('*Showing the newest 400 of {total}. Pick a day or search to see the rest.*', total=total))
        text = '\n'.join(out) or (tr('*Nothing found.*') if words else tr('*No history yet.*'))
        if text != getattr(self, '_hist_text', None):
            self._hist_text = text
            bar = self.hist.verticalScrollBar()
            at = bar.value()
            self.hist.setMarkdown(text)
            b = self.hist.document().begin()            # Qt's own link color is dark blue, also on a dark theme
            while b.isValid():
                l = b.textList()
                if l is not None and l.format().style() == QTextListFormat.Style.ListCircle:
                    f = l.format()                      # a very long list is made of several: all with the same dot
                    f.setStyle(QTextListFormat.Style.ListDisc)
                    l.setFormat(f)
                if '… ' in b.text() and histview.FOLD in text:
                    c = QTextCursor(b)
                    c.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.MoveAnchor, b.text().index('… '))
                    c.movePosition(QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor)
                    f = QTextCharFormat()
                    f.setForeground(QColor('#6cb6ff'))
                    f.setFontUnderline(False)
                    c.mergeCharFormat(f)
                b = b.next()
            if keep:
                bar.setValue(at)
        marks = []
        for w in words:
            c = self.hist.document().find(w)
            while not c.isNull() and len(marks) < 500:
                m = QTextBrowser.ExtraSelection()
                m.cursor = c
                m.format.setBackground(QColor('#d4a017'))
                m.format.setForeground(QColor('#000000'))
                marks.append(m)
                c = self.hist.document().find(w, c)
        self.hist.setExtraSelections(marks)
        self.h_note.setText(f'{total} {"match" if total == 1 else "matches"}' if words else
                            tr('{n} entr{y}', n=total, y='y' if total == 1 else 'ies'))

    # ------------------------------------------------------------- "opened by itself" line
    def _build_why(self):
        self.why = QFrame()
        self.why.setObjectName('why')
        self.why.setStyleSheet('QFrame#why {border: 1px solid #d4a017; border-radius: 4px; background: rgba(212,160,23,40);}')
        row = QHBoxLayout(self.why)
        row.setContentsMargins(10, 6, 6, 6)
        self.why_text = QLabel()
        self.why_text.setTextFormat(Qt.TextFormat.RichText)
        self.why_text.setWordWrap(True)
        row.addWidget(self.why_text, 1)
        b = QPushButton(tr('Show me'))
        b.setToolTip(tr('Go to the mod this is about'))
        b.clicked.connect(self._why_go)
        row.addWidget(b)
        b = QPushButton(tr('Settings…'))
        b.setToolTip(tr('Choose whether this window may open by itself'))
        b.clicked.connect(lambda: self.tabs.setCurrentIndex(self.TAB_SETTINGS))
        row.addWidget(b)
        b = QPushButton('✕')
        b.setFixedWidth(30)
        b.setToolTip(tr('Hide this line'))
        b.clicked.connect(lambda: self.show_why(None))
        row.addWidget(b)
        self.why.hide()
        self._why = None
        return self.why

    # NOTE: When the window opens by itself, this line at the top says why.
    # More: docs/how-it-was-made/window.md#the-settings-tab
    def show_why(self, why):
        self._why = why
        self.why.setVisible(bool(why))
        if why:
            self.why_text.setText(tr('Opened by itself because ') + why['text'])
            self._why_go()

    def _why_go(self):
        w = self._why or {}
        self.tabs.setCurrentIndex(w.get('tab', 0))
        t = self.fmods if w.get('tab', 0) == self.TAB_FOMODS else self.kmods
        for it, _path in _walk_items(t):
            if it.data(0, MOD_ROLE) == w.get('mod'):
                t.setCurrentItem(it)
                t.scrollToItem(it)
                break

    def _why_done(self):
        """The line goes away once what it was about is sorted."""
        w = self._why
        if not w:
            return
        if w['new']:
            left = {(r['installer'], r['group'], r['option']) for r in self.p._rows if r['status'] == engine.STATUS_TODO}
            done = not (w['new'] & left)
        else:
            done = not any(r['mod'] == w['mod'] and not r['ok'] for r in self.p._check_rows)
        if done:
            self.show_why(None)

    # ------------------------------------------------------------- Settings tab
    # NOTE: The same switches as in MO2's own settings, each with a sentence that says what it does.
    # More: docs/how-it-was-made/window.md#the-settings-tab
    def _build_settings(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(self._intro(tr('<b>Plugin settings.</b> Changes are saved straight away. These are the same settings as in '
                                     'MO2\'s own Settings → Plugins.')))
        outer, page = lay, QWidget()                    # the switches scroll, so the window can stay small
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        self._set_boxes = {}
        me, inst = self.p.name(), self.p.name() + tr(' Installer')

        def head(text):
            l = QLabel(f'<b>{text}</b>')
            l.setContentsMargins(0, 10, 0, 0)
            lay.addWidget(l)

        def tick(plugin, key, label, note):
            c = QCheckBox(label)
            c.setToolTip(note)
            c.clicked.connect(lambda on: self._set(plugin, key, bool(on), label))
            lay.addWidget(c)
            n = QLabel(note)
            n.setWordWrap(True)
            n.setContentsMargins(24, 0, 0, 4)
            n.setStyleSheet('color: #8a8a8a')
            lay.addWidget(n)
            self._set_boxes[(plugin, key)] = c
        head(tr('Language'))
        self.set_lang = QComboBox()
        self.set_lang.setMaximumWidth(320)
        self.set_lang.setToolTip(tr('The language of this window and the installer. Changes after you restart MO2'))
        self.set_lang.activated.connect(self._set_language)
        lay.addWidget(self.set_lang)
        self.set_lang_note = QLabel()
        self.set_lang_note.setWordWrap(True)
        self.set_lang_note.setContentsMargins(24, 0, 0, 4)
        self.set_lang_note.setStyleSheet('color: #8a8a8a')
        self.set_lang_note.setTextFormat(Qt.TextFormat.RichText)
        lay.addWidget(self.set_lang_note)
        if nexuskey.offered():
            head(tr('Your Nexus key (optional)'))
            row = QHBoxLayout()
            self.key_box = QLineEdit()
            self.key_box.setEchoMode(QLineEdit.EchoMode.Password)
            self.key_box.setMaximumWidth(320)
            self.key_box.setToolTip(tr('Paste the key here. It\'s hidden, and can\'t be shown again after you save it'))
            self.key_box.returnPressed.connect(self._save_key)
            row.addWidget(self.key_box)
            self.key_save = QPushButton(tr('Save key'))
            self.key_save.setToolTip(tr('Checks the key with Nexus, then keeps it in Windows\' Credential Manager'))
            self.key_save.clicked.connect(self._save_key)
            self.key_remove = QPushButton(tr('Remove key'))
            self.key_remove.setToolTip(tr('Deletes the key from this PC. To cancel the key itself, do that on Nexus'))
            self.key_remove.clicked.connect(self._remove_key)
            b = QPushButton(tr('Get a key…'))
            b.setToolTip(tr('Opens the API keys page of your Nexus account, in your browser. The personal key is at the bottom'))
            b.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(nexuskey.KEYS_PAGE)))
            for x in (self.key_save, self.key_remove, b):
                row.addWidget(x)
            row.addStretch()
            lay.addLayout(row)
            self.key_note = QLabel()
            n = QLabel(tr('With it, the Updates tab sees all files of a mod: which one replaces yours, and which one is for your game version. '
                          'A key gives access to your Nexus account, so keep it to yourself. It\'s kept by Windows, not in a file, and only sent to Nexus.'))
            for x in (self.key_note, n):
                x.setWordWrap(True)
                x.setContentsMargins(24, 0, 0, 4)
                lay.addWidget(x)
            n.setStyleSheet('color: #8a8a8a')
        head(tr('Opening by itself'))
        tick(me, 'popup_on_change', tr('Open this window when a new patch or a problem turns up'),
             tr('After you install a mod or turn a plugin on. A line at the top says why it opened. When this is off, '
                'everything is still found and logged in History.'))
        head(tr('Installing mods'))
        tick(inst, 'enabled', tr('Use this plugin\'s installer for FOMOD mods'),
             tr('When this is off, MO2 uses its own FOMOD installer, and new choices aren\'t saved until the next scan works them out.'))
        tick(inst, 'ask_updates', tr('Ask if I only want what changed when I update a mod'),
             tr('For mods without a FOMOD installer. The ones with an installer have Swap for this. When this is off, MO2 asks its own question.'))
        tick(me, 'check_installs', tr('Check every mod after it\'s installed'),
             tr('Looks for KID files in the wrong folder, missing masters and DLLs made for another game version (Mod checks tab).'))
        head(tr('Backups'))
        tick(me, backups.SETTING, tr('Make a backup before changing a mod\'s files'),
             tr('Every question that changes files has a "Make a backup" box, and this is how the box starts. You can still change it each time. '
                'Without a backup, a change can\'t be undone.'))
        from . import community
        head(tr('Tags from the community'))
        kinds = (community.ALL, community.MINE, community.NONE)
        self.set_tags = toggle_row([community.LABELS[k] for k in kinds], lambda i: self.p.choose_tags(kinds[i]), tips=[community.TIPS[k] for k in kinds])
        self.set_tags.setContentsMargins(24, 2, 0, 0)
        self.set_tags_show = QPushButton(tr('Show what changed…'))
        self.set_tags_show.clicked.connect(lambda: self.p.tag_news(self._show_tag_news, True))
        self.set_tags.addSpacing(16)
        self.set_tags.addWidget(self.set_tags_show)
        self.set_tags.addStretch()
        lay.addLayout(self.set_tags)
        self.set_tags_note = QLabel()
        self.set_tags_note.setWordWrap(True)
        self.set_tags_note.setContentsMargins(24, 0, 0, 4)
        self.set_tags_note.setStyleSheet('color: #8a8a8a')
        lay.addWidget(self.set_tags_note)
        head(tr('Config files'))
        tick(me, 'find_edits', tr('Find config files you edited outside this plugin'),
             tr('Each scan compares new and changed config files with their mod\'s download. The ones you edited show up in '
                'Config files → Current projects.'))
        head(tr('In MO2\'s own window'))
        tick(me, 'toolbar_button', tr('Show a button on MO2\'s top bar'),
             tr('The green F, next to your programs. It opens this window.'))
        tick(me, 'content_icon', tr('Show the green F badge in MO2\'s mod list'),
             tr('Click a mod\'s badge to open this window at that mod. Also adds "Contains FOMOD" to the Filter panel. '
                'Takes effect after you restart MO2.'))
        tick(me, 'edited_icon', tr('Show a blue pencil in MO2\'s mod list for config files you edited'),
             tr('Click it to open the file you edited last, with its place in Config files behind it. Also adds "Contains File '
                'Edited" to the Filter panel. Takes effect after you restart MO2.'))
        self.set_flags = toggle_row([tr('Flags'), tr('Content')], lambda i: self._set_place(i == 0),
                                    tips=(tr('Next to MO2\'s own flags, such as notes'), tr('With the other kinds of content, such as textures')))
        self.set_flags.insertWidget(0, QLabel(tr('Show these two in the column:')))
        self.set_flags.setContentsMargins(24, 0, 0, 4)
        self.set_flags.addStretch()
        lay.addLayout(self.set_flags)
        head(tr('If something goes wrong'))
        tick(me, 'crash_catcher', tr('Tell me at the next start if this plugin crashed MO2'),
             tr('Keeps one small file with your clicks in this plugin, and what was running if MO2 crashes. Only crashes that point at '
                'this plugin are mentioned. Nothing is sent unless you report it.'))
        head(tr('Game version for the DLL check'))
        row = QHBoxLayout()
        self.set_ver = QLineEdit()
        self.set_ver.setMaximumWidth(220)
        self.set_ver.setToolTip(tr('Leave it empty to use the version MO2 reports'))
        self.set_ver.editingFinished.connect(self._set_version)
        row.addWidget(self.set_ver)
        self.set_ver_note = QLabel()
        self.set_ver_note.setStyleSheet('color: #8a8a8a')
        row.addWidget(self.set_ver_note, 1)
        lay.addLayout(row)
        lay.addStretch()
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QFrame.Shape.NoFrame)
        area.setWidget(page)
        for x in (page, area.viewport()):               # the tab's own background
            x.setAutoFillBackground(False)
        outer.addWidget(area, 1)
        lay = outer
        self.set_note = QLabel()
        b1 = QPushButton(tr('Folders and tools…'))
        b1.setToolTip(tr('Data folder, history file, 7-Zip, BodySlide and the external program are on the Paths tab'))
        b1.clicked.connect(lambda: self.tabs.setCurrentIndex(self.TAB_PATHS))
        b2 = QPushButton(tr('Restore defaults'))
        b2.setToolTip(tr('Turn every tick above back on and use the game version MO2 reports'))
        b2.clicked.connect(self._set_defaults)
        lay.addLayout(self._bar(self.set_note, b1, b2))
        return w

    def _get(self, plugin, key):
        v = self.p._setting(key) if plugin == self.p.name() else self.p._org.pluginSetting(plugin, key)
        return True if v in (None, '') else v if isinstance(v, bool) else str(v).lower() not in ('false', '0')

    # The languages are the files in the lang folder. MO2's own language is used until you pick one (docs/translating.md).
    def _fill_language(self):
        langs, own = lang.available(), str(self.p._setting(lang.SETTING) or '')
        self.set_lang.clear()
        self.set_lang.addItem(tr('Same as MO2'), '')
        self.set_lang.addItem('English', lang.ENGLISH)
        for code, d in sorted(langs.items(), key=lambda x: x[1]['name'].lower()):
            self.set_lang.addItem(d['name'], code)
        k = self.set_lang.findData(own)
        self.set_lang.setCurrentIndex(max(0, k))
        d = langs.get(lang.CODE[0])
        if d:
            note = html.escape(tr('{language}: {done} of {total} texts translated. What isn\'t translated is shown in English.',
                                  language=d['name'], done=len(d['text']), total=max(d['total'], len(d['text']))))
            if d['translator']:
                note += ' ' + html.escape(tr('Translation: {translator}', translator=d['translator']))
        elif langs:
            note = html.escape(tr('Now in English.'))
        else:
            note = html.escape(tr('There are no other languages yet. A translation is one file in the plugin\'s lang folder.'))
        for n, why in lang.PROBLEMS:
            note += '<br><span style="color:#e0a040">' + html.escape(tr('⚠ {file} can\'t be read: {why}', file=n, why=why)) + '</span>'
        self.set_lang_note.setText(note)

    def _set_language(self, _i):
        code = self.set_lang.currentData()
        if code == str(self.p._setting(lang.SETTING) or ''):
            return
        self.p._org.setPluginSetting(self.p.name(), lang.SETTING, code)
        self.set_note.setText(tr('✓ Saved: {setting} is {value}', setting=tr('Language'), value=self.set_lang.currentText())
                              + tr(' (restart MO2 to see it)'))
        self.p._history.add(tr('Changed a setting'), [f'{tr("Language")}: {self.set_lang.currentText()}'])

    def _key_state(self, note=''):
        have = bool(nexuskey.load())
        self.key_remove.setEnabled(have)
        self.key_box.setPlaceholderText(tr('A key is saved. Paste a new one to replace it') if have else tr('Paste your personal API key'))
        self.key_note.setText(note or (tr('✓ A key is saved') if have else tr('No key saved. The Updates tab works without it too.')))

    # NOTE: The key goes from this box to Windows' Credential Manager, and is only sent to api.nexusmods.com. The box is emptied.
    # More: docs/how-it-was-made/updates.md#your-own-nexus-key
    def _save_key(self):
        key = nexuskey.clean(self.key_box.text())
        self.key_box.clear()
        if not key:
            return self._key_state(tr('⚠ That doesn\'t look like a key. Copy the whole thing from Nexus and paste it here.'))
        self.key_save.setEnabled(False)
        self.key_note.setText(tr('⏳ Checking it with Nexus…'))
        self._key_client = nexuskey.Client(key, '.'.join(map(str, VERSION)))

        def then(code, name):
            self.key_save.setEnabled(True)
            if code == 200:
                if nexuskey.save(key):
                    self.p._history.add(tr('Saved your Nexus key'), [tr('It\'s in Windows\' Credential Manager, not in a file.')])
                    self._key_state(tr('✓ Saved. Signed in as {name}. Now press Check now on the Updates tab.', name=html.escape(name)))
                else:
                    self._key_state(tr('⚠ The key works, but Windows didn\'t save it. It\'s used until you close MO2.'))
            elif code == 401:
                self._key_state(tr('⚠ Nexus doesn\'t accept this key. Not saved.'))
            else:
                self._key_state(tr('⚠ Couldn\'t reach Nexus, so the key wasn\'t saved. Try again later.'))
        self._key_client.who(then)

    def _remove_key(self):
        nexuskey.save('')
        self.p._history.add(tr('Removed your Nexus key'), [])
        self._key_state(tr('Removed from this PC. To cancel the key itself, press Get a key… and do that on Nexus.'))

    def _fill_settings(self):
        self._fill_language()
        if nexuskey.offered():
            self._key_state()
        for (plugin, key), c in self._set_boxes.items():
            c.setChecked(self._get(plugin, key))
        self._fill_tags()
        self.set_flags.grp.button(0 if self.p._on('icons_in_flags') else 1).setChecked(True)
        own = str(self.p._setting('game_version') or '')
        try:
            auto = self.p._org.managedGame().gameVersion() or tr('unknown')
        except Exception:
            auto = tr('unknown')
        self.set_ver.setText(own)
        self.set_ver.setPlaceholderText(tr('Automatic: {auto}', auto=auto))
        self.set_ver_note.setText(tr('Using your own number (MO2 reports {auto})', auto=auto) if own else tr('Leave empty unless MO2 gets it wrong'))

    def _set(self, plugin, key, value, label):
        self.p._org.setPluginSetting(plugin, key, value)
        if key == 'toolbar_button':
            entry.show_button(self.p, value)
        if key == 'crash_catcher':
            self.p.catch_crashes(value)
        if key == 'find_edits' and value:
            self.p._start_detect()
        self.set_note.setText(tr('✓ Saved: {label} is {what}', label=label, what=tr("on") if value else tr("off"))
                              + (tr(' (restart MO2 to see it)') if key in ('content_icon', 'edited_icon') else ''))
        self.p._history.add(tr('Changed a setting'), [f'{label}: {tr("on") if value else tr("off")}'])

    def _fill_tags(self):
        from . import community
        d, n = self.p._store.community.d, len(community.shipped())
        self.set_tags.grp.button((community.ALL, community.MINE, community.NONE).index(d['choice'])).setChecked(True)
        for b in self.set_tags.grp.buttons() + [self.set_tags_show]:
            b.setEnabled(bool(n or d['list']))
        self.set_tags_note.setText((tr('Corrected tags that people reported on GitHub. This version has {n}.', n=n) if n else
                                    tr('Corrected tags that people reported on GitHub. There are none yet: they come with updates of this plugin.'))
                                   + tr(' Your own tags are always kept, so you can switch back and forth.'))

    def _show_tag_news(self, news):
        if news:
            self.p.show_tag_question(news, self, True)
        else:
            self.set_note.setText(tr('Nothing is different for the mods you have.'))

    def _set_place(self, flags):
        self.p._org.setPluginSetting(self.p.name(), 'icons_in_flags', flags)
        where = tr('Flags') if flags else tr('Content')
        self.set_note.setText(tr('✓ Saved: the F and the pencil go in the {where} column (restart MO2 to see it)', where=where))
        self.p._history.add(tr('Changed a setting'), [tr('Column for the F and the pencil: {where}', where=where)])

    def _set_version(self):
        new, old = self.set_ver.text().strip(), str(self.p._setting('game_version') or '')
        if new == old:
            return
        if new and not re.fullmatch(r'1\.\d+\.\d+(?:\.\d+)?', new):
            self.set_note.setText(tr('⚠ Not saved: a game version looks like 1.6.1170'))
            self.set_ver.setText(old)
            return
        self.p._org.setPluginSetting(self.p.name(), 'game_version', new)
        self.p._facts.clear()                           # DLL verdicts depend on it
        self.set_note.setText(tr('✓ Saved: DLL check uses {new}', new=new or tr("the version MO2 reports")))
        self.p._history.add(tr('Changed a setting'), [tr('Game version for the DLL check: {new}', new=new or tr("automatic"))])
        self._fill_settings()

    def _set_defaults(self):
        changed = []
        for (plugin, key), c in self._set_boxes.items():
            if not self._get(plugin, key):
                self.p._org.setPluginSetting(plugin, key, True)
                if key == 'toolbar_button':
                    entry.show_button(self.p, True)
                if key == 'crash_catcher':
                    self.p.catch_crashes(True)
                changed.append(tr('{setting}: on', setting=c.text()))
        if self.p._on('icons_in_flags') != nexuskey.offered():
            self.p._org.setPluginSetting(self.p.name(), 'icons_in_flags', nexuskey.offered())
            changed.append(tr('Column for the F and the pencil: {where}', where=tr('Flags') if nexuskey.offered() else tr('Content')))
        if self.p._setting('game_version'):
            self.p._org.setPluginSetting(self.p.name(), 'game_version', '')
            self.p._facts.clear()
            changed.append(tr('Game version for the DLL check: automatic'))
        if changed:
            self.p._history.add(tr('Restored default settings'), changed)
        self.set_note.setText(tr('✓ Defaults restored') if changed else tr('Everything is already on its default'))
        self._fill_settings()

    # ------------------------------------------------------------- Paths tab
    def _build_paths(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(self._intro(tr('<b>Every folder Fomod & Config Manager uses.</b> Folders from MO2 are shown as MO2 '
                                     'reports them and can\'t be changed here. Where the plugin keeps its own files, and '
                                     'which tools it uses, are yours to choose: press <b>Apply</b> to save.')))
        grid = QGridLayout()
        grid.setColumnStretch(1, 1)
        grid.setHorizontalSpacing(8)
        self._path_grid = grid
        lay.addLayout(grid)
        lay.addStretch()
        self.path_note = QLabel()
        self.path_apply = QPushButton(tr('Apply'))
        self.path_apply.setToolTip(tr('Save the paths and tools above (asks before moving any files)'))
        self.path_apply.clicked.connect(self._apply_paths)
        self.path_revert = QPushButton(tr('Revert'))
        self.path_revert.setToolTip(tr('Throw away unsaved changes on this tab'))
        self.path_revert.clicked.connect(self._fill_paths)
        lay.addLayout(self._bar(self.path_note, self.path_apply, self.path_revert))
        self._path_edits = {}
        return w

    def _path_row(self, row, label, value, tip, buttons=(), editable=False, placeholder=''):
        g = self._path_grid
        lab = QLabel(label)
        lab.setToolTip(tip)
        g.addWidget(lab, row, 0)
        e = QLineEdit(value)
        e.setReadOnly(not editable)
        e.setToolTip(tip)
        if placeholder:
            e.setPlaceholderText(placeholder)
        if not editable:
            e.setStyleSheet('QLineEdit { background: transparent; border: none; }')
        else:
            e.textChanged.connect(lambda _=None: self._paths_dirty())
        g.addWidget(e, row, 1)
        box = QHBoxLayout()
        box.setSpacing(4)
        for text, btip, fn in buttons:
            b = QPushButton(text)
            b.setToolTip(btip)
            b.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            b.clicked.connect(fn)
            box.addWidget(b)
        box.addStretch()
        g.addLayout(box, row, 2)
        return e

    def _path_header(self, row, text):
        l = QLabel(f'<b>{text}</b>')
        l.setContentsMargins(0, 10 if row else 0, 0, 2)
        self._path_grid.addWidget(l, row, 0, 1, 3)

    def _fill_paths(self):
        g = self._path_grid
        while g.count():
            it = g.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
            elif it.layout():
                lay = it.layout()
                while lay.count():
                    x = lay.takeAt(0)
                    if x.widget():
                        x.widget().deleteLater()
        p = self.p
        r = 0
        self._path_header(r, tr('From MO2 (read only)')); r += 1
        for label, path, tip in p.mo2_paths():
            self._path_row(r, label, path, tip,
                           [(tr('Open'), tr('Open {label} in Explorer', label=label.lower()), lambda _=0, q=path: self._open_path(q, folder=True))])
            r += 1
        data, hist, inst = p._paths()
        d_data, d_hist, _ = p.default_paths()
        self._path_header(r, tr('Plugin files (yours to choose)')); r += 1
        e = self._path_row(r, tr('Data folder'), p._setting('data_folder') or '',
                           tr('Installer index, ignore list, saved results, window layout and Config Changes (the history of config files you edited).'),
                           [(tr('Open'), tr('Open the data folder in Explorer'), lambda: self._open_path(self._path_value('data', True), folder=True)),
                            (tr('Change…'), tr('Pick another folder'), lambda: self._pick_path('data')),
                            (tr('Default'), tr('Use the default folder again'), lambda: self._path_edits['data'].setText(''))],
                           editable=True, placeholder=tr('Default: {d_data}', d_data=d_data))
        self._path_edits['data'] = e; r += 1
        e = self._path_row(r, tr('History file'), p._setting('history_file') or '',
                           tr('Readable history of installs, choices and edits. The activity log sits next to it.'),
                           [(tr('Open'), tr('Open the history file'), lambda: self._open_path(self._path_value('hist', True))),
                            (tr('Change…'), tr('Pick another file'), lambda: self._pick_path('hist')),
                            (tr('Default'), tr('Use the default file again'), lambda: self._path_edits['hist'].setText(''))],
                           editable=True, placeholder=tr('Default: {d_hist}', d_hist=d_hist))
        self._path_edits['hist'] = e; r += 1
        self._path_header(r, tr('Tools')); r += 1
        z, how = p.sevenzip()
        e = self._path_row(r, '7-Zip', p._setting('sevenzip_path') or '',
                           tr('Reads .7z / .rar downloads. Without it Windows\' built-in tar.exe is used, which can\'t open every archive.'),
                           [(tr('Change…'), tr('Pick 7z.exe'), lambda: self._pick_path('7z')),
                            (tr('Auto'), tr('Find 7-Zip automatically'), lambda: self._path_edits['7z'].setText(''))],
                           editable=True,
                           placeholder=(tr('Auto: {z}  ✓ found', z=z) if how == 'found' else tr('Auto: not found (tar.exe is used)')))
        self._path_edits['7z'] = e; r += 1
        lab = QLabel('BodySlide')
        tip = tr('The MO2 executable "Open BodySlide" starts (MO2 → Executables).')
        lab.setToolTip(tip)
        g.addWidget(lab, r, 0)
        cb = QComboBox()
        cb.setToolTip(tip)
        cb.addItem(tr('Auto: first executable named BodySlide'), '')
        for t in p.mo2_executables():
            cb.addItem(t, t)
        cur = p._setting('bodyslide_exe') or ''
        i = cb.findData(cur)
        cb.setCurrentIndex(i if i >= 0 else 0)
        cb.currentIndexChanged.connect(lambda _=0: self._paths_dirty())
        g.addWidget(cb, r, 1)
        self._path_edits['body'] = cb
        r += 1
        e = self._path_row(r, tr('External program'), p._setting('external_editor') or '',
                           tr('Used by "Open in external program" in the conflicts window (Notepad++, VS Code, NifSkope…). '
                              'The file is backed up first.'),
                           [(tr('Change…'), tr('Pick a program'), lambda: self._pick_path('ext')),
                            (tr('Default'), tr('Use the Windows default app for each file type'),
                             lambda: self._path_edits['ext'].setText(''))],
                           editable=True, placeholder=tr('Default: the Windows default app for the file type'))
        self._path_edits['ext'] = e
        r += 1
        self._paths_saved = self._path_state()
        self._paths_dirty()
        engine.fill_missing_tips(self)

    def _path_state(self):
        e = self._path_edits
        return (e['data'].text().strip(), e['hist'].text().strip(), e['7z'].text().strip(), e['body'].currentData() or '',
                e['ext'].text().strip() if 'ext' in e else '')

    def _path_value(self, key, resolved=False):
        v = self._path_edits[key].text().strip()
        if v or not resolved:
            return v
        data, hist, _ = self.p._paths()
        return data if key == 'data' else hist

    def _paths_dirty(self):
        if not hasattr(self, '_paths_saved') or 'ext' not in self._path_edits:
            return
        dirty = self._path_state() != self._paths_saved
        self.path_apply.setEnabled(dirty)
        self.path_revert.setEnabled(dirty)
        data, hist, _ = self.p._paths()
        self.path_note.setText(tr('Unsaved changes') if dirty else tr('In use: {data}', data=data))

    def _pick_path(self, key):
        from PyQt6.QtWidgets import QFileDialog
        cur = self._path_value(key, resolved=key in ('data', 'hist'))
        if key == 'data':
            v = QFileDialog.getExistingDirectory(self, tr('Data folder'), cur)
        elif key == 'hist':
            v, _ = QFileDialog.getSaveFileName(self, tr('History file'), cur, tr('Markdown (*.md)'))
        elif key == 'ext':
            v, _ = QFileDialog.getOpenFileName(self, tr('External program'), cur or 'C:/Program Files', tr('Programs (*.exe)'))
        else:
            v, _ = QFileDialog.getOpenFileName(self, tr('7-Zip program'), cur or 'C:/Program Files/7-Zip',
                                               tr('7z.exe (7z.exe 7za.exe);;Programs (*.exe)'))
        if v:
            self._path_edits[key].setText(os.path.normpath(v))

    def _apply_paths(self):
        data_s, hist_s, z, body, ext = self._path_state()
        old = self._paths_saved
        p = self.p
        if z and not os.path.isfile(z):
            QMessageBox.warning(self, tr('Paths'), tr('7-Zip not found:\n{z}', z=z))
            return
        if ext and not os.path.isfile(ext):
            QMessageBox.warning(self, tr('Paths'), tr('Program not found:\n{ext}', ext=ext))
            return
        if (data_s, hist_s) != old[:2]:
            if p.scanning():
                QMessageBox.information(self, tr('Paths'), tr('A scan is running. Try again when it has finished.'))
                return
            new_data, new_hist, _ = p._paths(data_s, hist_s)
            cur_data, cur_hist, _ = p._paths()
            r = QMessageBox.question(
                self, tr('Paths'),
                tr('Data folder:\n  {cur_data}\n→ {new_data}\n\nHistory file:\n  {cur_hist}\n→ {new_hist}\n\nMove your existing '
                   'files to the new place?\nYes = move them · No = start fresh there (old files stay put)', cur_data=cur_data, new_data=new_data, cur_hist=cur_hist, new_hist=new_hist),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No | QMessageBox.StandardButton.Cancel)
            if r == QMessageBox.StandardButton.Cancel:
                return
            try:
                p.set_paths(data_s, hist_s, r == QMessageBox.StandardButton.Yes)
            except Exception as e:
                QMessageBox.warning(self, tr('Paths'), tr("Couldn't change the paths:\n{e}", e=e))
                return
        if (z, body, ext) != old[2:]:
            p.set_tool_paths(z, body, ext)
        self._fill_paths()
        self.path_note.setText('Saved.')

    def _intro(self, html):
        l = QLabel(html)
        l.setWordWrap(True)
        l.setTextFormat(Qt.TextFormat.RichText)
        return l

    def _legend(self):
        row = QHBoxLayout()
        row.addWidget(QLabel(tr('Legend:')))
        for k in PATCH_ORDER:
            chip = status_chip(k, button=True)
            chip.setCursor(Qt.CursorShape.PointingHandCursor)
            chip.setToolTip(chip.toolTip() + tr('\n\nClick to show only these in "All patch options".'))
            chip.clicked.connect(lambda _, k=k: self._show_status(k))
            row.addWidget(chip)
        row.addStretch()
        return row

    def _show_status(self, k):
        self.filter.setCurrentIndex(PATCH_ORDER.index(k) + 1)
        self.tabs.setCurrentIndex(self.TAB_ALL)

    def _remember(self, item, opened):
        key = item.data(0, GROUP_ROLE)
        if key:
            self._open[key] = opened

    def _tab_changed(self, i):
        if i == self.TAB_SETTINGS:
            self._fill_settings()
        elif i == self.TAB_HIST:
            self._fill_history()
        elif i == self.TAB_STORAGE:
            self._fill_storage()
        elif i == self.TAB_MEMORY:
            self.memory.opened()
        elif i == self.TAB_PATHS:
            self._fill_paths()
        elif i in self._stale:
            self._fill_tab(i)

    def _fill_tab(self, i):
        """Build a tab only when it's looked at (and only if its data changed)."""
        self._stale.discard(i)
        QTimer.singleShot(0, self._apply_mark)
        if i == self.TAB_FOMODS:
            self._fill_fomods()
        elif i == self.TAB_ALL:
            self._fill_all()
        elif i == self.TAB_PREFS:
            self._fill_prefs(check=not self._overrides_done)
        elif i == self.TAB_CHECKS:
            self._fill_checks()
        elif i == self.TAB_CONFIGS:
            self._fill_configs(build=True)
        elif i == self.TAB_LOAD:
            self.load_scan()
        elif i == self.TAB_UPDATES:
            self.updates_scan()
        elif i == self.TAB_FORMS:
            self._forms_scan()

    # ================================================================ Updates
    def _build_updates(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setSpacing(10)
        row = QHBoxLayout()
        title = look.style(QLabel(tr('Updates')), 'title')
        title.setToolTip(tr('Is the file you have still the current one? This goes by the file, not by the version number: that one is typed by hand '
                            'on Nexus, and often wrong. Nothing is downloaded by itself.'))
        row.addWidget(title, 1)
        self.usearch = self._search(lambda: self._fill_updates(), tr('Search mods'))
        self.usearch.setFixedWidth(230)
        self.usearch.setToolTip(tr('Only shows mods with this in their name'))
        row.addWidget(self.usearch)
        self.u_check = look.style(QPushButton(tr('Check now')), 'main')
        self.u_check.clicked.connect(lambda: self._ask_nexus())
        row.addWidget(self.u_check)
        lay.addLayout(row)
        self.ushow = toggle_row([tr('To look at'), tr('All from Nexus')], lambda i: self._fill_updates(),
                                tips=(tr('Files that are outdated or gone, the ones that might be, and newer ones that aren\'t for your game version.'), tr('Every mod that came from Nexus.')))
        for b in self.ushow.grp.buttons():
            look.style(b, 'pill')
        self.ushow.addStretch()
        lay.addLayout(self.ushow)
        self.upd = make_tree([tr('Mod'), tr('Version'), tr('What to do')], stretch=(0,), name='updates', mins={1: 160, 2: 170})
        self.upd.setRootIsDecorated(False)
        self.upd.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.upd.setStyleSheet(look.ROWS)
        self.upd.currentItemChanged.connect(lambda c, p_: self._update_details())
        self.upd.itemDoubleClicked.connect(lambda it, c: self._update_go(True))
        # The versions are in a box of their own: always in the same place, eight lines high, and it scrolls. The text around it is
        # plain. Only if the window is too small for all of it, the whole side scrolls.
        self.u_top, self.u_vers_head, self.u_vers, self.u_text = QLabel(), QLabel(), QTextBrowser(), QLabel()
        page, sl = QWidget(), QVBoxLayout()
        page.setLayout(sl)
        sl.setContentsMargins(8, 2, 6, 2)
        sl.setSpacing(4)
        line = self.u_vers.fontMetrics().lineSpacing()
        for x in (self.u_top, self.u_text):
            x.setWordWrap(True)
            x.setTextFormat(Qt.TextFormat.RichText)
            x.setAlignment(Qt.AlignmentFlag.AlignTop)
            x.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
            x.linkActivated.connect(lambda url: QDesktopServices.openUrl(QUrl(url)))
        self.u_top.setMinimumHeight(11 * line)
        self.u_vers.setOpenLinks(False)
        self.u_vers.setFixedHeight(8 * (line + 6) + 14)
        self.u_vers.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.u_vers.setStyleSheet('QTextBrowser { border: 1px solid #6a6a6a; border-radius: 4px; }')
        for x in (self.u_top, self.u_vers_head, self.u_vers, self.u_text):
            sl.addWidget(x)
        sl.addStretch(1)
        side = self.u_side = look.Side(page)
        self.u_vers_head.setToolTip(tr('Every version that\'s known, newest first, and the Skyrim version its author made it for'))
        for x in (self.u_vers, self.u_vers.viewport()):
            x.setToolTip(tr('✓ is for your game version, ✗ is for another one.\n"Not written down": its author doesn\'t say. Read the page on Nexus first.\n'
                            '"Yours" is the one you have now.'))
        self.u_text.setToolTip(tr('What the author wrote about it, when the files were uploaded, and links to them. A link opens in your browser'))
        self.u_timer = QTimer(self)                     # so that going through the list quickly doesn't ask about every mod
        self.u_timer.setSingleShot(True)
        self.u_timer.setInterval(600)
        self.u_timer.timeout.connect(self._ask_selected)
        self._asked_by_itself = set()
        sp = QSplitter()
        right, rl = QWidget(), QVBoxLayout()
        right.setLayout(rl)
        rl.setContentsMargins(4, 0, 0, 0)
        rl.addWidget(side, 1)
        sp.addWidget(self.upd)
        sp.addWidget(right)
        sp.setSizes([640, 370])
        lay.addWidget(sp, 1)
        self.u_note = QLabel()
        self.u_note.setWordWrap(True)
        self.u_note.setToolTip(tr('What was checked, and what\'s happening now. An answer from Nexus counts for 12 hours'))
        self.u_one = look.style(QPushButton(tr('Check again')), 'quiet')
        self.u_one.setToolTip(tr('Ask Nexus about the selected mod now'))
        self.u_one.clicked.connect(lambda: self._ask_nexus(one=True))
        self.u_skip = look.style(QPushButton(tr('Leave it as it is')), 'quiet')
        self.u_skip.setToolTip(tr('Takes it off this list until something newer is out. Click again to undo'))
        self.u_skip.clicked.connect(self._update_skip)
        self.u_undo = look.style(QPushButton(tr('Undo update')), 'quiet')
        self.u_undo.setToolTip(tr('Puts back the files and the version from before the last update'))
        self.u_undo.clicked.connect(self._update_undo)
        self.u_undo.hide()
        self.u_update = look.style(QPushButton(), 'main')       # downloads it if needed, and then asks how to install it
        self.u_update.clicked.connect(lambda: self._update_go())
        rl.addWidget(self.u_update)
        self.u_page = look.style(QPushButton(), 'quiet')
        self.u_page.clicked.connect(self._update_page)
        rl.addWidget(self.u_page)
        two = QHBoxLayout()
        for b in (self.u_one, self.u_skip, self.u_undo):
            two.addWidget(b, 1)
        rl.addLayout(two)
        lay.addWidget(self.u_note)
        return w

    def updates_scan(self):
        self._stale.discard(self.TAB_UPDATES)
        if getattr(self, '_upd_running', False):
            self._upd_again = True
            return
        self._upd_running = True
        if not getattr(self, '_upd_rows', None):
            self.u_note.setText(tr('⏳ Reading which files you have…'))
        ctx = self.p._context()

        def done(rows):
            self._upd_running = False
            if rows is not None:
                self._upd_rows = rows
                if self.p.fix_notes(rows):
                    self._upd_again = True
            self._fill_updates()
            if getattr(self, '_upd_again', False):
                self._upd_again = False
                self.updates_scan()
        ans, n = self.p.answers, len(self.p.answers.fits)

        def work():
            rows = updates.read(ctx, ans.fits)
            if len(ans.fits) != n:
                ans.save()
            return rows
        self.p.run_bg(work, done)

    def _update_short(self, r):
        s = r['state']
        if s == 'got':
            v = r['got']['version'] or r['got']['name']
            return tr('{version} is in your downloads', version=v) + (tr(', but isn\'t for your game version') if r['got']['fits'] == 'bad' else '')
        if s == 'other':
            return tr('There\'s a new update ({version}), but it\'s not for your game version', version=self._short_ver(r['got']['version'] if r['got'] else r['next']['version'] if r['next'] else r['page']))
        if s in ('old', 'maybe') and r['best']:
            return tr('{version} is the newest one for your game version', version=self._short_ver(r['best']['version']))
        if s in ('old', 'maybe') and r['next']:
            return tr('Newer file: {name} {version}', name=r['next']['name'], version=self._short_ver(r['next']['version']))
        if s == 'old' and r['builds']:
            return tr('Yours is made for {game} only: check the new one first', game=', '.join(r['builds']))
        if s == 'old':
            return tr('Has a DLL: check that the new one is for your game version') if r['dll'] else tr('There\'s a newer file on its page')
        if s == 'maybe':
            return tr('Its page says {version}', version=r['page'])
        if s == 'ok' and r['page'] and r['page'] != r['version']:
            return tr('Its page says {version}, but your file is current', version=r['page'])
        return ''

    @staticmethod
    def _short_ver(v):
        return re.sub(r'(?<=\d)(?:\.0)+$', '', v or '') if (v or '').count('.') > 1 else v or '—'

    @staticmethod
    def _day(t):
        return time.strftime('%Y-%m-%d', time.localtime(t)) if t else '—'

    @staticmethod
    def _ago(t):
        if not t:
            return tr('never')
        h = max(0, int((time.time() - t) / 3600))
        return tr('just now') if h < 1 else tr('{n} hour{s} ago', n=h, s='s' * (h != 1)) if h < 48 else tr('{n} days ago', n=h // 24)

    def _fill_updates(self):
        rows, q = getattr(self, '_upd_rows', None), self.usearch.text().strip().lower()
        if rows is None:
            return
        ans = self.p.answers
        for r in rows:
            updates.judge(r, ans.get(r), ans.page(r), ans.files(r))
            r['shown'] = 'skipped' if r['state'] in updates.TO_LOOK_AT and ans.skipped(r) else r['state']
        # what you updated in the last week stays in the list, so that undoing it is right there
        new = {m.lower(): c for m in self.p._changes.mods() for c in [self.p.last_update(m, undo=False)] if c and c.get('time', '') >= time.strftime('%Y-%m-%d', time.localtime(time.time() - 7 * 86400))}
        for r in rows:
            r['updated'] = new.get(r['mod'].lower())
            if r['updated'] and updates._plain(r['updated']['meta'].get('to') or r['version']) != updates._plain(r['version']):
                r['updated'] = None                     # another MO2 instance's, or it was changed some other way since
            if r['updated'] and r['shown'] not in updates.TO_LOOK_AT:
                r['shown'] = 'done'
        look = [r for r in rows if r['shown'] in updates.TO_LOOK_AT]
        cur = self.upd.currentItem()
        keep, pick, t = cur.text(0) if cur is not None else None, None, self.upd
        with bulk(t):
            t.clear()
            for r in updates.sort(rows if self.ushow.grp.checkedId() == 1 else look + [r for r in rows if r['shown'] == 'other']) + ([] if self.ushow.grp.checkedId() == 1 else [r for r in rows if r['shown'] == 'done']):
                if q and q not in r['mod'].lower():
                    continue
                lab, color, tip = UPDATE_DO[r['shown']]
                if (self._update_target(r)[0] or {}).get('fid') in self.p.getter.wanted:
                    lab = tr('Downloading…')
                it = QTreeWidgetItem([r['mod'], self._update_change(r), lab])
                it.setData(0, MOD_ROLE, r)
                if color:
                    it.setForeground(2, QBrush(QColor(color)))
                asked = tr('MO2 says so') if not r['checked'] and r['state'] != 'unchecked' and r['cat'] else self._ago(r['checked'])
                f, here = self._update_target(r)
                it.setToolTip(0, r['mod'] + '\n' + (tr('Double-click to install the file from your downloads') if here else tr('Double-click to update it') if f else
                                                    tr('Select it to read more on the right')))
                it.setToolTip(1, (tr('You have {version}, uploaded {day}', version=self._short_ver(r['version']), day=self._day(r['date']))
                                  + (tr('\nThe one to get: {version}, uploaded {day}', version=self._short_ver(f['version']), day=self._day(f['date'])) if f else '')))
                it.setToolTip(2, f'{tip} ' + tr('Checked: {when}', when=asked))
                t.addTopLevelItem(it)
                if r['mod'] == keep:
                    pick = it
            if t.topLevelItemCount():
                t.setCurrentItem(pick or t.topLevelItem(0))
        self.tabs.setTabText(self.TAB_UPDATES, tr('Updates') + (f' ({len(look)})' if look else ''))
        self._update_note()
        self._update_details()

    def _update_change(self, r):
        """'4.2.9 → 4.3.3': yours, and the one to get"""
        mine, f = self._short_ver(r['version']), r['got'] or r['best'] or r['next']
        if r['shown'] == 'done':
            return f'{self._short_ver(r["updated"]["meta"]["version"])} → {mine}'
        new = self._short_ver(f['version'] if f else r['page'])
        if r['state'] == 'other':
            return tr('{mine} ({new} is out)', mine=mine, new=new)
        return f'{mine} → {new}' if r['state'] in ('got', 'old', 'maybe') and new not in (mine, '—') else mine

    def say_updates(self, text):
        self._upd_said = (text, time.time() + 40)       # stays for a while, also when the list is read again
        self.u_note.setText(text)

    def _update_note(self, end=''):
        said, until = getattr(self, '_upd_said', ('', 0))
        end = end or (said if time.time() < until else '')
        a, rows = getattr(self, '_asker', None), getattr(self, '_upd_rows', None) or []
        busy = a is not None and a.running() and not getattr(self, '_by_itself', False)
        key = self._has_key()
        left = len(updates.due(rows, lists=self.p.answers if key else None))
        self.u_check.setText(tr('Stop') if busy else tr('Check now'))
        self.u_check.setToolTip(tr('Stops asking. The answers so far are kept') if busy else
                                tr('Asks Nexus about up to {n} files, the ones that were checked longest ago first. It has a limit per hour, '
                                   'so with many mods you press this a few times.', n=nexuskey.PER_PRESS if key else updates.PER_PRESS))
        if busy:
            self.u_note.setText(tr('⏳ Asking Nexus: {done} of {total}', done=a.done, total=a.total))
        else:
            self.u_note.setText(end or (tr('{n} mods from Nexus · {left} to check with your key', n=len(rows), left=left) if rows and key else tr('{n} mods from Nexus · {left} not checked in the last 12 hours', n=len(rows), left=left) if rows else
                                        tr('No mods from Nexus found.')))

    def _has_key(self):
        return nexuskey.offered() and bool(nexuskey.load())

    def _update_cur(self):
        it = self.upd.currentItem()
        return it.data(0, MOD_ROLE) if it is not None else None

    def _update_details(self):
        r, e = self._update_cur(), html.escape
        for b in (self.u_update, self.u_page, self.u_one, self.u_skip):
            b.setVisible(bool(r))
        self.u_undo.setVisible(bool(r and self.p.last_update(r['mod'])))
        self.u_one.setEnabled(bool(r and r['fid']))
        self.u_skip.setEnabled(bool(r and r['state'] in updates.TO_LOOK_AT))
        self.u_skip.setText(tr('Show it again') if r and r['shown'] == 'skipped' else tr('Leave it as it is'))
        if not r:
            self.u_vers.hide()
            self.u_text.clear()
            self.u_vers_head.clear()
            self.u_top.setText('' if self.usearch.text().strip() or not getattr(self, '_upd_rows', None) else
                                tr('<p><b>Nothing to look at.</b></p><p>As far as Nexus was asked, every file you have is still current.</p>'))
            return
        lab, color, tip = UPDATE_DO[r['shown']]
        ver = lambda f: self._short_ver(f['version'])
        if r['shown'] == 'got':
            tip = (tr('{version} is downloaded, but it isn\'t for your game version.', version=ver(r['got'])) if r['got']['fits'] == 'bad' else
                   tr('{version} is downloaded, but not installed yet.', version=ver(r['got'])))
        elif r['shown'] in ('old', 'maybe') and r['best']:
            tip = tr('{version} is the newest one for your game. You have {mine}.', version=ver(r['best']), mine=self._short_ver(r['version']))
        elif r['shown'] == 'done':
            tip = tr('You updated it from {old} to {new} ({time}).', old=self._short_ver(r['updated']['meta']['version']), new=self._short_ver(r['version']), time=r['updated']['time'][:16]) + ' ' + (
                tr('You can still undo that.') if self.p.last_update(r['mod']) else tr('Without a backup, so it can\'t be undone.'))
        elif r['shown'] == 'maybe' and r['next']:
            tip = tr('There\'s a newer file on the same page. Yours is still listed as current too.')
        elif r['shown'] == 'other':
            tip = tr('There\'s a new update ({version}), but it\'s not for your game version. Yours is the right one.', version=ver(r['got'] or r['next']) if r['got'] or r['next'] else self._short_ver(r['page']))
        out = [f'<p><span style="font-size:x-large"><b>{e(r["mod"])}</b></span></p><p>{e(tip)}</p>']
        self._update_main(r)
        self.u_vers.show()
        game = self._update_game(r)
        self.u_top.setText(out[0] + game)
        self.u_top.setToolTip(tr('Mods with a DLL only work with the game version they\'re made for.\n✓ fits your game, ✗ doesn\'t. The plugin looks inside the file you have, '
                                 'and reads what the author wrote about the new one.') if game else tip)
        self.u_vers_head.setText(tr('<b>Which version is for which game</b>'))
        a, todo = getattr(self, '_asker', None), self._to_ask(r)
        busy = todo or (isinstance(a, nexuskey.Lists) and a.running() and not self.p.answers.files(r))
        self.u_vers.setHtml(self._update_versions(r, updates.one_main(r, self.p.answers.files(r))) + (tr('<p style="color:#8a8a8a">⏳ Asking Nexus for all versions…</p>') if busy else
                                                        '' if self.p.answers.files(r) else tr('<p style="color:#8a8a8a">There may be more: these are the ones known on this PC.</p>')))
        if todo:
            self.u_timer.start()
        out = [self._update_so(r)]
        if r['got'] and r['state'] == 'got':
            g = r['got']
            out.append(tr('<p><b>In your downloads:</b><br>{file}<br>{version}, uploaded {day}</p>', file=e(g['name']), version=e(g['version'] or '—'), day=self._day(g['date'])))
            out.append({'ok': tr('<p>✓ It has a DLL that fits your game version ({game}).</p>', game=e(self._my_game())),
                        'bad': tr('<p style="color:#ff7b72">✗ None of its DLLs fit your game version ({game}). Don\'t install this one.</p>', game=e(self._my_game()))}.get(g['fits'], '')
                       + (tr('<p>If it has an installer, your choices are filled in again.</p>') if g['fits'] != 'bad' else ''))
        elif r['state'] == 'old' and r['dll'] and r['new_fits'] != 'no':
            out.append(tr('<p><b>Careful:</b> the new one may be for a newer game than yours ({game}). Read its page first.</p>', game=e(self._my_game())))
        if r['state'] in ('old', 'maybe') and r['next']:
            for f, what in ((r['best'], tr('The newest one for your game version')), (r['next'], tr('The newest one') if r['best'] else tr('The newer file'))):
                if f and not (what == tr('The newest one') and f is r['best']):
                    out.append(tr('<p><b>{what}:</b> {version}, uploaded {day}<br><a style="color:#6cb6ff" href="{link}">{file}</a></p>', what=what, link=html.escape(updates.link(r, f)),
                                  file=e(f['name']), version=e(self._short_ver(f['version'])), day=self._day(f['date'])))
            if not r['sure'] and r['state'] != 'other':
                out.append(tr('<p>It has the same name as yours, but its author didn\'t say that it replaces it. Have a look before you take it.</p>'))
        page = tr('<p><b>Yours:</b> {version}, uploaded {day}', version=e(self._short_ver(r['version'])), day=self._day(r['date']))
        page += '<br>' + (tr('<b>Its page:</b> {version}, changed {day}', version=e(self._short_ver(r['page'])), day=self._day(r['page_date'])) if r['page_date'] else
                          tr('<b>Its page:</b> {version}', version=e(self._short_ver(r['page']))))
        out.append(page + ('' if r['state'] == 'other' else '<br>' + tr('<a style="color:#6cb6ff" href="{link}">Open its files on Nexus</a>', link=updates.link(r))) + '</p>')
        self.u_text.setText(''.join(out))
        self.u_side.fit()

    # NOTE: With a key, the versions of the mod you select are asked for by themselves. Once per mod, and not again for 12 hours.
    # More: docs/how-it-was-made/updates.md#your-own-nexus-key
    def _to_ask(self, r):
        if not r or not r['fid'] or r['id'] == updates.SKSE or (r['game'], r['id']) in self._asked_by_itself or not self._has_key():
            return False
        return time.time() - (self.p.answers.files(r) or {}).get('time', 0) > updates.FRESH

    def _ask_selected(self):
        r, a = self._update_cur(), getattr(self, '_asker', None)
        if self.tabs.currentIndex() == self.TAB_UPDATES and self.isVisible() and self._to_ask(r) and not (a is not None and a.running()):
            self._asked_by_itself.add((r['game'], r['id']))
            self._ask_nexus(one=True, by_itself=True)

    def _my_game(self):
        return re.sub(r'^(\d+\.\d+\.\d+)\.0$', r'\1', str(self.p._game_version()))

    # NOTE: Compares three game versions: yours, the one your file is made for, and what's known about the newer file.
    # More: docs/how-it-was-made/updates.md#does-it-fit-your-game
    def _update_game(self, r):
        e, mine = html.escape, self._my_game()
        good, bad = '<span style="color:#7ddc8a">✓</span> ', '<span style="color:#ff7b72">✗</span> '
        rows = []
        if r['fits']:
            rows.append((tr('Your file'), (good if r['fits'] == 'ok' else bad) + (e(', '.join(r['builds'])) if r['builds'] else tr('several versions'))))
        elif r['says']:
            rows.append((tr('Your file'), e(r['says'][0])))
        higher = r['state'] in ('old', 'maybe', 'other', 'got')
        if r['got'] and r['got']['fits']:
            rows.append((tr('The new one'), good + tr('fits') if r['got']['fits'] == 'ok' else bad + tr('doesn\'t fit')))
        elif higher and r['new_fits'] == 'no':
            rows.append((tr('The new one'), bad + e(', '.join(r['new_builds']))))
        elif higher and r['new_fits'] == 'yes' and r['next'] and r['next']['fit'] == 'yes':
            rows.append((tr('The new one'), good + e(', '.join(r['new_builds']))))
        elif higher and (r['fits'] or r['new_fits']):
            rows.append((tr('The new one'), tr('not known: read its page first')))
        if not rows:
            return ''
        out = tr('<p><b>Game version</b></p>') + '<table cellpadding="2">' + ''.join(
            f'<tr><td>{a}:&nbsp;</td><td>{b}</td></tr>' for a, b in [(tr('Your game'), e(mine))] + rows) + '</table>'
        return out

    @staticmethod
    def _update_versions(r, one=None):
        """The box with every version that's known of. one = only these, because the page has a single main file"""
        e, good, bad = html.escape, '<span style="color:#7ddc8a">✓</span> ', '<span style="color:#ff7b72">✗</span> '
        grey = '<span style="color:#8a8a8a">{}</span>'
        rows = []
        for v, names, ok, where in one or r['by_game']:
            note = tr('yours') if where == 'mine' else tr('in your downloads') if where == 'file' else ''
            what = (good if ok else bad if ok is False else '') + e(names) if names else good + tr('several versions') if where == 'mine' and r['fits'] == 'ok' else grey.format(tr('not written down'))
            rows.append(f'<tr><td>{e(v if "." in v or not v.isdigit() else v + ".0")}&nbsp;&nbsp;</td><td>{what}</td><td>&nbsp;&nbsp;{grey.format(note)}</td></tr>')
        return (tr('<p>This mod has only one main file.</p>') if one else '') + '<table cellpadding="2">' + ''.join(rows) + '</table>'

    @staticmethod
    def _update_so(r):
        """What the list of versions comes down to."""
        e, out = html.escape, ''
        higher, mine = r['state'] in ('old', 'maybe', 'other', 'got'), updates._plain(r['version'])
        if higher and r['new_says']:
            out += (tr('<p>Its author says: <i>{line}</i></p>', line=e(r['new_says'])) if r['next'] and r['next']['fit'] else
                    tr('<p>Its page says: <i>{line}</i></p>', line=e(r['new_says'])))
        best = next((k for k, x in enumerate(r['by_game']) if x[2]), None)
        # "you have the newest one" only if it's known that every higher one is for another game version
        if r['best'] and r['shown'] in ('old', 'maybe'):
            pass                                        # that's at the top already
        elif best is not None and r['by_game'][best][0] != mine:
            out += tr('<p>{version} is the newest one known to be for your game.</p>', version=e(r['by_game'][best][0]))
        elif r['state'] != 'other' and best and all(x[2] is False for x in r['by_game'][:best]):
            out += tr('<p>{version} is the newest one known to be for your game. You have it.</p>', version=e(mine))
        if r['state'] == 'other':
            out += tr('<p>You don\'t have to do anything. Want it anyway? <a style="color:#6cb6ff" href="{link}">Get it on Nexus</a></p>', link=updates.link(r, r['next']))
        elif higher and r['fits'] == 'ok' and r['new_fits'] == 'no' and not r['builds']:
            out += tr('<p>Yours works with several game versions, so the new one may too. Read its page first.</p>')
        return out

    @staticmethod
    def _update_target(r):
        """(the newer file, True if it's in your downloads already), or (None, False) if there's nothing to update to"""
        if r['state'] == 'got' and r['got']['fits'] != 'bad':
            return r['got'], True
        return (r['best'] or r['next'], False) if r['state'] in ('old', 'maybe') else (None, False)

    def _update_main(self, r):
        """Update, if there's something to update to. And the mod's page on Nexus."""
        f, here = self._update_target(r)
        self.u_update.setVisible(bool(f))
        if f:
            busy, v = f['fid'] in self.p.getter.wanted, self._short_ver(f['version'])
            self.u_update.setText(tr('Downloading…') if busy else tr('Update to {version}', version=v))
            self.u_update.setEnabled(not busy)
            safe = f.get('fits') != '' if here else f.get('fit') == 'yes'
            look.switch(self.u_update, 'main' if safe or not r['dll'] else 'quiet')     # not known if it fits your game: not the button that asks to be pressed
            self.u_update.setToolTip(tr('It\'s in your downloads already. You\'re asked how to install it') if here else
                                     tr('MO2 downloads it, and then you\'re asked how to install it. Nexus only allows this for Premium members'))
        look_at = f and not here
        self.u_page.setText(tr('Get {version} on Nexus', version=self._short_ver(f['version'])) if look_at else tr('Open its files on Nexus'))
        self.u_page.setToolTip(tr('Opens this file on Nexus, in your browser') if look_at else tr('Opens the mod\'s files on Nexus, in your browser'))

    # NOTE: The Update button, and a double click on a mod. A double click is easily done by accident, so that one asks first.
    # More: docs/how-it-was-made/updates.md#updating-from-here
    def _update_go(self, ask=False):
        r = self._update_cur()
        if not r:
            return
        f, here = self._update_target(r)
        if f is None:
            return self.u_note.setText(tr('The new version of {mod} isn\'t for your game version, so there\'s nothing to update.', mod=r['mod']) if r['state'] in ('other', 'got') else
                                       tr('There\'s no newer file of {mod} known. "Check again" asks Nexus.', mod=r['mod']))
        if here:
            path = os.path.join(self.p._org.downloadsPath(), f['file'])
            if os.path.exists(path):
                return self.p.getter.install(path, r['mod'])
            return self.updates_scan()
        if f['fid'] in self.p.getter.wanted:
            return
        fits = {'yes': True, 'no': False}.get(f.get('fit')) if r['dll'] or f.get('fit') else ''        # '': no DLL, so it doesn't matter
        if ask or fits not in (True, ''):
            q = getting.Prompt(self, r['mod'], self._short_ver(r['version']), self._short_ver(f['version']), f['name'], self._day(f['date']), fits, self._my_game())
            got = q.exec()
            if got == q.PAGE:
                return self._update_page()
            if got != q.GO:
                return
        if self.p.getter.start(r, f):
            self._fill_updates()
        else:
            self._update_page()

    def _update_page(self):
        r = self._update_cur()
        if r:
            f, here = self._update_target(r)
            QDesktopServices.openUrl(QUrl(updates.link(r, f if f and not here else None)))

    def _update_undo(self):
        r = self._update_cur()
        c = self.p.last_update(r['mod']) if r else None
        if c:
            self.p.revert_change(r['mod'], c)

    def _update_skip(self):
        r = self._update_cur()
        if r:
            self.p.answers.skip(r, r['shown'] != 'skipped')
            self._fill_updates()

    # NOTE: The only place that contacts Nexus for this tab, and only after a click.
    # More: docs/how-it-was-made/updates.md#asking-nexus
    def _ask_nexus(self, one=False, by_itself=False):
        a = getattr(self, '_asker', None)
        if a is not None and a.running():
            if one:
                return
            a.stop()
            if not getattr(self, '_by_itself', False):
                return
        self._by_itself = by_itself
        rows = getattr(self, '_upd_rows', None) or []
        cur = self._update_cur()
        key = nexuskey.load() if nexuskey.offered() else ''
        todo = ([cur] if cur and cur['fid'] else []) if one else updates.due(rows, lists=self.p.answers)[:nexuskey.PER_PRESS] if key else updates.due(rows)[:updates.PER_PRESS]
        if not todo:
            return self._update_note(tr('Everything was checked in the last 12 hours. Use Check again to ask about a mod again.'))
        try:
            if key:
                self._asker = a = nexuskey.Lists(nexuskey.Client(key, '.'.join(map(str, VERSION))), self.p.answers, updates.domain, updates.game_lines, self._update_note, self._asked)
            else:
                self._asker = a = updates.Asker(self.p._org, self.p.answers, self._update_note, self._asked)
            a.start(todo)
        except Exception as e:
            self._asker = None
            crashlog.log('Error connecting to Nexus through MO2', traceback.format_exc())
            return self._update_note(tr('This MO2 doesn\'t let plugins ask Nexus: {e}', e=e))

    def _asked(self):
        a = self._asker
        self._fill_updates()
        if getattr(self, '_by_itself', False) and not a.stopped:
            return
        with_key = isinstance(a, nexuskey.Lists)
        left = len(updates.due(self._upd_rows or [], lists=self.p.answers if with_key else None))
        if not a.stopped and not a.done:
            a.stopped = 'quiet'
        if a.stopped == 'key':
            end = tr('⚠ Nexus doesn\'t accept your key any more. Paste a new one in the Settings tab, or remove it.')
        elif a.stopped == 'limit':
            end = tr('⚠ Stopped after {n} mods, because your limit on Nexus is almost used up. The answers so far are kept.', n=a.done)
        elif a.stopped == 'quiet' and with_key:
            end = tr('⚠ Nexus stopped answering after {n} mods. Try again later.', n=a.done)
        elif a.stopped == 'quiet':
            end = tr('⚠ Nexus stopped answering after {n} file{s}. Check that you\'re signed in (MO2 → Settings → Nexus). If you are, this '
                     'hour\'s limit may be used up: try again later.', n=a.done, s='s' * (a.done != 1))
        elif a.stopped == 'error':
            end = tr('⚠ Something went wrong while reading Nexus\'s answer. It\'s in the crash log.')
        else:
            end = tr('✓ Checked {n} file{s}.', n=a.done, s='s' * (a.done != 1)) + (tr(' {left} more to go: press Check now again.', left=left) if left else '')
        self._update_note(end)

    # ================================================================ Load order
    def _build_load(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        self.l_stack = QStackedWidget()
        lay.addWidget(self.l_stack, 1)
        # ---- page 1: what's wrong now
        a = QWidget()
        al = QVBoxLayout(a)
        al.setContentsMargins(0, 0, 0, 0)
        al.addWidget(self._intro(
            tr('<b>Is anything loading in the wrong place?</b> Checked again whenever you install a mod, or turn on or move a plugin. '
               '<b>Drag</b> plugins to move them, or into <b>Turned off</b> and out of it. You can undo everything.')))
        row = QHBoxLayout()
        row.addWidget(QLabel(tr('Search:')))
        self.lsearch = self._search(lambda: self._fill_load(), tr('plugin or mod…'))
        row.addWidget(self.lsearch, 1)
        self.l_sort = QPushButton(tr('Sort with LOOT…'))
        self.l_sort.setToolTip(tr('Saves your order, lets LOOT sort, and shows what moved. You then keep it or put yours back.'))
        self.l_sort.clicked.connect(lambda: self._load_sort())
        row.addWidget(self.l_sort)
        al.addLayout(row)
        self.load = make_tree(['#', '', tr('Plugin'), tr('Mod'), tr('Status'), tr('In short')], chip_cols=(4,), stretch=(2, 3, 5), name='load_order',
                              mins={0: 46, 1: 30, 4: 130}, tree=loaddrag.DragList(self))
        self.load.setRootIsDecorated(False)
        self.load.header().setMinimumSectionSize(24)
        self.load._pw_fit = (1,)
        self.load._pw_locked = {0, 1}
        self.load.headerItem().setIcon(1, look.padlock(True, '#c8c8c8'))
        self.load.itemClicked.connect(self._load_click)
        self.load.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.load.currentItemChanged.connect(lambda c, p_: self._load_details())
        self.load.itemSelectionChanged.connect(self._load_on_button)
        self.load.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.load.customContextMenuRequested.connect(self._load_menu)
        self.l_text = QTextBrowser()
        self.l_text.setOpenLinks(False)
        self.l_text.anchorClicked.connect(QDesktopServices.openUrl)
        sp = QSplitter()
        sp.addWidget(self.load)
        side = QWidget()
        sl = QVBoxLayout(side)
        sl.setContentsMargins(0, 0, 0, 0)
        sl.addWidget(self.l_text, 1)
        self.l_on = look.style(QPushButton(tr('Turn on')), 'main')
        self.l_on.setToolTip(tr('Turns on the selected plugins, like a tick in MO2\'s list. Their place in the load order stays the same'))
        self.l_on.clicked.connect(lambda: self._load_turn_on())
        self.l_on.hide()
        sl.addWidget(self.l_on)
        sp.addWidget(side)
        sp.setSizes([820, 330])
        al.addWidget(sp, 1)
        self.l_note = QLabel()
        self.l_note.setWordWrap(True)
        self.l_note.linkActivated.connect(lambda _u: self._load_undo())
        self._load_done, self._drag, self._drag_wait, self._load_told = [], None, False, ('', '')
        self._load_tied, self._load_lines, self._load_refs = {}, [], {}
        self._load_same = {}                            # locked plugin (lower) -> {plugin: entries both change differently}
        self._drag_look = QTimer(self)                  # what a move would cause: looked up when the mouse rests for a moment
        self._drag_look.setSingleShot(True)
        self._drag_look.setInterval(60)
        self._drag_look.timeout.connect(self._drag_tell)
        self.l_pick = QComboBox()
        self.l_pick.setToolTip(tr('Orders that were saved for this profile: before each sort, and the first one of each day it changed'))
        self.l_go = QPushButton(tr('Go back to this one…'))
        self.l_go.setToolTip(tr('Shows what would move, and asks first. The order you have now is saved too.'))
        self.l_go.clicked.connect(lambda: self._load_back())
        al.addLayout(self._bar(self.l_note, QLabel(tr('Saved orders:')), self.l_pick, self.l_go))
        self.l_stack.addWidget(a)
        # ---- page 2: what LOOT moved
        b = QWidget()
        bl = QVBoxLayout(b)
        bl.setContentsMargins(0, 0, 0, 0)
        row = QHBoxLayout()
        self.l_head = QLabel()
        self.l_head.setWordWrap(True)
        row.addWidget(self.l_head, 1)
        self.l_undo = QPushButton(tr('Put my order back'))
        self.l_undo.setToolTip(tr('Everything goes back to where it was before sorting'))
        self.l_undo.clicked.connect(lambda: self._load_decide(False))
        self.l_keep = QPushButton(tr('Keep'))
        self.l_keep.setToolTip(tr('Keep LOOT\'s order. Your old one stays under Saved orders'))
        self.l_keep.clicked.connect(lambda: self._load_decide(True))
        row.addWidget(self.l_undo)
        row.addWidget(self.l_keep)
        bl.addLayout(row)
        self.moves = make_tree([tr('Plugin'), tr('Place'), tr('Moved'), tr('Why')], stretch=(0, 3), name='load_moves', mins={1: 110, 2: 80})
        self.moves.setRootIsDecorated(False)
        bl.addWidget(self.moves, 1)
        self.l_stack.addWidget(b)
        return w

    def load_changed(self):
        self._stale.add(self.TAB_LOAD)
        if self.isVisible():
            self._stale.discard(self.TAB_LOAD)
            self.load_scan()

    # NOTE: Asks MO2 for the order, checks it beside MO2, and shows the result. Nothing is changed here.
    # More: docs/how-it-was-made/load-order.md#watching
    def load_scan(self):
        self._stale.discard(self.TAB_LOAD)
        if getattr(self, '_load_running', False):
            self._load_again = True
            return
        try:
            plugins = loadorder.read(self.p._org)
        except Exception as e:
            self._load_rows, self._load_tied = [], {}
            self._fill_load()
            self.l_note.setText(tr("This MO2 doesn't tell plugins the load order: {e}", e=e))
            return
        self._load_running = True
        rules, locked = self.p.load_rules, list(self.p.locks.of(self.p.profile_name()))

        def work():
            rules.load()
            return loadorder.check(plugins, rules, locked)

        def done(rows):
            self._load_running = False
            if rows is not None:
                self._load_rows, self._load_tied = rows, {}
            self._fill_load()
            if getattr(self, '_load_again', False):
                self._load_again = False
                self.load_scan()
            elif rows and locked:
                self._load_ties(locked)
        self.p.run_bg(work, done)

    def _load_files(self):
        """{plugin: its file} for the ones that are on. (UI thread: it asks MO2)"""
        locked = {n.lower() for n in self.p.locks.of(self.p.profile_name())}
        rows = [r for r in self._load_rows if r['state'] != 'off' or r['name'].lower() in locked]
        was, self._load_paths = getattr(self, '_load_paths', {}), {}
        for r in rows:                                              # MO2 is only asked for the ones it wasn't asked for before
            k = r['name'], r['mod']
            self._load_paths[k] = was.get(k) or self.p._org.resolvePath(r['name'])
        return {n: p for (n, _m), p in self._load_paths.items() if p}

    # NOTE: Looks up what the locked plugins are tied to, after the list is already shown. The first time it reads all plugins,
    # which takes a few seconds. After that only changed files are read.
    # More: docs/how-it-was-made/load-order.md#locked
    def _load_ties(self, locked):
        if getattr(self, '_ties_running', False):
            self._ties_again = True
            return
        self._ties_running = True
        files = self._load_files()

        def done(got):
            self._ties_running = False
            if got is not None and got != self._load_same:
                self._load_same, self._load_tied = got, {}
                self._fill_load()
            if getattr(self, '_ties_again', False):
                self._ties_again = False
                self._load_ties(list(self.p.locks.of(self.p.profile_name())))
        mine = {n.lower() for v in self.p.locks.items.values() for n in v}

        def work():
            self.p.ties.forget([p for n, p in files.items() if n.lower() in mine])
            return self.p.ties.find(locked, files)
        self.p.run_bg(work, done)

    def _load_tie(self, name):
        """tied() of a locked plugin, or None while that isn't known yet."""
        same, known = self._load_same.get(name.lower()), self._load_tied
        if same is None:
            return None
        if name not in known:
            if '' not in known:
                known[''] = loadorder.children(self._load_rows)
            known[name] = loadorder.tied(self._load_rows, name, same, known[''])
        return known[name]

    def _load_short(self, r):
        o = ', '.join(r['other'][:2]) + (tr(' and {n} more', n=len(r["other"]) - 2) if len(r['other']) > 2 else '')
        many = len(r['other']) > 1
        if r['state'] == 'ok' and r['other']:
            return tr("Locked. LOOT's list: loads after {o}", o=o)
        return {'missing': tr("Needs {o}, which {end}'t active", o=o, end="aren" if many else "isn"),
                'early': tr('Needs {o}, which load{s} after it', o=o, s="" if many else "s"),
                'loot': tr("LOOT's list: loads after {o}", o=o)}.get(r['state'], '' if r['known'] or r['state'] == 'off' else tr('Not in LOOT\'s list'))

    def _fill_load(self):
        if self._drag is not None:                      # not while you drag: it's filled again when you let go
            self._drag_wait = True
            return
        rows, q = getattr(self, '_load_rows', []), self.lsearch.text().strip().lower()
        bad = loadorder.problems(rows)
        cur = self.load.currentItem()
        keep, pick, t = cur.text(2) if cur is not None else None, None, self.load
        shown = [r for r in rows if not q or q in r['name'].lower() or q in r['mod'].lower()]
        locked = {n.lower() for n in self.p.locks.of(self.p.profile_name())}
        with bulk(t, keep_current=False):
            t.clear()
            held = [r for r in shown if r['name'].lower() in locked]
            wrong, off = [r for r in shown if r['state'] in ('missing', 'early', 'loot')], [r for r in shown if r['state'] == 'off']
            rest = [r for r in shown if r['state'] == 'ok']
            # only shown on top: the number is still its place in the load order
            groups = [('lock', tr('Locked ({n})', n=len(held)), '#50cc6600', held), ('off', tr('Turned off ({n})', n=len(off)), '#508a8a8a', off), ('bad', tr('Problems ({n})', n=len(wrong)), '#50c0392b', wrong),
                      ('ok', tr('Load order ({n})', n=len(rest)), '#305fd47a', rest)]
            self.l_heads, self._load_names, self._load_items, self._load_refs, lines = {}, {}, {}, {}, []
            for kind, text, tint, rs in groups:
                if not shown or not (rs or kind in ('off', 'ok')):  # those two are always there, to drag plugins into
                    continue
                g = self.l_heads[kind] = header_item(text, tint, cols=t.columnCount())
                lines.append(g)
                for r in rs:
                    short, name = self._load_lock_short(r) if kind == 'lock' else self._load_short(r), r['name']
                    it = QTreeWidgetItem([str(r['at']), '', name, 'Skyrim' if r['mod'] == 'data' else r['mod'], '', short])
                    set_chip(it, 4, LOAD_CHIP[r['state']])
                    if short:
                        it.setToolTip(5, short)
                    if not loadorder.fixed(name):
                        self._load_padlock(it, name.lower() in locked)
                    if kind == 'lock':                              # only a copy to find them by: the plugin itself is further down
                        it.setFlags(Qt.ItemFlag.ItemIsEnabled)      # can't be selected or dragged
                        it.setData(0, LOCK_ROLE, name)
                        for c in (0, 2, 3, 4):
                            it.setToolTip(c, tr('Click to jump to its place in the list'))
                        self._load_refs[name] = it
                    else:
                        it.setData(0, MOD_ROLE, r)
                        self._load_names[id(it)], self._load_items[name] = name, it
                        if name == keep:
                            pick = it
                    lines.append(it)
            t.addTopLevelItems(lines)                               # all at once: one by one is slow with thousands
            for g in self.l_heads.values():
                g.setFirstColumnSpanned(True)
            self._load_lines = lines                                # also keeps the rows alive, so id() stays the same
            if shown:
                t.setCurrentItem(pick or next(x for x in lines if id(x) in self._load_names))
        self.tabs.setTabText(self.TAB_LOAD, tr('Load order') + (f' ({len(bad)} ⚠)' if bad else ''))
        on = [r for r in rows if r['state'] != 'off']
        unknown = sum(not r['known'] for r in on)
        self.l_note.setText((tr('{n} active plugins · ', n=len(on)) + (tr('<b>{n} problem{s}</b>', n=len(bad), s="s" * (len(bad) != 1)) if bad else tr('no problems'))
                             + (tr(" · {unknown} aren't in LOOT's list", unknown=unknown) if self.p.load_rules.path else tr(' · LOOT\'s list wasn\'t found')))
                            if rows else '')
        said, until = getattr(self, '_load_said', ('', 0))      # a few seconds: MO2 lets us fill this more than once per change
        if said and time.time() < until:
            self.l_note.setText(said + ' · ' + self.l_note.text())
        if self._load_done:
            self.l_note.setText(self.l_note.text() + ' · ' + tr('<a href="undo">Undo: {what}</a>', what=html.escape(self._load_done[-1]['what'])))
        self._fill_orders()
        self._load_details()

    def _load_lock_short(self, r):
        t = self._load_tie(r['name'])
        return tr('Looking up what it\'s tied to…') if t is None else tr('Behind {name}', name=t['anchor']) if t['anchor'] else tr('Above {name}', name=t['below'][0]) if t['below'] else tr('Keeps its number')

    def _load_lock_html(self, name):
        """What the panel says about a lock."""
        t, b = self._load_tie(name), lambda n: f'<b>{html.escape(n)}</b>'
        if t is None:
            return tr('<p><b>Locked.</b> Looking up what it\'s tied to…</p>')
        out = [tr('<p><b>Locked</b> behind {o}.<br>', o=b(t['anchor'])) if t['anchor'] else tr('<p><b>Locked.</b><br>')]
        if t['anchor']:
            out.append(tr('It needs that plugin.') if t['needs'] else tr('Both change {n} of the same things, and this one wins.', n=t['same']) if t['same'] != 1 else
                       tr('Both change one of the same things, and this one wins.'))
            out.append(' ' + tr('When LOOT sorts, it keeps its distance, and goes along if that one moves.') + '</p>')
        elif t['below']:
            out.append(tr('Nothing above it matters to it, so it keeps its number when LOOT sorts, as long as it stays above {o}.', o=b(t['below'][0])) + '</p>')
        else:
            out.append(tr('No other plugin changes the same things, so its place makes no difference in the game. It keeps its number when LOOT sorts.') + '</p>')
        if t['above'][:-1] or t['anchor'] and t['below']:
            some = lambda ns: ', '.join(html.escape(n) for n in ns[:4]) + (tr(' and {n} more', n=len(ns) - 4) if len(ns) > 4 else '')
            if t['above'][:-1]:
                out.append(tr('<p><b>Also stay above it:</b> {names}</p>', names=some(t['above'][-2::-1])))
            if t['anchor'] and t['below']:
                out.append(tr('<p><b>Stay below it:</b> {names}</p>', names=some(t['below'])))
        return ''.join(out) + tr('<p style="color:#8a8a8a">You can still drag it yourself.</p>')

    @staticmethod
    def _load_padlock(it, locked):
        it.setIcon(1, look.padlock(locked))
        it.setToolTip(1, tr("Unlock: Allows LOOT to dictate position.") if locked else tr("Lock: Will lock plugin into position despite LOOT's sorting"))

    # NOTE: A click on a padlock locks or unlocks. A click on a line under Locked goes to the plugin's real place in the list.
    # More: docs/how-it-was-made/load-order.md#locked
    def _load_click(self, it, col):
        r, ref = it.data(0, MOD_ROLE), it.data(0, LOCK_ROLE)
        name = ref or (r and r['name'])
        if not name or self._drag is not None:
            return
        if col == 1 and not loadorder.fixed(name):
            self._load_lock([name], name.lower() not in {n.lower() for n in self.p.locks.of(self.p.profile_name())})
        elif ref:
            for k in range(self.load.topLevelItemCount()):
                x = self.load.topLevelItem(k)
                if (x.data(0, MOD_ROLE) or {}).get('name') == name:
                    self.load.setCurrentItem(x)
                    self.load.scrollToItem(x, QAbstractItemView.ScrollHint.PositionAtCenter)
                    break

    def _load_lock(self, names, lock):
        try:
            self.p.locks.set(self.p.profile_name(), names, lock)
        except OSError as e:
            QMessageBox.warning(self, tr('Load order'), tr('It couldn\'t be saved: {e}', e=e))
            return
        self.p._history.add(tr('Locked {n} plugin{s} in the load order', n=len(names), s='s' * (len(names) != 1)) if lock else
                            tr('Unlocked {n} plugin{s} in the load order', n=len(names), s='s' * (len(names) != 1)), names)
        bar = self.load.verticalScrollBar()
        lines, at = self.load.topLevelItemCount(), bar.value()
        self._fill_load()                                           # right away; the scan after it checks LOOT's list again
        more = self.load.topLevelItemCount() - lines                # the group on top grew or shrank: stay at the same plugin
        QTimer.singleShot(0, lambda: bar.setValue(max(0, at + more)) if at else None)
        self.load_scan()

    def _load_off(self):
        """The selected plugins that are turned off."""
        got = [it.data(0, MOD_ROLE) for it in self.load.selectedItems()]
        return [r['name'] for r in got if r and r['state'] == 'off']

    def _load_on_button(self):
        n = len(self._load_off())
        self.l_on.setVisible(n > 0)
        self.l_on.setText(tr('Turn on {n} plugins', n=n) if n > 1 else tr('Turn on'))

    def _load_menu(self, pos):
        if self._drag is not None:
            return
        n, on = len(self._load_off()), self._load_on()
        m = QMenu(self)
        a = m.addAction(tr('Turn on {n} plugins', n=n) if n > 1 else tr('Turn on')) if n else None
        b = m.addAction(tr('Turn off {n} plugins', n=len(on)) if len(on) > 1 else tr('Turn off')) if on else None
        sel = [r['name'] for r in (x.data(0, MOD_ROLE) for x in self.load.selectedItems()) if r and not loadorder.fixed(r['name'])]
        have = {x.lower() for x in self.p.locks.of(self.p.profile_name())}
        lock = any(x.lower() not in have for x in sel)              # some aren't locked yet: lock them all
        c = m.addAction(look.padlock(lock), (tr('Lock {n} plugins', n=len(sel)) if len(sel) > 1 else tr('Lock')) if lock else
                        tr('Unlock {n} plugins', n=len(sel)) if len(sel) > 1 else tr('Unlock')) if sel else None
        got = m.exec(self.load.viewport().mapToGlobal(pos)) if n or on or sel else None
        if got is not None and got is c:
            self._load_lock(sel, lock)
        if got is not None and got is a:
            self._load_turn_on()
        elif got is not None and got is b:
            off = self._load_ask_off(on)
            if off:
                self._load_change(None, off=off)

    def _load_on(self):
        """The selected plugins that are on and can be turned off."""
        got = [it.data(0, MOD_ROLE) for it in self.load.selectedItems()]
        return [r['name'] for r in got if r and r['state'] != 'off' and not loadorder.fixed(r['name'])]

    # NOTE: Turns plugins on where they are. If one needs something that's off or missing, you're asked first.
    # More: docs/how-it-was-made/load-order.md#turned-off
    def _load_turn_on(self):
        want = self._load_ask_on(self._load_off())
        if want:
            self._load_change(None, on=want)

    def _load_ask_on(self, want):
        """All the plugins to turn on, or [] if you changed your mind."""
        if not want:
            return []
        off, gone = loadorder.needs(self._load_rows, want)
        listed = lambda names: '\n'.join(f'  • {n}' for n in names[:12]) + (tr('\n  … and {n} more', n=len(names) - 12) if len(names) > 12 else '')
        what = want[0] if len(want) == 1 else tr('These {n} plugins', n=len(want))
        many = len(want) != 1
        if gone and QMessageBox.warning(
                self, tr('Turn on'), tr('{what} need{s} something you don\'t have:\n{list}\n\nThe game can crash when it starts. Turn on anyway?', what=what, s='' if many else 's', list=listed(gone)),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No) != QMessageBox.StandardButton.Yes:
            return []
        if off:
            box = QMessageBox(QMessageBox.Icon.Question, tr('Turn on'), tr('{what} need{s} these, which are turned off too:\n{list}\n\nTurn them on as well?', what=what, s='' if many else 's', list=listed(off)),
                              parent=self)
            both = box.addButton(tr('Turn on all of them'), QMessageBox.ButtonRole.AcceptRole)
            only = box.addButton(tr('Only what I picked'), QMessageBox.ButtonRole.ActionRole)
            box.addButton(QMessageBox.StandardButton.Cancel)
            box.setDefaultButton(both)
            box.exec()
            if box.clickedButton() is both:
                want = want + off
            elif box.clickedButton() is not only:
                return []
        return want

    def _load_ask_off(self, want):
        """All the plugins to turn off, or [] if you changed your mind."""
        kids = loadorder.needed_by(self._load_rows, want)
        if not kids or not want:
            return want
        what, many = want[0] if len(want) == 1 else tr('These {n} plugins', n=len(want)), len(want) != 1
        box = QMessageBox(QMessageBox.Icon.Warning, tr('Turn off'), tr('{what} {end} needed by:\n{list}\n\nThe game can crash when it starts if those stay on. Turn them off as well?', what=what,
                          end='are' if many else 'is', list='\n'.join(f'  • {n}' for n in kids[:12]) + (tr('\n  … and {n} more', n=len(kids) - 12) if len(kids) > 12 else '')), parent=self)
        both = box.addButton(tr('Turn off all of them'), QMessageBox.ButtonRole.AcceptRole)
        only = box.addButton(tr('Only what I picked'), QMessageBox.ButtonRole.ActionRole)
        box.addButton(QMessageBox.StandardButton.Cancel)
        box.setDefaultButton(both)
        box.exec()
        return want + kids if box.clickedButton() is both else want if box.clickedButton() is only else []

    # NOTE: Everything you change on this page by hand goes through here: MO2 gets it, it's in History, and it can be undone.
    # More: docs/how-it-was-made/load-order.md#dragging
    def _load_change(self, order, on=(), off=(), moved=()):
        p, org = self.p, self.p._org
        now, on, off = loadorder.names(org), list(on), list(off)
        if order is not None and ([x.lower() for x in order] == [x.lower() for x in now]):
            order, moved = None, ()
        if order is None and not on and not off:
            return
        mine = p.orders.of(p.profile_name())
        if order is not None and not (mine and mine[0]['label'] == 'Before moving plugins' and mine[0]['time'][:10] == f'{datetime.date.today()}'):
            p.orders.add(now, p.profile_name(), 'Before moving plugins')        # one a day: Undo is for the single moves
        try:
            left = loadorder.change(org, order, on, off)
        except Exception as e:
            crashlog.log('Error changing the load order', traceback.format_exc())
            QMessageBox.warning(self, tr('Load order'), tr('MO2 didn\'t change it: {e}', e=e))
            self.load_scan()
            return
        on, off = [n for n in on if n not in left], [n for n in off if n not in left]
        said = []
        for names, one, many, log in ((on, 'Turned on {name}', 'Turned on {n} plugins', 'Turned on {n} plugin{s}'), (off, 'Turned off {name}', 'Turned off {n} plugins', 'Turned off {n} plugin{s}'),
                                      ([n for n in moved if n not in on], 'Moved {name}', 'Moved {n} plugins', 'Moved {n} plugin{s} in the load order')):
            if names:
                said.append(tr(one, name=names[0]) if len(names) == 1 else tr(many, n=len(names)))
                then = {n.lower(): i for i, n in enumerate(loadorder.names(org))}
                was = {n.lower(): i for i, n in enumerate(now)}
                p._history.add(tr(log, n=len(names), s='s' * (len(names) != 1)),
                               [f'{n}: {was[n.lower()]} → {then[n.lower()]}' if order is not None and was[n.lower()] != then[n.lower()] else n for n in names])
        if said:
            self._load_done = self._load_done[-29:] + [{'was': now, 'now': loadorder.names(org), 'moved': order is not None, 'on': on, 'off': off, 'what': said[0]}]
        if on or off:
            p._rescan_async(lambda todo: setattr(p, '_known_todo', todo))       # patches depend on what's on
        if left:
            QMessageBox.information(self, tr('Load order'), tr('MO2 kept these as they were:\n{list}\n\nThat happens with files the game always loads, and with light plugins (.esl) if the game can\'t load them.',
                                    list='\n'.join(f'  • {n}' for n in left[:12])))
        self._load_said = ('✓ ' + ', '.join(html.escape(x) for x in said) if said else '', time.time() + 6)
        self.load_scan()

    def _load_undo(self):
        if not self._load_done or self._drag is not None:
            return
        x, org = self._load_done.pop(), self.p._org
        if x['moved'] and loadorder.names(org) != x['now']:
            self._load_done = []
            QMessageBox.information(self, tr('Load order'), tr('The order was changed somewhere else since then, so this can\'t be undone by itself any more.\n\nYou can still go back to an order under Saved orders.'))
            self.load_scan()
            return
        try:
            loadorder.change(org, x['was'] if x['moved'] else None, x['off'], x['on'])
        except Exception as e:
            crashlog.log('Error undoing a load order change', traceback.format_exc())
            QMessageBox.warning(self, tr('Load order'), tr('MO2 didn\'t change it: {e}', e=e))
        self.p._history.add(tr('Undid a change in the load order'), [x['what']])
        if x['on'] or x['off']:
            self.p._rescan_async(lambda todo: setattr(self.p, '_known_todo', todo))
        self._load_said, self._load_told = (tr('✓ Undone'), time.time() + 6), ('', '')
        self.load_scan()

    # ---- dragging (the list itself is in loaddrag.py)
    def drag_start(self, items):
        rows = [it.data(0, MOD_ROLE) for it in items]
        mine = [(it, r) for it, r in zip(items, rows) if r and not loadorder.fixed(r['name'])]
        if not mine or getattr(self, '_load_running', False):
            if not mine and any(rows):
                self.l_text.setHtml(tr('<p><b>This one can\'t be moved.</b></p><p>It\'s part of the game. The game always loads these files first, in its own order.</p>'))
            return False
        mine.sort(key=lambda x: x[1]['at'])
        states = {r['state'] for _it, r in mine}
        self._drag = {'items': [it for it, _r in mine], 'names': [r['name'] for _it, r in mine], 'off': [r['name'] for _it, r in mine if r['state'] == 'off'],
                      'lines': list(self._load_lines), 'num': {r['name']: r['at'] for r in self._load_rows}, 'order': None, 'stop': {}, 'after': None, 'zone': states.pop() if states in ({'ok'}, {'off'}) else None}
        return True

    # NOTE: The mouse is over another row: the dragged plugins take its place, and it moves up or down. If they aren't allowed
    # there, they stop at the last place that is.
    # More: docs/how-it-was-made/load-order.md#dragging
    def drag_over(self, it):
        d, t = self._drag, self.load
        if it is not None and it in d['items']:
            return True
        if it is not None and it.data(0, LOCK_ROLE):
            return False                                            # the lines under Locked are only there to find them
        # NOTE: this runs on every step of the mouse, so nothing here may ask the rows themselves: with 3,000 of them that stutters
        lines, name = d['lines'], self._load_names
        at = {id(x): k for k, x in enumerate(lines)}
        k = at[id(it)] if it is not None else len(lines) - 1
        ok = at[id(self.l_heads['ok'])]
        bad = at[id(self.l_heads['bad'])] if 'bad' in self.l_heads else ok
        if k >= ok:
            mine = {id(x) for x in d['items']}
            down = d['zone'] == 'ok' and k > min(at[i] for i in mine) or it is None
            if d['zone'] != 'ok' and not down:                      # coming in: below the row you're on
                down = True
            up = k if down else k - 1
            while up > ok and id(lines[up]) in mine:
                up -= 1
            after = name[id(lines[up])] if up > ok else ''
            if (d['zone'], d['after']) == ('ok', after):
                return not d['stop']
            order, stop = loadorder.place(self._load_rows, d['names'], after)
            same = d['zone'] == 'ok' and order == d['order']
            d.update(zone='ok', after=after, order=order, stop=stop)
            if not same:
                num = {n: i for i, n in enumerate(order)}
                want = sorted([x for x in lines[ok + 1:] if id(x) not in mine] + d['items'], key=lambda x: num[name[id(x)]])
                d['lines'] = [x for x in lines[:ok + 1] if id(x) not in mine] + want
                t.put_rows(d['items'], lambda: t.indexOfTopLevelItem(self.l_heads['ok']) + 1, want)
                self._drag_numbers(num)
            if not self._drag_look.isActive():                      # not start() again: while the list scrolls it would never get there
                self._drag_look.start()
            return not stop
        top = at[id(self.l_heads['off'])]
        if top <= k < bad:
            if d['zone'] != 'off':
                d.update(zone='off', after=None, order=None, stop={})
                mine = {id(x) for x in d['items']}
                num = {r['name']: r['at'] for r in self._load_rows}
                want = sorted([x for x in lines[top + 1:bad] if id(x) not in mine] + d['items'], key=lambda x: num[name[id(x)]])
                d['lines'] = lines[:top + 1] + want + [x for x in lines[bad:] if id(x) not in mine]
                t.put_rows(d['items'], lambda: t.indexOfTopLevelItem(self.l_heads['off']) + 1, want)
                self._drag_numbers(num)
                if not self._drag_look.isActive():
                    self._drag_look.start()
            return True
        return False                                                # Problems isn't a place to put something

    def _drag_numbers(self, num):
        d, was = self._drag, self._drag['num']
        for n, i in num.items():
            if was[n] != i:
                for x in (self._load_items.get(n), self._load_refs.get(n)):
                    if x is not None:
                        x.setText(0, str(i))
        d['num'] = num
        for x in d['items']:
            s_ = 'off' if d['zone'] == 'off' else 'ok'
            set_chip(x, 4, LOAD_CHIP[s_])

    def _drag_html(self, done=False):
        d, e = self._drag, html.escape
        turn_on, turn_off = (d['off'], []) if d['zone'] == 'ok' else ([], [n for n in d['names'] if n not in d['off']])
        order = d['order'] or [r['name'] for r in self._load_rows]
        new, solved = loadorder.causes(self._load_rows, order, turn_on, turn_off, self.p.load_rules,
                                       [n for n in self.p.locks.of(self.p.profile_name()) if n not in d['names']])
        num, many = {n: i for i, n in enumerate(order)}, len(d['names']) > 1
        what = tr('{n} plugins', n=len(d['names'])) if many else d['names'][0]
        n = num[d['names'][0]]
        out = [f'<p><b>{e(what)}</b><br>' + ((tr('turned off') if done else tr('will be turned off')) if d['zone'] == 'off' else
               (tr('turned on, at place {n}', n=n) if done else tr('will be turned on, at place {n}', n=n)) if turn_on else
               tr('is at place {n} now', n=n) if done else tr('goes to place {n}', n=n)) + '</p>']
        told = []
        for n, (why, other) in d['stop'].items():
            if (why, other) in told:
                continue
            told.append((why, other))
            o = f'<b>{e(other)}</b>'
            out.append('<p><b style="color:#e07b1a">' + tr('It can\'t go further.') + '</b><br>' + {
                'needs': tr('{name} needs {o}, so it has to load below it. Otherwise the game can crash when it starts.', name=e(n), o=o),
                'needed': tr('{o} needs {name}, so this has to load above it. Otherwise the game can crash when it starts.', name=e(n), o=o),
                'game': tr('The game always loads its own files first. {o} is the last one of them.', o=o),
                'first': tr('{o} is an .esm or .esl file. The game loads those before all .esp files.', o=o),
                'esp': tr('{name} is an .esm or .esl file. The game loads those before all .esp files, and {o} is the first of them.', name=e(n), o=o)}[why] + '</p>')
        if new:
            out.append('<p><b style="color:#e05a4a">' + tr('⚠ This causes {n} problem{s}', n=len(new), s='s' * (len(new) != 1)) + '</b></p>')
        for r in new[:6]:
            o = ', '.join(f'<b>{e(x)}</b>' for x in r['other'][:3]) + (tr(' and {n} more', n=len(r['other']) - 3) if len(r['other']) > 3 else '')
            out.append(f'<p><b>{e(r["name"])}</b><br>' + {
                'missing': tr('It needs {o}, which won\'t be active. The game can crash when it starts.<br><b>To fix it:</b> turn that on too, or turn this plugin off.', o=o),
                'early': tr('It would load before {o}, which it needs. The game can crash when it starts.<br><b>To fix it:</b> drag it below.', o=o),
                'loot': tr('LOOT\'s list says it should load after {o}. The game starts fine, but one of the two may not work as meant.<br><b>To fix it:</b> drag it below, or sort with LOOT.', o=o)}[r['state']] + '</p>')
        if len(new) > 6:
            out.append(tr('<p>… and {n} more</p>', n=len(new) - 6))
        if solved:
            out.append('<p><b style="color:#5fd47a">' + tr('✓ This solves {n} problem{s}', n=len(solved), s='s' * (len(solved) != 1)) + '</b><br>' + '<br>'.join(e(r['name']) for r in solved[:6]) + '</p>')
        return ''.join(out), bool(new), bool(new or solved or told)

    def _drag_tell(self):
        if self._drag is None or not self._drag['zone']:
            return
        if self._drag['zone'] == 'off' and len(self._drag['off']) == len(self._drag['names']):
            return self._load_details()                             # it was off, and is back there
        text, _bad, more = self._drag_html()
        self.l_text.setHtml(text + ('' if more else tr('<p>No problems here.</p>')) + tr('<p style="color:#8a8a8a">Let go to keep it. Esc puts it back.</p>'))

    def drag_end(self, ok):
        self._drag_look.stop()
        d = self._drag
        text, bad = '', False
        if ok and d['zone']:
            text, bad, _more = self._drag_html(done=True)
        self._drag, self._drag_wait = None, False
        on = off = ()
        if ok and d['zone'] == 'ok' and d['off']:
            on = self._load_ask_on(d['off'])
            ok = bool(on)
        elif ok and d['zone'] == 'off':
            off = self._load_ask_off([n for n in d['names'] if n not in d['off']])
            ok = bool(off)
        before = len(self._load_done)
        if ok and d['zone']:
            self._load_told = (d['names'][0], text) if bad else ('', '')
            self._load_change(d['order'], on=on, off=off, moved=d['names'] if d['zone'] == 'ok' else ())
        if len(self._load_done) == before:                          # nothing changed: the rows go back
            self._load_told = ('', '')
            self._fill_load()

    def _fill_orders(self):
        self.l_pick.clear()
        for x in self.p.orders.of(self.p.profile_name()):
            self.l_pick.addItem(f'{loadorder.day(x)} · {tr(x["label"])}', x)
        self.l_go.setEnabled(self.l_pick.count() > 0)

    def _load_details(self):
        it, e = self.load.currentItem(), html.escape
        r = it.data(0, MOD_ROLE) if it is not None else None
        if self._load_told[0]:                          # what your last move caused, until you select another plugin
            if r and r['name'] == self._load_told[0]:
                self.l_text.setHtml(self._load_told[1])
                return
            if r:
                self._load_told = ('', '')
        if not r:
            rows = getattr(self, '_load_rows', [])
            self.l_text.setHtml('' if not rows or self.lsearch.text().strip() else
                                tr('<p><b>No problems.</b></p><p>Every plugin loads after the ones it needs, and nothing goes against '
                                   'LOOT\'s list.</p>') if self.p.load_rules.path else
                                tr('<p><b>No problems.</b></p><p>Every plugin loads after the ones it needs.</p><p>LOOT\'s list wasn\'t '
                                   'found, so its rules weren\'t checked. Start LOOT once, and it\'s used from then on.</p>'))
            return
        t = [f'<p><b>{e(r["name"])}</b><br><span style="color:#8a8a8a">{tr("part of the game") if r["mod"] == "data" else tr("from ") + e(r["mod"])}</span></p>']
        o = '<br>'.join(f'&nbsp;&nbsp;<b>{e(x)}</b>' for x in r['other'])
        if r['state'] == 'missing':
            links = [self.p.finder().html(x) for x in r['other']]
            t.append(tr("<p>It needs a plugin that isn't active:<br>{o}</p><p>The game can crash when it starts.</p><p><b>To fix "
                        "it:</b> install or turn on what's missing, or turn this plugin off.</p><p>{x}</p>", o=o, x="<br>".join(x for x in links if x)))
        elif r['state'] == 'early':
            t.append(tr('<p>It needs this, but loads before it:<br>{o}</p><p>The game can crash when it starts.</p><p><b>To fix '
                        'it:</b> sort with LOOT, or drag it below that one.</p>', o=o))
        elif r['state'] == 'loot':
            t.append(tr("<p>LOOT's list says it should load after:<br>{o}</p><p>The game starts fine, but one of the two may not "
                        'work as meant.</p><p><b>To fix it:</b> sort with LOOT, or drag it below that one.</p>', o=o))
        elif r['state'] == 'off':
            t.append(tr('<p>It\'s turned off, so the game doesn\'t load it. Its place is {at}, and it keeps that when you turn it on.</p>', at=r['at']))
        else:
            t.append(tr('<p>Everything it needs loads before it.</p>'))
            if r['other']:
                t.append(tr("<p>LOOT's list says it should load after:<br>{o}</p><p>You locked it here, so this doesn't count as a problem.</p>", o=o))
        if r['name'].lower() in {n.lower() for n in self.p.locks.of(self.p.profile_name())}:
            t.append(self._load_lock_html(r['name']))
        if r['masters']:
            t.append(tr('<p><b>What it needs:</b><br>') + '<br>'.join('&nbsp;&nbsp;' + e(x) for x in r['masters']) + '</p>')
        if not r['known'] and r['state'] != 'off':
            t.append(tr('<p style="color:#8a8a8a">LOOT\'s list has nothing about this plugin. LOOT still sorts it, by what it needs and changes.</p>'))
        self.l_text.setHtml(''.join(t))

    # NOTE: The whole sort: save your order, let LOOT sort, compare, and show what moved. You decide what happens then.
    # More: docs/how-it-was-made/load-order.md#letting-loot-sort
    def _load_sort(self):
        p, org = self.p, self.p._org
        exe, args = loadorder.find_loot(org, str(p._setting('loot_exe') or '').strip())
        if not exe:
            if QMessageBox.question(self, tr('Sort with LOOT'), tr('LOOT wasn\'t found. It\'s a free program that sorts your load order '
                                       '(loot.github.io).\n\nIf you have it, show where LOOT.exe is?')) != QMessageBox.StandardButton.Yes:
                return
            exe = QFileDialog.getOpenFileName(self, tr('Where is LOOT.exe?'), '', tr('LOOT (LOOT.exe)'))[0]
            if not exe:
                return
            org.setPluginSetting(p.name(), 'loot_exe', exe)
        if QMessageBox.question(
                self, tr('Sort with LOOT'), tr('LOOT will open, sort your plugins and close by itself. MO2 waits until it\'s done.\n\nYour order is saved first. '
                   'Afterwards you see what moved, and can put it back.\n\nSort now?')) != QMessageBox.StandardButton.Yes:
            return
        try:
            plugins = loadorder.read(org)
            game = org.managedGame()
            args = loadorder.arguments(args, game.gameName(), game.gameDirectory().absolutePath())
        except Exception as e:
            QMessageBox.warning(self, tr('Sort with LOOT'), tr('Nothing was changed.\n\n{e}', e=e))
            return
        old = [x['name'] for x in plugins]
        saved = p.orders.add(old, p.profile_name(), 'Before sorting')
        since = time.time()
        self.l_sort.setEnabled(False)
        try:
            wrong = loadorder.run_loot(org, exe, args)
        finally:
            self.l_sort.setEnabled(True)
        QTimer.singleShot(400, lambda: self._load_sorted(plugins, saved, wrong, loadorder.loot_errors(args, since)))

    def _load_sorted(self, plugins, saved, wrong, errors):
        old, new = [x['name'] for x in plugins], loadorder.names(self.p._org)
        # LOOT sorted everything. The locked ones go back behind the plugin they're tied to
        locked, by_loot, lost, room, tie = [n for n in self.p.locks.of(self.p.profile_name()) if n in old], new, [], set(), {}
        if locked and new != old:
            files = self._load_files()
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            try:
                same = self.p.ties.find(locked, files)
            finally:
                QApplication.restoreOverrideCursor()
            kids = loadorder.children(plugins)
            tie = {n.lower(): loadorder.tied(plugins, n, same.get(n.lower(), {}), kids) for n in locked}
            want, lost = loadorder.hold(plugins, new, locked, tie)
            if want != new:
                try:
                    loadorder.change(self.p._org, want)
                    new = loadorder.names(self.p._org)
                    if new != want:                                 # MO2 has its own limits
                        now = {n: i for i, n in enumerate(new)}
                        lost = lost + [n for n in locked if n not in lost and (any(now[x] > now[n] for x in tie[n.lower()]['above']) or any(now[x] < now[n] for x in tie[n.lower()]['below']))]
                    room = {n for n, _a, _b in loadorder.moves(by_loot, new)}
                except Exception:
                    crashlog.log('Error keeping the locked plugins in place', traceback.format_exc())
        got = [x for x in loadorder.moves(old, new) if x[1] != x[2] or x[0] not in locked]      # a locked one with the same number didn't move
        if not got:
            text = wrong or (tr('LOOT stopped with an error, and moved nothing:\n\n') + errors[-1] if errors else
                             tr('LOOT is done, and nothing had to move.\n\nIf its window stayed open with a message, that says why.'))
            self.p._history.add(tr('Sorted with LOOT'), [text.replace('\n\n', ' ')])
            QMessageBox.information(self, tr('Sort with LOOT'), text)
            self.load_scan()
            return
        masters = {x['name']: x['masters'] for x in plugins}
        rows = [(n, a, b, tr('Locked behind {name}, so it went along', name=tie[n.lower()]['anchor']) if n in locked and n not in lost and tie.get(n.lower(), {}).get('anchor') else
                 tr('It made room for a plugin you locked') if n in room and n not in lost else loadorder.why(n, old, new, masters.get(n, []), self.p.load_rules)) for n, a, b in got]
        self._load_review = {'saved': saved, 'moves': rows}
        t = self.moves
        with bulk(t):
            t.clear()
            for n, a, b, y in rows:
                it = QTreeWidgetItem([n, f'{a} → {b}', f'▼ {b - a}' if b > a else f'▲ {a - b}' if a > b else '=', y])
                it.setForeground(2, QColor('#5b9bd5' if b > a else '#4caf50'))
                it.setToolTip(3, y)
                t.addTopLevelItem(it)
        k = len(rows)
        self.l_head.setText(tr('<b>LOOT moved {k} of {n} plugins.</b> The others only shifted along. Your order from before is saved.', k=k, n=len(new))
                            + ('<br>' + tr('🔒 {n} locked plugin{s} stayed in the right place.', n=len(locked) - len(lost), s='s' * (len(locked) - len(lost) != 1)) if len(locked) > len(lost) else '')
                            + ('<br><span style="color:#e0a030">' + tr('⚠ These locks couldn\'t be kept, or a plugin would load before one it needs: {names}', names=html.escape(', '.join(lost[:5])))
                               + (tr(' and {n} more', n=len(lost) - 5) if len(lost) > 5 else '') + '</span>' if lost else '')
                            + (f'<br><span style="color:#e0a030">{html.escape(wrong)}</span>' if wrong else ''))
        self.p._history.add(tr('Sorted with LOOT: {k} plugin{s} moved', k=k, s="s" * (k != 1)), [f'{n}: {a} → {b} ({y})' for n, a, b, y in rows])
        self.l_stack.setCurrentIndex(1)
        self.tabs.setCurrentIndex(self.TAB_LOAD)
        self.l_keep.setFocus()
        self.load_scan()

    def _load_decide(self, keep):
        x, self._load_review = getattr(self, '_load_review', None), None
        self.l_stack.setCurrentIndex(0)
        if x and not keep:
            self._load_put(x['saved'])
        elif x:
            self.p._history.add(tr('Kept LOOT\'s order'), [tr('The order from {time} is under Saved orders', time=x["saved"]["time"])])
            self._fill_orders()
            self.l_note.setText(tr('✓ Kept LOOT\'s order. Your old one is under Saved orders.'))

    def _load_back(self, x=None):
        x = x if isinstance(x, dict) else self.l_pick.currentData()
        if not x:
            return
        now = loadorder.names(self.p._org)
        n = len(loadorder.moves(now, x['order']))
        have = {y.lower() for y in now}
        gone, new = sum(y.lower() not in have for y in x['order']), len(have - {y.lower() for y in x['order']})
        if not n:
            self.l_note.setText(tr('✓ That\'s the order you have now.'))
            if self.tabs.currentIndex() != self.TAB_LOAD:
                QMessageBox.information(self, tr('Go back to a saved order'), tr('That\'s the order you have now.'))
            return
        if QMessageBox.question(
                self, tr('Go back to a saved order'), tr('Go back to the order from {day} ({label})?\n\n{n} plugin{s} will move.', day=loadorder.day(x), label=tr(x["label"]), n=n, s="s" * (n != 1))
                + (tr('\n{gone} from then {end} gone, and skipped.', gone=gone, end="is" if gone == 1 else "are") if gone else '') + (tr('\n{new} new one{end} to the end.', new=new, end=" goes" if new == 1 else "s go") if new else '')
                + tr('\n\nThe order you have now is saved first.')) != QMessageBox.StandardButton.Yes:
            return
        self.p.orders.add(now, self.p.profile_name(), 'Before going back')
        self._load_put(x)

    def _load_put(self, x):
        try:
            ok = loadorder.put(self.p._org, x['order'])
        except Exception as e:
            ok = False
            crashlog.log('Error setting the load order', traceback.format_exc())
            QMessageBox.warning(self, tr('Load order'), tr("The order couldn't be set: {e}", e=e))
        self.p._history.add(tr('Went back to a saved load order') if ok else tr('Couldn\'t go back to a saved load order'), [f'{x["time"]} ({tr(x["label"])})'])
        self.load_scan()
        QTimer.singleShot(600, lambda: self.l_note.setText(tr('✓ Your order from ') + loadorder.day(x) + tr(' is back.') if ok else
                                                          tr('⚠ MO2 kept some plugins in another place (it always loads some files first).')))

    # ================================================================ Forms
    def _forms_scan(self, then=None):
        """Read the plugins in the background. Ones that didn't change since last time are remembered."""
        if getattr(self, '_forms_running', False):
            self._forms_again = True
            return
        self._forms_running = True
        ctx, log, scan = self.p._context(), self.p.form_log, self.p._form_scan
        self._form_prog = (0, 0)
        self.o_note.setText(tr('⏳ Reading your plugins in the background…'))
        self._form_buttons()

        def done(rows):
            self._forms_running = False
            if rows is not None:
                self._form_rows = rows
            self._fill_forms()
            if then:
                then()
            if getattr(self, '_forms_again', False):
                self._forms_again = False
                self._forms_scan()
        self.p.run_bg(lambda: scan.run(ctx, log), done)

    @staticmethod
    def _form_key(r):
        if r['item']:
            return r['state']
        return 'ok' if not r['needed'] else 'stop' if r['stop'] else 'weapons' if r['form'] >= forms.NEW else 'convert'

    def _form_cur(self):
        it = self.forms.currentItem()
        r = it.data(0, MOD_ROLE) if it is not None else None
        return r if isinstance(r, dict) else None

    def _fill_forms(self):
        rows, q = getattr(self, '_form_rows', []), self.osearch.text().strip().lower()
        cur = self._form_cur()
        keep = cur['path'] if cur else None
        todo = sum(bool(r['needed'] and not r['stop']) for r in rows)
        rank = {'convert': 0, 'weapons': 0, 'changed': 1, 'back': 1, 'stop': 2, 'converted': 3, 'missing': 4, 'ok': 5}
        shown = [r for r in rows if (self.oshow.grp.checkedId() == 1 or self._form_key(r) != 'ok')
                 and (not q or q in r['name'].lower() or q in r['mod'].lower())]
        t, pick = self.forms, None
        with bulk(t):
            t.clear()
            for r in sorted(shown, key=lambda r: (rank[self._form_key(r)], r['name'].lower())):
                k, x = self._form_key(r), r['item']
                n = str(r['form'])
                if x and k == 'converted' and x['from'] != x['to']:
                    n = f'{x["from"]} → {x["to"]}'
                it = QTreeWidgetItem([r['name'], r['mod'] + (tr(' (off)') if r.get('off') else ''), n, f'{r["entries"]:,}', '',
                                      x['time'][:16] if x else '—', self._form_short(r, k)])
                it.setData(0, MOD_ROLE, r)
                set_chip(it, 4, FORM_CHIP[k])
                it.setToolTip(0, r['path'])
                it.setToolTip(6, self._form_short(r, k))
                t.addTopLevelItem(it)
                if keep and r['path'] == keep:
                    pick = it
            if pick is not None or t.topLevelItemCount():
                t.setCurrentItem(pick or t.topLevelItem(0))
        self.tabs.setTabText(self.TAB_FORMS, tr('Form 43 converter') + (f' ({todo})' if todo else ''))
        if not getattr(self, '_forms_running', False):
            made = sum(self._form_key(r) == 'converted' for r in rows)
            self.o_note.setText(tr('{n} plugins read · {todo} can be converted · {made} converted', n=len(rows), todo=todo, made=made) if rows else tr('No plugins found.'))
        self._form_details()

    def _form_short(self, r, k):
        x = r['item']
        if k == 'stop':
            return r['stop']
        if k == 'converted':
            n = x['weapons'] + x['ammo']
            return tr('Header number') + (tr(' and {n} repaired entr{y}', n=n, y="y" if n == 1 else "ies") if n else tr(' only'))
        if k in ('back', 'changed', 'missing', 'ok'):
            return FORM_CHIP[k][3].split('. ')[0]
        n = len(r['plan']['changes'])
        return (tr('Would change the header number') if r['form'] < forms.NEW else tr('Would change')) + (
            tr('{what} {n} weapon or ammo entr{y}', what=tr(" and") if r["form"] < forms.NEW else "", n=n, y="y" if n == 1 else "ies") if n else tr(' only'))

    @staticmethod
    def _form_html(sections):
        e = html.escape
        return ''.join(f'<p style="margin-bottom:2px"><b>{e(tr(h))}</b></p>' + ''.join(
            f'<div style="margin-left:{34 if l.startswith("    ") else 14}px">{"◦" if l.startswith("    ") else "•"} {e(l.strip())}</div>'
            for l in ls) for h, ls in sections)

    def _form_plan_html(self, r, keep=True):
        """Everything converting would do, in words."""
        return self._form_html(forms.describe(r['plan'], r['mod'], r['name'])
                               + [(tr('What keeps it safe'), forms.SAFETY if keep else forms.SAFETY[1:2]), (tr('Good to know'), forms.risks(keep))])

    def _form_details(self):
        r = self._form_cur()
        self._form_buttons()
        if r is None:
            self.o_text.setHtml(tr('<p style="color:gray">Nothing here needs converting. Plugins you convert stay in this list.</p>')
                                if getattr(self, '_form_rows', None) else '')
            return
        k, x, e = self._form_key(r), r['item'], html.escape
        lab, bg, fg, tip = FORM_CHIP[k]
        out = [tr('<b>{plugin}</b> in <b>{mod}</b>', plugin=e(r["name"]), mod=e(r["mod"])) + f' <span style="background:{bg};color:{fg}">&nbsp;{lab}&nbsp;</span> {e(tip.split(" Select it")[0])}']
        if r['plan'] and r['plan']['kinds']:
            ks = sorted(r['plan']['kinds'].items(), key=lambda v: -v[1])
            out.append(tr('<p>In it: ') + e(', '.join(forms.kind(a, n) for a, n in ks[:14])) + (tr(' and more') if len(ks) > 14 else '') + '.</p>')
        if x and k in ('converted', 'changed', 'missing'):
            a, b = x['size']
            out.append(self._form_html([(tr('Converted {time}: form {v_from} → {to}, {a:,} → {b:,} bytes', time=x["time"], v_from=x["from"], to=x["to"], a=a, b=b), [])]
                                       + [(h.replace('What changes', tr('What was changed')).replace('What stays', tr('What stayed')), ls)
                                          for h, ls in x['did']]
                                       + [(tr('Checked after converting (all passed)'), x['checks']),
                                          (tr('The original'), [tr('Not kept: you chose no backup.') if x.get('nobackup') else self.p.form_log.original(x)])]))
        elif x and x.get('back'):
            out.append(tr('<p>You converted it on {time}, and put the original back on {back}.</p>', time=e(x["time"]), back=e(x["back"])))
        elif x and k == 'back':
            out.append(tr('<p>You converted it on {time}. The mod has the original again, most likely because it was '
                          'reinstalled.</p>', time=e(x["time"])))
        if r['needed'] and r['stop']:
            out.append(self._form_html([(tr('Why it isn\'t converted here'), [r['stop'], tr('The file is left alone: a wrong guess could break '
                                           'the mod.')]),
                                        (tr('What you can do'), [tr('Look for a Special Edition version of the mod: that\'s the best fix.'),
                                                             tr('Or open the plugin in the Special Edition Creation Kit and save it. Use it '
                                                                'with Creation Kit Platform Extended: without it, saving can erase the '
                                                                'critical hit effects of weapons.'),
                                                             tr('Or leave it: if the mod works in the game, nothing has to be done.')]),
                                        (tr('Help it learn'), [tr('Press Report it… to send what it didn\'t recognize. Once it\'s checked against '
                                                              'Bethesda\'s own files, a later version can convert plugins like this one.'),
                                                           tr('You see the whole report on GitHub before you submit it.')])]))
        elif r['needed'] and r['plan']:
            out.append(self._form_plan_html(r))
        self.o_text.setHtml(''.join(out))

    def _form_buttons(self):
        r = self._form_cur()
        busy = getattr(self, '_forms_running', False)
        x = r['item'] if r else None
        self.o_send.setEnabled(bool(r and r['needed'] and r['stop'] and not busy))
        self.o_conv.setEnabled(bool(r and r['needed'] and not r['stop'] and not busy))
        self.o_back.setEnabled(bool(x and r['state'] in ('converted', 'changed') and not x.get('nobackup') and not busy))
        self.o_rep.setEnabled(bool(x and os.path.isfile(os.path.join(self.p.form_log.folder(x), 'report.txt'))))
        self.o_dir.setEnabled(bool(r and os.path.isfile(r['path'])))

    def _form_report(self):
        """A GitHub issue with everything needed to teach the converter this layout."""
        from . import report
        r = self._form_cur()
        if not r or not r['stop']:
            return
        g = engine.read_meta(os.path.dirname(r['path']))['general']
        clean = lambda k: str(g.get(k, '')).strip().strip('"')
        mid, game = clean('modid'), {'skyrim': 'skyrim', 'skyrimse': 'skyrimspecialedition'}.get(clean('gameName').lower(), '')
        try:
            code = forms.evidence(r['path'])
        except (forms.CantConvert, OSError) as e:
            code = f'form {r["form"]}\nwhy: {e}'
        report.open_issue(self.p._org, 'Forms', 'Won\'t convert', r['name'], [
            ('Mod', r['mod']), ('Plugin file', r['name']),
            ('Page', f'https://www.nexusmods.com/{game}/mods/{mid}' if game and mid not in ('', '0', '-1') else
             f'Nexus mod {mid}' if mid not in ('', '0', '-1') else '')],
            code, '\n\n**Does the mod work in the game as it is?** \n\n**Anything else that helps:** \n')
        self.o_note.setText(tr('Report opened on GitHub (also copied to the clipboard). Look it over, then submit it there.'))

    def _form_open(self, name):
        r = self._form_cur()
        if r and r['item'] and hasattr(os, 'startfile'):
            os.startfile(os.path.join(self.p.form_log.folder(r['item']), name))

    def _form_ask(self, r):
        """The whole plan once more, with a tick before Convert works."""
        d = QDialog(self)
        d.setWindowTitle(tr('Convert {name} (experimental)', name=r["name"]))
        d.resize(760, 620)
        lay = QVBoxLayout(d)
        lay.addWidget(self._intro(tr('<b><span style="color:#e07b1a">EXPERIMENTAL</span> · Convert {name} ({mod})?</b><br>Close Skyrim, xEdit '
                                     'and the Creation Kit first. This is everything it does:', name=html.escape(r["name"]), mod=html.escape(r["mod"]))))
        text = QTextBrowser()
        lay.addWidget(text, 1)
        keep, undo = backups.box(), QLabel()
        undo.setWordWrap(True)

        def say(on):
            at = text.verticalScrollBar().value()
            text.setHtml(self._form_plan_html(r, on) + self._form_html([(tr('The original goes to') if on else tr('The original'),
                                                                         [os.path.join(self.p.form_log.root, r['mod']) if on else tr('Not kept: you chose no backup.')])]))
            text.verticalScrollBar().setValue(at)
            go.setToolTip(tr('Save the original, convert, check the result, and write it to the mod') if on else
                          tr('Convert, check the result, and write it to the mod. The original isn\'t kept'))
            undo.setText(tr('↩ You can undo this. "Put original back" restores the exact file you have now.') if on else
                         f'<span style="color:{look.WARN}">' + html.escape(backups.cant() + ' ' + tr('The original is deleted once the new file has passed its checks.')) + '</span>')
        keep.toggled.connect(say)
        lay.addWidget(keep)
        lay.addWidget(undo)
        tick = QCheckBox(tr('I\'ve read what will change'))
        tick.setToolTip(tr('Convert works once this is ticked'))
        lay.addWidget(tick)
        go, no = QPushButton(tr('Convert')), QPushButton(tr('Cancel'))
        go.setEnabled(False)
        say(keep.isChecked())
        no.setToolTip(tr('Close without changing anything'))
        no.setDefault(True)
        tick.toggled.connect(go.setEnabled)
        go.clicked.connect(d.accept)
        no.clicked.connect(d.reject)
        lay.addLayout(self._bar(QLabel(), go, no))
        return ('yes' if keep.isChecked() else 'yes, no backup') if d.exec() == QDialog.DialogCode.Accepted else ''

    def _form_convert(self):
        r = self._form_cur()
        yes = self._form_ask(r) if r and r['needed'] and not r['stop'] else ''
        if not yes:
            return
        try:
            x = self.p.form_log.convert(r['path'], r['mod'], r['plan']['md5'], yes != 'yes, no backup')
        except Exception as e:
            if not isinstance(e, (forms.CantConvert, OSError, RuntimeError)):
                crashlog.log('Error converting a plugin', traceback.format_exc())
            self.p._history.add(tr("Couldn't convert {name}", name=r["name"]), [str(e)])
            QMessageBox.warning(self, tr('Not converted'), tr("{name} wasn't converted, and it's as it was.\n\n{e}", name=r["name"], e=e))
            return self._forms_scan()
        lines = [tr('{mod}: form {v_from} → {to}', mod=r["mod"], v_from=x["from"], to=x["to"])]
        lines += [l.strip() for h, ls in x['did'] if h == 'What changes' for l in ls]
        lines += [tr('Checks passed: {n}', n=len(x["checks"])), tr('No backup, as you chose') if x.get('nobackup') else tr('Original: {original}', original=self.p.form_log.original(x))]
        self.p._history.add(tr('Converted a plugin (experimental): {name}', name=r["name"]), lines)
        self._form_changed(tr('✓ Converted {name}. Everything that was done is written above. Try the mod in the game before you save.', name=r["name"]))

    def _form_back(self, r=None):
        r = r if isinstance(r, dict) else self._form_cur()
        if not r or not r['item']:
            return
        extra = tr('\n\nSomething changed the plugin after you converted it. Those changes are lost.') if r['state'] == 'changed' else ''
        if QMessageBox.question(self, tr('Put original back'), tr('Replace {name} with the file you had before converting ({time})?{extra}', name=r["name"], time=r["item"]["time"], extra=extra)) != QMessageBox.StandardButton.Yes:
            return
        try:
            self.p.form_log.put_back(r['item'], r['path'])
        except (OSError, RuntimeError) as e:
            QMessageBox.warning(self, tr('Put original back'), tr("The plugin wasn't changed.\n\n{e}", e=e))
            return self._forms_scan()
        self.p._history.add(tr("Put a plugin's original back: {name}", name=r["name"]), [tr('{mod}: form {v_from} again', mod=r["mod"], v_from=r["item"]["from"])])
        self._form_changed(tr('✓ The original {name} is back.', name=r["name"]))

    def _form_changed(self, note):
        try:
            self.p._org.refresh(True)                   # MO2's own form 43 warning goes away (or comes back)
        except Exception:
            pass
        self._forms_scan(lambda: self.o_note.setText(note))

    def _patch_rows(self):
        return [r for r in self.p._rows if r['status'] != engine.STATUS_CHOICE]


    def _config_path_for(self, mod, g, wins):
        """The config file of a physics/config group: the winning copy if another mod replaces it."""
        mods_path = self.p._org.modsPath()
        for w in wins:
            if w['real'].lower().endswith(engine.CONFIG_EXTS):
                return os.path.join(mods_path, w['winner'], *w['real'].split('/'))
        sc = self.p._scanner
        for c in g['choices']:
            if c['option'] in g['picked'] or not g['picked']:
                for f in c['files']:
                    if f.endswith(engine.CONFIG_EXTS):
                        p_ = os.path.join(mods_path, mod, *sc.real_case(mod, f).split('/'))
                        if os.path.exists(p_):
                            return p_
        return None

    def view_file(self, path, mod):
        rel = os.path.relpath(path, os.path.join(self.p._org.modsPath(), mod)).replace('\\', '/')
        dlg = cfg_editor.EditorDialog(self, path, mod, rel, self.p._data_dir, (), self.p._history, read_only=True)
        dlg.exec()

    def compare_files(self, a, b, w):
        dlg = QDialog(self)
        dlg.setWindowTitle(tr('Compare — {real}', real=w["real"]))
        dlg.resize(1000, 650)
        l = QVBoxLayout(dlg)
        tb = QTextBrowser()
        l.addWidget(tb)

        def info(p_):
            try:
                st = os.stat(p_)
                import datetime
                return tr('{st_size:,} bytes · modified {fromtimestamp:%Y-%m-%d %H:%M}', st_size=st.st_size, fromtimestamp=datetime.datetime.fromtimestamp(st.st_mtime))
            except OSError:
                return 'missing'
        la, lb = w.get('labels') or (tr('Yours ({mine}, loses)', mine=w["mine"]), tr('Actual ({winner}, loads in game)', winner=w["winner"]))
        head = (f'<p><b>{html.escape(la)}</b>: {html.escape(a)}<br>{info(a)}</p>'
                f'<p><b>{html.escape(lb)}</b>: {html.escape(b)}<br>{info(b)}</p>')
        if a.lower().endswith(engine.CONFIG_EXTS):
            try:
                ta, _, _ = cfg_editor.read_text(a)
                tb_, _, _ = cfg_editor.read_text(b)
                engine.act('read', a, 'Compared with the copy that loads')
                body = cfg_editor.diff_html(ta, tb_, la.lower(), lb.lower())
            except Exception as e:
                body = html.escape(str(e))
        else:
            body = tr('<p><i>Not a text file: compared by size and date above.</i></p>')
        tb.setHtml(head + body)
        bb = QPushButton(tr('Close'))
        bb.setToolTip(tr('Close this comparison'))
        bb.clicked.connect(dlg.accept)
        l.addWidget(bb)
        dlg.exec()

    # ------------------------------------------------------------- Mod checks
    def _check_all(self):
        self.clast.setText(tr('  ⏳ Checking every mod in the background… (MO2 stays usable)'))
        self.b_checkall.setEnabled(False)

        def done():
            self.b_checkall.setEnabled(True)
            self.cshow.grp.button(0).setChecked(True)
            self._fill_checks()
        self.p.check_all_mods(done)

    def _fix_one(self, r):
        self._fix_files([(r['mod'], r.get('data'))])

    def _fix_kid(self):
        todo = [(r['mod'], r.get('data')) for r in self.p._check_rows if r['kind'] == 'kid' and not r['ok']]
        have = {p_ for _m, p_ in todo}
        base = self.p._org.modsPath()
        for kind, _msg, path in self.p._checks:
            if kind == 'kid' and path not in have:
                todo.append((os.path.relpath(path, base).replace('\\', '/').split('/')[0], path))
        self._fix_files(todo)

    def _fix_files(self, todo):
        """Move misplaced KID files, then list exactly what was changed."""
        done, already, failed = [], [], []
        for mod, path in todo:
            if not path or not os.path.exists(path):
                already.append((mod, os.path.basename(path or '')))
                continue
            try:
                done.append((mod, engine.move_kid_file(path)))
            except Exception as e:
                failed.append((mod, os.path.basename(path), str(e)))
        bad = {(m, f) for m, f, _e in failed}
        gone = {p_ for m, p_ in todo if (m, os.path.basename(p_ or '')) not in bad}
        self.p._check_rows = [x for x in self.p._check_rows if x.get('data') not in gone or x['kind'] != 'kid']
        self.p._checks = [c for c in self.p._checks if c[2] not in gone]
        for m in {m for m, _p in todo}:                 # the saved check results for these mods are out of date
            self.p._facts.pop(m, None)
        by = {}
        for m, d in done:
            by.setdefault(m, []).append(d)
        for m, ds in by.items():                        # History tab, and the mod's own list in the FOMODs tab
            label = tr('Fixed KID file{s}', s="s" * (len(ds) != 1))
            lines = [self._fix_line(d) for d in ds]
            self.p._history.add(f'{label}: {m}', lines)
            self.p._changes.add_moved(m, label + tr(' (moved to the right folder)'), [
                [(d['from'].replace('\\', '/') + '/' if d['from'] else '') + d['file'], f'{d["to"]}/{d["file"]}'] for d in ds], lines)
        if self._sel(self.fmods) in by:
            self._fill_fom_changes()
        self._fill_checks()
        self.p._rescan_async(changed=[m for m, _p in todo])
        self._show_fixes(done, already, failed)

    @staticmethod
    def _fix_line(d):
        where = d['from'] + '\\' if d['from'] else tr('the mod\'s main folder')
        return tr('{file}: moved from {where} to {to}\\', file=d["file"], where=where, to=d["to"]) + (f' ({d["note"]})' if d['note'] else '')

    def _show_fixes(self, done, already, failed):
        e, out = html.escape, []

        def block(title, items):
            by = {}
            for m, text in items:
                by.setdefault(m, []).append(text)
            if by:
                out.append(f'<p><b>{title}</b></p>' + ''.join(
                    f'<p style="margin-left:12px"><b>{e(m)}</b><br>' + '<br>'.join('• ' + e(x) for x in xs) + '</p>'
                    for m, xs in by.items()))
        block(tr('✓ Changed {n} file{s}', n=len(done), s="s" * (len(done) != 1)), [(m, self._fix_line(d)) for m, d in done])
        block(tr('Already fixed'), [(m, tr('{f}: no longer in the wrong folder', f=f)) for m, f in already])
        block(tr('⚠ Couldn\'t fix'), [(m, f'{f}: {err}') for m, f, err in failed])
        if done:
            out.append(tr('<p>KID only reads files in KeywordItemDistributor\\, so these now work in game. '
                          'Logged in the History tab, and for FOMOD mods under Changes to this mod (FOMODs tab).</p>'))
        box = QMessageBox(self)
        box.setWindowTitle(tr('What was fixed'))
        box.setIcon(QMessageBox.Icon.Warning if failed else QMessageBox.Icon.Information)
        box.setTextFormat(Qt.TextFormat.RichText)
        box.setText(''.join(out) or tr('Nothing needed fixing.'))
        box.exec()

    # ------------------------------------------------------------- Config files
    def _fill_configs(self, build=False):
        if build and not getattr(self, '_cfg_built', False) and not getattr(self, '_cfg_running', False):
            self._cfg_running = True
            self.cf_note.setText(tr('⏳ Indexing config files in the background…'))

            def done():
                self._cfg_running = False
                self._cfg_built = True
                self._cfg_gen = getattr(self.p, '_gen', 0)
                self._fill_configs()
            self.p.build_configs(done)
        with bulk(self.cmods, keep_current=False):      # the list picks its own row (_cfg_sel)
            self._fill_cfg_mods()
        n = len(self._cfg_projects(search=False))
        self.cview.setTabText(1, tr('Current projects ({n})', n=n))
        self._fill_cfg_files()
        if self.cview.currentIndex() == 1 and not getattr(self, '_cfg_running', False):
            lost = sum(1 for x in self._cfg_state.values() if x in ('changed', 'missing'))
            self.cf_note.setText(tr('{toplevelitemcount} of {n} files you edited', toplevelitemcount=self.configs.topLevelItemCount(), n=n)
                                 + (tr(' · <b style="color:#e07b1a">{lost} replaced or missing</b>', lost=lost) if lost else '') if n else
                                 tr('Nothing here yet: edit a config file and it shows up here.'))

    def _cfg_visible(self):
        """Config rows passing the Show ticks and search."""
        want = set()
        if self.c_set.isChecked():
            want.add('Settings')
        if self.c_dist.isChecked():
            want.add('Distributor rules')
        if self.cother.isChecked():
            want.add('Other')
        q = self.csearch.text().strip().lower()
        off = {e for e, c in self.c_types.items() if not c.isChecked()}
        out = []
        for r in self.p._config_rows:
            if r.get('section', 'Other') not in want:
                continue
            ext = os.path.splitext(r['rel'])[1].lower()
            if ext in off or (ext not in self.c_types and off):
                continue
            if q and q not in r['rel'].lower() and q not in r['mod'].lower() \
                    and not any(q in a.lower() for a, w in r['affects']) and q not in r.get('type', '').lower():
                continue
            out.append(r)
        return out

    def _cfg_keys(self, r):
        if self.cgroup.grp.checkedId() == 1:          # by affected mod
            keys = [a for a, w in r['affects']]
            c = r.get('conflict')
            if c and not c['wins']:
                keys.append(c['to'][0])
            elif c:
                keys += [o for o, _ in c['over']]
            return list(dict.fromkeys(keys))
        return [r['mod']]

    def _fill_cfg_mods(self):
        rows = self._cfg_visible()
        groups = {}
        for r in rows:
            for k in self._cfg_keys(r):
                groups.setdefault(k, []).append(r)
        t = self.cmods
        keep = getattr(self, '_cfg_want', None) or getattr(self, '_cfg_sel', None)
        t.clear()
        sel = None
        favs = set(UI_STATE.setdefault('favorites', []))
        mine = {os.path.normcase(r['path']) for r in self._cfg_projects(search=False)}
        worked = {k for k, rs in groups.items() if any(os.path.normcase(r['path']) in mine for r in rs)}
        # favourites first, then mods with files you edited, then the rest
        for k in sorted(groups, key=lambda x: (x not in favs, x not in worked, x.lower())):
            rs = groups[k]
            lose = any(r.get('conflict') and not r['conflict']['wins'] and r['mod'] == k for r in rs)
            win = any(r.get('conflict') and r['conflict']['wins'] and r['mod'] == k for r in rs)
            fav = k in favs
            it = QTreeWidgetItem(['★' if fav else '☆', k, str(len(rs)), '⚠' if lose else ('✓' if win else '')])
            it.setData(0, MOD_ROLE, k)
            it.setToolTip(0, tr('Favourite: click to unpin') if fav else tr('Click to make this a favourite (pinned at the top)'))
            it.setToolTip(1, k)
            it.setTextAlignment(0, Qt.AlignmentFlag.AlignCenter)
            if fav:
                it.setForeground(0, QBrush(QColor('#d4a017')))
                f = QFont(it.font(1))
                f.setBold(True)
                it.setFont(1, f)
            if k in worked:
                for col in range(t.columnCount()):
                    it.setBackground(col, QBrush(EDITED_BLUE))
                it.setData(0, EDITED_ROLE, True)
                it.setToolTip(1, tr("{k}\nHas files you edited, so it's kept near the top", k=k))
            if lose:
                it.setForeground(3, QBrush(QColor('#e07b1a')))
                it.setToolTip(3, tr('Has a config file that another mod\'s copy replaces'))
            elif win:
                it.setForeground(3, QBrush(QColor('#3c9a4a')))
                it.setToolTip(3, tr('Has a config file that wins over another mod\'s copy'))
            t.addTopLevelItem(it)
            if k == keep:
                sel = it
                self._cfg_want = None                   # until the list has been read, keep looking for it
        self._cfg_groups = groups
        if sel is None and t.topLevelItemCount():
            sel = t.topLevelItem(0)
        if sel is not None:
            t.setCurrentItem(sel)
        n_main = sum(1 for r in self.p._config_rows if r.get('section') != 'Other')
        n_other = len(self.p._config_rows) - n_main
        self.cother.setText(tr('Other files ({n_other})', n_other=n_other))
        # file-type counts, within the ticked sections
        secs = {'Settings': self.c_set.isChecked(), 'Distributor rules': self.c_dist.isChecked(),
                'Other': self.cother.isChecked()}
        cnt = {}
        for r in self.p._config_rows:
            if secs.get(r.get('section', 'Other')):
                e = os.path.splitext(r['rel'])[1].lower()
                cnt[e] = cnt.get(e, 0) + 1
        for e, c in self.c_types.items():
            c.setText(f'{e} ({cnt.get(e, 0)})')
            c.setEnabled(cnt.get(e, 0) > 0 or not c.isChecked())
        if not getattr(self, '_cfg_running', False):
            self.cf_note.setText(tr('{n} mods · {n2} files shown', n=len(groups), n2=len(rows)) if self.p._config_rows else
                                 tr('Open this tab to index config files (runs in the background).'))
        self.tabs.setTabText(self.TAB_CONFIGS, tr('Config files ({n_main})', n_main=n_main) if self.p._config_rows else tr('Config files'))

    def _type_toggled(self, ext, on):
        offs = UI_STATE.setdefault('cfg_types_off', [])
        if not on and ext not in offs:
            offs.append(ext)
        elif on and ext in offs:
            offs.remove(ext)
        if UI_SAVE[0]:
            UI_SAVE[0]()
        if not getattr(self, '_types_bulk', False):
            self._fill_configs()

    def _set_types(self, on):
        self._types_bulk = True
        try:
            for c in self.c_types.values():
                c.setChecked(on)
        finally:
            self._types_bulk = False
        self._fill_configs()

    # ---- "Current projects": the files you edited
    def _cfg_edits(self):
        """Backup folders that exist, {(mod folder, file folder): path}: one look at the disk instead of one per file."""
        base, out = os.path.join(self.p._data_dir, cfg_editor.FOLDER), {}
        try:
            for m in os.listdir(base):
                try:
                    for f in os.listdir(os.path.join(base, m)):
                        out[(m.lower(), f.lower())] = os.path.join(base, m, f)
                except OSError:
                    pass
        except OSError:
            pass
        return out

    def _cfg_key(self, r):
        d = cfg_editor.Backups(self.p._data_dir, r['mod'], r['rel']).dir
        return os.path.basename(os.path.dirname(d)).lower(), os.path.basename(d).lower()

    def _cfg_projects(self, search=True):
        made, q = self._cfg_edits(), self.csearch.text().strip().lower() if search else ''
        rows = []
        for r in self.p._config_rows:
            if self._cfg_key(r) in made:
                bk = cfg_editor.Backups(self.p._data_dir, r['mod'], r['rel'])
                if bk.mine() or bk.master():
                    rows.append(r)
        rows += self._cfg_unlisted(rows)
        return [r for r in rows if not q or q in r['rel'].lower() or q in r['mod'].lower()]

    def _cfg_unlisted(self, rows):
        """Files you have a copy of that the list doesn't show: deleted by an update, or in a mod that's turned off."""
        have, out = {self._cfg_key(r) for r in rows}, []
        info = f'your copy - {cfg_editor.safe(cfg_editor.INSTANCE[0])}.info'
        for k, folder in self._cfg_edits().items():
            if k in have:
                continue
            try:
                with open(os.path.join(folder, info), encoding='utf-8') as fh:
                    d = json.load(fh)
                mod, rel = d['mod'], d['rel']
                root = self.p._org.overwritePath() if mod == 'Overwrite' else os.path.join(self.p._org.modsPath(), mod)
            except Exception:
                continue
            if os.path.isdir(root) and rel.lower().endswith(engine.CONFIG_EXTS):
                folder, _, name = rel.rpartition('/')
                path = os.path.normpath(os.path.join(root, *rel.split('/')))
                out.append({'mod': mod, 'rel': rel, 'name': name, 'location': folder + '/' if folder else tr('(mod root)'),
                            'path': path, 'affects': [], 'section': tr('Settings'),
                            'type': tr('In a mod that\'s off') if os.path.isfile(path) else tr('Deleted from the mod')})
        return out

    def _cfg_picked(self, states):
        """The selected files whose copy is in one of these states."""
        got = [it.data(0, MOD_ROLE) for it in self.configs.selectedItems()]
        st = getattr(self, '_cfg_state', {})
        return [r for r in got if isinstance(r, dict) and st.get(os.path.normcase(r['path'])) in states]

    # NOTE: Puts your version of the file back after a mod update replaced it.
    # More: docs/how-it-was-made/config-files.md#current-projects
    def _cfg_put_back(self):
        rows = self._cfg_picked(('changed', 'missing'))
        done, bad = [], []
        for r in rows:
            try:
                cfg_editor.Backups(self.p._data_dir, r['mod'], r['rel']).put_back(r['path'])
                done.append(f'{r["mod"]}: {r["rel"]}')
            except OSError as e:
                bad.append(f'{r["mod"]}: {r["rel"]} ({e.strerror or e})')
        if done:
            self.p._history.add(tr('Put your copy of a config file back'), done)
        self._fill_configs()
        if bad:
            QMessageBox.warning(self, tr('Put my copy back'), tr('Couldn\'t replace:\n\n') + '\n'.join(bad)
                                + tr('\n\nYour copies are still kept.'))
        elif done:
            self.cf_note.setText(tr('Put back: {done}', done=done[0].split(": ", 1)[1]) + (tr(' and {n} more', n=len(done) - 1) if len(done) > 1
                                                                             else '') + tr('. Your copy is still kept.'))

    def _cfg_take(self):
        rows = self._cfg_picked(('changed',))
        for r in rows:
            cfg_editor.Backups(self.p._data_dir, r['mod'], r['rel']).set_master(r['path'], r['mod'], r['rel'])
        if rows:
            self.p._history.add(tr('Made the current file your copy'), [f'{r["mod"]}: {r["rel"]}' for r in rows])
        self._fill_configs()

    def _cfg_not_mine(self):
        rows = self._cfg_picked(('found',))
        try:
            if rows:
                self.p.not_my_edit(rows)
        except OSError as e:
            QMessageBox.warning(self, tr('Not my edit'), tr("Couldn't take it off the list:\n{e}", e=e))
        self._fill_configs()

    def _cfg_compare_mine(self):
        r = self._cfg_current()
        if r:
            bk = cfg_editor.Backups(self.p._data_dir, r['mod'], r['rel'])
            self.compare_files(bk.master_path, r['path'], {'real': r['rel'], 'mine': tr('your copy'), 'winner': r['mod'],
                                                           'labels': (tr('Your copy'), tr('File now'))})

    def _cfg_show_all(self):
        self.cview.blockSignals(True)
        self.cview.setCurrentIndex(0)
        self.cview.blockSignals(False)
        self.cmods.setVisible(True)

    def _cfg_view(self, i):
        self.cmods.setVisible(i == 0)
        self._fill_configs()

    def _fill_cfg_files(self):
        cur = self.cmods.currentItem()
        mod = cur.data(0, MOD_ROLE) if cur is not None else None
        self._cfg_sel = mod
        projects = self.cview.currentIndex() == 1
        if projects:
            rows = self._cfg_projects()
        else:
            rows = getattr(self, '_cfg_groups', {}).get(mod, []) if mod else []
        data = self.p._data_dir
        keep_file = getattr(self, '_cfg_select_file', None)
        if not keep_file:
            cr = self._cfg_current()
            keep_file = cr['path'] if cr else None       # keep the selection when the list refreshes
        GREEN, ORANGE = QColor(60, 154, 74, 70), QColor(224, 123, 26, 80)
        with bulk(self.configs):
            t = self.configs
            t.clear()
            pick = None
            made = self._cfg_edits()
            edited, state = {}, {}
            for r in rows:
                if self._cfg_key(r) not in made:
                    continue
                bk = cfg_editor.Backups(data, r['mod'], r['rel'])
                idx = bk.mine()
                if not idx and bk.master() is None:
                    continue
                try:
                    if bk.master() is None and os.path.isfile(r['path']):   # edited before the plugin kept copies
                        bk.set_master(r['path'], r['mod'], r['rel'], when=idx[-1]['time'])
                    state[id(r)] = bk.master_state(r['path'])
                    if state[id(r)] == 'same' and (bk.master() or {}).get('found'):
                        state[id(r)] = 'found'
                except OSError:
                    state[id(r)] = 'none'
                edited[id(r)] = (bk.master() or idx[-1])['time']
            order = sorted(rows, key=lambda r: (r.get('section') != 'Settings', r['rel'].lower()))
            mine = sorted((r for r in order if id(r) in edited), key=lambda r: edited[id(r)], reverse=True)
            order = mine if projects else mine + [r for r in order if id(r) not in edited]      # last edited on top
            self._cfg_state = {os.path.normcase(r['path']): state[id(r)] for r in rows if id(r) in state}
            for r in order:
                when = edited.get(id(r))
                c = r.get('conflict')
                if c and c['wins']:
                    conf = tr('✓ wins over → ') + ', '.join(o for o, _ in c['over'])
                elif c:
                    conf = tr('✗ loses to → {to} ↗', to=c["to"][0])
                else:
                    conf = '—'
                aff = ', '.join(a for a, w in r['affects']) or '—'
                it = QTreeWidgetItem([r.get('name') or r['rel'].split('/')[-1], r.get('location', ''),
                                      r.get('type', ''), conf, aff, r['mod'], when or '—', '' if when else '—'])
                it.setData(0, MOD_ROLE, r)
                it.setToolTip(0, r['path'])
                it.setToolTip(1, r['path'])
                tip = '\n'.join(f'• {a}: {w}' for a, w in r['affects']) or tr('No link to another mod found.')
                if r.get('not_installed'):
                    tip += tr("\n\nAlso names {n} plugin(s) you don't have, e.g. ", n=len(r["not_installed"])) \
                           + ', '.join(r['not_installed'][:5])
                it.setToolTip(4, tip)
                if c:
                    it.setToolTip(3, (tr('This copy is the one the game uses. It replaces:\n') +
                                      '\n'.join(f'• {o}: {p_}' for o, p_ in c['over'])) if c['wins'] else
                                  tr("Not used: {to}'s copy replaces it:\n{to2}", to=c["to"][0], to2=c["to"][1])
                                  + tr('\n\nClick to jump to the winning file.'))
                    for col in range(8):
                        it.setBackground(col, QBrush(GREEN if c['wins'] else ORANGE))
                    f = QFont(it.font(3))
                    f.setUnderline(True)
                    it.setFont(3, f)
                    it.setForeground(3, QBrush(QColor('#7cc4ff' if not c['wins'] else '#9be59b')))
                if when:
                    set_chip(it, 7, COPY_CHIP[state[id(r)]])
                    it.setText(0, '✎ ' + it.text(0))
                    for col in ((0, 6, 7) if c else range(8)):      # a conflict keeps its own colour in between
                        it.setBackground(col, QBrush(EDITED_BLUE))
                    f = QFont(it.font(0))
                    f.setBold(True)
                    it.setFont(0, f)
                    note = (tr('This file was edited outside the plugin (last: {when})', when=when) if state[id(r)] == 'found' else
                            tr('You edited this file (last: {when})', when=when)) + tr(', so it\'s at the top, and in Current projects.')
                    it.setToolTip(0, f'{note}\n{r["path"]}')
                    it.setToolTip(6, note)
                t.addTopLevelItem(it)
                if keep_file and os.path.normcase(keep_file) in (os.path.normcase(r['rel']), os.path.normcase(r['path'])):
                    pick = it
            if pick is not None:
                self._cfg_select_file = None
                t.setCurrentItem(pick)
                t.scrollToItem(pick)
            elif t.currentItem() is None and t.topLevelItemCount():
                t.setCurrentItem(t.topLevelItem(0))
        self._cfg_buttons()

    def _cfg_current(self):
        it = self.configs.currentItem()
        r = it.data(0, MOD_ROLE) if it is not None else None
        return r if isinstance(r, dict) else None

    def _cfg_hover(self, item, col):
        r = item.data(0, MOD_ROLE) if item is not None else None
        link = col == 3 and isinstance(r, dict) and r.get('conflict')
        self.configs.viewport().setCursor(Qt.CursorShape.PointingHandCursor if link else Qt.CursorShape.ArrowCursor)

    def _cfg_mark_other(self, r):
        """Highlight the mod(s) on the other side of the selected file's conflict in the mod list."""
        t = self.cmods
        for it in getattr(self, '_cfg_marked', []):
            try:
                was = QBrush(EDITED_BLUE) if it.data(0, EDITED_ROLE) else None
                for col in range(t.columnCount()):
                    it.setData(col, Qt.ItemDataRole.BackgroundRole, was)
                f = QFont(it.font(1))
                f.setBold(it.data(1, Qt.ItemDataRole.UserRole + 77) or False)
                it.setFont(1, f)
                it.setToolTip(1, it.data(0, MOD_ROLE) + (tr('\nHas files you edited, so it\'s kept near the top') if was else ''))
            except RuntimeError:
                pass
        self._cfg_marked = []
        c = r.get('conflict') if r else None
        if not c:
            return
        others = [o for o, _ in c['over']] if c['wins'] else [c['to'][0]]
        col_ = QColor(224, 123, 26, 110) if c['wins'] else QColor(60, 154, 74, 120)
        for i in range(t.topLevelItemCount()):
            it = t.topLevelItem(i)
            if it.data(0, MOD_ROLE) in others:
                it.setData(1, Qt.ItemDataRole.UserRole + 77, it.font(1).bold())
                for col in range(t.columnCount()):
                    it.setBackground(col, QBrush(col_))
                f = QFont(it.font(1))
                f.setBold(True)
                it.setFont(1, f)
                it.setToolTip(1, f'{it.data(0, MOD_ROLE)}\n' + (tr('Its copy of {rel} loses to the selected file', rel=r["rel"])
                                                               if c['wins'] else
                                                               tr('Its copy of {rel} wins: the game uses that one', rel=r["rel"])))
                self._cfg_marked.append(it)
                if len(self._cfg_marked) == 1:
                    t.scrollToItem(it)

    def _cfg_buttons(self):
        r = self._cfg_current()
        self._cfg_mark_other(r)
        self.cf_edit.setEnabled(bool(r))
        self.cf_open.setEnabled(bool(r))
        self.cf_cmp.setEnabled(bool(r and r.get('conflict')))
        for b in (self.cf_back, self.cf_mine, self.cf_cmpm, self.cf_notm):
            b.setVisible(self.cview.currentIndex() == 1)
        st = getattr(self, '_cfg_state', {}).get(os.path.normcase(r['path'])) if r else None
        self.cf_back.setEnabled(bool(self._cfg_picked(('changed', 'missing'))))
        self.cf_mine.setEnabled(bool(self._cfg_picked(('changed',))))
        self.cf_cmpm.setEnabled(st == 'changed')
        self.cf_notm.setEnabled(bool(self._cfg_picked(('found',))))
        self.cf_edit.setEnabled(bool(r) and st != 'missing')

    def _cfg_double(self, item, col):
        if col == 3:
            return self._cfg_clicked(item, col)
        self._edit_item(item)

    def _cfg_clicked(self, item, col):
        """Click the Conflict cell: jump to the other half of the pair."""
        if col != 3:
            return
        r = item.data(0, MOD_ROLE)
        c = r.get('conflict') if isinstance(r, dict) else None
        if not c:
            return
        other = c['over'][0][0] if c['wins'] else c['to'][0]
        self.cgroup.grp.button(0).setChecked(True)
        self.csearch.blockSignals(True)
        self.csearch.clear()
        self.csearch.blockSignals(False)
        self._cfg_show_all()
        self._cfg_sel = other
        self._cfg_select_file = r['rel']
        self._fill_configs()

    def _cfg_compare(self):
        r = self._cfg_current()
        c = r.get('conflict') if r else None
        if not c:
            return
        if c['wins']:
            other_mod, other_path = c['over'][0]
            w = {'real': r['rel'], 'mine': other_mod, 'winner': r['mod']}
            self.compare_files(other_path, r['path'], w)
        else:
            w = {'real': r['rel'], 'mine': r['mod'], 'winner': c['to'][0]}
            self.compare_files(r['path'], c['to'][1], w)

    def show_configs_for(self, mod):
        self.cgroup.grp.button(0).setChecked(True)
        self.csearch.blockSignals(True)
        self.csearch.clear()
        self.csearch.blockSignals(False)
        self._cfg_show_all()
        self._cfg_sel = self._cfg_want = mod
        self.tabs.setCurrentIndex(self.TAB_CONFIGS)
        self._fill_configs(build=True)

    def open_edited(self, mod, rel):
        self._cfg_want = mod
        self._cfg_select_file = rel or None
        self.show_configs_for(mod)
        path = os.path.normpath(os.path.join(self.p._org.modsPath(), mod, *rel.split('/'))) if rel else ''
        if path and os.path.isfile(path):
            QTimer.singleShot(0, lambda: self._edit_path(path))
        elif rel:                                       # gone from the mod: Current projects can put it back
            self.cview.setCurrentIndex(1)

    def _edit_item(self, item):
        r = item.data(0, MOD_ROLE) if item is not None else None
        if isinstance(r, dict) and 'rel' in r and os.path.isfile(r['path']):
            self.open_editor(r['path'], r['mod'], r['rel'], r['affects'])

    def _edit_path(self, path):
        if not path or not os.path.isfile(path) or not path.lower().endswith(engine.CONFIG_EXTS):
            return
        mods = os.path.normcase(self.p._org.modsPath())
        np_ = os.path.normcase(path)
        mod, rel = 'Overwrite', os.path.basename(path)
        if np_.startswith(mods + os.sep):
            parts = os.path.relpath(path, self.p._org.modsPath()).replace('\\', '/').split('/')
            mod, rel = parts[0], '/'.join(parts[1:])
        aff = next((r['affects'] for r in self.p._config_rows if os.path.normcase(r['path']) == np_), [])
        self.open_editor(path, mod, rel, aff)

    def open_editor(self, path, mod, rel, affects=()):
        dlg = cfg_editor.EditorDialog(self, path, mod, rel, self.p._data_dir, affects, self.p._history)
        dlg.exec()
        self.p.refresh_edited([mod])
        if self.tabs.currentIndex() == self.TAB_CONFIGS:
            self._fill_configs()

    def _open_path(self, p, folder=False):
        if not p:
            return
        p = p.split(' → ')[0]
        if folder or not os.path.exists(p) or os.path.isfile(p):
            p = p if os.path.isdir(p) else os.path.dirname(p)
        while p and not os.path.exists(p):
            p = os.path.dirname(p)
        if p and hasattr(os, 'startfile'):
            os.startfile(p)

    def mark_mod(self, mod, state):
        """Highlight the rows of a mod being reinstalled ('busy'), just changed ('done'), or clear (None)."""
        self._marked = (mod, state) if state else None
        self._apply_mark()
        if state == 'busy':
            from PyQt6.QtWidgets import QApplication as _QA
            _QA.processEvents()

    def _apply_mark(self):
        m = getattr(self, '_marked', None)
        for t in (self.fmods, self.agroups, self.pmods, self.kmods, getattr(self, 'cmods', None)):
            if t is None:
                continue
            for it, path in _walk_items(t):
                d = it.data(0, MOD_ROLE)
                name = d if isinstance(d, str) else (d.get('installer') if isinstance(d, dict) else None)
                is_mod_row = isinstance(d, str) and it.data(0, GROUP_ROLE) is None
                if not m or name != m[0] or not is_mod_row:
                    if it.data(0, Qt.ItemDataRole.UserRole + 9):
                        old = it.data(0, Qt.ItemDataRole.UserRole + 11) or []
                        for c in range(t.columnCount()):
                            if c < len(old) and old[c] is not None:
                                it.setBackground(c, old[c])
                            else:
                                it.setData(c, Qt.ItemDataRole.BackgroundRole, None)
                        it.setData(0, Qt.ItemDataRole.UserRole + 9, None)
                        it.setToolTip(0, it.data(0, Qt.ItemDataRole.UserRole + 10) or '')
                    continue
                col = QColor(74, 144, 217, 110) if m[1] == 'busy' else QColor(60, 154, 74, 90)
                if not it.data(0, Qt.ItemDataRole.UserRole + 9):
                    it.setData(0, Qt.ItemDataRole.UserRole + 11,
                               [it.data(c, Qt.ItemDataRole.BackgroundRole) for c in range(t.columnCount())])
                for c in range(t.columnCount()):
                    it.setBackground(c, QBrush(col))
                if not it.data(0, Qt.ItemDataRole.UserRole + 9):
                    it.setData(0, Qt.ItemDataRole.UserRole + 10, it.toolTip(0))
                it.setData(0, Qt.ItemDataRole.UserRole + 9, True)
                it.setToolTip(0, tr('⏳ Reinstalling now…') if m[1] == 'busy' else tr('✓ Just changed'))
                if t.isVisible() and m[1] == 'busy':
                    t.scrollToItem(it)

    def show_scanning(self, on):
        self._scanning_note = on
        if on:
            self.status.setText(tr('⏳ Scanning in the background… (MO2 stays usable)'))
            self.progress.setRange(0, 0)                      # busy until the first count arrives
            self.progress.show()
            self._prog_timer.start(200)
        else:
            self._tick_progress()

    def _tick_progress(self):
        """Progress bar for background work: the scan, saving earlier choices, the contents check."""
        busy = self.p.scanning() or getattr(self.p, '_resolving', False) or getattr(self.p, '_detecting', False)
        if not busy:
            self._prog_timer.stop()
            self.progress.hide()
            return
        if not self.progress.isVisible():
            self.progress.show()
            self._prog_timer.start(200)
        pr = getattr(self.p._scanner, 'progress', None)
        if not pr or not pr[1]:
            self.progress.setRange(0, 0)
            return
        done, total, what, mod = pr
        self.progress.setRange(0, total)
        self.progress.setValue(min(done, total))
        self.progress.setFormat(f'{what}: {done}/{total}')
        self.progress.setToolTip(tr('{what}: {done} of {total}', what=what, done=done, total=total) + (tr('\nNow: {mod}', mod=mod) if mod else ''))
        self.status.setText(tr('⏳ {what} in the background… (MO2 stays usable)', what=what))

    # ------------------------------------------------------------- refresh / ignore
    def refresh(self, rescan=False):
        if rescan:
            self._overrides_done = False

            def done(todo):
                self.p._known_todo = todo
            self.p._rescan_async(done, full=True)          # refreshes this window again when finished
            return
        gen = getattr(self.p, '_gen', 0)
        if gen != getattr(self, '_seen_gen', None):
            self._seen_gen = gen
            self._overrides_done = False
        self._stale = {self.TAB_FOMODS, self.TAB_ALL, self.TAB_PREFS, self.TAB_CHECKS, self.TAB_CONFIGS, self.TAB_LOAD, self.TAB_UPDATES, self.TAB_FORMS}
        if gen != getattr(self, '_cfg_gen', None):
            self._cfg_built = False
        todo = [r for r in self.p._rows if r['status'] == engine.STATUS_TODO]
        # tab titles from counts (cheap); the tables themselves are built when you open a tab
        mods = set(getattr(self.p._scanner, 'fomods', {}) or {}) | {r['installer'] for r in self._patch_rows()}
        n_need = len({r['installer'] for r in todo})
        self.tabs.setTabText(self.TAB_FOMODS, tr('FOMODs ({n})', n=len(mods)) + (tr(' · {n_need} need patch', n_need=n_need) if n_need else ''))
        n = sum(len(g) for g in (getattr(self.p._scanner, 'prefs', {}) or {}).values())
        self.tabs.setTabText(self.TAB_PREFS, tr('Preferences ({n})', n=n))
        bad = sum(not r['ok'] for r in self.p._check_rows)
        self.tabs.setTabText(self.TAB_CHECKS, tr('Mod checks') + (f' ({bad} ⚠)' if bad else ''))
        cur = self.tabs.currentIndex()
        if cur in self._stale:
            self._fill_tab(cur)
        if self.TAB_LOAD in self._stale:                 # its title shows problems, so it's checked right away
            self.load_scan()
        self._apply_mark()
        upd = tr('Updated {results_time}', results_time=self.p._results_time) if self.p._results_time else tr('Not scanned yet')
        if self.p.scanning():
            self.status.setText(tr('⏳ Updating in the background… (showing results from {results_time})', results_time=self.p._results_time or "—"))
        else:
            nn = sum(r['status'] == engine.STATUS_UNNEEDED for r in self.p._rows)
            self.status.setText(tr('{upd} · {n} need patch · ', upd=upd, n=len(todo)) + (tr('{nn} not needed · ', nn=nn) if nn else '') +
                                tr('{n} not needed yet', n=sum(r["status"] == engine.STATUS_WAIT for r in self.p._rows)))
        self._why_done()
        if self.tabs.currentIndex() == self.TAB_HIST:
            self._fill_history()

    def _ignore(self):
        tab = self.tabs.currentIndex()
        if tab == self.TAB_FOMODS:
            self._skip_from(self.fopts)
        elif tab == self.TAB_ALL:
            self._skip_from(self.all)
        else:
            QMessageBox.information(self, 'Fomod & Config Manager', tr('Select patch options on the FOMODs or '
                                       'All patch options tab first.'))

    def _ignore_keys(self, keys):
        keys = {k for k in keys if isinstance(k, tuple)}
        if not keys:
            return
        reason, ok = QInputDialog.getText(self, 'Fomod & Config Manager', tr('Reason (shown in history):'))
        if not ok:
            return
        for inst, group, opt in keys:
            self.p._store.add_ignore(inst, opt, reason or 'ignored')
        self.p._history.add(tr('Ignored'), [f'{i} · "{o}" — {reason or tr("ignored")}' for i, g, o in sorted(keys)])
        self.refresh(rescan=True)


def createPlugins():
    return [PatchWatch(), PatchWatchInstaller()]


# ============================================================================ conflicts window
class ConflictsDialog(QDialog):
    """Every file of one preference choice, every mod's copy in priority order, and the one that loads.
    Resolve: make yours win (moves the mod), hide another copy (MO2 .mohidden, undoable) or mark it expected."""

    def __init__(self, tool_dlg, mod, g):
        super().__init__(tool_dlg)
        self.d, self.p, self.mod, self.g = tool_dlg, tool_dlg.p, mod, g
        self.sc = self.p._scanner
        self.mods_path = self.p._org.modsPath()
        self.setWindowTitle(tr('Conflicts — {mod}: {group}', mod=mod, group=g["group"]))
        self.resize(1050, 620)
        QTimer.singleShot(0, lambda: wrap_tips(self))
        l = QVBoxLayout(self)
        picked = ', '.join(g['picked']) or '?'
        self.head = QLabel()
        self.head.setWordWrap(True)
        l.addWidget(self.head)
        self.only = QCheckBox(tr('Only files another mod also has'))
        self.only.setToolTip(tr('Hide the files no other mod touches'))
        self.only.setChecked(True)
        self.only.toggled.connect(lambda _: self.fill())
        l.addWidget(self.only)
        self.tree = make_tree([tr('File / copy'), tr('Mod'), tr('Priority'), tr('Status')], stretch=(0, 1), name='conflicts')
        self.tree.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tree.currentItemChanged.connect(lambda c, p_: self.buttons())
        self.tree.itemDoubleClicked.connect(lambda it, c: self._edit(self._cur_copy()))
        l.addWidget(self.tree, 1)
        self.note = QLabel()
        self.note.setWordWrap(True)

        def btn(text, tip, fn):
            b = QPushButton(text)
            b.setToolTip(tip)
            b.clicked.connect(fn)
            return b
        self.b_win = btn(tr('Make mine win'), tr('Move {mod} just after the mod that wins this file, so your copy loads. Shows the move first.', mod=mod), self.make_mine_win)
        self.b_hide = btn(tr('Hide this copy'), tr('Hide the selected copy the way MO2 does (renamed to .mohidden). '
                             'Undo with Unhide.'), self.toggle_hide)
        self.b_exp = btn(tr('Expected: stop flagging'), tr('This file is meant to be replaced: stop counting it as overridden '
                            '(saved; click again to undo)'), self.toggle_expected)
        self.b_edit_mine = btn(tr('Edit yours'), tr('Edit your copy in the config editor (backed up first). Text files only.'),
                               lambda: self._edit(self._copy_of(self.mod)))
        self.b_edit_win = btn(tr('Edit winner'), tr('Edit the copy that loads in the config editor (backed up first). '
                                 'Text files only.'), lambda: self._edit(self._winner()))
        self.b_cmp = btn(tr('Compare'), tr('Your copy and the selected (or winning) copy side by side'), self.compare)
        self.b_ext = btn(tr('Open in external program'), tr('Open the selected copy in the program set in the Paths tab '
                            '(or the Windows default app). Backed up first.'), self.external)
        self.b_folder = btn(tr('Open folder'), tr('Open the selected copy\'s folder in Explorer'),
                            lambda: self._cur_copy() and self.d._open_path(self._cur_copy()['path'], folder=True))
        close = btn(tr('Close'), tr('Close this window'), self.accept)
        r1 = QHBoxLayout()
        r1.addWidget(QLabel(tr('Resolve:')))
        for b in (self.b_win, self.b_hide, self.b_exp):
            r1.addWidget(b)
        r1.addStretch(1)
        r2 = QHBoxLayout()
        r2.addWidget(QLabel(tr('File:')))
        for b in (self.b_edit_mine, self.b_edit_win, self.b_cmp, self.b_ext, self.b_folder):
            r2.addWidget(b)
        r2.addStretch(1)
        r2.addWidget(close)
        l.addWidget(self.note)
        l.addLayout(r1)
        l.addLayout(r2)
        self.head.setText(tr('<b>{mod}</b> · {step} → {group} · your pick: <b>{picked}</b><br>Each file lists every mod that has a '
                             'copy, lowest priority first. The <span style="color:#3c9a4a"><b>last one loads</b></span> in game.', mod=html.escape(mod), step=html.escape(g["step"]), group=html.escape(g["group"]), picked=html.escape(picked)))
        self.fill()

    # ---- data
    def _files(self):
        fs = list(self.g.get('all_files') or [])
        if not fs:
            fs = sorted({w['file'] for w in self.g.get('winners') or []})
        return fs

    def fill(self, keep=None):
        self.sc.check_overrides()             # cheap when nothing changed; picks up moves / hides
        with bulk(self.tree):
            t = self.tree
            t.clear()
            n_conf = 0
            sel = None
            for f in self._files():
                cps = self.sc.copies(f, self.mods_path)
                live = [c for c in cps if not c['hidden']]
                if self.only.isChecked() and len(cps) < 2:
                    continue
                win = live[-1] if live else None
                flagged = self.sc.is_flagged(self.mod, f)
                mine_wins = bool(win and win['mod'] == self.mod)
                if not mine_wins and len(live) > 1:
                    n_conf += 1
                top = QTreeWidgetItem([self.sc.real_case(self.mod, f), '', '',
                                       tr('yours loads') if mine_wins else
                                       (tr('{mod} wins', mod=win["mod"]) + (tr(' (expected)') if flagged else '') if win else tr('hidden'))])
                top.setData(0, MOD_ROLE, {'file': f})
                top.setForeground(3, QBrush(QColor('#3c9a4a' if mine_wins else '#888888' if flagged else '#e07b1a')))
                for c in cps:
                    st = (tr('hidden') if c['hidden'] else tr('loads ✓') if c is win else tr('loses'))
                    ch = QTreeWidgetItem([('★ ' if c['mod'] == self.mod else '') + c['real'], c['mod'],
                                          str(c['prio'] + 1), st])
                    ch.setData(0, MOD_ROLE, {'file': f, 'copy': c})
                    ch.setToolTip(0, c['path'])
                    col = '#888888' if c['hidden'] else '#3c9a4a' if c is win else '#e07b1a'
                    ch.setForeground(3, QBrush(QColor(col)))
                    top.addChild(ch)
                    if keep and keep == (f, c['mod']):
                        sel = ch
                t.addTopLevelItem(top)
                top.setExpanded(True)
            if t.topLevelItemCount() == 0:
                e = QTreeWidgetItem([tr('No other mod has a copy of these files.') if self.only.isChecked()
                                     else tr('No files found for this choice.')])
                e.setFlags(Qt.ItemFlag.NoItemFlags)
                t.addTopLevelItem(e)
                e.setFirstColumnSpanned(True)
            if sel is not None:
                t.setCurrentItem(sel)
            elif t.topLevelItem(0) is not None and t.topLevelItem(0).childCount():
                t.setCurrentItem(t.topLevelItem(0).child(0))
        self.note.setText(tr("{n_conf} file{s} where another mod's copy loads instead of yours.", n_conf=n_conf, s="s" * (n_conf != 1))
                          if n_conf else tr('Your copies load for every file shown.'))
        self.buttons()

    def _cur(self):
        it = self.tree.currentItem()
        d = it.data(0, MOD_ROLE) if it is not None else None
        return d if isinstance(d, dict) else None

    def _cur_copy(self):
        d = self._cur()
        if not d:
            return None
        if d.get('copy'):
            return d['copy']
        return self._winner()

    def _copies(self):
        d = self._cur()
        return self.sc.copies(d['file'], self.mods_path) if d else []

    def _winner(self):
        live = [c for c in self._copies() if not c['hidden']]
        return live[-1] if live else None

    def _copy_of(self, mod):
        return next((c for c in self._copies() if c['mod'] == mod and not c['hidden']), None)

    def buttons(self):
        d, c, w = self._cur(), self._cur_copy(), self._winner()
        mine = self._copy_of(self.mod)
        text = bool(c and c['path'].lower().endswith(engine.CONFIG_EXTS))
        self.b_win.setEnabled(bool(w and mine and w['mod'] != self.mod))
        self.b_hide.setEnabled(bool(d and d.get('copy') and d['copy']['mod'] != self.mod))
        self.b_hide.setText(tr('Unhide this copy') if d and d.get('copy') and d['copy']['hidden'] else tr('Hide this copy'))
        fl = bool(d and self.sc.is_flagged(self.mod, d['file']))
        self.b_exp.setEnabled(bool(d))
        self.b_exp.setText(tr('Expected: flag it again') if fl else tr('Expected: stop flagging'))
        self.b_edit_mine.setEnabled(bool(mine and mine['path'].lower().endswith(engine.CONFIG_EXTS)))
        self.b_edit_win.setEnabled(bool(w and w['path'].lower().endswith(engine.CONFIG_EXTS)))
        self.b_cmp.setEnabled(bool(mine and c and c['path'] != mine['path']) or bool(mine and w and w is not mine
                                                                                        and w['mod'] != self.mod))
        self.b_ext.setEnabled(bool(c))
        self.b_folder.setEnabled(bool(c))
        _ = text

    # ---- actions
    # NOTE: Moves your mod below the other one in MO2's list, so you can see and undo it there.
    # More: docs/how-it-was-made/preferences.md#changing-the-winner
    def make_mine_win(self):
        w, mine = self._winner(), self._copy_of(self.mod)
        if not (w and mine) or w['mod'] == self.mod:
            return
        ml = self.p._org.modList()
        try:
            cur, target = ml.priority(self.mod), ml.priority(w['mod'])
        except Exception:
            cur, target = mine['prio'], w['prio']
        f = self.sc.real_case(self.mod, self._cur()['file'])
        others = [c['mod'] for c in self._copies() if not c['hidden'] and c['prio'] > mine['prio']
                  and c['mod'] != w['mod']]
        r = QMessageBox.question(
            self, tr('Make mine win'),
            tr('Move "{mod}" from priority {cur} to {target}, just after "{mod2}".\n\nThen your copy of {f} loads. The '
               'mods in between move up one place.\n', mod=self.mod, cur=cur, target=target, mod2=w["mod"], f=f)
            + (tr('\nOther mods with this file between them: {others}', others=", ".join(others)) if others else '')
            + tr('\n\nThis can change which copy wins for other files too. Move it?'),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if r != QMessageBox.StandardButton.Yes:
            return
        try:
            ok = ml.setPriority(self.mod, target)
        except Exception as e:
            ok, err = False, str(e)
        else:
            err = ''
        if ok is False:
            QMessageBox.warning(self, tr('Make mine win'), tr("MO2 didn't move the mod. {err}", err=err))
            return
        engine.act('write', os.path.join(self.p._org.profilePath(), 'modlist.txt'),
                   f'Moved {self.mod} from priority {cur} to {target} (after {w["mod"]})')
        self.p._history.add(tr('Made a preference win a file conflict'),
                            [tr('{mod}: priority {cur} → {target}, now loads after {mod2}', mod=self.mod, cur=cur, target=target, mod2=w["mod"]),
                             tr('File: {f}', f=f), tr('To undo: move {mod} back to priority {cur}', mod=self.mod, cur=cur)])
        self._rescan_then_fill((self._cur()['file'], self.mod))

    def _rescan_then_fill(self, keep):
        """MO2's mod order / files changed: rescan in the background, then redraw (if still open)."""
        self.note.setText(tr('⏳ Updating…'))

        def done(_=None):
            if self.isVisible():
                self.fill(keep=keep)
        self.p._rescan_async(then=done, full=True)

    # NOTE: Hides a copy the way MO2 does it, by adding .mohidden to the name. Click again to undo.
    # More: docs/how-it-was-made/preferences.md#changing-the-winner
    def toggle_hide(self):
        d = self._cur()
        if not d or not d.get('copy') or d['copy']['mod'] == self.mod:
            return
        c = d['copy']
        src = c['path']
        dst = src[:-len('.mohidden')] if c['hidden'] else src + '.mohidden'
        verb = tr('Unhide') if c['hidden'] else tr('Hide')
        if os.path.exists(dst):
            QMessageBox.warning(self, verb, tr("Can't {verb}: this already exists:\n{dst}", verb=verb.lower(), dst=dst))
            return
        if not c['hidden']:
            r = QMessageBox.question(self, tr('Hide this copy'),
                                     tr('Hide {mod}\'s copy of\n{file}\n\nIt is renamed to .mohidden, the way MO2\'s own "Hide" does, so the game '
                                        "doesn't see it. Unhide puts it back.", mod=c["mod"], file=d["file"]),
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if r != QMessageBox.StandardButton.Yes:
                return
        try:
            os.rename(src, dst)
        except OSError as e:
            QMessageBox.warning(self, verb, tr("Couldn't {verb} it:\n{e}", verb=verb.lower(), e=e))
            return
        engine.act('rename', src, f'{verb} → {os.path.basename(dst)}')
        self.p._history.add(tr('{verb} a conflicting file', verb=verb), [f'{c["mod"]}: {c["real"]} → {os.path.basename(dst)}',
                                                           tr('(for {mod}: {group})', mod=self.mod, group=self.g["group"])])
        self.p._scanner.forget(c['mod'])
        try:
            self.p._org.refresh(True)
        except Exception:
            pass
        self.fill(keep=(d['file'], c['mod']))
        self._rescan_then_fill((d['file'], c['mod']))

    # NOTE: For replacements you're fine with: they stop showing up as a problem.
    # More: docs/how-it-was-made/preferences.md#which-copy-does-the-game-load
    def toggle_expected(self):
        d = self._cur()
        if not d:
            return
        on = not self.sc.is_flagged(self.mod, d['file'])
        self.sc.flag_expected(self.mod, d['file'], on)
        self.p._history.add(tr('Marked a replaced file as expected') if on else tr('Flagging a replaced file again'),
                            [f'{self.mod}: {self.sc.real_case(self.mod, d["file"])}'])
        self.fill(keep=(d['file'], (d.get('copy') or {}).get('mod')))

    def _edit(self, c):
        if not c:
            return
        if not c['path'].lower().endswith(engine.CONFIG_EXTS):
            QMessageBox.information(self, tr('Edit'), tr('Not a text file. Use "Open in external program" '
                                       '(set a program like NifSkope in the Paths tab) or Compare.'))
            return
        self.d._edit_path(c['path'])
        self.fill(keep=(self._cur() or {}).get('file') and ((self._cur() or {})['file'], c['mod']))

    def compare(self):
        mine, c = self._copy_of(self.mod), self._cur_copy()
        if c is None or (mine and c['path'] == mine['path']):
            c = self._winner()
        if not mine or not c:
            return
        self.d.compare_files(mine['path'], c['path'], {'real': c['real'], 'mine': self.mod, 'winner': c['mod']})

    def external(self):
        c = self._cur_copy()
        if c:
            self.p.open_external(c['path'], self)
