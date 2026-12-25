"""The plugin's text in other languages.

tr('Text') gives the text in the language you use, and the English text if there's no translation for it.
tr('{n} files', n=3) also fills in the values. A language is one file in the "lang" folder, such as lang/ru.json: only
text, no code. How to make one: docs/translating.md
"""
import json
import os
import re
import string

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(HERE, 'lang')
SETTING = 'language'
KEY = 'Fomod and Config Manager'
ENGLISH = 'en'

_text = {}                      # English -> translation, for the language in use
_shown = {}                     # shown text -> English, so that reports can be sent in English
CODE = [ENGLISH]                # the language in use
PROBLEMS = []                   # language files that can't be read: (file name, why)


# ------------------------------------------------------------------- the files
def read(path):
    """A language file: {'code', 'name', 'translator', 'text': {English: translation}}. Raises ValueError if it isn't one."""
    with open(path, encoding='utf-8-sig') as f:
        d = json.load(f)
    if not isinstance(d, dict) or not isinstance(d.get('text'), dict):
        raise ValueError('there is no "text" part in it')
    flat = {}
    for part, texts in d['text'].items():
        if not isinstance(texts, dict):
            raise ValueError(f'the part "{part}" is not a list of texts')
        for en, to in texts.items():
            forms = list(to.values()) if isinstance(to, dict) else [to]
            if to and all(isinstance(x, str) and plain(x) for x in forms):
                flat[en] = to
    code = os.path.splitext(os.path.basename(path))[0]
    return {'code': code, 'name': str(d.get('language') or code), 'translator': str(d.get('translator') or ''), 'text': flat,
            'total': sum(len(t) for t in d['text'].values())}


def plain(text):
    """Only simple {values}: a language file never gets to look inside them ({n.something})."""
    try:
        return not any(f and ('.' in f or '[' in f) for _, f, _, _ in string.Formatter().parse(text))
    except ValueError:
        return False


def available(folder=None):
    """Every language file in the folder, by code. Files that can't be read go in PROBLEMS."""
    out, folder = {}, folder or FOLDER
    PROBLEMS.clear()
    for n in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if n.lower().endswith('.json') and not n.startswith('_'):
            try:
                out[n[:-5]] = read(os.path.join(folder, n))
            except (OSError, ValueError) as e:
                PROBLEMS.append((n, str(e)))
    return out


# ------------------------------------------------------------------- which language
def _mo2_ini():
    """MO2's settings file. This is read before MO2 starts the plugin, because the text is needed from the first moment."""
    base = os.path.dirname(os.path.dirname(HERE))                       # portable: next to the plugins folder
    p = os.path.join(base, 'ModOrganizer.ini')
    if os.path.isfile(p):
        return p
    try:
        from PyQt6.QtCore import QSettings
        inst = QSettings('Mod Organizer Team', 'Mod Organizer').value('CurrentInstance') or ''
        p = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'ModOrganizer', str(inst), 'ModOrganizer.ini')
        return p if inst and os.path.isfile(p) else None
    except Exception:
        return None


def wanted(ini):
    """(your own pick or '', MO2's language) from MO2's settings file."""
    own = mo2 = part = ''
    try:
        with open(ini, encoding='utf-8', errors='replace') as f:
            for line in f:
                line = line.strip()
                if line.startswith('['):
                    part = line.strip('[]').lower()
                k, eq, v = line.partition('=')
                if not eq:
                    continue
                k, v = k.strip().replace('%20', ' ').lower(), v.strip().strip('"')
                if part == 'settings' and k == 'language':
                    mo2 = v
                elif part == 'plugins' and k == f'{KEY}\\{SETTING}'.lower():
                    own = v
    except (OSError, TypeError):
        pass
    return own, mo2


def pick(own, mo2, codes):
    """The language file to use: your pick, else MO2's language ('pt_BR' also finds 'pt'), else English."""
    low = {c.lower().replace('-', '_'): c for c in codes}
    for w in (own, '' if own else mo2):
        w = (w or '').lower().replace('-', '_')
        if w == ENGLISH:
            return ENGLISH
        for x in (w, w.split('_')[0]):
            if x and x in low:
                return low[x]
    return ENGLISH


def use(code, langs=None):
    langs = available() if langs is None else langs
    _text.clear()
    _shown.clear()
    CODE[0] = code if code in langs else ENGLISH
    if CODE[0] != ENGLISH:
        _text.update(langs[code]['text'])


