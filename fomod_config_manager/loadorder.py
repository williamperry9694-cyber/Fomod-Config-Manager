"""The Load order tab without its window: finds plugins that load in the wrong place, saves your order, and lets LOOT
sort. LOOT does all the sorting; this only starts it, and shows what it moved."""
import bisect
import datetime
import functools
import json
import os
import re

from . import engine
from .finder import _name, _unquote, masterlists
from . import lang
from .lang import tr

KEEP = 40                       # saved orders per profile
ITEM = r"'(?:[^']|'')*'|\"[^\"]*\"|[^\s,\]\[{}#][^,\]\n#]*"


# ------------------------------------------------------------------- LOOT's list
# NOTE: Reads which plugins should load after which from LOOT's list. Rules that only count in some setups are left out,
# because guessing them wrong would show problems that aren't there.
# More: docs/how-it-was-made/load-order.md#what-counts-as-a-problem
def read_rules(path):
    """({plugin or pattern (lower): [names it loads after]}, {plugins LOOT knows}, [(regex, key)])."""
    with open(path, encoding='utf-8', errors='replace') as f:
        text = f.read()
    m = re.search(r'(?m)^plugins:', text)
    after, known, rx = {}, set(), []
    for b in re.split(r'(?m)^  - (?=name:)', text[m.end():] if m else '')[1:]:
        name, body = _name(b)
        key = name.lower()
        if is_pattern(name):
            try:
                rx.append((re.compile(name + r'\Z', re.I), key))
            except re.error:
                continue
        else:
            known.add(key)
        a = re.search(r'(?m)^    after:(.*(?:\n(?:      .*|[ \t]*(?=\n)))*)', body)
        if not a:
            continue
        got = []
        if a[1].lstrip().startswith('['):               # after: [ 'A.esp', 'B.esp' ]
            got = [_unquote(x) for x in re.findall(ITEM, a[1].strip()[1:]) if not x.startswith('*')]
        else:                                           # one per line; some are {name, condition}
            for part in re.split(r'(?m)^\s*- ', a[1])[1:]:
                if 'condition:' in part:
                    continue
                n = re.match(r'\s*(?:name:\s*)?(' + ITEM + ')', part)
                if n and not n[1].startswith('*'):
                    got.append(_unquote(n[1]))
        after.setdefault(key, []).extend(x.strip() for x in got)
    return after, known, rx


def is_pattern(name):
    return bool(re.search(r'[:\\*?|]', name))


class Rules:
    """LOOT's list, read once and again when LOOT updated it."""

    def __init__(self, base='', game='Skyrim Special Edition'):
        self.base, self.game, self.path, self.at = base, game, '', None
        self.after, self.known, self.rx = {}, set(), []
        self._of, self._knows = {}, {}

    def load(self):
        """(background thread)"""
        for p in masterlists(self.base, self.game)[:1]:
            at = (p, os.path.getmtime(p))
            if at != self.at:
                self.after, self.known, self.rx = read_rules(p)
                self._of, self._knows = {}, {}
                self.path, self.at = p, at
                engine.act('read', p, f'LOOT\'s list: which plugins load after which ({len(self.after)} rules)')
        return self

    # NOTE: The answers are remembered: LOOT's list has hundreds of name patterns, and trying them all on 3,000 plugins again and
    # again made dragging stutter.
    # More: docs/how-it-was-made/speed.md#very-large-lists
    def of(self, plugin):
        got = self._of.get(plugin)
        if got is None:
            got = self._of[plugin] = self.after.get(plugin.lower(), []) + [
                a for r, key in self.rx if key in self.after and r.match(plugin) for a in self.after[key]]
        return got

    def knows(self, plugin):
        got = self._knows.get(plugin)
        if got is None:
            got = self._knows[plugin] = plugin.lower() in self.known or any(r.match(plugin) for r, _k in self.rx)
        return got


