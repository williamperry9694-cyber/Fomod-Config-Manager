"""Which mod does a missing plugin come from? Looks, in this order, at: your mods (also the ones turned off), your
downloads, LOOT's masterlist (read from the copy LOOT or MO2 already keeps on this PC: nothing is downloaded), and
the names other installers give the option that needs the same plugin."""
import difflib
import glob
import os
import re
import urllib.parse

from . import engine
from .lang import tr

PLUGIN = engine.PLUGIN_EXTS
# option names that say nothing about the mod
GENERIC = re.compile(r'^(?:the\s+)?(?:main|full|lite|light|base|default|standard|vanilla|none|yes|no|esp|esl|esm|patch(?:es)?|'
                     r'version|install|option|all|both|other|normal|original|regular|core|complete|required|optional|'
                     r'compatibility|plugin|files?|only|one|two|with|without|for|\d+|[ .,_+&/()-])*$', re.I)
TAIL = re.compile(r'\s*(?:[-–:(\[]\s*)?\b(?:compatibility\s+|consistency\s+)?(?:patch(?:es)?|support|compatibility|compat)\b\s*[)\]]?\s*$', re.I)


def _key(s):
    return re.sub(r'[^a-z0-9]', '', (s or '').lower())


def _stem(plugin):
    return re.sub(r'\.(?:esp|esm|esl)$', '', os.path.basename(plugin.replace('\\', '/')), flags=re.I).strip()


def _clean(option):
    s = re.sub(r'[^\w\s\'’&+.,:()\[\]/!-]', ' ', option or '')
    s = re.sub(r'\((?:[^()]*\b(?:choose|recommended|optional|requires?|esl|esp|installed)\b[^()]*)\)', ' ', s, flags=re.I)
    s = re.sub(r'^\s*(?:patch|compatibility|support)\s+(?:for|with)\s+', '', s, flags=re.I)
    s = TAIL.sub('', re.sub(r'\s+', ' ', s).strip())
    return s.strip(' -–:,.')


def _title(s):
    return re.sub(r'\s*\((?:nexus(?:\s*mods)?|SSE?|AE|Skyrim SE|Special Edition|Main)\)\s*$', '', (s or '').strip(), flags=re.I)


# NOTE: How much a name looks like the file name. Initials count too.
# More: docs/how-it-was-made/missing-mod.md#the-search-in-order
def like(name, plugin):
    """0-1: how much the option's name looks like the plugin's file name (initials count too)."""
    a, b = _key(name), _key(_stem(plugin))
    if not a or not b:
        return 0
    if a in b or b in a:
        return 1 if min(len(a), len(b)) >= 4 else .5
    ini = ''.join(w[0] for w in re.findall(r'[A-Za-z0-9]+', name)).lower()
    if len(ini) >= 3 and ini in b:
        return .7
    return difflib.SequenceMatcher(None, a, b).ratio()


# --------------------------------------------------------------------------- LOOT
# NOTE: Looks for LOOT's list on this PC. Nothing is downloaded.
# More: docs/how-it-was-made/missing-mod.md#where-the-answer-was
def masterlists(base='', game='Skyrim Special Edition'):
    """LOOT's masterlist.yaml files on this PC for this game, newest first."""
    roots = [os.path.join(os.environ.get('LOCALAPPDATA', ''), 'LOOT')] if os.environ.get('LOCALAPPDATA') else []
    try:
        with open(os.path.join(base, 'ModOrganizer.ini'), encoding='utf-8', errors='replace') as f:
            ini = f.read().replace('\\\\', '\\')
        roots += [m.strip() for m in re.findall(r'--loot-data-path=\\?"?([^"\r\n]+?)\\?"', ini)]
        for exe in re.findall(r'(?im)^\d+\\binary=(.*loot\.exe)\s*$', ini):
            d = os.path.dirname(exe.strip())
            roots += [d, os.path.join(d, 'data')]
    except OSError:
        pass
    out = []
    for r in dict.fromkeys(os.path.normpath(x) for x in roots if x):
        for pat in (os.path.join('games', '*', 'masterlist.yaml'), os.path.join('*', 'masterlist.yaml')):
            out += [p for p in glob.glob(os.path.join(glob.escape(r), pat))
                    if os.path.basename(os.path.dirname(p)).lower() == game.lower()]
    return sorted(set(out), key=lambda p: -os.path.getmtime(p))


def _name(b):
    """(name, the rest) of a plugin's part of the list. A # inside quotes is part of the name, and long names run over
    several lines."""
    q = re.match(r"name:\s*('(?:[^']|'')*'|\"(?:[^\"\\]|\\.)*\")[^\n]*\n?", b)
    if q:
        return _unquote(re.sub(r'\s*\n\s*', ' ', q[1])), b[q.end():]
    head, _, body = b.partition('\n')
    return _unquote(re.sub(r'\s+#.*$', '', head[5:])), body


