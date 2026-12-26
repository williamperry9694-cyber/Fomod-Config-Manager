"""Updates tab: is the file you installed still the current one on Nexus?

It goes by the file, not by the version number: MO2's "newest version" is a number from the mod's page, and authors don't
always keep it right. Nexus is asked through MO2's own connection, one file at a time, and only when you press the button.
"""
import datetime
import html
import json
import os
import re
import shutil
import time

from PyQt6.QtCore import QObject, QTimer

from . import crashlog
from . import engine
from . import saving

MAIN, OLD, REMOVED, ARCHIVED = 1, 4, 6, 7                    # where Nexus files a file: 1 main, 2 update, 3 optional, 5 miscellaneous
SKSE = '30379'                                      # has to match the game's version, so it's never called outdated
ORDER = ['old', 'gone', 'got', 'maybe', 'other', 'unchecked', 'cant', 'skse', 'ok']
TO_LOOK_AT = ('old', 'gone', 'got', 'maybe')
AT_ONCE = 3                                         # questions at the same time
PER_PRESS = 80                                      # Nexus has a limit per hour, and MO2 needs some of it too
FRESH = 12 * 3600
PATIENCE = 45


# ------------------------------------------------------------------- small readers
_INI = {}                                               # path -> (size and date, what's in it): most of them never change


def ini(path):
    """{section: {key: value}} of a meta file, keys in lower case. Only what's needed here."""
    out, part = {}, ''
    try:
        st = os.stat(path)
        sig = st.st_size, st.st_mtime_ns
        if _INI.get(path, (0,))[0] == sig:
            return _INI[path][1]
        with open(path, encoding='utf-8', errors='replace') as f:
            for line in f:
                line = line.rstrip('\r\n')
                if line.startswith('['):
                    part = line.strip('[]').lower()
                elif '=' in line:
                    k, v = line.split('=', 1)
                    out.setdefault(part, {}).setdefault(k.strip().lower(), v.strip().strip('"'))
    except OSError:
        return out
    _INI[path] = sig, out
    return out


def name_date(name):
    """When a file was uploaded, from its name: both ways Nexus has written it. Seconds, or 0."""
    m = re.search(r'(\d{4})-(\d\d)-(\d\d)T(\d\d)-(\d\d)Z', name)
    try:
        if m:
            return int(datetime.datetime(*map(int, m.groups()), tzinfo=datetime.timezone.utc).timestamp())
    except ValueError:
        return 0
    m = re.search(r'-(1[2-9]\d{8})(?:\s*\(\d+\))?\.\w{2,4}$', name)
    return int(m[1]) if m else 0


def iso(text):
    try:
        return int(datetime.datetime.fromisoformat((text or '')[:19]).replace(tzinfo=datetime.timezone.utc).timestamp())
    except ValueError:
        return 0


def key(name):
    """The name of a file without its version, to see if two files are the same thing: 'Lux (main) 7.1' -> 'lux main'."""
    s = re.sub(r'\.(zip|7z|rar)$', '', name or '', flags=re.I)
    # the size of the textures isn't a version: the 4K and the 1K one are two different things
    size = sorted({x.lower() for x in re.findall(r'(?i)(?<![\d.])(?:\d{1,2}k|256|512|1024|2048|4096|8192)(?![\w.]\d|\w)', s)})
    s = re.sub(r'(?i)\bv(?:er(?:sion)?)?[ ._]?(?=\d)|\d+(?:[._]\d+)*[a-z]?\b', ' ', s)
    return ' '.join(re.findall(r'[^\W\d_]+', s.lower()) + size)


def not_higher(a, b):
    """Is version a the same as b, or lower? '1' = 'v1.0' = '1.0.0'. Only if both can be read."""
    def parts(v):
        m = re.fullmatch(r'v?(\d+(?:\.\d+)*)[ ._-]?([a-z]*)', (v or '').strip().lower())
        return (re.sub(r'(?:\.0)+$', '', m[1]), m[2]) if m else None
    x, y = parts(a), parts(b)
    return bool(x and y and (x == y or newer(y[0], x[0])))


def newer(a, b):
    """Is version a higher than b? Only for plain numbers: anything else can't be compared (None)."""
    x, y = ([int(n) for n in v.split('.')] if re.fullmatch(r'\d+(\.\d+)*', v or '') else None for v in (a, b))
    if not x or not y or max(x[0], y[0]) > 1900:    # a date as a version
        return None
    n = max(len(x), len(y))
    return x + [0] * (n - len(x)) > y + [0] * (n - len(y))


