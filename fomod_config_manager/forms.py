"""Fomod & Config Manager - plugins made for the 2011 Skyrim ("form 43"), and converting them. EXPERIMENTAL.

A plugin's form number says which game its entries (records) were written for: 43 is the 2011 game, 44 Special Edition.
Special Edition still reads old entries: Bethesda's own Skyrim.esm holds over 800,000 of them under a form 44 header.
So this converter changes as little as it can:

  1. the form number in the plugin's header, 43 (or lower) -> 44
  2. weapons: their critical hit data (CRDT) goes from the old 16 byte layout to the new 24 byte one. It's the one thing the
     game misreads, and Bethesda converted every weapon in its own files
  3. ammo: the weight Special Edition added (0.1, like 85 of the 87 kinds in Bethesda's files; the old game had none)

Every other entry stays byte for byte as it was, its own older number included. An entry is only left like that if
Bethesda's files hold old entries of the same kind (AS_IS), or every field in it has a size the form 44 version has too
(LAYOUT). If one doesn't fit, nothing is converted and the reason is given."""
import collections
import datetime
import hashlib
import json
import os
import struct
import zlib

from . import engine, patcher
from .forms_layout import AS_IS, LAYOUT

NEW = 44
AMMO_WEIGHT = struct.pack('<f', 0.1)
MAX_SIZE = 300_000_000
COMPRESSED = 0x40000
NAMES = {'ACHR': 'placed character', 'ACTI': 'activator', 'ALCH': 'potion or food', 'AMMO': 'ammo', 'ARMA': 'armor model',
         'ARMO': 'armor', 'AVIF': 'skill or perk tree', 'BOOK': 'book', 'BPTD': 'body part', 'CELL': 'cell', 'CLAS': 'class',
         'COBJ': 'crafting recipe', 'CONT': 'container', 'CSTY': 'combat style', 'DIAL': 'dialogue topic', 'DOOR': 'door',
         'EFSH': 'effect shader', 'ENCH': 'enchantment', 'EXPL': 'explosion', 'EYES': 'eyes', 'FACT': 'faction',
         'FLOR': 'harvestable plant', 'FLST': 'form list', 'FURN': 'furniture', 'GLOB': 'global variable', 'GMST': 'game setting',
         'GRAS': 'grass', 'HAZD': 'hazard', 'HDPT': 'head part', 'IDLE': 'animation', 'IMAD': 'image effect',
         'IMGS': 'image space', 'INFO': 'dialogue line', 'INGR': 'ingredient', 'KEYM': 'key', 'KYWD': 'keyword',
         'LAND': 'land', 'LCTN': 'location', 'LIGH': 'light', 'LSCR': 'loading screen', 'LVLI': 'leveled item list',
         'LVLN': 'leveled character list', 'MESG': 'message', 'MGEF': 'magic effect', 'MISC': 'misc item', 'NAVI': 'navigation map',
         'NAVM': 'navigation mesh', 'NPC_': 'character', 'OTFT': 'outfit', 'PACK': 'AI package', 'PERK': 'perk',
         'PROJ': 'projectile', 'QUST': 'quest', 'RACE': 'race', 'REFR': 'placed object', 'REGN': 'region', 'SCEN': 'scene',
         'SCRL': 'scroll', 'SHOU': 'shout', 'SLGM': 'soul gem', 'SNDR': 'sound', 'SOUN': 'sound marker', 'SPEL': 'spell',
         'STAT': 'static object', 'TREE': 'tree', 'TXST': 'texture set', 'WATR': 'water', 'WEAP': 'weapon', 'WOOP': 'word of power',
         'WRLD': 'world', 'WTHR': 'weather'}


class CantConvert(Exception):
    """Why a plugin is left alone. The text is shown to the user."""


def kind(sig, n=1):
    """'3 weapons' / 'weapon'"""
    name = NAMES.get(sig)
    if name is None:
        return f'{n:,} {sig} entr{"y" if n == 1 else "ies"}'
    if n == 1:
        return f'1 {name}'
    if name in ('ammo', 'armor', 'eyes', 'furniture', 'grass', 'land', 'water', 'weather', 'potion or food'):
        return f'{n:,} {name} entries'
    return f'{n:,} {name}es' if name.endswith(('s', 'x', 'sh')) else f'{n:,} {name[:-1]}ies' if name.endswith('ty') else f'{n:,} {name}s'