def _unquote(s):
    s = s.strip()
    if s[:1] == "'" and s[-1:] == "'" and len(s) > 1:
        return s[1:-1].replace("''", "'")
    if s[:1] == '"' and s[-1:] == '"' and len(s) > 1:
        return re.sub(r'\\(.)', r'\1', s[1:-1])
    return s


# NOTE: Reads names and links from LOOT's list. It's written in YAML, which MO2's Python can't read, so this small
# reader does it.
# More: docs/how-it-was-made/missing-mod.md#where-the-answer-was
def read_masterlist(path):
    """({plugin: (name, url)}, [(regex, (name, url))]). A small reader for just the parts needed (MO2's Python has
    no YAML library)."""
    with open(path, encoding='utf-8', errors='replace') as f:
        text = f.read()
    m = re.search(r'(?m)^plugins:', text)
    exact, rx = {}, []
    for b in re.split(r'(?m)^  - (?=name:)', text[m.end():] if m else '')[1:]:
        plug, body = _name(b)
        u = re.search(r'(?m)^    url:(.*(?:\n(?:      .*|[ \t]*))*)', body)
        if not u:
            continue
        found = []
        for part in re.split(r'(?m)(?:^\s*-\s+|[\[,]\s*(?=[\'"{h]))', u.group(1)):
            link = re.search(r'https?://[^\s\'",\]}]+', part)
            if link:
                n = re.search(r'\bname:\s*(\'(?:[^\']|\'\')*\'|"[^"]*"|[^\n,}]+)', part)
                found.append((_unquote(n.group(1)) if n else '', link.group(0)))
        if not found:
            continue
        best = next((x for x in found if 'nexusmods.com' in x[1]), found[0])
        if re.search(r'[\\*?|+(\[]', plug):
            try:
                rx.append((re.compile(plug + r'\Z', re.I), best))
            except re.error:
                pass
        else:
            exact[plug.lower()] = best
    return exact, rx