# ------------------------------------------------------------------- game versions
# Builds that exist, so a mod's own "1.5.0" isn't taken for one. "1.61170" is how some authors type 1.6.1170.
BUILD = r'1\.(?:5\.[1-9]\d|6\.(?:3[1-9]\d|[4-9]\d\d|1[01]\d\d)|7\.(?:99|[1-9]\d\d)|[567]\.(?:x+|\*))'
GAME = re.compile(r'(?<![\d.])v?(' + BUILD + r')(?:\.0)?(?![\d]|\.\d)', re.I)
ONLY = re.compile(r'\b(?:compatible|works?|supports?|made|built|for)\b[^.;]{0,20}\bonly\b|\bonly\b[^.;]{0,20}\b(?:compatible|works?|supports?|for|with)\b', re.I)

ADDED = re.compile(r'\b(?:add(?:s|ed)?|also|initial|experimental|beta)\b', re.I)        # "Added 1.7.x support": the older ones may still work


def game_lines(text):
    """The lines of a mod's page (or a file's description) that name a game version, as plain text."""
    if not text or not re.search(r'1\.[567]', text) and '1.6' not in text:
        return []
    s = re.sub(r'\\r|\\n|<\s*(?:br|li|p)\b[^>\n]*>|\[\*\]', '\n', text or '')
    s = re.sub(r'\[/?[a-z*][^\]\n]{0,300}\]|</?[a-z][^>\n]{0,300}>', '', s, flags=re.I)
    out = []
    for line in s.split('\n'):
        if '1.5' not in line and '1.6' not in line and '1.7' not in line:
            continue
        line = re.sub(r'(?<![\d.])1\.6(1130|1170|1179)(?!\d)', r'1.6.\1', html.unescape(line).replace('\ufeff', ''))
        line = re.sub(r'(?<![\d.])(1\.[5-7]\.\d{2,4})\.0(?![\d.])', r'\1', line)
        line = re.sub(r'\s+', ' ', line.replace('\\"', '"')).strip(' "')
        if GAME.search(line) and line[:240] not in out:
            out.append(line[:240])
    return out[:12]


STILL = re.compile(r'\b(?:previous|older|earlier|all|other)\b[^.;]{0,40}\bstill\b[^.;]{0,20}\b(?:compatible|supported|works?)\b', re.I)


def too_new(text, game_version):
    """Every game version it names is newer than yours, like "1.7.99+" for 1.6.1170"""
    mine, lows = re.match(r'1\.(\d+)\.(\d+)', str(game_version or '')), []
    for m in GAME.finditer(text or ''):
        n = re.match(r'1\.(\d+)\.(\d+)?', m[1])
        lows.append((int(n[1]), int(n[2] or 0)))
    return bool(mine and lows and min(lows) > (int(mine[1]), int(mine[2])) and not ADDED.search(text))


# NOTE: What a mod's page says about the game version of its newest file: the changelog line of that version, or a sentence
# like "Compatible only with 1.7.104". A page can be out of date, so a "yes" is never used as proof.
# More: docs/how-it-was-made/updates.md#does-it-fit-your-game
def page_fit(lines, version, game_version):
    """('yes' / 'no' / '', the line that says so, the game versions it names)"""
    want = re.sub(r'(?:\.0)+$', '', version or '')
    said = []
    for line in lines or ():
        m = re.match(r'\W*(?:version\s*)?v?(\d+(?:\.\d+)*)\b(?!\.\d)', line, re.I)
        log = m and want and re.sub(r'(?:\.0)+$', '', m[1]) == want and not ADDED.search(line)
        if log or (ONLY.search(line) and not re.search(r'\b(?:if|not only)\b', line, re.I)):
            fit = 'yes' if engine.fits_version(line, game_version) else 'no'
            said.append((fit, line, names(line)))
    # one line that takes in your version is enough to not say "no"
    return next((s for s in said if s[0] == 'yes'), said[0] if said else ('', '', []))


def names(text):
    """The game versions a text names: ['1.5.97', '1.6.1130+']"""
    out = [m[1] + ('+' if re.match(engine._UP, text[m.end():], re.I) else '') for m in GAME.finditer(text)]
    return list(dict.fromkeys(out))


def _plain(v):
    return re.sub(r'(?:\.0)+$', '', v or '')