# --------------------------------------------------------------------------- reading
class Rec:
    __slots__ = ('sig', 'pos', 'size', 'flags', 'id', 'ver', 'head')

    def __init__(self, buf, pos):
        self.sig = buf[pos:pos + 4].decode('latin-1')
        self.size, self.flags, self.id = struct.unpack_from('<III', buf, pos + 4)
        self.ver = struct.unpack_from('<H', buf, pos + 20)[0]
        self.pos = pos

    def data(self, buf):
        d = bytes(buf[self.pos + 24:self.pos + 24 + self.size])
        if not self.flags & COMPRESSED:
            return d
        try:
            out = zlib.decompress(d[4:])
        except zlib.error as e:
            raise CantConvert(f'{self.sig} {self.id:08X} is damaged (its compressed data can\'t be read: {e})')
        if len(out) != struct.unpack_from('<I', d)[0]:
            raise CantConvert(f'{self.sig} {self.id:08X} is damaged (its data has another length than it says)')
        return out


# NOTE: Goes through every entry in the plugin, and checks that everything fits exactly.
# More: docs/form-converter.md#what-happens-when-you-press-convert
def walk(buf, start=0, end=None, path=()):
    """Every record, in file order. Checks that groups and records fit exactly in what holds them."""
    end = len(buf) if end is None else end
    pos = start
    while pos < end:
        if pos + 24 > end:
            raise CantConvert(f'the file isn\'t put together the way it should be (at byte {pos:,})')
        sig, size = bytes(buf[pos:pos + 4]), struct.unpack_from('<I', buf, pos + 4)[0]
        if sig == b'GRUP':
            if size < 24 or pos + size > end:
                raise CantConvert(f'a group in the file has the wrong size (at byte {pos:,})')
            yield from walk(buf, pos + 24, pos + size, path + (pos,))
            pos += size
        else:
            if not all(48 <= c <= 90 or c == 95 for c in sig) or pos + 24 + size > end:
                raise CantConvert(f'something in the file can\'t be read (at byte {pos:,})')
            r = Rec(buf, pos)
            r.head = path
            yield r
            pos += 24 + size


def fields(d, what=''):
    """[(name, start of its data, size)] of one record's data."""
    out, i, big = [], 0, None
    while i < len(d):
        if i + 6 > len(d):
            raise CantConvert(f'{what} is damaged (a field is cut off)')
        sig, size = d[i:i + 4].decode('latin-1'), struct.unpack_from('<H', d, i + 4)[0]
        if sig == 'XXXX':                               # the next field is too big for a 16 bit size
            big = struct.unpack_from('<I', d, i + 6)[0]
            i += 6 + size
            continue
        size, big = (size if big is None else big), None
        if i + 6 + size > len(d):
            raise CantConvert(f'{what} is damaged (field {sig} is longer than the entry)')
        out.append((sig, i + 6, size))
        i += 6 + size
    return out


def editor_id(d):
    if d[:4] == b'EDID':
        n = struct.unpack_from('<H', d, 4)[0]
        return d[6:6 + n].rstrip(b'\0').decode('cp1252', 'replace')
    return ''


def header(path):
    """(form number, plugin version) or None if it isn't a plugin."""
    try:
        with open(path, 'rb') as f:
            b = f.read(34)
    except OSError:
        return None
    if len(b) < 34 or b[:4] != b'TES4':
        return None
    return struct.unpack_from('<H', b, 20)[0], round(struct.unpack_from('<f', b, 30)[0], 2)


