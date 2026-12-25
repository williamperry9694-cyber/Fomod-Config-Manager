"""Catches crashes of MO2 that this plugin causes. An ordinary error ends up in crashlog.py; a crash closes MO2 before
anything can be written, so this works in two halves:

- while MO2 runs, one small file is kept: what you clicked in this plugin, and (written by Python itself, at the moment of
  the crash) which code was running
- at the next start that file is read. If MO2 crashed and it points at this plugin, a message says so.

Crashes that point somewhere else are ignored: no message, nothing saved. MO2's own crash file is only looked at by name
and date, never opened or sent."""
import datetime
import faulthandler
import html
import os
import re
import time

from PyQt6.QtCore import QCoreApplication, QObject, Qt
from PyQt6.QtWidgets import QAbstractButton, QDialog, QHBoxLayout, QLabel, QPlainTextEdit, QPushButton, QVBoxLayout

from . import crashlog
from . import lang
from .lang import tr

HERE = os.path.basename(os.path.dirname(os.path.abspath(__file__)))
SOON = 5                        # seconds: a crash this soon after a click in this plugin is probably from that click
BIG = 1 << 20
PART = r'[\\/]+'
CLOSED, STEP = '# closed normally', '# step '
HEAD = re.compile(r'^(?:Windows fatal exception|Fatal Python error): (.+)$', re.M)
HARMLESS = re.compile(r'^code 0x(?!c0000)', re.I)       # Windows uses these for ordinary messages between programs
_state = {'fd': None, 'path': '', 'mine': False, 'quit': False}


# ------------------------------------------------------------------- while MO2 runs
def _write(line):
    if _state['fd'] is not None:
        try:
            os.write(_state['fd'], (line + '\n').encode('utf-8', 'replace'))
        except OSError:
            pass


# NOTE: Writes each click down at once. After a crash it would be too late.
# More: docs/how-it-was-made/storage.md#when-it-crashes-mod-organizer
def step(text):
    """Remember what was just clicked. Written straight away, so a crash can't lose it."""
    _write(f'{STEP}{time.time():.1f} {" ".join(lang.english(str(text)).split())[:200]}')
    try:
        if _state['mine'] and os.fstat(_state['fd']).st_size > BIG:
            faulthandler.disable()                  # something keeps writing to it: enough
            _state['mine'] = False
    except OSError:
        pass


class _Watch(QObject):
    def pressed(self):
        b = self.sender()
        if b is not None:
            where = b.property('crash_window') or 'the window'
            step(f'Clicked "{b.property("crash_name") or b.text().replace("&&", "&") or b.toolTip()[:60] or "a button"}" {"on" if "bar" in where else "in"} {where}')


_watch = _Watch()


def watch(widget, where, name=None):
    """Remember clicks on this button, or on every button in this window."""
    for b in [widget] if isinstance(widget, QAbstractButton) else widget.findChildren(QAbstractButton):
        if not b.property('crash_window'):
            b.setProperty('crash_window', where)
            if name:
                b.setProperty('crash_name', name)
            b.pressed.connect(_watch.pressed)


def _closed():
    _write(CLOSED)


# NOTE: Lets Python itself write down what was running, at the very moment of a crash.
# More: docs/how-it-was-made/storage.md#when-it-crashes-mod-organizer
def start(folder, inst):
    """Begin a new record. The old one is gone after this, so read it with last_crash() first."""
    stop()
    _state['path'] = os.path.join(folder, f'crash record - {inst}.txt')
    try:
        os.makedirs(folder, exist_ok=True)
        _state['fd'] = os.open(_state['path'], os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_APPEND | getattr(os, 'O_BINARY', 0))
        _write(f'# started {time.time():.1f}\n# If MO2 crashes, this shows what it was doing. Read at the next start, then started over.')
        if not faulthandler.is_enabled():           # another plugin may be using it already: leave that alone
            faulthandler.enable(_state['fd'], all_threads=False)
            _state['mine'] = True
        if not _state['quit'] and QCoreApplication.instance() is not None:
            QCoreApplication.instance().aboutToQuit.connect(_closed)
            _state['quit'] = True
    except (OSError, ValueError, RuntimeError):
        stop()


