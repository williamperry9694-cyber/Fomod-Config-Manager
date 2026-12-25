"""One report for every "Report an issue…" button: works out what kind of problem it's about from what you were
looking at, and opens a GitHub issue with that filled in. Nothing is sent until you submit it on GitHub."""
import re
import sys
import time
import urllib.parse

from PyQt6.QtCore import QUrl
from PyQt6.QtGui import QDesktopServices, QGuiApplication

from .crashlog import clean_paths
from . import lang
from .lang import tr

NEW = 'https://github.com/williamperry9694-cyber/Fomod-Config-Manager/issues/new?'
RECENT = 600                 # seconds: an error older than this probably isn't what you're reporting


def clean(x, n=250):
    """One line, not too long, and without your Windows user name in paths."""
    return re.sub(r'\s+', ' ', clean_paths(x)).strip()[:n]


def recent_error():
    """The last error the plugin itself ran into, if it was just now."""
    from . import engine
    e = engine.LAST_ERROR
    return e if e and time.time() - e['t'] < RECENT else None


# NOTE: Opens a GitHub page in your browser with the report filled in. Nothing is sent until you submit it there.
# More: docs/how-it-was-made/wrong-tags.md#how-reports-are-sent
def open_issue(org, window, kind, subject='', details=(), code='', ask='', error=True):
    """kind = what the problem is about, in a few words. details = (label, text) pairs. code = text
    to show as it is. ask = the questions at the end, instead of the usual ones. error=False:
    don't add the plugin's last error. Returns the kind used."""
    window, kind, code = lang.english(window), lang.english(kind), lang.english(code)       # reports are always in English
    details = [(label, [lang.english(x) for x in t] if isinstance(t, (list, tuple)) else lang.english(t)) for label, t in details]
    err = recent_error() if error else None
    if err:
        kind = 'Plugin error'
    ver = '.'.join(map(str, getattr(sys.modules.get(__package__), 'VERSION', ('?',))))
    try:
        mo2 = org.appVersion().canonicalString()
    except Exception:
        mo2 = '?'
    lines = [f'**Kind of problem:** {clean(kind)} _(filled in automatically: change it if it\'s something else)_',
             f'**Window:** {window}', f'**Plugin:** Fomod & Config Manager {ver}', f'**MO2:** {mo2}'] + ([f'**Language:** {lang.CODE[0]}'] if lang.CODE[0] != lang.ENGLISH else [])
    for label, text in details:
        if isinstance(text, (list, tuple)):
            if text:
                lines += [f'**{label}:**'] + [f'- {clean(x)}' for x in text[:5]]
        elif text not in (None, ''):
            lines.append(f'**{label}:** {clean(text)}')
    if err:
        lines += [f'**Error:** {clean(err["what"])}', '```']
        lines += [err['text'][-1500:].strip(), '```', '_(from the plugin\'s crash log)_']
    if code:
        lines += ['', '```', code, '```']
    body = '\n'.join(lines) + (ask or '\n\n**What happened:** \n\n**What you expected:** \n\n'
                               '**Screenshot (if you can):** \n')
    title = f'[{window}] {clean(kind, 80)}' + (f': {clean(subject, 80)}' if subject else '')
    QGuiApplication.clipboard().setText(body)
    url = NEW + urllib.parse.urlencode({'title': title, 'body': body})
    if len(url) > 7500:
        url = NEW + urllib.parse.urlencode({'title': title, 'body': 'The details are on your clipboard: paste them '
                                                                    'here (Ctrl+V) in place of this line.'})
    QDesktopServices.openUrl(QUrl(url))
    return kind


def done_text(kind):
    return tr('Issue opened on GitHub as "{kind}" (details also copied). Add what happened, then submit.', kind=kind)