# ------------------------------------------------------------------- what's wrong
# NOTE: Goes through your order once. A plugin is a problem if something it needs is missing or loads later, or if LOOT's
# list says it should come after a plugin that's below it.
# More: docs/how-it-was-made/load-order.md#what-counts-as-a-problem
def check(plugins, rules, locked=()):
    """plugins: [{'name', 'mod', 'active', 'first' (.esm or .esl: always loads before .esp), 'masters'}] in load order.
    Returns them with 'at', 'state' ('missing' | 'early' | 'loot' | 'ok' | 'off'), 'other' (the plugins it's about), 'known'.
    A plugin you locked stays 'ok' if it only goes against LOOT's list: that's what the lock is for."""
    locked = {n.lower() for n in locked}
    place = {p['name'].lower(): i for i, p in enumerate(plugins)}
    on = {p['name'].lower() for p in plugins if p['active'] or engine.is_always_active(p['name'])}    # MO2 always loads these
    first = {p['name'].lower() for p in plugins if p['first']}
    out = []
    for i, p in enumerate(plugins):
        r = dict(p, at=i, state='ok', other=[], known=rules.knows(p['name']))
        out.append(r)
        if p['name'].lower() not in on:
            r['state'] = 'off'
            continue
        gone = [m for m in p['masters'] if m.lower() not in on]
        late = [m for m in p['masters'] if place.get(m.lower(), -1) > i]
        if gone:
            r['state'], r['other'] = 'missing', gone
        elif late:
            r['state'], r['other'] = 'early', late
        else:
            below = []
            for a in rules.of(p['name']):
                names = [a]
                if is_pattern(a):
                    try:
                        names = [q['name'] for q in plugins[i + 1:] if re.fullmatch(a, q['name'], re.I)]
                    except re.error:
                        names = []
                for n in names:
                    k = n.lower()
                    # an .esm can't load after an .esp, whatever the list says
                    if k in on and place[k] > i and not (p['first'] and k not in first) and k != p['name'].lower():
                        below.append(plugins[place[k]]['name'])
            if below:
                r['state'], r['other'] = 'ok' if p['name'].lower() in locked else 'loot', list(dict.fromkeys(below))
    return out


# NOTE: A plugin that's turned on needs its masters too. This finds the ones that are off, also the masters of those.
# More: docs/how-it-was-made/load-order.md#turned-off
def needs(rows, picked):
    """(plugins that are off and needed by `picked`, plugins that are needed and not there at all)"""
    by = {r['name'].lower(): r for r in rows}
    todo, seen, off, gone = [by[n.lower()] for n in picked], {n.lower() for n in picked}, [], []
    while todo:
        for m in todo.pop(0)['masters']:
            k = m.lower()
            if k in seen:
                continue
            seen.add(k)
            if k not in by:
                if not engine.is_always_active(m):
                    gone.append(m)
            elif by[k]['state'] == 'off':
                off.append(by[k]['name'])
                todo.append(by[k])
    return off, gone


def needed_by(rows, picked):
    """The plugins that are on and need one of `picked`, also the ones that need those."""
    gone, out, more = {n.lower() for n in picked}, [], True
    while more:
        more = [r['name'] for r in rows if r['state'] != 'off' and r['name'].lower() not in gone and any(m.lower() in gone for m in r['masters'])]
        out += more
        gone |= {n.lower() for n in more}
    return out


def change(org, order=None, on=(), off=()):
    """Gives MO2 this order, and turns plugins on or off. Returns the ones MO2 didn't turn on or off."""
    import mobase
    pl = org.pluginList()
    if order:
        have = {n.lower(): n for n in pl.pluginNames()}
        pl.setLoadOrder([have[n.lower()] for n in order if n.lower() in have])
    for ns, state in ((on, mobase.PluginState.ACTIVE), (off, mobase.PluginState.INACTIVE)):
        for n in ns:
            pl.setState(n, state)
    save_list(org)
    return [n for n in on if pl.state(n) != mobase.PluginState.ACTIVE] + [n for n in off if pl.state(n) == mobase.PluginState.ACTIVE]


# ------------------------------------------------------------------- moving by hand
OFFICIAL = re.compile(r'cc[a-z]{3}sse\d{3}|_resourcepack\.esl$', re.I)


def creation_club(name):
    return bool(OFFICIAL.match(name))


@functools.lru_cache(maxsize=20000)
def fixed(name):
    """The game's own files: the game loads them first, in its own order, so they can't be moved or turned off."""
    return name.lower() in engine.BASE_PLUGINS or bool(OFFICIAL.match(name))