def stop(remove=False):
    if _state['mine']:
        faulthandler.disable()
        _state['mine'] = False
    if _state['fd'] is not None:
        _closed()
        os.close(_state['fd'])
        _state['fd'] = None
    if remove and _state['path']:
        try:
            os.remove(_state['path'])
        except OSError:
            pass


def path():
    return _state['path']


# ------------------------------------------------------------------- at the next start
def _newest_dump(folder, since):
    """(time, path) of the crash file MO2 saved after this moment, or None."""
    try:
        got = [(os.path.getmtime(p), p) for p in (os.path.join(folder, x) for x in os.listdir(folder)) if p.lower().endswith('.dmp')]
    except OSError:
        return None
    got = [g for g in got if g[0] >= since]
    return max(got) if got else None


# NOTE: Was it this plugin? Only if its code was running, or MO2 crashed right after a click in it.
# More: docs/how-it-was-made/storage.md#when-it-crashes-mod-organizer
def judge(text, written, dump):
    """What a record says: None if MO2 didn't crash or it doesn't point at this plugin. text = the record,
    written = when it was last changed, dump = (time, path) of MO2's crash file or None."""
    heads = [m for m in HEAD.finditer(text) if not HARMLESS.match(m[1])]
    tail = text[heads[-1].start():] if heads else ''
    if STEP in tail:                                # you went on clicking after it, so that wasn't the crash
        tail = ''
    if not dump and (not tail or CLOSED in text):
        return None
    when = dump[0] if dump else written
    steps = [(float(m[1]), m[2]) for m in re.finditer(r'(?m)^' + re.escape(STEP) + r'([\d.]+) (.*)$', text)]
    recent = [s for s in steps if s[0] <= when + 1][-6:]
    # the code that was running, newest first. Python's and Qt's own files say nothing about whose code it was
    m = re.search(r'(?ms)^(?:Current thread|Stack) .*?$(.*?)(?=^\S|\Z)', tail)
    frames = re.findall(r'File "([^"]+)", line (\d+) in (.+)', m[1]) if m else []
    plugins = [f for f in frames if re.search(r'[\\/]plugins[\\/](?!plugin_python[\\/])', f[0], re.I) or _ours(f[0])]
    if plugins:
        if not _ours(plugins[0][0]):
            return None                             # another plugin's code
        file, line, func = plugins[0]
        at = f'{re.split(PART, file)[-1]}, line {line} ({func.strip()})'
    elif recent and 0 <= when - recent[-1][0] + 1 <= SOON + 1:
        at = ''
    else:
        return None
    return {'when': when, 'kind': heads[-1][1].strip() if tail else 'unknown', 'at': at, 'steps': recent,
            'record': tail.strip(), 'dump': dump[1] if dump else ''}


def _ours(file):
    return HERE.lower() in [x.lower() for x in re.split(PART, file)[:-1]]


# NOTE: At the next start: reads what was written down, and says something only if it points here.
# More: docs/how-it-was-made/storage.md#when-it-crashes-mod-organizer
def last_crash(folder, inst, dumps):
    """Did MO2 crash last time because of this plugin? Then what's known about it, else None."""
    if _state['fd'] is not None:
        return None                                 # MO2 restarted itself without closing
    p = os.path.join(folder, f'crash record - {inst}.txt')
    try:
        written = os.path.getmtime(p)
        with open(p, encoding='utf-8', errors='replace') as f:
            text = f.read(BIG * 4)
        began = float(re.search(r'^# started ([\d.]+)', text)[1])
    except (OSError, TypeError, ValueError):
        return None
    got = judge(text, written, _newest_dump(dumps, began))
    if got:
        crashlog.log('MO2 crashed, probably because of this plugin', details(got), just_now=False, before=[])
    return got


