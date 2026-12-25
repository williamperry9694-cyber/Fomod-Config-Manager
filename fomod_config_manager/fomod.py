"""FOMOD installer format (ModuleConfig.xml) - parser, conditions and install plan.

Written from the public FOMOD schema (ModuleConfig 5.x). No MO2 or Qt imports,
so it can be tested on its own.
"""
import re
import xml.etree.ElementTree as ET

from .lang import tr

GROUP_TYPES = ('SelectAtLeastOne', 'SelectAtMostOne', 'SelectExactlyOne', 'SelectAll', 'SelectAny')
REQUIRED, RECOMMENDED, OPTIONAL, NOT_USABLE, COULD_BE_USABLE = (
    'Required', 'Recommended', 'Optional', 'NotUsable', 'CouldBeUsable')


def _decode(raw):
    if isinstance(raw, str):
        return raw
    for bom, enc in ((b'\xef\xbb\xbf', 'utf-8'), (b'\xff\xfe', 'utf-16-le'), (b'\xfe\xff', 'utf-16-be')):
        if raw.startswith(bom):
            return raw[len(bom):].decode(enc, 'replace')
    if len(raw) > 1 and raw[1:2] == b'\x00':
        return raw.decode('utf-16-le', 'replace')
    try:
        return raw.decode('utf-8')
    except UnicodeDecodeError:
        return raw.decode('cp1252', 'replace')


def npath(p):
    p = (p or '').replace('\\', '/').strip()
    p = re.sub(r'(^|/)\.(?=/|$)', '', p)       # drop "." segments: "./interface" -> "interface"
    p = re.sub(r'/+', '/', p)
    return p.strip('/')


def _ver(v):
    return tuple(int(x) for x in re.findall(r'\d+', v or '')[:4]) or (0,)


# --------------------------------------------------------------------------- model
class Dep:
    """A dependency tree: op 'And'/'Or' over items.
    Items: ('file', name, state) | ('flag', name, value) | ('game', version) |
           ('fose', version) | ('fomm', version) | Dep"""

    def __init__(self, op='And', items=None):
        self.op = op
        self.items = items or []

    # NOTE: Answers a condition like "only if this plugin is active". Conditions can hold other conditions.
    # More: docs/how-it-was-made/installer.md#reading-the-installer
    def evaluate(self, env):
        if not self.items:
            return True
        res = (self._one(i, env) for i in self.items)
        return all(res) if self.op != 'Or' else any(res)

    @staticmethod
    def _one(i, env):
        if isinstance(i, Dep):
            return i.evaluate(env)
        kind = i[0]
        if kind == 'file':
            return env.plugin_state(i[1]) == i[2]
        if kind == 'flag':
            return env.flags.get(i[1], '') == (i[2] or '')
        if kind == 'game':
            return _ver(env.game_version) >= _ver(i[1])
        if kind == 'fose':
            return env.script_extender
        return True     # fomm / unknown: treat as met

    def files(self):
        """(name, state) of every file condition, nested included."""
        out = []
        for i in self.items:
            if isinstance(i, Dep):
                out += i.files()
            elif i[0] == 'file':
                out.append((i[1], i[2]))
        return out


class FileOp:
    __slots__ = ('kind', 'source', 'dest', 'priority', 'always', 'if_usable', 'order')

    def __init__(self, kind, source, dest, priority=0, always=False, if_usable=False, order=0):
        self.kind, self.source, self.dest = kind, source, dest
        self.priority, self.always, self.if_usable, self.order = priority, always, if_usable, order

    def target(self):
        """Where it lands. file: full path (empty dest = same name at the root, None = same path);
        folder: the folder its contents go into ('' = data root)."""
        if self.kind == 'file':
            if self.dest is None:
                return self.source
            d = npath(self.dest)
            return d if d else self.source.split('/')[-1]
        return self.source if self.dest is None else npath(self.dest)


class Plugin:
    def __init__(self, name):
        self.name = name
        self.desc = ''
        self.image = ''
        self.files = []
        self.flags = {}
        self.default_type = OPTIONAL
        self.patterns = []          # [(Dep, type)]

    def type_for(self, env):
        for dep, t in self.patterns:
            if dep.evaluate(env):
                return t
        return self.default_type

    def file_deps(self):
        out = []
        for dep, t in self.patterns:
            if t in (RECOMMENDED, REQUIRED, OPTIONAL, COULD_BE_USABLE):
                out += [f for f, s in dep.files() if s == 'Active']
        seen = []
        for f in out:
            if f.lower() not in [x.lower() for x in seen]:
                seen.append(f)
        return seen


class Group:
    def __init__(self, name, gtype):
        self.name = name
        self.type = gtype if gtype in GROUP_TYPES else 'SelectAny'
        self.plugins = []