# --------------------------------------------------------------------------- the plan: what would change, before anything does
# NOTE: Moves a weapon's critical hit data to the new layout. The values stay the same.
# More: docs/form-converter.md#what-it-changes
def fix_weapon(d, what):
    """Critical hit data in the 16 byte layout -> (new data, sentence), or None if it's in the new one already."""
    for sig, at, size in fields(d, what):
        if sig != 'CRDT':
            continue
        if size == 24:
            return None
        if size != 16:
            raise CantConvert(f'{what}: its critical hit data has a size nobody uses ({size} bytes)')
        dmg, u1, mult, flags, effect = struct.unpack_from('<HHfB3xI', d, at)
        new = struct.pack('<HHfB7xI4x', dmg, u1, mult, flags, effect)
        said = (f'critical damage {dmg}, multiplier {mult:g}, '
                + (f'effect {effect:08X} kept (the game would have lost it)' if effect else 'no critical effect'))
        return d[:at - 2] + struct.pack('<H', 24) + new + d[at + 16:], said
    return None


# NOTE: Adds the weight that Special Edition's ammo has.
# More: docs/form-converter.md#what-it-changes
def fix_ammo(d, what):
    for sig, at, size in fields(d, what):
        if sig == 'DATA':
            if size == 20:
                return None
            if size != 16:
                raise CantConvert(f'{what}: its DATA field has a size nobody uses ({size} bytes)')
            return d[:at - 2] + struct.pack('<H', 20) + d[at:at + 16] + AMMO_WEIGHT + d[at + 16:], 'weight 0.1 added'
    return None


FIXES = {'WEAP': fix_weapon, 'AMMO': fix_ammo}


# NOTE: Works out everything converting would do, without writing anything. This is what you read first.
# More: docs/form-converter.md#what-it-leaves-alone-and-why
def plan(path):
    """Read the plugin and work out exactly what converting would do. Nothing is written.
    -> dict: form, version, entries, kinds, old {kind: {'n', 'why'}}, changes [{'pos','sig','id','name','said','data'}], stop (why
    it can't be converted, or '')"""
    size = os.path.getsize(path)
    if size > MAX_SIZE:
        raise CantConvert(f'the file is too big ({size / 1e6:.0f} MB)')
    with open(path, 'rb') as f:
        buf = f.read()
    if buf[:4] != b'TES4':
        raise CantConvert('this isn\'t a Skyrim plugin')
    out = {'path': path, 'size': size, 'md5': hashlib.md5(buf).hexdigest(), 'form': struct.unpack_from('<H', buf, 20)[0],
           'version': header(path)[1], 'kinds': {}, 'old': {}, 'changes': [], 'stop': '', 'entries': 0}
    kinds, old, bad, grows, ofst = collections.Counter(), {}, {}, False, False
    try:
        for r in walk(buf):
            if r.sig == 'TES4':
                continue
            kinds[r.sig] += 1
            fix = FIXES.get(r.sig)
            if r.sig == 'WRLD' and not ofst:
                ofst = any(s == 'OFST' for s, _a, _n in fields(r.data(buf), f'WRLD {r.id:08X}'))
            if fix is None and (r.ver >= NEW or r.sig in AS_IS):
                if r.ver < NEW:
                    old.setdefault(r.sig, {'n': 0, 'why': 'bethesda'})['n'] += 1
                continue
            d = r.data(buf)
            what = f'{NAMES.get(r.sig, r.sig)} {editor_id(d) or f"{r.id:08X}"}'
            if fix is not None:
                got = fix(d, what)
                odd = _odd_fields(r.sig, d, what) if got else ''
                if odd:
                    bad.setdefault(r.sig, []).append((what, odd))
                    continue
                if got:
                    grows = True
                    out['changes'].append({'pos': r.pos, 'sig': r.sig, 'id': f'{r.id:08X}', 'name': editor_id(d), 'said': got[1],
                                           'data': got[0], 'ver': r.ver})
                    continue
                if r.ver >= NEW:
                    continue
            odd = _odd_fields(r.sig, d, what)
            if odd:
                bad.setdefault(r.sig, []).append((what, odd))
            old.setdefault(r.sig, {'n': 0, 'why': 'layout'})['n'] += 1
    except CantConvert as e:
        out['stop'] = str(e)[0].upper() + str(e)[1:] + '.'
    out['kinds'], out['old'], out['entries'] = dict(kinds), old, sum(kinds.values())
    if bad and not out['stop']:
        sig, xs = next(iter(bad.items()))
        n = sum(len(v) for v in bad.values())
        what, it = ('1 entry isn\'t', 'it') if n == 1 else (f'{n:,} entries aren\'t', 'them')
        out['stop'] = (f'{what} laid out like in Special Edition, so converting could break {it}. '
                       f'First one: {xs[0][0]} ({xs[0][1]}).')
    if ofst and grows and not out['stop']:
        out['stop'] = ('The plugin has a world with a position table (OFST), and repairing its weapons would move what the table '
                       'points at.')
    out['needed'] = out['form'] < NEW or bool(out['changes'])
    return out