# NOTE: Where plugins really go when you drag them somewhere. They stop at what would crash the game: a plugin has to stay
# below everything it needs, and above everything that needs it. An .esm or .esl always stays above the .esp files.
# More: docs/how-it-was-made/load-order.md#dragging
def place(rows, picked, after):
    """`rows` in load order, `picked` names go right after the plugin `after` ('' = to the top).
    Returns (all names in the new order, {picked name: (why it stopped, plugin)} for the ones that couldn't go there)."""
    want = {n.lower() for n in picked}
    seq = [r for r in rows if r['name'].lower() not in want]
    at = next((i + 1 for i, r in enumerate(seq) if r['name'].lower() == after.lower()), 0)
    anchor, stop = seq[at - 1]['name'] if at else '', {}
    for first in (True, False):
        block = [r for r in rows if r['name'].lower() in want and bool(r['first']) == first]
        if not block:
            continue
        at = next((i + 1 for i, r in enumerate(seq) if r['name'] == anchor), 0)
        to, why = at, None
        start = max([i + 1 for i, r in enumerate(seq) if fixed(r['name'])], default=0)
        border = max([i + 1 for i, r in enumerate(seq) if r['first']], default=0)      # the last .esm or .esl
        lo, hi = (start, max(border, start)) if first else (max(border, start), len(seq))
        if to < lo:
            to, why = lo, ('game' if first or start >= border else 'first', seq[lo - 1]['name'])
        elif to > hi:
            to, why = hi, ('esp', seq[hi]['name'])
        names, needed = {r['name'].lower() for r in block}, {m.lower() for r in block for m in r['masters']}
        kid = next((i for i, r in enumerate(seq) if any(m.lower() in names for m in r['masters'])), None)
        if kid is not None and to > kid:
            to, why = kid, ('needed', seq[kid]['name'])
        need = max([i + 1 for i, r in enumerate(seq) if r['name'].lower() in needed], default=0)
        if to < need:
            to, why = need, ('needs', seq[need - 1]['name'])
        seq[to:to] = block
        if why:
            stop.update({r['name']: why for r in block})
    return [r['name'] for r in seq], stop


# NOTE: Checks the order you'd get before anything is changed, and keeps only what's new compared to now.
# More: docs/how-it-was-made/load-order.md#dragging
def causes(rows, order, on, off, rules, locked=()):
    """(problems this would cause, problems it would solve), as rows from check()."""
    by, on, off = {r['name']: r for r in rows}, set(on), set(off)
    new = check([dict(by[n], active=n in on or (by[n]['active'] and n not in off)) for n in order], rules, locked)
    was = {r['name']: r for r in rows}
    bad = ('missing', 'early', 'loot')
    return ([r for r in new if r['state'] in bad and (was[r['name']]['state'] != r['state'] or set(r['other']) - set(was[r['name']]['other']))],
            [was[r['name']] for r in new if r['state'] == 'ok' and was[r['name']]['state'] in bad])


def problems(rows):
    return [r for r in rows if r['state'] in ('missing', 'early', 'loot')]


# ------------------------------------------------------------------- what moved
# NOTE: If one plugin jumps up, all others shift by one, but only that one really moved. This finds the smallest set of
# plugins that explains the new order.
# More: docs/how-it-was-made/load-order.md#what-really-moved
def moves(old, new):
    """[(plugin, old place, new place)] of the plugins that really moved, in the new order. Only ones in both lists."""
    was = {p.lower(): i for i, p in enumerate(old)}
    both = [p for p in new if p.lower() in was]
    seq = [was[p.lower()] for p in both]
    ends, at, back = [], [], [-1] * len(seq)            # the longest run that kept its order
    for i, v in enumerate(seq):
        k = bisect.bisect_left(ends, v)
        back[i] = at[k - 1] if k else -1
        if k == len(ends):
            ends.append(v)
            at.append(i)
        else:
            ends[k], at[k] = v, i
    stay, i = set(), at[-1] if at else -1
    while i >= 0:
        stay.add(i)
        i = back[i]
    now = {p.lower(): i for i, p in enumerate(new)}
    return [(p, was[p.lower()], now[p.lower()]) for i, p in enumerate(both) if i not in stay]


def why(plugin, old, new, masters, rules):
    """Why LOOT moved it, as far as that can be known."""
    was, now = ({p.lower(): i for i, p in enumerate(x)} for x in (old, new))
    k = plugin.lower()
    fixed = [m for m in masters if m.lower() in was and was[m.lower()] > was[k] and now[m.lower()] < now[k]]
    if fixed:
        return tr('It needs {fixed}, which loads first now', fixed=fixed[0])
    for a in rules.of(plugin):
        a_ = a.lower()
        if a_ in was and a_ in now and was[a_] > was[k] and now[a_] < now[k]:
            return tr("LOOT's list says it loads after {a}", a=a)
    return tr('LOOT\'s own sorting (it doesn\'t say why)')