class Step:
    def __init__(self, name):
        self.name = name
        self.visible = None
        self.groups = []


class Module:
    def __init__(self):
        self.name = ''
        self.image = ''
        self.required = []
        self.steps = []
        self.conditional = []       # [(Dep, [FileOp])]
        self.version = ''
        self.author = ''


# --------------------------------------------------------------------------- parsing
def _strip_ns(x):
    x = re.sub(r'\sxmlns(:\w+)?="[^"]*"', '', x)
    x = re.sub(r'\s\w+:\w+="[^"]*"', '', x)
    return x


def _sorted(items, order, key):
    if order == 'Explicit':
        return items
    rev = order == 'Descending'
    return sorted(items, key=lambda i: key(i).lower(), reverse=rev)


def _parse_dep(el):
    if el is None:
        return None
    d = Dep(el.get('operator') or 'And')
    for c in el:
        t = c.tag
        if t == 'fileDependency':
            d.items.append(('file', (c.get('file') or '').strip(), (c.get('state') or 'Active').strip()))
        elif t == 'flagDependency':
            d.items.append(('flag', c.get('flag') or '', c.get('value') or ''))
        elif t == 'gameDependency':
            d.items.append(('game', c.get('version') or ''))
        elif t == 'foseDependency':
            d.items.append(('fose', c.get('version') or ''))
        elif t == 'fommDependency':
            d.items.append(('fomm', c.get('version') or ''))
        elif t == 'dependencies':
            d.items.append(_parse_dep(c))
    return d


_counter = [0]


def _parse_files(el):
    out = []
    if el is None:
        return out
    for c in el:
        if c.tag not in ('file', 'folder'):
            continue
        _counter[0] += 1
        try:
            prio = int(c.get('priority') or 0)
        except ValueError:
            prio = 0
        dest = c.get('destination')
        out.append(FileOp(c.tag, npath(c.get('source')), dest if dest is None else npath(dest), prio,
                          (c.get('alwaysInstall') or '').lower() == 'true',
                          (c.get('installIfUsable') or '').lower() == 'true', _counter[0]))
    return out


# NOTE: Turns the installer script (ModuleConfig.xml) into pages, groups and options. No window or MO2 needed, so
# it can be tested alone.
# More: docs/how-it-was-made/installer.md#reading-the-installer
def parse(raw):
    """ModuleConfig.xml bytes/str -> Module. Raises ValueError on unreadable XML."""
    x = _strip_ns(_decode(raw))
    x = re.sub(r'^[^<]+', '', x)
    try:
        root = ET.fromstring(x)
    except ET.ParseError as e:
        raise ValueError(tr('ModuleConfig.xml is not valid XML: {e}', e=e))
    m = Module()
    m.name = (root.findtext('moduleName') or '').strip()
    img = root.find('moduleImage')
    m.image = npath(img.get('path')) if img is not None else ''
    m.required = _parse_files(root.find('requiredInstallFiles'))
    steps_el = root.find('installSteps')
    if steps_el is not None:
        steps = []
        for st in steps_el.findall('installStep'):
            s = Step(st.get('name') or '')
            vis = st.find('visible')
            if vis is not None:
                inner = vis.find('dependencies')
                s.visible = _parse_dep(inner if inner is not None else vis)
            gl = st.find('optionalFileGroups')
            groups = []
            if gl is not None:
                for g in gl.findall('group'):
                    grp = Group(g.get('name') or '', g.get('type') or 'SelectAny')
                    pl = g.find('plugins')
                    plugins = []
                    if pl is not None:
                        for p in pl.findall('plugin'):
                            plugins.append(_parse_plugin(p))
                        grp.plugins = _sorted(plugins, pl.get('order') or 'Ascending', lambda p: p.name)
                    groups.append(grp)
                groups = _sorted(groups, gl.get('order') or 'Ascending', lambda g: g.name)
            s.groups = groups
            steps.append(s)
        m.steps = _sorted(steps, steps_el.get('order') or 'Ascending', lambda s: s.name)
    cfi = root.find('conditionalFileInstalls')
    if cfi is not None:
        pats = cfi.find('patterns')
        for pat in (pats.findall('pattern') if pats is not None else []):
            m.conditional.append((_parse_dep(pat.find('dependencies')) or Dep(), _parse_files(pat.find('files'))))
    return m