# fields that hold text: any length is fine
TEXT = {'EDID', 'FULL', 'DESC', 'MODL', 'MOD2', 'MOD3', 'MOD4', 'MOD5', 'ICON', 'MICO', 'ICO2', 'MIC2'}


# NOTE: If a field has a size it doesn't know, it says so and leaves the file alone. No guessing.
# More: docs/form-converter.md#when-it-says-wont-convert
def _odd_fields(sig, d, what):
    """'' if each field has a size that form 44 entries of this kind have too, else which one doesn't."""
    known = LAYOUT.get(sig)
    if known is None:
        return f'there\'s nothing to compare a {sig} entry with'
    for name, _at, size in fields(d, what):
        if name in TEXT:
            continue
        sizes = known.get(name)
        if sizes is None:
            return f'field {name} isn\'t in any form 44 entry of this kind'
        if sizes and size != sizes:
            return f'field {name} is {size} bytes, in form 44 it\'s {sizes}'
    return ''


def evidence(path):
    """For a report about a plugin that isn't converted: which entries don't fit, field by field, so their layout can be added.
    Holds field names and sizes, and the bytes of the odd fields (32 at most). No text from the mod but the entries' IDs."""
    p = plan(path)
    out = [f'form {p["form"]}, version {p["version"]:g}, {p["size"]:,} bytes, md5 {p["md5"]}', f'why: {p["stop"]}',
           'entries: ' + ', '.join(f'{k} {n}' for k, n in sorted(p['kinds'].items(), key=lambda x: -x[1])[:25])]
    with open(path, 'rb') as f:
        buf = f.read()
    seen, more = {}, collections.Counter()
    try:
        for r in walk(buf):
            if r.sig == 'TES4' or (r.sig not in FIXES and (r.ver >= NEW or r.sig in AS_IS)):
                continue
            d = r.data(buf)
            fs = fields(d, r.sig)
            known = LAYOUT.get(r.sig)
            odd = {n for n, _a, s in fs if known is None or (n not in TEXT and (n not in known or known[n] not in (0, s)))}
            odd |= {n for n, _a, s in fs if (r.sig, n) in (('WEAP', 'CRDT'), ('AMMO', 'DATA')) and s not in (16, 20, 24)}
            if not odd or (r.sig in FIXES and r.ver >= NEW):
                continue
            key = (r.sig, r.ver, tuple(sorted((n, s) for n, _a, s in fs if n in odd)))
            more[key] += 1
            if key in seen or len(seen) >= 6:
                continue
            lines = [f'{r.sig} {editor_id(d) or "-"} [{r.id:08X}] form {r.ver}' + ('' if known else '  (a kind of entry it doesn\'t know)'),
                     '  fields: ' + ' '.join(f'{n}{"!" if n in odd else ""}:{s}' for n, _a, s in fs[:60])]
            for n, a, s in fs:
                if n in odd and n not in TEXT and len(lines) < 8:
                    want = (known or {}).get(n)
                    lines.append(f'  {n}: {s} bytes' + (f' (form 44: {want})' if want else ' (not in form 44)' if known else '')
                                 + f' = {d[a:a + min(s, 32)].hex(" ")}{" ..." if s > 32 else ""}')
            seen[key] = lines
    except CantConvert:
        pass                                            # damaged: the reason is in "why"
    for key, lines in seen.items():
        out += [''] + lines + ([f'  ({more[key]} entries like this)'] if more[key] > 1 else [])
    return '\n'.join(out)[:4200]