# --------------------------------------------------------------------------- the finder
class Finder:
    def __init__(self, base='', mods_path='', cache=None, game='Skyrim Special Edition', enabled=()):
        self.game, self.enabled, self.memo = game, set(enabled), {}
        self.mine, self.archives, self.named = {}, {}, {}
        self.have = {}                          # tidied name -> mod you have
        self.exact, self.rx, self.loot = {}, [], ''
        self._mods(mods_path)
        self._downloads(cache or {})
        for p in masterlists(base, game)[:1]:
            try:
                self.exact, self.rx = read_masterlist(p)
                self.loot = p
            except Exception:
                pass

    def _mods(self, mods_path):
        """Every plugin in every mod folder (also turned-off mods)."""
        try:
            mods = [e for e in os.scandir(mods_path) if e.is_dir()]
        except OSError:
            return
        for m in mods:
            self.have[_key(m.name)] = m.name
            try:
                for f in os.scandir(m.path):
                    if f.name.lower().endswith(PLUGIN):
                        self.mine.setdefault(f.name.lower(), []).append(m.name)
            except OSError:
                pass

    def _downloads(self, cache):
        """From the installer index: which download holds a plugin, and what options that need it are called."""
        for key, v in cache.items():
            if not isinstance(v, dict):
                continue
            arch = key.split('|')[0]
            mod = v.get('module') or arch
            for n in v.get('names') or []:
                if isinstance(n, str) and n.lower().endswith(PLUGIN):
                    self.archives.setdefault(os.path.basename(n.replace('\\', '/')).lower(), (mod, ''))
            for o in v.get('options') or []:
                for d in o.get('dests') or []:
                    if d.lower().endswith(PLUGIN):
                        self.archives[os.path.basename(d.replace('\\', '/')).lower()] = (mod, o.get('option') or '')
                name = _clean(o.get('option'))
                if len(o.get('deps') or []) == 1 and name and not GENERIC.match(name):
                    self.named.setdefault(o['deps'][0].lower(), {}).setdefault(name, set()).add(mod)

    # NOTE: If an option called "Cloaks of Skyrim" needs only Cloaks.esp, that's most likely the mod's name.
    # More: docs/how-it-was-made/missing-mod.md#the-search-in-order
    def _from_names(self, k):
        best = None
        for name, mods in self.named.get(k, {}).items():
            score = like(name, k) * 2 + len(mods)
            if best is None or score > best[0]:
                best = (score, name, mods)
        return best

    def find(self, plugin):
        """{'name', 'url', 'kind', 'text', 'sure'} for a plugin that isn't active, or None when nothing is known.
        kind: off / download / loot / named / sibling."""
        k = os.path.basename((plugin or '').replace('\\', '/')).lower()
        if k not in self.memo:
            r = self._find(k, plugin)
            if r and r['kind'] in ('loot', 'download', 'named') and r['sure']:
                have = self.have.get(_key(r['name'])) or (self._sibling(k) or {}).get('name')
                if have:
                    r = dict(r, name=have, kind='version', text=tr('you have this mod, but not with this plugin: it\'s in another '
                                                                   'version or option of it'))
            self.memo[k] = r
        return self.memo[k]

    # NOTE: The search itself: your mods, your downloads, LOOT's list, then names used in other installers.
    # More: docs/how-it-was-made/missing-mod.md#the-search-in-order
    def _find(self, k, plugin):
        if k in self.mine:
            m = self.mine[k][0]
            on = m in self.enabled
            return dict(name=m, url='', kind='off', sure=True,
                        text=tr('you have it, but ') + (tr('this plugin is turned off') if on else tr('the mod is turned off')))
        cc = re.match(r'cc[a-z]{3}sse\d{3}-', k)
        loot = self.exact.get(k) or next((v for r, v in self.rx if r.match(k)), None)
        named = self._from_names(k)
        if cc:
            return dict(name=named[1] if named and named[0] >= 1.6 else _stem(plugin), url='', kind='cc', sure=bool(named),
                        text=tr('a Creation Club creation (in-game Creations menu)'))
        if k in self.archives:
            mod, opt = self.archives[k]
            return dict(name=mod, url='', kind='download', sure=True,
                        text=tr('already in your downloads') + (tr(', option "{opt}"', opt=opt) if opt else ''))
        if loot:
            name = _title(loot[0]) or (named[1] if named and named[0] >= 1.8 else '') or _stem(plugin)
            return dict(name=name, url=loot[1], kind='loot', sure=True, text='')
        sib = self._sibling(k)
        if named and (named[0] >= 1.6 or not sib):
            where = sorted(named[2])
            return dict(name=named[1], url='', kind='named', sure=named[0] >= 1.8,
                        text=tr("that's what the {where} installer calls it", where=where[0]))
        return sib

    # NOTE: You may have the mod already, just another version of it. Then "install it" would be bad advice.
    # More: docs/how-it-was-made/missing-mod.md#details-that-needed-care
    def _sibling(self, k):
        """Another edition of a mod you have ("1nivWICCloaksCRAFT.esp" next to your "1nivWICCloaks.esp")."""
        s, best = _stem(k), None
        for other, mods in self.mine.items():
            o = _stem(other)
            if len(o) >= 5 and s != o and s.startswith(o) and (len(o) >= 10 or not s[len(o)].isalnum()) \
                    and len(s) - len(o) <= 20 and (best is None or len(o) > len(best[0])):
                best = (o, mods[0])
        return best and dict(name=best[1], url='', kind='sibling', sure=False, text=tr('probably another version of a mod you have'))

    def link(self, plugin):
        """The mod's page when it's known, else a web search for the mod's name (or the file name)."""
        r = self.find(plugin)
        if r and r['url']:
            return r['url']
        what = f'"{r["name"]}"' if r and r['kind'] == 'named' and r['sure'] else f'"{os.path.basename(plugin)}"'
        return 'https://www.google.com/search?q=' + urllib.parse.quote_plus(f'{what} {self.game} nexusmods')

    def html(self, plugin):
        """One line for the Needs list: which mod it comes from, with a link."""
        import html
        r, e = self.find(plugin), html.escape
        url = e(self.link(plugin), quote=True)
        if r is None:
            return tr('I don\'t know this one. <a style="color:#6fb3ff" href="{url}">Search for it</a>', url=url)
        name = f'<b>{e(r["name"])}</b>'
        if r['kind'] == 'off':
            return f'{name}: {e(r["text"])}'
        if r['kind'] == 'cc':
            return f'{name}, {e(r["text"])}'
        if r['kind'] == 'version':
            return f'{name}: {e(r["text"])}' + (tr(' · <a style="color:#6fb3ff" href="{url}">Open its page</a>', url=url) if r['url'] else '')
        if r['kind'] == 'download':
            return f'{name}: {e(r["text"])}'
        if r['kind'] == 'sibling':
            return tr('{name}? It\'s {v_text}. <a style="color:#6fb3ff" href="{url}">Search for it</a>', name=name, v_text=e(r["text"]), url=url)
        if r['kind'] == 'loot':
            return tr('{name} · <a style="color:#6fb3ff" href="{url}">Open its page</a>', name=name, url=url)
        return ('' if r['sure'] else tr('Probably ')) + tr('{name} · <a style="color:#6fb3ff" href="{url}">Search for it</a>', name=name, url=url)

    def label(self, plugin):
        """What to call it in "(needs …)": the mod's name when that's fairly certain, else the file name."""
        r = self.find(plugin)
        if r and r['kind'] == 'version':
            return tr('another version of {name}', name=r["name"])
        return r['name'] if r and r['sure'] and r['kind'] != 'off' else plugin