def _parse_plugin(p):
    pl = Plugin((p.get('name') or '').strip())
    pl.desc = (p.findtext('description') or '').strip()
    img = p.find('image')
    pl.image = npath(img.get('path')) if img is not None else ''
    pl.files = _parse_files(p.find('files'))
    cf = p.find('conditionFlags')
    if cf is not None:
        for f in cf.findall('flag'):
            pl.flags[f.get('name') or ''] = (f.text or '').strip()
    td = p.find('typeDescriptor')
    if td is not None:
        t = td.find('type')
        if t is not None:
            pl.default_type = t.get('name') or OPTIONAL
        dt = td.find('dependencyType')
        if dt is not None:
            d = dt.find('defaultType')
            if d is not None:
                pl.default_type = d.get('name') or OPTIONAL
            pats = dt.find('patterns')
            for pat in (pats.findall('pattern') if pats is not None else []):
                ty = pat.find('type')
                pl.patterns.append((_parse_dep(pat.find('dependencies')) or Dep(),
                                    ty.get('name') if ty is not None else OPTIONAL))
    return pl


def parse_info(raw):
    """fomod/info.xml -> dict(name, author, version, website)."""
    try:
        root = ET.fromstring(_strip_ns(_decode(raw)).lstrip('\ufeff'))
    except Exception:
        return {}
    return {k: (root.findtext(t) or '').strip() for k, t in
            (('name', 'Name'), ('author', 'Author'), ('version', 'Version'), ('website', 'Website'))}


# --------------------------------------------------------------------------- session
class Env:
    def __init__(self, plugin_state, game_version='', script_extender=True):
        self.plugin_state = plugin_state      # callable(name) -> 'Active'|'Inactive'|'Missing'
        self.game_version = game_version
        self.script_extender = script_extender
        self.flags = {}


# NOTE: One run through an installer: what's ticked, which pages that shows, and which files it installs.
# More: docs/how-it-was-made/installer.md#reading-the-installer
class Session:
    """Selections for one install, step by step. Keys: (step index, group index) -> [plugin names]."""

    def __init__(self, module, env, previous=None, own_before=None):
        self.m = module
        self.env = env
        self.sel = {}
        self.own_before = own_before or {}    # not-usable options you picked anyway last time, same keys
        self.previous = previous or {}        # {(step name, group name): [option names]} lowercased keys
        self.visited = set()
        self.own_risk = set()                 # (i, gi, name) picked although the installer calls it not usable

    # flags as of the start of step i (from visible earlier steps' selections)
    def flags_before(self, i):
        flags = {}
        for si in range(i):
            if not self.is_visible(si, flags):
                continue
            for gi, g in enumerate(self.m.steps[si].groups):
                for p in g.plugins:
                    if p.name in self.sel.get((si, gi), []):
                        flags.update(p.flags)
        return flags

    # NOTE: A page can depend on what you ticked before it, so this is asked again after every tick.
    # More: docs/how-it-was-made/installer.md#reading-the-installer
    def is_visible(self, i, flags=None):
        st = self.m.steps[i]
        if st.visible is None:
            return True
        self.env.flags = self.flags_before(i) if flags is None else flags
        return st.visible.evaluate(self.env)

    def visible_steps(self):
        return [i for i in range(len(self.m.steps)) if self.is_visible(i)]

    def types(self, i):
        """{(gi, plugin name): type} for step i, evaluated with the flags at that point."""
        self.env.flags = self.flags_before(i)
        return {(gi, p.name): p.type_for(self.env)
                for gi, g in enumerate(self.m.steps[i].groups) for p in g.plugins}

    def prev_for(self, i, gi):
        st, g = self.m.steps[i], self.m.steps[i].groups[gi]
        return self.previous.get((st.name.lower(), g.name.lower()))

    def defaults(self, i, use_previous=True):
        """Starting selection for each group of step i."""
        self.sel.update(self.default_pick(i, use_previous))

    def default_pick(self, i, use_previous=True):
        """What defaults() would select on step i, without changing anything."""
        out = {}
        types = self.types(i)
        for gi, g in enumerate(self.m.steps[i].groups):
            names = [p.name for p in g.plugins]
            usable = [n for n in names if types[(gi, n)] != NOT_USABLE]
            forced = [n for n in names if types[(gi, n)] == REQUIRED]
            prev = self.prev_for(i, gi) if use_previous else None
            if g.type == 'SelectAll':
                pick = list(names)
            elif prev is not None:
                pl = [p.lower() for p in prev]
                own = {x.lower() for x in self.own_before.get((self.m.steps[i].name.lower(), g.name.lower()), ())}
                pick = [n for n in names if n.lower() in pl and (n in usable or n.lower() in own)]
            else:
                pick = [n for n in usable if types[(gi, n)] == RECOMMENDED]
            pick = list(dict.fromkeys(forced + pick))
            if g.type in ('SelectExactlyOne', 'SelectAtMostOne') and len(pick) > 1:
                pick = pick[:1]
            if g.type in ('SelectExactlyOne', 'SelectAtLeastOne') and not pick and usable:
                pick = [usable[0]]
            out[(i, gi)] = pick
        return out

    def nothing_usable(self, i, gi, types=None):
        """Every option of this group is marked not usable: then nothing has to be picked."""
        types = self.types(i) if types is None else types
        g = self.m.steps[i].groups[gi]
        return bool(g.plugins) and all(types.get((gi, p.name)) == NOT_USABLE for p in g.plugins)

    def problems(self, i):
        out = []
        types = self.types(i)
        for gi, g in enumerate(self.m.steps[i].groups):
            n = len(self.sel.get((i, gi), []))
            if self.nothing_usable(i, gi, types):
                continue
            if g.type in ('SelectExactlyOne', 'SelectAtLeastOne') and n == 0 and g.plugins:
                out.append(tr('"{name}": pick {what} option', name=g.name, what=tr("one") if g.type == "SelectExactlyOne" else tr("at least one")))
        return out

    def final_flags(self):
        return self.flags_before(len(self.m.steps))

    def chosen(self):
        """[(step name, group name, [names])] for visible steps."""
        out = []
        for i in self.visible_steps():
            st = self.m.steps[i]
            for gi, g in enumerate(st.groups):
                out.append((st.name, g.name, list(self.sel.get((i, gi), []))))
        return out

    # NOTE: Which files get installed with these ticks, in order. If two options bring the same file, the higher
    # priority wins.
    # More: docs/how-it-was-made/installer.md#reading-the-installer
    def plan(self):
        """Ordered FileOps to install (lowest priority first; later ones overwrite)."""
        ops = list(self.m.required)
        vis = set(self.visible_steps())
        for i, st in enumerate(self.m.steps):
            types = self.types(i) if i in vis else {}
            for gi, g in enumerate(st.groups):
                picked = set(self.sel.get((i, gi), [])) if i in vis else set()
                for p in g.plugins:
                    usable = types.get((gi, p.name), OPTIONAL) != NOT_USABLE
                    for f in p.files:
                        if p.name in picked or f.always or (f.if_usable and usable and i in vis):
                            ops.append(f)
        self.env.flags = self.final_flags()
        for dep, files in self.m.conditional:
            if dep.evaluate(self.env):
                ops += files
        return sorted(ops, key=lambda f: (f.priority, f.order))

    def _steps_record(self):
        out = []
        for i in self.visible_steps():
            st = self.m.steps[i]
            types, groups = self.types(i), []
            for gi, g in enumerate(st.groups):
                rec = {'name': g.name, 'selected': list(self.sel.get((i, gi), []))}
                own = [n for n in rec['selected'] if types.get((gi, n)) == NOT_USABLE]
                if own:
                    rec['not_usable'] = own
                groups.append(rec)
            out.append({'name': st.name, 'groups': groups})
        return out

    def record(self, archive=''):
        import datetime
        return {'v': 1, 'source': 'installer', 'archive': archive,
                'date': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
                'steps': self._steps_record(),
                'flags': self.final_flags()}