# --------------------------------------------------------------------------- converting
# NOTE: Makes the new file in memory. Nothing is written yet.
# More: docs/form-converter.md#what-happens-when-you-press-convert
def build(buf, changes):
    """The converted plugin's bytes."""
    todo = {c['pos']: c['data'] for c in changes}
    buf = bytes(buf)
    out = [bytes(buf[:20]) + struct.pack('<H', max(NEW, struct.unpack_from('<H', buf, 20)[0])) + bytes(buf[22:24])]
    first = 24 + struct.unpack_from('<I', buf, 4)[0]
    out.append(buf[24:first])

    def group(start, end):
        parts, pos, flat = [], start, start             # flat: start of a stretch that's copied as it is
        hits = [p for p in todo if start <= p < end]
        if not hits:
            return buf[start:end]
        while pos < end:
            size = struct.unpack_from('<I', buf, pos + 4)[0]
            if buf[pos:pos + 4] == b'GRUP':
                stop = pos + size
                if any(pos <= p < stop for p in hits):
                    inner = group(pos + 24, stop)
                    parts += [buf[flat:pos], b'GRUP', struct.pack('<I', len(inner) + 24), buf[pos + 8:pos + 24], inner]
                    flat = stop
                pos = stop
            else:
                stop = pos + 24 + size
                if pos in todo:
                    d = todo[pos]
                    if struct.unpack_from('<I', buf, pos + 8)[0] & COMPRESSED:
                        d = struct.pack('<I', len(d)) + zlib.compress(d, 9)
                    parts += [buf[flat:pos], buf[pos:pos + 4], struct.pack('<I', len(d)), buf[pos + 8:pos + 20],
                              struct.pack('<H', NEW), buf[pos + 22:pos + 24], d]
                    flat = stop
                pos = stop
        parts.append(buf[flat:end])
        return b''.join(parts)
    out.append(group(first, len(buf)))
    return b''.join(out)


# NOTE: Reads the result back and compares it with the original, entry by entry.
# More: docs/form-converter.md#what-happens-when-you-press-convert
def verify(old, new, changes):
    """Read the converted bytes back and compare them with the original, entry by entry. -> [(ok, what was checked)]"""
    todo = {c['pos']: c for c in changes}
    a, b = list(walk(old)), list(walk(new))
    checks = [(struct.unpack_from('<H', new, 20)[0] >= NEW, f'The header says form {struct.unpack_from("<H", new, 20)[0]}'),
              (old[:20] == new[:20] and old[22:24 + a[0].size] == new[22:24 + b[0].size],
               'The rest of the header (author, masters, flags) is identical'),
              (len(a) == len(b) and [(x.sig, x.id, x.flags) for x in a] == [(x.sig, x.id, x.flags) for x in b],
               f'All {len(a) - 1:,} entries are there, in the same order, with the same IDs')]
    same = fixed = wrong = 0
    for x, y in zip(a[1:], b[1:]):
        if x.pos in todo:
            good = y.data(new) == todo[x.pos]['data'] and y.ver == NEW and _same_values(x.sig, x.data(old), y.data(new))
            fixed, wrong = fixed + good, wrong + (not good)
        elif old[x.pos:x.pos + 24 + x.size] == new[y.pos:y.pos + 24 + y.size]:
            same += 1
        else:
            wrong += 1
    checks.append((not wrong and same + fixed == len(a) - 1, f'{same:,} entries are byte for byte the same as before'))
    if changes:
        checks.append((fixed == len(changes), f'{fixed:,} repaired entr{"y was" if fixed == 1 else "ies were"} read back, and '
                                              'the values are the same as before'))
    return checks


def _same_values(sig, old, new):
    fo, fn = fields(old), fields(new)
    if [f[0] for f in fo] != [f[0] for f in fn]:
        return False
    for (n, a, s), (_n, b, t) in zip(fo, fn):
        x, y = old[a:a + s], new[b:b + t]
        if x == y:
            continue
        if sig == 'WEAP' and n == 'CRDT' and (s, t) == (16, 24):
            if struct.unpack('<HHfB3xI', x) != struct.unpack('<HHfB7xI4x', y):
                return False
        elif not (sig == 'AMMO' and n == 'DATA' and (s, t) == (16, 20) and y[:16] == x and y[16:] == AMMO_WEIGHT):
            return False
    return True