# NOTE: Which version of a mod is for which game version: from the changelog on its page, and from what the author wrote
# about each file you downloaded. Mod Organizer can't give a plugin the whole list of files safely.
# More: docs/how-it-was-made/updates.md#which-version-is-for-which-game
def by_game(r, lines):
    """Every version that's known of: [(version, 'which game versions', fits: True / False / None, where)], highest first.
    where: 'page' / 'list' / 'file' (in your downloads) / 'mine'. An empty text = nobody wrote it down."""
    out, here, mine = {}, {f['fid'] for f in r['files']}, _plain(r['version'])
    for line in lines or ():
        m = re.match(r'\W*(?:version\s*)?v?(\d+(?:\.\d+)+)\b(?!\.\w)(.*)', line, re.I)
        if not m or len(line) > 160 or not re.search(r'\b(?:runtime|support|compatib|for|game|skyrim)', m[2], re.I):
            continue
        named = names(m[2])
        if named and _plain(m[1]) not in out:
            fits = engine.fits_version(m[2], r['game_version'])
            out[_plain(m[1])] = [(', '.join(named), True if fits else None if ADDED.search(m[2]) else False, 'page')]
    listed = {}                                         # what's written about the file itself counts before the page
    for f in [f for f in r.get('family') or [] if f['cat'] not in (REMOVED, ARCHIVED) and f['fid'] not in here] + r['files']:
        if not f['version']:
            continue
        v, text = _plain(f['version']), ' '.join(f['says'])
        fits = engine.fits_version(text, r['game_version']) if text else None
        row = (', '.join(names(text)), True if fits or (STILL.search(text) and r['fits'] == 'ok') else False if too_new(text, r['game_version']) else None if not text or ADDED.search(text) or not r['builds'] else False,
               'file' if f['fid'] in here else 'list')
        if row not in listed.setdefault(v, []):
            listed[v].append(row)
    for v, rows in listed.items():                      # a file nobody wrote anything about says nothing new
        out[v] = [x for x in rows if x[0]] or out.get(v) or rows[:1]
    if mine:
        own = (', '.join(r['builds']), r['fits'] == 'ok', 'mine') if r['builds'] else None
        out[mine] = [own] if own else [x[:2] + ('mine',) for x in out.get(mine) or [('', None, '')]]
    page = _plain(r.get('page'))
    if page and page not in out and newer(page, r['version']):
        out[page] = [('', None, 'page')]

    def high(v):
        return [int(n) for n in re.findall(r'\d+', v)]
    return [(v,) + row for v in sorted(out, key=high, reverse=True) for row in out[v]]


# NOTE: Most pages have one main file. Then there's nothing to pick from, and a list of every old version only looks like it.
# More: docs/how-it-was-made/updates.md#one-main-file
def one_main(r, got):
    """The lines of by_game() that matter if the page has a single main file: that one, yours, and
    the newest one for your game. None if it has more, or if
    nobody asked Nexus for the list yet."""
    main = [f for f in (got or {}).get('files', []) if f['cat'] == MAIN]
    if len(main) != 1:
        return None
    f, mine = main[0], _plain(r['version'])
    best = _plain(r['best']['version']) if r.get('best') else None        # an older file can be the newest one for your game
    v = _plain(f['version'])
    tried = {_plain(d['version']) for d in [r.get('got')] + (r.get('failed') or []) if d}
    rows = [x for x in r['by_game'] if x[0] and (x[0] in (v, best) or x[0] in tried) or x[3] == 'mine']
    if not any(x[0] == v for x in rows):                # it has another name than yours, so it isn't in that list
        text = ' '.join(f['says'])
        rows.insert(0, (v or f['name'], ', '.join(names(text)), True if engine.fits_version(text, r['game_version']) else False if too_new(text, r['game_version']) else None,
                        'mine' if v and v == mine else 'list'))
    return rows


def own_dlls(folder, game_version):
    """What the installed DLLs are for: ('ok' / 'bad' / '', ['1.6.1170']). An empty list with 'ok' = several game versions."""
    said, builds = [], []
    try:
        for a in os.listdir(folder):
            if a.lower() == 'skse':
                for b in os.listdir(os.path.join(folder, a)):
                    if b.lower() == 'plugins':
                        for x in os.listdir(os.path.join(folder, a, b)):
                            info = engine.skse_plugin_info(os.path.join(folder, a, b, x)) if x.lower().endswith('.dll') else None
                            v = engine.dll_verdict(info, game_version) if game_version else None
                            if v in ('ok', 'bad'):
                                said.append(v)
                                if not info['indep'] & 3:
                                    builds += [c for c in info['compat'] if c not in builds]
    except OSError:
        pass
    return ('bad' if 'bad' in said else 'ok' if said else ''), builds