def own_from_record(rec):
    """Options picked last time although the installer called them not usable (your call then, kept now)."""
    return {((st.get('name') or '').lower(), (g.get('name') or '').lower()): list(g['not_usable'])
            for st in (rec or {}).get('steps', []) for g in st.get('groups', []) if g.get('not_usable')}


# NOTE: Turns saved choices back into ticks. They're kept by page and group name, so a newer version may have more
# pages.
# More: docs/how-it-was-made/installer.md#remembering-your-choices
def previous_from_record(rec):
    out = {}
    for st in (rec or {}).get('steps', []):
        for g in st.get('groups', []):
            if g.get('unsure'):
                continue          # couldn't tell from the files: let the installer's defaults decide
            out[((st.get('name') or '').lower(), (g.get('name') or '').lower())] = list(g.get('selected', []))
    return out


_IDX = {}


def expand(ops, names, prefix=''):
    """Resolve FileOps against archive file names -> {target path (lower): (source path, target path)}.
    names: every file path in the archive (folders optional)."""
    key = (id(names), len(names))
    idx = _IDX.get(key)
    if idx is None:                       # the archive's file index, built once per file list
        idx = {}
        for n in names:
            nn = npath(n)
            if nn and not n.endswith(('/', '\\')):
                idx[nn.lower()] = nn
        _IDX.clear()
        _IDX[key] = idx
    out = {}
    pre = npath(prefix)
    pre = pre + '/' if pre else ''
    for op in ops:
        src = (pre + op.source).lower()
        tgt = op.target()
        if op.kind == 'file':
            if src in idx:
                out[tgt.lower()] = (idx[src], tgt)
        else:
            base = (src.rstrip('/') + '/') if op.source else pre.lower()
            for k, real in idx.items():
                if not k.startswith(base):
                    continue
                rel = real[len(base):]
                if not rel or (not op.source and rel.lower().startswith('fomod/')):
                    continue
                t = f'{tgt}/{rel}' if tgt else rel
                out[t.lower()] = (real, t)
    return out