# --------------------------------------------------------------------------- the words
def describe(p, mod, name):
    """What converting will do, in full: [(heading, [lines])]. Shown before converting, and kept in the report."""
    out = []
    n_same = p['entries'] - len(p['changes'])
    ch = []
    if p['form'] < NEW:
        ch.append(f'The form number in the file\'s header: {p["form"]} → {NEW}. Nothing else in the header.')
    for sig, word in (('WEAP', 'critical hit data moves to the Special Edition layout (16 → 24 bytes)'),
                      ('AMMO', 'gets the weight field Special Edition added: 0.1, like nearly all of Bethesda\'s ammo. In normal play '
                       'ammo weighs nothing either way')):
        xs = [c for c in p['changes'] if c['sig'] == sig]
        if xs:
            ch.append(f'{kind(sig, len(xs))}: {word}.')
            ch += [f'    {c["name"] or "(no name)"} [{c["id"]}]: {c["said"]}' for c in xs]
    out.append(('What changes', ch or ['Nothing: it doesn\'t need converting.']))
    st = [f'{n_same:,} of {p["entries"]:,} entries stay byte for byte as they are.' if p['entries'] else 'The file has no entries.']
    old = p['old']
    if old:
        b = {k: v['n'] for k, v in old.items() if v['why'] == 'bethesda'}
        l_ = {k: v['n'] for k, v in old.items() if v['why'] == 'layout'}
        lst = lambda d: ', '.join(kind(k, n) for k, n in sorted(d.items(), key=lambda x: -x[1]))
        if b:
            st.append(f'Left in the older format on purpose: {lst(b)}. The game reads old entries like these in Bethesda\'s own files, '
                      'which still have ' + ', '.join(kind(k, AS_IS[k]) for k in sorted(b, key=lambda x: -b[x])) + ' in an old format.')
        if l_:
            st.append(f'Also left as they are: {lst(l_)}. Bethesda\'s files have no old ones of this kind to go by, so every field '
                      'was compared: they all have the size Special Edition uses. That\'s a check of the layout, not a guarantee.')
    out.append(('What stays the same', st))
    return out


def risks():
    return ['This is experimental. It has been tested on real and made-up plugins, but not in the game with every kind of mod.',
            'It converts the plugin file only. Meshes, textures, animations and scripts made for the 2011 game are not checked or '
            'changed, and they cause more crashes than the form number does.',
            'If the game or the mod acts differently afterwards, use Put original back.',
            'If a page for the mod has a Special Edition version, that\'s better than converting.']


SAFETY = ['A copy of the original is saved before anything is written.',
          'The new file is read back and compared with the original, entry by entry. If one check fails, nothing is changed.',
          'Put original back restores the exact file you have now, any time.']


def as_text(sections):
    return '\n'.join(f'{h}\n' + '\n'.join(('  ' if x.startswith('    ') else '  - ') + x for x in ls) + '\n' for h, ls in sections)