# ------------------------------------------------------------------- what you have
# NOTE: Which file from Nexus a mod came from: its number, name and upload date. Nothing is asked online here.
# More: docs/how-it-was-made/updates.md#going-by-the-file
def read(ctx, known=None):
    """[{mod, game, id, fid, file, name, version, date, ...}] for every mod from Nexus. Slow: runs in the background.
    known = answers about downloads that were unpacked before: {name|size|game version: what fits() said}"""
    t0 = time.perf_counter()
    down, by_file = {}, {}
    if os.path.isdir(ctx.downloads_path):
        there = os.listdir(ctx.downloads_path)
        here = set(there)
        for n in there:
            if not n.lower().endswith('.meta') or n[:-5] not in here:
                continue
            g = ini(os.path.join(ctx.downloads_path, n)).get('general', {})
            if not (g.get('fileid') or '').isdigit() or g.get('removed') == 'true':
                continue
            d = {'file': n[:-5], 'fid': int(g['fileid']), 'name': g.get('name') or n[:-5], 'version': g.get('version', ''),
                 'cat': int(g['filecategory']) if (g.get('filecategory') or '').isdigit() else 0,
                 'date': name_date(n[:-5]), 'says': game_lines(g.get('description'))}
            down.setdefault(g.get('modid', ''), []).append(d)
            by_file[n[:-5].lower()] = d
    out = []
    for mod in ctx.mods:
        m = ini(os.path.join(ctx.mods_path, mod, 'meta.ini'))
        g = m.get('general', {})
        mid = g.get('modid', '')
        if not mid.isdigit() or mid == '0':
            continue
        arch = os.path.basename((g.get('installationfile') or '').replace('\\', '/'))
        mine = by_file.get(arch.lower())
        fids = [int(v) for k, v in m.get('installedfiles', {}).items() if k.endswith('\\fileid') and v.isdigit() and v != '0']
        fid = mine['fid'] if mine else fids[0] if fids else 0
        r = {'mod': mod, 'game': g.get('gamename') or '', 'id': mid, 'fid': fid, 'file': arch,
             'name': mine['name'] if mine else re.sub(rf'[- ]{mid}[- ].*$', '', arch) or mod, 'version': g.get('version', ''),
             'date': name_date(arch), 'on': mod in ctx.enabled_mods, 'page_version': g.get('newestversion', ''),
             'page_date': iso(g.get('nexuslastmodified')), 'cat': int(g['nexusfilestatus']) if (g.get('nexusfilestatus') or '').isdigit() else 0,
             'asked': iso(g.get('lastnexusquery')), 'dll': has_dll(os.path.join(ctx.mods_path, mod)),
             'says': mine['says'] if mine else [], 'lines': game_lines(g.get('nexusdescription')), 'game_version': ctx.game_version}
        # files of the same thing you downloaded, for what their author says about game versions
        r['files'] = [d for d in down.get(mid, []) if d is mine or key(d['name']) == key(r['name'])]
        r['fits'], r['builds'] = own_dlls(os.path.join(ctx.mods_path, mod), ctx.game_version) if r['dll'] else ('', [])
        if mine and fids and mine['fid'] not in fids:   # updated without MO2's own install: its notes are about the old file
            r['cat'], r['asked'] = mine['cat'] or r['cat'], 0
        # a newer download of the same thing: same page, same name without the version, uploaded later (numbers only go up)
        same = [d for d in down.get(mid, []) if fid and d['fid'] > (max([fid] + fids) if fid in fids else fid) and key(d['name']) == key(r['name'])]
        r['got'], r['failed'] = None, []
        known = {} if known is None else known
        for d in sorted(same, key=lambda d: -d['fid']):     # the newest one that isn't made for another game version
            p = os.path.join(ctx.downloads_path, d['file'])
            k = fit_key(p, ctx.game_version)
            if k not in known:                          # unpacking it is slow, and the answer stays the same
                known[k] = fits(p, ctx.game_version)
            d['fits'] = known[k]
            if d['fits'] != 'bad':
                r['got'] = d
                break
            r['failed'].append(d)
        r['got'] = r['got'] or (r['failed'] or [None])[0]
        # files with another name on the same page that failed before: look() knows if they were meant to replace yours
        r['page_failed'] = [dict(d, fits='bad') for d in down.get(mid, []) if d not in same and known.get(fit_key(os.path.join(ctx.downloads_path, d['file']), ctx.game_version)) == 'bad']
        out.append(r)
    engine.act('read', ctx.mods_path, f'Updates: read which files {len(out)} mods came from. Took {time.perf_counter() - t0:.1f} s')
    return out


def has_dll(folder):
    try:
        for a in os.listdir(folder):
            if a.lower() == 'skse':
                for b in os.listdir(os.path.join(folder, a)):
                    if b.lower() == 'plugins':
                        return any(x.lower().endswith('.dll') for x in os.listdir(os.path.join(folder, a, b)))
    except OSError:
        pass
    return False


def fit_key(path, game_version):
    try:
        return f'{os.path.basename(path)}|{os.path.getsize(path)}|{game_version}'
    except OSError:
        return ''


# NOTE: Unpacks only the DLLs of a download, and reads from them which game versions they're for.
# More: docs/how-it-was-made/updates.md#does-it-fit-your-game
def fits(archive, game_version):
    """'ok', 'bad', or '' if it has no DLL or can't be told. One DLL that fits is enough: installers often have several."""
    said = [engine.dll_verdict(info, game_version) for info in read_dlls(archive)] if game_version else []
    return 'ok' if 'ok' in said else 'bad' if 'bad' in said else ''