# ------------------------------------------------------------------- locked plugins
class Locks:
    """<data>/locked plugins - <instance>.json: {profile: [plugins that keep their place when LOOT sorts]}."""

    def __init__(self, data, inst):
        self.path = os.path.join(data, f'locked plugins - {inst}.json')
        try:
            with open(self.path, encoding='utf-8') as f:
                self.items = {str(k): [str(n) for n in v] for k, v in json.load(f).items()}
        except (OSError, ValueError, AttributeError, TypeError):
            self.items = {}

    def of(self, profile):
        return self.items.get(profile, [])

    def set(self, profile, plugins, lock):
        names = {n.lower() for n in plugins}
        left = [n for n in self.of(profile) if n.lower() not in names]
        self.items[profile] = left + (list(plugins) if lock else [])
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path + '.tmp', 'w', encoding='utf-8') as f:
            json.dump(self.items, f, ensure_ascii=False)
        os.replace(self.path + '.tmp', self.path)
        engine.act('write', self.path, f'Locked plugins ({len(self.items[profile])})')


# NOTE: What a locked plugin is tied to: the plugins above it that it needs or that change the same things, and the ones below it
# that need it or change the same things. The last one above is its anchor.
# More: docs/how-it-was-made/load-order.md#locked
def children(rows):
    """{plugin (lower): the plugins that need it (lower)}"""
    out = {}
    for r in rows:
        for m in r['masters']:
            out.setdefault(m.lower(), set()).add(r['name'].lower())
    return out


def tied(rows, name, same, kids=None):
    """`rows` in load order, `same`: {plugin: how many entries both change differently}. {'above', 'below', 'anchor', 'same', 'needs'}"""
    k, same = name.lower(), {n.lower(): v for n, v in same.items()}
    low = [r['name'].lower() for r in rows]
    at = low.index(k)
    need, kids = {m.lower() for m in rows[at]['masters']}, (children(rows) if kids is None else kids).get(k, ())
    above = [rows[i]['name'] for i in range(at) if (low[i] in need or (low[i] in same and rows[i]['active'])) and not fixed(rows[i]['name'])]
    below = [rows[i]['name'] for i in range(at + 1, len(rows)) if low[i] in kids or (low[i] in same and rows[i]['active'])]
    anchor = above[-1] if above else ''
    return {'above': above, 'below': below, 'anchor': anchor, 'same': same.get(anchor.lower(), 0), 'needs': anchor.lower() in need}


# NOTE: LOOT doesn't know about locks, so it sorts everything. After that, each locked plugin goes back behind its anchor, as far
# from it as before. So it stays if the anchor stayed, and goes along if LOOT moved the anchor. What was above it and matters
# stays above, and what was below it and matters stays below.
# More: docs/how-it-was-made/load-order.md#locked
def hold(plugins, new, locked, ties):
    """`plugins` as they were before (from read()), `new` LOOT's order, `ties`: {locked plugin (lower): tied()}.
    Returns (the order to use, [locked ones that couldn't stay])."""
    by = {p['name'].lower(): p for p in plugins}
    old = [p['name'].lower() for p in plugins]
    todo = [n.lower() for n in new]
    was, held = {k: i for i, k in enumerate(old)}, [k for k in old if k in {n.lower() for n in locked}]
    if not held or todo == old or sorted(todo) != sorted(old):
        return list(new), []
    rank = {k: i for i, k in enumerate(todo)}
    top, first = {k for k in todo if fixed(k)}, {k for k in todo if by[k]['first']}
    up = {}                                             # what has to be above it, by the game's own rules
    for k in todo:
        up[k] = {m.lower() for m in by[k]['masters'] if m.lower() in by and m.lower() != k}
        if k not in top:
            up[k] |= top
            if k not in first:
                up[k] |= first
        up[k] = {m for m in up[k] if rank[m] < rank[k]}        # what's wrong already isn't this one's to solve
    for k in held:                                      # and by the locks
        up[k] |= {n.lower() for n in ties[k]['above']}
        for n in ties[k]['below']:
            up[n.lower()].add(k)
    # an order that fits all of that, as close to LOOT's as possible. The locked ones come as soon as they can
    out, done, left = [], set(), sorted(todo, key=lambda k: (0, was[k]) if k in held else (1, rank[k]))
    while left:
        k = next((x for x in left if up[x] <= done), None)
        if k is None:                                   # they contradict each other: let go of one lock, and try again
            drop = next(x for x in left if x in held) if any(x in held for x in left) else held[-1]
            order, lost = hold(plugins, new, [n for n in locked if n.lower() != drop], ties)
            return order, [by[drop]['name']] + lost
        left.remove(k)
        out.append(k)
        done.add(k)
    down = {}
    for k in todo:
        for m in up[k]:
            down.setdefault(m, set()).add(k)
    under = {}
    for k in held:                                      # everything that has to stay below it, also through others
        go, seen = [k], set()
        while go:
            for x in down.get(go.pop(), ()):
                if x not in seen:
                    seen.add(x)
                    go.append(x)
        under[k] = seen
    # now give each locked one its distance to its anchor back, as far as there's room
    out = [k for k in out if k not in held]
    for k in held * 4:                                  # more than once: one that moves in above shifts the others by one
        if k in out:
            out.remove(k)
        at = {x: i for i, x in enumerate(out)}
        anchor = ties[k]['anchor'].lower()
        want = at[anchor] + was[k] - was[anchor] if anchor in at else was[k]
        lo = max((at[x] + 1 for x in up[k] if x in at), default=0)
        hi = min((at[x] for x in under[k] if x in at), default=len(out))
        out.insert(max(lo, min(want, hi)), k)
    return [by[k]['name'] for k in out], []