# --------------------------------------------------------------------------- the list that's kept
class Log:
    """<data>/converted plugins - <instance>.json, with the originals and reports in <data>/Converted plugins/<mod>/."""

    def __init__(self, data_dir, inst):
        self.path = os.path.join(data_dir, f'converted plugins - {inst}.json')
        self.root = os.path.join(data_dir, 'Converted plugins')
        self.inst = inst
        try:
            with open(self.path, encoding='utf-8') as f:
                self.items = json.load(f)
        except Exception:
            self.items = []

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        tmp = self.path + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(self.items, f, indent=1, ensure_ascii=False)
        os.replace(tmp, self.path)
        engine.act('write', self.path, 'List of the plugins you converted')

    def get(self, mod, name):
        return next((x for x in reversed(self.items) if x['mod'].lower() == mod.lower() and x['name'].lower() == name.lower()), None)

    def forget(self, item):
        self.items = [x for x in self.items if x is not item]
        self.save()

    # ---- actions
    # NOTE: The real conversion: check, keep the original, write, and check again.
    # More: docs/form-converter.md#what-happens-when-you-press-convert
    def convert(self, path, mod, expect_md5=None):
        """Back up, convert, check, write. Returns the entry for the list. Raises CantConvert / RuntimeError, and then the
        plugin is as it was."""
        name = os.path.basename(path)
        p = plan(path)
        if p['stop']:
            raise CantConvert(p['stop'])
        if expect_md5 and p['md5'] != expect_md5:
            raise CantConvert('The file changed since the check. Look at it again before converting.')
        if not p['needed']:
            raise CantConvert('It doesn\'t need converting.')
        with open(path, 'rb') as f:
            old = f.read()
        new = build(old, p['changes'])
        checks = verify(old, new, p['changes'])
        if not all(ok for ok, _w in checks):
            raise CantConvert('The converted file didn\'t pass this check, so nothing was changed: '
                              + '; '.join(w for ok, w in checks if not ok))
        now = datetime.datetime.now()
        folder = os.path.join(self.root, patcher._safe(mod), f'{name} {now:%Y-%m-%d %H-%M-%S}')
        n = 1
        while os.path.exists(folder):
            n += 1
            folder = os.path.join(self.root, patcher._safe(mod), f'{name} {now:%Y-%m-%d %H-%M-%S} ({n})')
        os.makedirs(folder)
        backup = os.path.join(folder, name)
        patcher._put(path, backup)
        with open(backup, 'rb') as f:
            if hashlib.md5(f.read()).hexdigest() != p['md5']:
                raise CantConvert('The copy of the original isn\'t identical, so nothing was changed.')
        engine.act('backup', backup, f'Original of {mod}: {name}, before converting')
        tmp = os.path.join(folder, name + '.new')
        with open(tmp, 'wb') as f:
            f.write(new)
        try:
            patcher._put(tmp, path)
            with open(path, 'rb') as f:
                written = f.read()
            if written != new:
                raise RuntimeError('The file in the mod isn\'t what was written.')
        except Exception:
            patcher._put(backup, path)                  # as it was
            raise
        finally:
            try:
                os.remove(tmp)
            except OSError:
                pass
        checks.append((True, 'The file in the mod was read back after saving, and it\'s what was checked'))
        item = {'mod': mod, 'name': name, 'time': f'{now:%Y-%m-%d %H:%M:%S}', 'from': p['form'], 'to': max(NEW, p['form']),
                'weapons': sum(c['sig'] == 'WEAP' for c in p['changes']), 'ammo': sum(c['sig'] == 'AMMO' for c in p['changes']),
                'entries': p['entries'], 'size': [len(old), len(new)], 'md5': [p['md5'], hashlib.md5(new).hexdigest()],
                'folder': os.path.relpath(folder, self.root).replace('\\', '/'), 'did': describe(p, mod, name),
                'checks': [w for _ok, w in checks], 'back': ''}
        with open(os.path.join(folder, 'report.txt'), 'w', encoding='utf-8') as f:
            f.write(self.report(item))
        self.items = [x for x in self.items if not (x['mod'].lower() == mod.lower() and x['name'].lower() == name.lower()
                                                    and x.get('md5', ['', ''])[0] == item['md5'][0])] + [item]
        self.save()
        engine.act('write', path, f'Converted from form {p["form"]} to {NEW}. Original: {backup}')
        return item

    def folder(self, item):
        return os.path.join(self.root, *item['folder'].split('/'))

    def original(self, item):
        return os.path.join(self.folder(item), item['name'])

    # NOTE: Puts the exact original back, after checking that it's still the same file.
    # More: docs/form-converter.md#what-happens-when-you-press-convert
    def put_back(self, item, path):
        """The exact file from before converting. Refuses if the copy isn't that file any more."""
        src = self.original(item)
        try:
            with open(src, 'rb') as f:
                ok = hashlib.md5(f.read()).hexdigest() == item['md5'][0]
        except OSError:
            raise RuntimeError(f'The copy of the original is gone:\n{src}')
        if not ok:
            raise RuntimeError(f'The copy of the original was changed, so it isn\'t used:\n{src}')
        patcher._put(src, path)
        for x in self.items:                            # the table hands out copies of the entries
            if x['folder'] == item['folder']:
                x['back'] = f'{datetime.datetime.now():%Y-%m-%d %H:%M:%S}'
        self.save()
        engine.act('restore', path, 'Put the plugin\'s original back')

    def report(self, x):
        a, b = x['size']
        return (f'{x["name"]}\nMod: {x["mod"]}\nConverted: {x["time"]}   (experimental converter, Fomod & Config Manager)\n'
                f'Form {x["from"]} -> {x["to"]}, {a:,} -> {b:,} bytes\n\n'
                + as_text([(h, ls) for h, ls in x['did']] + [('Checks after converting (all passed)', x['checks']),
                                                              ('Good to know', risks())])
                + f'\nOriginal: {self.original(x)}\nMD5 before: {x["md5"][0]}\nMD5 after:  {x["md5"][1]}\n')