def builds_in(archive):
    """The game versions that the DLLs in a download name: ['1.5.97', '1.6.640']"""
    out = {c for info in read_dlls(archive) if info and not info.get('legacy') for c in info['compat']}
    return sorted(out, key=lambda c: [int(n) for n in c.split('.')])


def read_dlls(archive):
    """What every SKSE DLL in a download says about itself. Slow: unpacks them, and cleans up after."""
    tmp = None
    try:
        tools = engine.find_extractors()
        names = engine.read_moduleconfig_sized(archive, tools)[2]
        dlls = [n for n in names if n.lower().endswith('.dll') and 'plugins' in n.lower().replace('\\', '/').split('/')[:-1]][:12]
        if not dlls:
            return []
        tmp, got = engine.extract_members(archive, dlls, tools, 'to see if its DLL fits your game version')
        return [engine.skse_plugin_info(p) for p in got.values()]
    except Exception:
        return []
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)


# ------------------------------------------------------------------- the verdict
# NOTE: With the whole list of files, it can say which file replaces yours, and which one is for your game version.
# More: docs/how-it-was-made/updates.md#your-own-nexus-key
def look(r, got):
    """Adds what a page's list of files says: 'next' (what replaces yours) and 'best' (the newest one for your game)."""
    r['next'] = r['best'] = r['listed'] = None
    r['family'] = []
    if not got or not r['fid']:
        return
    files = {f['fid']: f for f in got['files']}
    r['listed'] = files.get(r['fid'], {'cat': REMOVED, 'date': 0, 'says': []})
    chain, now, after = [], r['fid'], {a: b for a, b in got['after'] if b > a}
    while now in after:                                 # what the author said replaces it, step by step
        now = after[now]
        if now in files:
            chain.append(files[now])
    line, grew = {r['fid']} | {f['fid'] for f in chain}, True
    while grew:                                         # and everything that came before, also under another name
        more = {a for a, b in got['after'] if b in line} - line
        line |= more
        grew = bool(more)
    mine = key(files[r['fid']]['name'] if r['fid'] in files else r['name'])
    r['family'] = [f for f in got['files'] if f['fid'] in line or key(f['name']) == mine]
    ids = {f['fid'] for f in r['family']} - {d['fid'] for d in r.get('failed') or ()}
    r['failed'] = (r.get('failed') or []) + [d for d in r.get('page_failed') or () if d['fid'] in ids and d['fid'] > r['fid']]
    later = [dict(f) for f in r['family'] if f['fid'] > r['fid'] and f['cat'] not in (REMOVED, ARCHIVED)]
    if r['listed']['cat'] not in (OLD, REMOVED, ARCHIVED):      # yours is current: only a higher version is news, unless the author said it replaces yours
        said = {f['fid'] for f in chain}
        later = [f for f in later if f['fid'] in said or not not_higher(f['version'], r['listed'].get('version') or r['version'])]
    current = [f for f in later if f['cat'] != OLD]
    r['next'] = max(current or later, key=lambda f: f['fid'], default=None)
    r['sure'] = bool(r['next'] and r['next']['fid'] in {f['fid'] for f in chain})
    for f in later:
        f['fit'] = file_fit(f, r)
    good = [f for f in later if f['fit'] == 'yes']
    r['best'] = max(good, key=lambda f: f['fid'], default=None)


def file_fit(f, r):
    """Does what the author wrote about this file say it's for your game version? 'yes' / 'no' / ''"""
    if any(d['fid'] == f['fid'] for d in r.get('failed') or ()):
        return 'no'                                     # you have it, and the file itself says so
    text = '. '.join(f['says'])
    if not text or not r['game_version']:
        return ''
    if engine.fits_version(text, r['game_version']) or (STILL.search(text) and r['fits'] == 'ok'):
        return 'yes'
    return 'no' if too_new(text, r['game_version']) or (r['builds'] or re.search(r'\bonly\b', text, re.I)) and not ADDED.search(text) else ''


def shipped():
    """Game versions that people reported, checked by hand: {'skyrimse/123': {'4.2.1': '1.6.1170'}}"""
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'community_versions.json'), encoding='utf-8') as f:
            return json.load(f)['versions']
    except (OSError, ValueError, KeyError):
        return {}


# NOTE: What you fill in for a version is treated as if its author had written it with the file. So every check that reads
# those lines uses it too, and there's no second set of rules.
# More: docs/how-it-was-made/updates.md#fill-it-in-yourself
def told(got, said):
    """The page's list of files, with what you said about a version instead of what was written. The saved list isn't changed."""
    if not said or not got:
        return got
    return dict(got, files=[dict(f, says=[line_of(said[_plain(f['version'])])]) if _plain(f['version']) in said else f for f in got['files']])