# ------------------------------------------------------------------- saved orders
class Orders:
    """<data>/load orders - <instance>.json: orders you can go back to, newest first."""

    def __init__(self, data, inst):
        self.path = os.path.join(data, f'load orders - {inst}.json')
        try:
            with open(self.path, encoding='utf-8') as f:
                self.items = [x for x in json.load(f) if x.get('order')]
        except (OSError, ValueError, AttributeError):
            self.items = []

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path + '.tmp', 'w', encoding='utf-8') as f:
            json.dump(self.items, f, ensure_ascii=False)
        os.replace(self.path + '.tmp', self.path)
        engine.act('write', self.path, f'Saved load orders ({len(self.items)})')

    def of(self, profile):
        return [x for x in self.items if x.get('profile') == profile]

    # NOTE: Saves the order as it is now. If the newest saved one is the same, that one is used, so the list stays short.
    # More: docs/how-it-was-made/load-order.md#going-back
    def add(self, order, profile, label):
        """Returns the saved entry."""
        mine = self.of(profile)
        if mine and mine[0]['order'] == list(order):
            if label not in mine[0]['label'] and not label.startswith('First'):
                mine[0]['label'] = label
                self.save()
            return mine[0]
        x = {'time': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'label': label, 'profile': profile, 'order': list(order)}
        self.items.insert(0, x)
        for old in self.of(profile)[KEEP:]:
            self.items.remove(old)
        self.save()
        return x

    def daily(self, order, profile):
        """Once a day, the first order that's seen, if it changed since the last saved one."""
        mine = self.of(profile)
        if order and not (mine and (mine[0]['time'][:10] == f'{datetime.date.today()}' or mine[0]['order'] == list(order))):
            self.add(order, profile, 'First start of the day')


# ------------------------------------------------------------------- MO2
def read(org):
    """Your plugins in load order, for check(). (UI thread: it asks MO2)"""
    import mobase
    pl = org.pluginList()
    out = []
    for n in sorted(pl.pluginNames(), key=pl.priority):
        first = n.lower().endswith(('.esm', '.esl'))
        try:
            first = first or pl.isMasterFlagged(n)
        except Exception:
            pass
        out.append({'name': n, 'mod': pl.origin(n), 'active': pl.state(n) == mobase.PluginState.ACTIVE, 'first': first,
                    'masters': list(pl.masters(n))})
    return out


def names(org):
    pl = org.pluginList()
    return sorted(pl.pluginNames(), key=pl.priority)


def day(x):
    t = datetime.datetime.strptime(x['time'], '%Y-%m-%d %H:%M:%S')
    if lang.CODE[0] != lang.ENGLISH:
        return f'{lang.date(t, "d MMM")}, {t:%H:%M}'
    return f'{t:%b} {t.day}, {t:%H:%M}'