def details(c):
    t = lambda x: datetime.datetime.fromtimestamp(x).strftime('%H:%M:%S')
    out = [f'Crashed at: {datetime.datetime.fromtimestamp(c["when"]):%Y-%m-%d %H:%M:%S}', f'Kind of crash: {c["kind"]}',
           f'In this plugin\'s code: {c["at"] or "unknown (it crashed right after a click in this plugin)"}']
    if c['steps']:
        out += ['Your last clicks in this plugin:'] + [f'  {t(a)} {b}' for a, b in c['steps']]
    if c['dump']:
        out.append(f'MO2\'s own crash file: {os.path.basename(c["dump"])}')
    if c['record']:
        out += ['', c['record'][:3000]]
    return crashlog.clean_paths('\n'.join(out))


class CrashDialog(QDialog):
    """"MO2 crashed last time": what's known, and what you can do with it."""

    def __init__(self, tool, crash, parent=None):
        super().__init__(parent)
        self.tool, self.crash = tool, crash
        self.setWindowTitle('Fomod & Config Manager')
        from . import entry
        self.setWindowIcon(entry.icon())
        lay = QVBoxLayout(self)
        lay.setSpacing(10)
        lay.setContentsMargins(16, 14, 16, 14)
        when = datetime.datetime.fromtimestamp(crash['when'])
        e = lambda x: html.escape(crashlog.clean_paths(x))
        rows = [(tr('Probably from'), tr('this plugin, Fomod &amp; Config Manager'))]
        if crash['steps']:
            rows.append((tr('Your last click'), e(crash['steps'][-1][1].replace('Clicked ', '', 1))))
        if crash['at']:
            rows.append((tr('In the code'), e(crash['at'])))
        t = QLabel(tr('<p style="font-size:14px"><b>Mod Organizer crashed last time</b> &nbsp;<span '
                      'style="color:#8a8a8a">{when:%b} {day}, {when:%H:%M}</span></p><table cellspacing="0" cellpadding="3">', when=when, day=when.day)
                   + ''.join(f'<tr><td style="color:#8a8a8a">{a}&nbsp;&nbsp;</td><td>{b}</td></tr>' for a, b in rows) + tr('</table>'
                      '<p>Reporting it helps to get it fixed. You see the whole report on GitHub before you send it.</p>'))
        t.setTextFormat(Qt.TextFormat.RichText)
        t.setWordWrap(True)
        t.setMinimumWidth(460)
        lay.addWidget(t)
        self.box = QPlainTextEdit(details(crash))
        self.box.setReadOnly(True)
        self.box.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.box.setMinimumHeight(200)
        self.box.hide()
        lay.addWidget(self.box)
        row = QHBoxLayout()
        self.b_report = QPushButton(tr('Report it…'))
        self.b_report.setDefault(True)
        self.b_report.clicked.connect(self._report)
        self.b_more = QPushButton(tr('Show details'))
        self.b_more.clicked.connect(self._more)
        b_dir = QPushButton(tr('Open crash folder'))
        b_dir.setToolTip(tr('MO2\'s own crash file is in there. It isn\'t sent with the report: it can hold private things.'))
        b_dir.setVisible(bool(crash['dump']))
        b_dir.clicked.connect(self._folder)
        b_no = QPushButton(tr('Dismiss'))
        b_no.setToolTip(tr('It stays in the plugin\'s crash log'))
        b_no.clicked.connect(self.close)
        for b in (self.b_report, self.b_more, b_dir):
            row.addWidget(b)
        row.addStretch()
        row.addWidget(b_no)
        lay.addLayout(row)
        self.note = QLabel()
        self.note.setStyleSheet('color: #8a8a8a')
        self.note.hide()
        lay.addWidget(self.note)

    def _more(self):
        on = self.box.isHidden()
        self.box.setVisible(on)
        self.b_more.setText(tr('Hide details') if on else tr('Show details'))
        self.adjustSize()

    def _folder(self):
        os.startfile(os.path.dirname(self.crash['dump']))

    def _report(self):
        from . import report
        last = self.crash['steps'][-1][1] if self.crash['steps'] else ''
        kind = report.open_issue(self.tool._org, 'Crash', 'MO2 crashed', self.crash['at'] or last, code=details(self.crash),
                                 ask='\n\n**What were you doing just before it crashed?** \n\n**Does it happen again if you do the same?** \n',
                                 error=False)
        self.note.setText(report.done_text(kind))
        self.note.show()