def line_of(text):
    return text if '+' in text else f'Only for {text}'


# NOTE: Where Nexus keeps your file decides. The page's version and date are only a reason to look, never proof.
# More: docs/how-it-was-made/updates.md#the-questions
def judge(r, said=None, page_said=None, files=None, yours=None):
    """Adds 'state' and 'checked' (seconds, 0 = never). said = what Nexus answered about this file, if it was asked, and
    page_said = what the mod's page said about game versions. yours = {version: the game versions you filled in for it}"""
    yours, files = yours or {}, told(files, yours)
    r['files'] = [dict(f, says=[line_of(yours[_plain(f['version'])])]) if _plain(f['version']) in yours else f for f in r.setdefault('files_read', r['files'])]
    said = said if said and said.get('fid') == r['fid'] else None
    look(r, files)
    if files and r['listed'] and files['time'] >= max(r['asked'], said['time'] if said else 0):
        cat, r['checked'], r['by'] = r['listed']['cat'], files['time'], 'us'
        r['date'] = r['listed']['date'] or r['date']
    elif said and said['time'] >= r['asked']:
        cat, r['checked'], r['by'] = said['cat'], said['time'], 'us'
        r['date'] = said.get('date') or r['date']
    else:
        cat, r['checked'], r['by'] = r['cat'], r['asked'] if r['cat'] else 0, 'mo2'
    # the answer about a file has a "mod_version" too, but that's the file's own: only the page knows the page's version
    page = page_said['version'] if page_said and page_said.get('version') and page_said['time'] >= r['asked'] else r['page_version']
    r['page'] = page
    r['higher'] = newer(page, r['version'])
    lines = [f'{v}: {line_of(t)}' for v, t in yours.items()] + list((page_said['lines'] if page_said else r['lines']) or [])
    r['by_game'] = by_game(r, lines)
    r['new_fits'], r['new_says'], r['new_builds'] = page_fit(lines, page, r['game_version'])
    n = r['next']
    if n and n['fit']:                                  # what's written about the file itself counts before the page
        r['new_fits'], r['new_says'], r['new_builds'] = n['fit'], '. '.join(n['says'])[:240], names(' '.join(n['says']))
    if n and any(d['fid'] == n['fid'] for d in r.get('failed') or ()):
        r['new_says'], r['new_builds'] = '', []         # its author was wrong about it, so don't repeat that
    r['new_mine'] = _plain((n or {}).get('version') or page) in yours
    if r['id'] == SKSE:
        r['state'] = 'skse'
    elif r['got']:
        r['state'] = 'got'
    elif cat == OLD:
        r['state'] = 'old'
    elif cat in (REMOVED, ARCHIVED):
        r['state'] = 'gone'
    elif not r['fid']:
        r['state'] = 'cant'
    elif not r['checked']:
        r['state'] = 'unchecked'
    elif r['listed'] and r['by'] == 'us' and files['time'] == r['checked']:
        r['state'] = 'old' if n and r['sure'] else 'maybe' if n else 'ok'      # no guessing from the page's version any more
    elif r['higher'] and not (r['date'] and r['page_date'] and r['page_date'] - r['date'] < 86400):
        r['state'] = 'maybe'                            # the page says more, and it changed after your file went up
    else:
        r['state'] = 'ok'
    if r['state'] == 'got' and r['got']['fits'] == 'bad' and r['best']:
        r['state'] = 'old'                              # what you downloaded doesn't work, but Nexus has one that does
    # Yours is right for your game and the newer one isn't: nothing to do. A page's word only counts if your DLL is made for
    # exactly your version, because then the author makes one file per game version.
    if r['fits'] == 'ok' and (r['got']['fits'] == 'bad' if r['state'] == 'got' else
                              r['state'] in ('old', 'maybe') and (r['builds'] or n) and r['new_fits'] == 'no' and not r['best']):
        r['state'] = 'other'
    return r


def tested(r, v):
    """The download of this version, if the file itself was looked at: its 'fits' is 'ok' or 'bad'"""
    return next((d for d in [r.get('got')] + (r.get('failed') or []) if d and d.get('fits') and _plain(d['version']) == v), None)


def ask_page(r):
    """Is it worth asking what the mod's page says about game versions? Only if yours is made for exactly one."""
    return bool(r['builds'] and r['fits'] == 'ok' and r['state'] in ('old', 'maybe', 'other'))


def sort(rows):
    return sorted(rows, key=lambda r: (ORDER.index(r['state']), r['mod'].lower()))


def domain(r):
    return {'skyrimse': 'skyrimspecialedition', 'skyrim': 'skyrim', 'skyrimvr': 'skyrimspecialedition',
            'enderalse': 'enderalspecialedition'}.get(r['game'].lower() or 'skyrimse', r['game'].lower())