# NOTE: What a plugin changes in MO2's plugin list, the order or what's on, is only changed in memory. Moving the last plugin
# to the place it's already in makes MO2 redraw the list and save it. The order stays the same.
# More: docs/how-it-was-made/load-order.md#going-back
def save_list(org):
    now = names(org)
    if now:
        org.pluginList().setPriority(now[-1], len(now) - 1)


def put(org, order):
    """Give MO2 this order. Plugins that are gone are skipped, and new ones go to the end. True if MO2 has it now."""
    pl = org.pluginList()
    have = {n.lower(): n for n in pl.pluginNames()}
    want = [have[n.lower()] for n in order if n.lower() in have]
    pl.setLoadOrder(want)
    save_list(org)
    return names(org)[:len(want)] == want


# ------------------------------------------------------------------- LOOT
# NOTE: Finds LOOT: the one set up in MO2 first (with its own settings), then the one you picked, then the usual folders.
# More: docs/how-it-was-made/load-order.md#letting-loot-sort
def find_loot(org, picked=''):
    """(LOOT.exe, arguments) or ('', '')."""
    base = org.basePath()
    try:
        with open(os.path.join(base, 'ModOrganizer.ini'), encoding='utf-8', errors='replace') as f:
            ini = f.read()
        for n, exe in re.findall(r'(?im)^(\d+)\\binary=(.*loot\.exe)\s*$', ini):
            if os.path.isfile(exe.strip()):
                a = re.search(rf'(?m)^{n}\\arguments=(.*)$', ini)
                a = a[1].strip() if a else ''
                if a[:1] == '"' and a[-1:] == '"' and len(a) > 1:
                    a = re.sub(r'\\(.)', r'\1', a[1:-1])
                return os.path.normpath(exe.strip()), a
    except OSError:
        pass
    up = os.path.dirname(os.path.dirname(base))
    spots = [picked, os.path.join(base, 'tools', 'LOOT', 'LOOT.exe'), os.path.join(up, 'tools', 'LOOT', 'LOOT.exe')]
    for v, *rest in (('LOCALAPPDATA', tr('Programs'), 'LOOT'), ('ProgramFiles', 'LOOT'), ('ProgramFiles(x86)', 'LOOT')):
        if os.environ.get(v):
            spots.append(os.path.join(os.environ[v], *rest, 'LOOT.exe'))
    return next((os.path.normpath(p), '') for p in spots if p and os.path.isfile(p)) if any(p and os.path.isfile(p) for p in spots) else ('', '')


def arguments(args, game, game_dir):
    """LOOT's own arguments, plus the ones that make it sort by itself and close. It needs to know the game for that."""
    if '--game=' not in args and '--game ' not in args:
        args += f' --game="{game}" --game-path="{game_dir}"'
    return (args if '--auto-sort' in args else args + ' --auto-sort').strip()


def loot_errors(args, since):
    """The errors in LOOT's own log since this moment (newest last)."""
    m = re.search(r'--loot-data-path="?([^"]+?)"?(?:\s--|$)', args)
    log = os.path.join(m[1] if m else os.path.join(os.environ.get('LOCALAPPDATA', ''), 'LOOT'), 'LOOTDebugLog.txt')
    try:
        if os.path.getmtime(log) < since:
            return []
        with open(log, encoding='utf-8', errors='replace') as f:
            return [x[1].strip() for x in re.finditer(r'(?m)^\[[\d:.]+\] \[(?:error|critical|fatal)\]: (.+)$', f.read())]
    except OSError:
        return []


# NOTE: Starts LOOT through MO2, so it sees your mods. LOOT sorts, saves and closes by itself; MO2 waits for that.
# More: docs/how-it-was-made/load-order.md#letting-loot-sort
def run_loot(org, exe, args):
    """'' if LOOT ran to the end, else what went wrong."""
    engine.act('run', exe, f'Sort the load order ({args})')
    try:
        h = org.startApplication(exe, [args], os.path.dirname(exe))
    except Exception as e:
        return tr("MO2 couldn't start LOOT: {e}", e=e)
    if not h or h == -1 or h == 0xFFFFFFFFFFFFFFFF:
        return tr('MO2 couldn\'t start LOOT.')
    ok, _code = org.waitForApplication(h, True)
    return '' if ok else tr('You unlocked MO2 before LOOT was done, so there is nothing to compare yet. Wait until LOOT has closed.')