# ------------------------------------------------------------------- the text
def plural(code, n):
    """Which plural form a number takes: 'one', 'few', 'many' or 'other' (the names Unicode uses)."""
    n, c = abs(int(n)), code.lower().replace('-', '_').split('_')[0]
    if c in ('ru', 'uk', 'be', 'sr', 'hr', 'bs'):
        if n % 10 == 1 and n % 100 != 11:
            return 'one'
        return 'few' if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else 'many'
    if c == 'pl':
        return 'one' if n == 1 else 'few' if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else 'many'
    if c in ('cs', 'sk'):
        return 'one' if n == 1 else 'few' if 2 <= n <= 4 else 'many'
    if c in ('fr', 'pt'):
        return 'one' if n < 2 else 'other'
    if c in ('ja', 'ko', 'zh', 'vi', 'th', 'id'):
        return 'other'
    return 'one' if n == 1 else 'other'


def _form(forms, values):
    """One of the plural forms. The number it goes by: the one named in "by", else the first whole number in the text."""
    n = values.get(forms.get('by', ''))
    if not isinstance(n, int) or isinstance(n, bool):
        n = next((v for v in values.values() if isinstance(v, int) and not isinstance(v, bool)), 1)
    f = plural(CODE[0], n)
    return forms.get(f) or forms.get('many') or forms.get('other') or forms.get('few') or forms.get('one') or ''


def tr(text, /, **values):
    to = _text.get(text)
    if to is None:
        return text.format(**values) if values else text
    en = text
    try:
        if isinstance(to, dict):
            to = _form(to, values)
        if values:
            en = text.format(**{k: english(v) if isinstance(v, str) else v for k, v in values.items()})
            to = to.format(**values)
    except (KeyError, IndexError, ValueError, AttributeError):          # a mistake in the language file: English it is
        return text.format(**values) if values else text
    if not to:
        return en
    if len(_shown) > 20000:
        _shown.clear()
    if to not in _shown:
        _shown[to] = en
    return to


def english(text):
    """The English for something that's on the screen, for bug reports. Text the plugin didn't write stays as it is."""
    if CODE[0] == ENGLISH or not isinstance(text, str) or not text:
        return text
    if text in _shown:
        return _shown[text]
    for to in sorted((x for x in _shown if len(x) > 3 and x in text), key=len, reverse=True):
        text = re.sub(r'(?<!\w)' + re.escape(to) + r'(?!\w)' if to[0].isalnum() and to[-1].isalnum() else re.escape(to),
                      lambda m, en=_shown[to]: en, text)
    return text


def date(d, how):
    """A date in the language in use. how: Qt's date format, such as 'd MMMM yyyy'."""
    from PyQt6.QtCore import QDate, QLocale
    return QLocale(CODE[0].replace('-', '_')).toString(QDate(d.year, d.month, d.day), how)


# ------------------------------------------------------------------- checking a translation
def names(text):
    """The {values} in a text. None if the braces don't add up."""
    try:
        return {f.split('.')[0].split('[')[0] for _, f, _, _ in string.Formatter().parse(text) if f is not None}
    except ValueError:
        return None


ENDINGS = re.compile(r'^(s|es|ies|y|end)\d*$')      # English word endings, such as the s of "file{s}": may be left out


def check(en, to):
    """What's wrong with one translation, in English: a list of sentences."""
    out, want = [], names(en)
    for form, x in (to.items() if isinstance(to, dict) else [('', to)]):
        if form == 'by':
            if x not in (want or ()):
                out.append(f'"by" names {{{x}}}, which isn\'t in the English text')
            continue
        where = f' (form "{form}")' if form else ''
        if form and form not in ('one', 'few', 'many', 'other'):
            out.append(f'the plural form "{form}" doesn\'t exist: use one, few, many or other')
        if want:
            got = names(x)
            if got is None:
                out.append(f'a {{ or }} is missing or left over{where}')
                continue
            out += [f'{{{n}}} isn\'t in the English text{where}' for n in sorted(got - want)]
            out += [f'{{{n}}} is missing{where}' for n in sorted(want - got) if not ENDINGS.match(n)]
        ends = lambda s: (s[:len(s) - len(s.lstrip())], s[len(s.rstrip()):])
        if ends(en) != ends(x):
            out.append(f'the spaces or line breaks at the start or end are not the same as in the English text{where}')
        tags = lambda s: sorted(re.findall(r'</?[a-z]+\d?', s))
        if tags(en) != tags(x):
            out.append(f'the <tags> are not the same as in the English text{where}')
    return out


use(pick(*wanted(_mo2_ini()), available()))