def link(r, f=None):
    return f'https://www.nexusmods.com/{domain(r)}/mods/{r["id"]}?tab=files' + (f'&file_id={f["fid"]}' if f else '')


# ------------------------------------------------------------------- what Nexus said
class Answers:
    """What Nexus answered about each file, and when. Kept, so the same question isn't asked again."""

    def __init__(self, data, inst):
        self.path = os.path.join(data, f'updates - {inst}.json')
        try:
            with open(self.path, encoding='utf-8') as f:
                self.items = json.load(f)
        except (OSError, ValueError):
            self.items = {}
        self.skips = self.items.pop('skipped', {})
        self.fits = self.items.pop('fits', {})
        self.yours = self.items.pop('yours', {})       # {'game/id': {version: {'text', 'reported'}}}
        self.sent = self.items.pop('sent', {})         # {'game/id': [version]}: a report was opened for it
        self._shipped = shipped()

    def get(self, r):
        return self.items.get(f'{r["game"]}/{r["id"]}/{r["fid"]}')

    def files(self, r):
        return self.items.get(f'{r["game"]}/{r["id"]}/files')

    def put_files(self, r, got):
        self.items[f'{r["game"]}/{r["id"]}/files'] = got

    def page(self, r):
        return self.items.get(f'{r["game"]}/{r["id"]}/page')

    def put_page(self, r, lines, version):
        self.items[f'{r["game"]}/{r["id"]}/page'] = {'lines': lines, 'version': version, 'time': int(time.time())}

    def said(self, r):
        """{version: the game versions it's for}: what people reported, and what you filled in yourself, which counts first"""
        k = f'{r["game"]}/{r["id"]}'
        return {**self._shipped.get(k.lower(), {}), **{v: x['text'] for v, x in self.yours.get(k, {}).items()}}

    def said_by_you(self, r):
        return self.yours.get(f'{r["game"]}/{r["id"]}', {})

    def say(self, r, version, text, reported=False):
        """text: '1.6.1170', '1.5.97, 1.6.1170', '1.5.97+'. None takes it back."""
        k = f'{r["game"]}/{r["id"]}'
        mine = self.yours.setdefault(k, {})
        if text:
            mine[version] = {'text': text, 'reported': reported}
        else:
            mine.pop(version, None)
        if not mine:
            self.yours.pop(k)
        self.save()

    def was_sent(self, r):
        return self.sent.get(f'{r["game"]}/{r["id"]}', [])

    def known(self, r):
        """The versions that came with the plugin: those were reported before"""
        return self._shipped.get(f'{r["game"]}/{r["id"]}'.lower(), {})

    def send(self, r, version):
        got = self.sent.setdefault(f'{r["game"]}/{r["id"]}', [])
        if version not in got:
            got.append(version)
            self.save()

    def put(self, r, answer):
        self.items[f'{r["game"]}/{r["id"]}/{r["fid"]}'] = dict(answer, fid=r['fid'], time=int(time.time()))

    @staticmethod
    def _sign(r):
        return [r['fid'], r['page'], r['got']['fid'] if r['got'] else 0]

    def skipped(self, r):
        """You said to leave it, and nothing newer came out since."""
        return self.skips.get(f'{r["game"]}/{r["id"]}/{r["name"]}') == self._sign(r)

    def skip(self, r, on):
        k = f'{r["game"]}/{r["id"]}/{r["name"]}'
        if on:
            self.skips[k] = self._sign(r)
        else:
            self.skips.pop(k, None)
        self.save()

    def later(self):
        saving.later('answers', self.save)

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path + '.tmp', 'w', encoding='utf-8') as f:
            f.write(json.dumps(dict(self.items, skipped=self.skips, fits=self.fits, yours=self.yours, sent=self.sent), ensure_ascii=False))
        os.replace(self.path + '.tmp', self.path)
        engine.act('write', self.path, f'Saved what Nexus said about {sum(not k.endswith("/page") for k in self.items)} files')


def due(rows, now=None, lists=None):
    """The mods to ask about, longest ago first. lists = the saved answers, if whole lists of files are asked for."""
    now = now or time.time()
    if lists is not None:
        when = {id(r): (lists.files(r) or {}).get('time', 0) for r in rows}
        return sorted((r for r in rows if r['fid'] and r['id'] != SKSE and now - when[id(r)] > FRESH), key=lambda r: (when[id(r)], r['mod'].lower()))
    return sorted((r for r in rows if r['fid'] and r['id'] != SKSE and now - r['checked'] > FRESH),
                  key=lambda r: (r['checked'], r['mod'].lower()))