# --------------------------------------------------------------------------- the list
def state(path, item):
    """For a plugin you converted: 'converted' | 'back' (original is back) | 'changed' | 'missing'"""
    try:
        with open(path, 'rb') as f:
            m = hashlib.md5(f.read()).hexdigest()
    except OSError:
        return 'missing'
    return 'converted' if m == item['md5'][1] else 'back' if m == item['md5'][0] else 'changed'


class Scan:
    """Reads the plugins in your mods. What hasn't changed since last time isn't read again."""

    def __init__(self):
        self.seen = {}                                  # path -> (size, mtime, result)

    def run(self, ctx, log, progress=None):
        rows, have = [], set()
        mods = [m for m in ctx.mods if m in ctx.enabled_mods and not m.endswith('_separator')]
        for k, mod in enumerate(mods):
            if progress:
                progress(k, len(mods), mod)
            folder = os.path.join(ctx.mods_path, mod)
            try:
                names = sorted(n for n in os.listdir(folder) if n.lower().endswith(engine.PLUGIN_EXTS))
            except OSError:
                continue
            for n in names:
                if n.lower() in engine.BASE_PLUGINS:
                    continue                            # the game's own files
                path = os.path.join(folder, n)
                r = self._one(path)
                if r is None:
                    continue
                item = log.get(mod, n)
                have.add((mod.lower(), n.lower()))
                rows.append(dict(r, mod=mod, name=n, path=path, item=item, state=state(path, item) if item else ''))
        for x in log.items:                             # converted, but its mod is off or gone: still listed
            if (x['mod'].lower(), x['name'].lower()) not in have and log.get(x['mod'], x['name']) is x:
                path = os.path.join(ctx.mods_path, x['mod'], x['name'])
                there = os.path.isfile(path)
                r = self._one(path) if there else None
                rows.append(dict(r or {'form': x['to'], 'entries': x['entries'], 'needed': False, 'stop': '', 'plan': None},
                                 mod=x['mod'], name=x['name'], path=path, item=x, state=state(path, x), off=there))
        return rows

    def _one(self, path):
        try:
            st = os.stat(path)
        except OSError:
            return None
        old = self.seen.get(path)
        if old and old[:2] == (st.st_size, st.st_mtime):
            return old[2]
        h = header(path)
        if h is None:
            return None
        try:
            p = plan(path)
            for c in p['changes']:
                c.pop('data')                           # only needed while converting
        except (CantConvert, OSError) as e:
            p = {'form': h[0], 'version': h[1], 'entries': 0, 'kinds': {}, 'old': {}, 'changes': [], 'stop': str(e),
                 'needed': h[0] < NEW, 'md5': '', 'size': st.st_size}
        out = {'form': p['form'], 'entries': p['entries'], 'needed': p['needed'], 'stop': p['stop'] if p['needed'] else '', 'plan': p}
        self.seen[path] = (st.st_size, st.st_mtime, out)
        return out