def understand(res):
    """The parts of Nexus's answer that are used, or None if it isn't an answer about a file."""
    try:
        res = dict(res)
        cat = int(res.get('category_id') or 0)
        name = str(res.get('category_name') or '').upper()
        cat = {'OLD_VERSION': OLD, 'REMOVED': REMOVED, 'DELETED': REMOVED, 'ARCHIVED': ARCHIVED}.get(name, cat)
        if not cat:
            return None
        return {'cat': cat, 'version': str(res.get('version') or ''),
                'date': int(res.get('uploaded_timestamp') or 0), 'name': str(res.get('name') or '')}
    except (TypeError, ValueError):
        return None


# NOTE: Asks through MO2's own Nexus connection, a few at a time, and stops by itself if Nexus stops answering. MO2 can also
# give a mod's whole list of files, but its code for that hands out memory that's already freed, which can crash it.
# More: docs/how-it-was-made/updates.md#asking-nexus
class Asker(QObject):
    def __init__(self, org, answers, on_step, on_end):
        super().__init__()
        self.answers, self.on_step, self.on_end = answers, on_step, on_end
        self.todo, self.out, self.done, self.total, self.bad, self.stopped = [], {}, 0, 0, 0, ''
        self.bridge = org.createNexusBridge()
        self.bridge.fileInfoAvailable.connect(self._answer)
        self.bridge.requestFailed.connect(self._failed)
        self.bridge.descriptionAvailable.connect(self._page)
        self.clock = QTimer(self)
        self.clock.setInterval(1000)
        self.clock.timeout.connect(self._tick)

    def running(self):
        return bool(self.out or self.todo)

    def start(self, rows):
        if self.running() or not rows:
            return
        self.todo, self.done, self.total, self.bad, self.stopped = list(rows), 0, len(rows), 0, ''
        engine.act('read', 'nexusmods.com', f'Asking about {len(rows)} files (only their numbers are sent)')
        self.clock.start()
        self._next()

    def stop(self, why='you'):
        self.todo, self.out, self.stopped = [], {}, why
        self._end()

    def _next(self):
        while self.todo and len(self.out) < AT_ONCE:
            r = self.todo.pop(0)
            self.out[(int(r['id']), r['fid'])] = (r, time.time())
            self.bridge.requestFileInfo(r['game'] or 'SkyrimSE', int(r['id']), r['fid'], '')
        self.on_step()
        if not self.running():
            self._end()

    def _end(self):
        if self.clock.isActive():
            self.clock.stop()
            if self.done:
                self.answers.later()
            self.on_end()

    def _take(self, mod_id, file_id):
        got = self.out.pop((int(mod_id), int(file_id)), None)
        return got[0] if got else None

    def _then_page(self, r):
        """The file is outdated, and yours is made for one game version: what does the page say about the new one?"""
        judge(r, self.answers.get(r), self.answers.page(r))
        if ask_page(r):
            self.out[(int(r['id']), 0)] = (r, time.time())
            self.bridge.requestDescription(r['game'] or 'SkyrimSE', int(r['id']), '')

    def _page(self, _game, mod_id, _user, result):
        try:
            r = self._take(mod_id, 0)
            if r is None:
                return
            res = dict(result)
            if res.get('description'):
                self.answers.put_page(r, game_lines(str(res['description'])), str(res.get('version') or ''))
            self._go_on()
        except Exception as e:
            crashlog.log('Error reading an answer from Nexus', repr(e))
            self.stop('error')

    def _answer(self, _game, mod_id, file_id, _user, result):
        try:
            r = self._take(mod_id, file_id)
            if r is None:
                return
            a = understand(result)
            if a:
                self.answers.put(r, a)
                self.done, self.bad = self.done + 1, 0
                self._then_page(r)
            else:
                self.bad += 1
            self._go_on()
        except Exception as e:
            crashlog.log('Error reading an answer from Nexus', repr(e))
            self.stop('error')

    def _failed(self, _game, mod_id, file_id, _user, code, _message):
        try:
            r = self._take(mod_id, file_id)
            if r is None:
                return
            if not int(file_id):                        # only the page's text: the answer about the file is already in
                return self._go_on()
            if int(code) in (203, 404):                 # it's not there any more
                self.answers.put(r, {'cat': REMOVED})
                self.done, self.bad = self.done + 1, 0
            else:
                self.bad += 1
            self._go_on()
        except Exception as e:
            crashlog.log('Error reading an answer from Nexus', repr(e))
            self.stop('error')

    def _tick(self):
        late = [k for k, (r, t) in self.out.items() if time.time() - t > PATIENCE]
        for k in late:
            del self.out[k]
            self.bad += 1
        if late:
            self._go_on()

    def _go_on(self):
        if self.bad >= AT_ONCE:                         # nobody's answering: not signed in, offline, or over the limit
            return self.stop('quiet')
        self._next()
