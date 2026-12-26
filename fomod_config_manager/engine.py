"""Fomod & Config Manager engine - no MO2/Qt imports, so it can be tested outside MO2.

Finds FOMOD installer options (patches) that apply to plugins you now have,
remembers what you chose, checks new installs, and keeps a readable history.
"""
import datetime
import hashlib
import json
import mmap
import os
import pickle
import re
import shutil
import struct
import subprocess
import tempfile
import time
import zipfile
import xml.etree.ElementTree as ET

from . import aside, lang, packed
from .lang import tr

PLUGIN_EXTS = ('.esp', '.esm', '.esl')
BASE_PLUGINS = {'skyrim.esm', 'update.esm', 'dawnguard.esm', 'hearthfires.esm',
                'dragonborn.esm', '_resourcepack.esl'}
PATCHY = re.compile(r'patch|compat|support|addon|add-on|integration', re.I)

STATUS_DONE, STATUS_TODO, STATUS_WAIT = 'done', 'todo', 'waiting'
STATUS_ALT, STATUS_IGNORED, STATUS_INFO = 'alternative', 'ignored', 'info'
STATUS_CHOICE = 'choice'
STATUS_SETTING = 'setting'       # turns a feature of the mod itself on / off: your choice, not a patch
# NOTE: A patch you installed, for a mod that's gone. Scanner.scan decides when that's really the case.
# More: docs/how-it-was-made/fomods-tab.md#not-needed
STATUS_UNNEEDED = 'unneeded'     # installed, but the mod it patches isn't active

_SUFFIX = re.compile(r'(patchhub|patchcollection|patches|patch|official|fomod)$')
MANUAL = re.compile(r'not (?:be )?auto-?\s?detect|no plugin for|select (?:it|this) manually|manually select'
                    r'|must (?:be )?select', re.I)


def family_base(name):
    """'Lux (patch hub)' -> 'lux', 'Legacy of the Dragonborn Patches (Official)' and
    'LegacyoftheDragonborn 11802 6.11.0 2026' -> 'legacyofthedragonborn'."""
    n = re.sub(r'\(.*?\)|\[.*?\]', ' ', (name or '').lower())
    n = re.sub(r'\.(esp|esm|esl)$', '', n.strip())
    words = [w for w in re.findall(r'[a-z0-9]+', n) if not w.isdigit()]
    out = ''.join(words)
    prev = None
    while out != prev and len(out) > 3:
        prev, out = out, _SUFFIX.sub('', out)
    return out


# NOTE: All the Lux files belong together, so one Lux file needing another isn't a patch for a different mod.
# More: docs/how-it-was-made/fomods-tab.md#what-counts-as-a-patch
def same_family(installer, plugin, origin):
    """True when a required plugin belongs to the installer's own mod family (Lux.esp for the Lux
    patch hub): needing it doesn't make an option a patch *for another mod*."""
    base = family_base(installer)
    if not base:
        return False
    return base in (family_base(origin or ''), family_base(plugin))


# files that only change how a person looks: SkyPatcher's rules for people, and their faces
PEOPLE = re.compile(r'(?:^|/)skypatcher/npc/|(?:^|/)facegendata/|(?:^|/)facetint/', re.I)
LOOKS = re.compile(r'\boutfits?\b|appearance|cosmetic|alternative (?:armou?rs?|outfits?)|\blooks?\b', re.I)


# NOTE: Armor in another mod's style needs that mod too, but it's a choice about looks, not a patch.
# More: docs/how-it-was-made/fomods-tab.md#what-counts-as-a-patch
def is_look_choice(gtype, name, files, siblings, where=''):
    """An option that swaps a look (an outfit from another mod) rather than patching: no plugin of
    its own and not called a patch, and either on an outfit/appearance page or in a pick-one group
    whose other option needs nothing."""
    if PATCHY.search(name or ''):
        return False
    if any(str(f).lower().endswith(PLUGIN_EXTS) for f in files or ()):
        return False
    if LOOKS.search(where or '') or any(PEOPLE.search(str(f).replace('\\', '/')) for f in files or ()):
        return True
    if gtype not in SINGLE:
        return False
    return any(not c.get('deps') and (c.get('files') or c.get('dests')) for c in siblings
               if c.get('option') != name)
# ---- options that name a mod, but don't say which plugin they need
NOT_PART = re.compile(r"\b(?:se|sse|ae|le|le/se|skyrim|special edition|anniversary edition|by \w+)\b", re.I)
ASKS = re.compile(r"^\W*(?:install|add|enable|use|with|for|patch(?:es)?|compat\w*|support|the)\b[\s:-]*|"
                  r"[\s:-]*\b(?:(?:compat\w*\s*)?patch(?:es)?|support|compat\w*|add-?on|version)\W*$", re.I)
PLAIN = {'vanilla', 'default', 'original', 'standalone', 'performance', 'textures', 'meshes', 'armors', 'armours', 'weapons', 'dragonborn',
         'dawnguard', 'hearthfire', 'hearthfires', 'creationclub', 'interface', 'sounds', 'music', 'animations', 'quality', 'settings', 'config'}


def _bare(name):
    n = re.sub(r'\(.*?\)|\[.*?\]', ' ', re.sub(r'\.(?:esp|esm|esl)$', '', (name or '').strip(), flags=re.I))
    return re.sub(r'[^a-z0-9]', '', NOT_PART.sub(' ', n).lower())


def names_of(ctx):
    """{bare name: mod} of every mod and plugin that's on."""
    out = {}
    for m in sorted(ctx.enabled_mods, key=lambda x: (len(x), x)):        # the shortest name first: the mod itself, not its translation
        for part in (m, re.split(r'\s+[-–:]\s+', m)[0]):
            out.setdefault(_bare(part), m)
    for p in ctx.active:
        if not is_always_active(p) and p not in ctx.game_data:
            out.setdefault(_bare(p), ctx.origin.get(p, p))
    return {k: m for k, m in out.items() if len(k) >= 5 and k not in PLAIN}


# NOTE: Some options are for another mod but never say which plugin they need. If the whole name is a mod you have, that's the
# one. Only the whole name counts: a word that also happens to be in a mod's name proves nothing.
# More: docs/how-it-was-made/fomods-tab.md#what-counts-as-a-patch
def named_mod(option, names, installer=''):
    """The mod this option is named after, or ''."""
    n, prev = option or '', None
    while n != prev:
        prev, n = n, ASKS.sub('', n).strip()
    for part in (n, re.split(r'\s+[-–:]\s+', n)[0]):
        m = names.get(_bare(part))
        if m and m != installer and not same_family(installer, m, ''):
            return m
    return ''


# "None", "No" and "No X support": you pick it because you don't use that
NOTHING = re.compile(r"^\W*(?:none\b|nothing\b|no\s*$|no thanks|no\b.*\b(?:support|patch(?:es)?|compat\w*)\W*$)", re.I)
# the author says it isn't needed or supported any more
RETIRED = re.compile(r"\bno patch(?:es)? (?:is |are )?(?:required|needed|necessary)|\bpatch(?:es)? (?:is |are )?(?:no longer|not) (?:required|needed|necessary|supported)|"
                     r"\bno longer (?:supported|maintained)", re.I)


def picks_nothing(o):
    """An option that only says you don't use something: it brings no files."""
    return not o.get('deps') and not o.get('dests') and bool(NOTHING.search(o.get('option') or ''))


CACHE_VERSION = 6
NAME = 'Fomod & Config Manager'          # what the user sees
KEY = 'Fomod and Config Manager'          # settings, meta.ini and file/folder names (no '&')
OLD_NAMES = ('FOMOD Manager', 'Patch Watch')   # earlier names, newest first: read as fallbacks
RECORD_KEY = KEY.lower() + '\\choices'
OLD_RECORD_KEYS = tuple(n.lower() + '\\choices' for n in OLD_NAMES)
GROUP_TYPES = {'SelectExactlyOne': tr('pick one'), 'SelectAtMostOne': tr('pick one or none'),
               'SelectAny': tr('pick any'), 'SelectAtLeastOne': tr('pick at least one'), 'SelectAll': tr('all required')}
SINGLE = ('SelectExactlyOne', 'SelectAtMostOne')
CATEGORIES = [
    ('Armor & outfits', re.compile(r'armou?r|outfit|cloth|robe|dress|cuirass|gauntlet|boots|helm|shield', re.I)),
    ('Weapons', re.compile(r'weapon|sword|bow|dagger|axe|mace|staff', re.I)),
    ('Body & physics', re.compile(r'body|cbbe|3ba|uunp|bhunp|himbo|sos|tng|skeleton|xpmse|physics|smp|cbpc|'
                                  r'weight|breast|butt|feet|hands?\b', re.I)),
    ('Faces, hair & skin', re.compile(r'face|hair|eye|brow|skin|complexion|tint|makeup|beard|scar', re.I)),
    ('Texture size & quality', re.compile(r'\b[1-8]k\b|resolution|quality|texture size|performance|lite|ultra', re.I)),
    ('Audio', re.compile(r'sound|music|voice|audio|sfx', re.I)),
    ('Interface', re.compile(r'\bui\b|menu|hud|font|icon|widget|map', re.I)),
    ('Styles & variants', re.compile(r'colou?r|variant|style|version|option|theme|look|type', re.I)),
]


# NOTE: Mods with names like these are output of tools. They're supposed to replace files, so it isn't a problem.
# More: docs/how-it-was-made/preferences.md#which-copy-does-the-game-load
# tool output mods (BodySlide, Pandora, DynDOLOD…) are meant to replace files: not a real override
GENERATED = re.compile(r'output|bodyslide|pandora|nemesis|fnis|dyndolod|texgen|parallaxgen|synthesis|xlodgen|'
                       r'overwrite', re.I)


# NOTE: The kind of file says what reads it. Physics settings, for example, do nothing without a physics mod.
# More: docs/how-it-was-made/preferences.md#used-by
def used_by(choices):
    """What reads these files: BodySlide, CBPC/SMP physics, a skeleton or animations (else None)."""
    fs = [f for c in choices for f in c.get('files', [])]
    if any(f.startswith('calientetools/bodyslide/') for f in fs):
        return 'BodySlide'
    if any(('cbpc' in f or 'cbpconfig' in f.split('/')[-1]) and f.endswith(('.txt', '.ini')) for f in fs):
        return 'CBPC physics'
    if any(f.endswith('.xml') and (f.startswith('meshes/') or 'hdt' in f or 'smp' in f) for f in fs):
        return 'SMP physics'
    if any(f.split('/')[-1].startswith('skeleton') and f.endswith(('.hkx', '.nif')) for f in fs):
        return 'Skeleton'
    if any('/animations/' in f and f.endswith('.hkx') for f in fs):
        return 'Animations'
    return None


# NOTE: How a tool is recognized: by a file that only that tool has.
# More: docs/how-it-was-made/preferences.md#used-by
# mods that read each kind of file, found by a file only they ship
FRAMEWORKS = {
    'SMP physics': ('skse/plugins/hdtsmp64.dll',),
    'CBPC physics': ('skse/plugins/cbp.dll',),
    'BodySlide': ('calientetools/bodyslide/bodyslide x64.exe', 'calientetools/bodyslide/bodyslide.exe'),
    'Animations': ('skse/plugins/openanimationreplacer.dll', 'nemesis_engine/', 'tools/generatefnis_for_users/',
                   'pandora_engine/', 'pandora behaviour engine+.exe', 'pandora behaviour engine.exe'),
}
FRAMEWORK_NEEDS = {'SMP physics': tr('an SMP mod (FSMP / HDT-SMP)'), 'CBPC physics': 'CBPC',
                   'BodySlide': 'BodySlide', 'Animations': tr('an animation engine (Pandora, Nemesis, FNIS or OAR)')}


def guess_category(*names):
    text = ' '.join(n for n in names if n)
    for cat, rx in CATEGORIES:
        if rx.search(text):
            return cat
    return 'Other'


def norm(p):
    p = (p or '').replace('\\', '/').strip()
    if '/.' not in p and '//' not in p and p[:1] != '.':         # nearly always: nothing to clean up
        return p.strip('/').lower()
    p = re.sub(r'(^|/)\.(?=/|$)', '', p)
    return re.sub(r'/+', '/', p).strip('/').lower()


# NOTE: Goes through a mod's folder and builds the paths itself. Asking Windows for each file's path took longer than everything
# else in a scan together.
# More: docs/how-it-was-made/speed.md#the-first-pass
def walk(base):
    """Like os.walk, but gives (folder inside base with '/' at the end or '', [folder names], [file names])."""
    todo = [('', base)]
    while todo:
        rel, full = todo.pop()
        ds, fs, go = [], [], []
        try:
            with os.scandir(full) as it:
                for e in it:
                    if e.is_dir():
                        ds.append(e.name)
                        if not e.is_symlink():
                            go.append((f'{rel}{e.name}/', e.path))
                    else:
                        fs.append(e.name)
        except OSError:
            continue
        yield rel, ds, fs
        todo += reversed(go)


def is_always_active(plugin):
    p = plugin.lower()
    return p in BASE_PLUGINS or p.startswith('cc')


# --------------------------------------------------------------------------- store
# Tags a user can give an option themselves (installer right-click). Patch-like tags make it a patch you need;
# every other tag means "not a patch for another mod".
PATCH_TAGS = ('need', 'patch')
TAG_NAMES = {'need': tr('Needs patch'), 'unneeded': tr('Not needed'), 'conflict': tr('Conflicts'), 'check': tr('Read first'),
             'wrongver': tr('Wrong version'), 'patch': tr('Patch'), 'covered': tr('Covered'), 'required': tr('Required'),
             'look': tr('Look'), 'setting': tr('Setting'), 'version': tr('Version'), 'extra': tr('Extra'), 'language': tr('Language'),
             'addon': tr('Add-on'), 'recommended': tr('Recommended'), 'nodetect': tr('Please Define'), 'wait': tr('Not needed yet'),
             'alt': tr('Other option picked'), 'skip': tr('Ignored'), 'notpatch': tr('Not a patch')}
CONFLICT = re.compile(r"(?:\bnot\s+compatible|\bincompatible|\bdo\s*n[o']t\s+(?:use|install)\b[^.]*?\bwith|\bconflicts?\s+with"
                      r"|\bdon't\s+use\s+(?:this\s+)?(?:with|alongside)|\bnot\s+(?:to\s+be\s+)?used\s+(?:with|alongside))"
                      r"\s+(?:with\s+)?([^.;\n]{3,80})", re.I)
WRONGVER = re.compile(r"\b(?:LE|Oldrim|Legendary\s+Edition)\b(?!\s*(?:and|&|/)\s*(?:SE|AE))|\bVR\s+only\b|\bfor\s+VR\b"
                      r"|\bSkyrim\s*VR\b", re.I)
WRONGVER_OLDSE = re.compile(r"\b1\.5\.97\b|\bpre[- ]?AE\b|\bSE\s+only\b|\b(?:for\s+)?SE\s*\(?1\.5", re.I)
LANGUAGE = re.compile(r"\b(?:translation|translated|language|english|german|deutsch|french|fran[cç]ais|spanish|"
                      r"espa[nñ]ol|italian|italiano|russian|polish|polski|portuguese|portugu[eê]s|brazilian|czech|"
                      r"chinese|japanese|korean|turkish|hungarian|ukrainian)\b|русск|中文|日本語|한국어", re.I)
VERSIONY = re.compile(r"\b(?:lite|light|full|performance|quality|potato|esl|esp-?fe|esl-?flagged|esm|no\s*esp|"
                      r"plugin-?(?:free|less)|without\s+(?:the\s+)?(?:esp|plugin)|version|edition|vanilla|v\d|"
                      r"main\s+file|core|base\s+(?:mod|files?)|standalone|replacer|loose|bsa|archive)\b", re.I)


STANDALONE = re.compile(r"\bstandalone\s+(?:version|variant|mod|plugin|esp)\b|\bworks\s+as\s+a\s+standalone\b", re.I)


# NOTE: An option that only needs its own mod is an extra, so nobody has to say what it is. But some authors only check for their own
# plugin, and write the other mod in the text: "Generic patch for X". Those are still asked about.
# More: docs/how-it-was-made/fomods-tab.md#an-extra-or-a-patch
FOR_ANOTHER = re.compile(r"(?<!not )(?<!n't )\b(?:patch(?:es)?|compatib\w+|support)\s+(?:\w+\s+)?(?:for|with|between)\b", re.I)


def own_extra(o):
    """Is it an extra of the mod itself, going by what its author wrote? Only for options that need nothing but the mod's own plugins"""
    name = f"{o['group']} / {o['option']}"
    return not FOR_ANOTHER.search(o.get('desc', '')) and not re.search(r'\b(?:patch(?:es)?|compatib\w*|support)\b', name, re.I)


# Option names that read as an action on the mod itself ("Enable Sheathed Dodge", "Forward dodge scurry fix").
SETTINGY = re.compile(r'^\W*(?:enable|disable|allow|remove|cancel|hide|show|toggle|reduce|increase|prevent|old version)\b'
                      r'|\b(?:fix|tweak|setting)(?:es|s)?\W*$', re.I)


def is_setting(option, desc='', dests=()):
    """A feature switch that only sits in a group called "…Patch": no plugin of its own, not called a patch, and
    the name says what it does rather than which mod it's for. (The caller checks it needs no other mod.)"""
    return bool(SETTINGY.search(option or '') and not PATCHY.search(option or '') and not MANUAL.search(desc or '')
                and not any(d.lower().endswith(PLUGIN_EXTS) for d in dests))


def conflict_with(desc, names):
    """The mod (from names: active mod / plugin names) the description says not to use this option with."""
    for m in CONFLICT.finditer(desc or ''):
        part = m.group(1).lower()
        for n in names:
            stem = re.sub(r'\.(esp|esm|esl)$', '', (n or '').lower()).strip()
            if len(stem) >= 4 and re.search(r'(?<![a-z0-9])' + re.escape(stem) + r'(?![a-z0-9])', part):
                return n
    return None


_VER = r'v?(1\.[4-9])(?:\.(\d+|x+|\*))?(?!\.?\d)'
_UP = r'\s*(?:\+|(?:and|or)\s+(?:up|above|newer|later|higher|greater)\b|or\s+any\s+newer\b)'
VER_ONE = re.compile(r'(?<![\d.])' + _VER + '(' + _UP + ')?', re.I)
VER_RANGE = re.compile(r'(?<![\d.])' + _VER + r'\s*(?:-|–|—|~|to|through|thru|until)\s*' + _VER + '(' + _UP + ')?', re.I)
VER_NOT = re.compile(r"(?:\b(?:pre|before|below|under|not|no|non|older\s+than|earlier\s+than|except)[\s-]*(?:for\s+)?|<\s*)$", re.I)
AE_YES = re.compile(r'(?<!pre-)(?<!pre )(?<!non-)(?<!non )(?<!not )(?<!not for )(?<!no )\bAE\b', re.I)
VR_ALONE = re.compile(r'\W*(?:skyrim\s*)?VR(?:\s+(?:version|edition|users?|files?))?\W*', re.I)


def _ver(minor, build, top=False):
    """(1.6, 1170) as numbers; a missing or .x build means the whole of that minor version."""
    n = int(build) if build and build.isdigit() else (10 ** 6 if top else 0)
    return int(minor.split('.')[1]), n


def fits_version(text, game_version):
    """The text names a game version, or a range of them, that takes in yours ("1.5.97-1.6+", "1.5.97 and up",
    "1.6.x", "SE/AE" on a 1.6 game)."""
    text = text or ''
    m = re.match(r'1\.(\d+)(?:\.(\d+))?', str(game_version or ''))
    if not m:
        return False
    mine = int(m.group(1)), int(m.group(2) or 0)
    spans = []
    for r in VER_RANGE.finditer(text):
        spans.append(r.span())
        if not VER_NOT.search(text[:r.start()]) and _ver(r.group(1), r.group(2)) <= mine and (
                r.group(5) or mine <= _ver(r.group(3), r.group(4), True)):
            return True
    for r in VER_ONE.finditer(text):
        if any(a <= r.start() < b for a, b in spans) or VER_NOT.search(text[:r.start()]):
            continue
        low = _ver(r.group(1), r.group(2))
        if low <= mine and (r.group(3) or mine <= _ver(r.group(1), r.group(2), True)):
            return True
    return bool(mine[0] >= 6 and not VER_ONE.search(text) and AE_YES.search(text))


def names_version(option):
    """The option is a choice of game version ("1.5.97-1.6+", "1.6.1170", "SE", "AE")."""
    return bool(VER_ONE.search(option or '') or VR_ALONE.fullmatch(option or '')
                or re.fullmatch(r'\W*(?:SE|AE|SSE)(?:\W+(?:SE|AE|SSE|VR))*\W*', option or '', re.I))


# NOTE: Is this option made for another game version? Understands ranges like "1.5.97-1.6+".
# More: docs/how-it-was-made/installer.md#giving-every-option-a-tag
def wrong_version(option, game_version='', group=''):
    """The option is made for another game version (LE / VR, or 1.5.97 on a 1.6 game). A range that takes in your
    version is fine, and what the option itself says counts before what its group is called."""
    for text in (option or '', group or ''):
        if re.search(r'\bVR\s+only\b', text, re.I):
            return tr('VR only')
        if fits_version(text, game_version):
            return None
        if text == option and VR_ALONE.fullmatch(text):
            return 'VR'
        m = WRONGVER.search(text)
        if not m and str(game_version).startswith('1.6'):
            m = WRONGVER_OLDSE.search(text)
        if m:
            return m.group(0)
    return None


def tag_status(tag):
    """Which scan status a tag you gave an option stands for."""
    if tag in PATCH_TAGS:
        return STATUS_TODO
    if tag in ('alt', 'covered'):
        return STATUS_ALT
    if tag == 'skip':
        return STATUS_IGNORED
    if tag == 'wait':
        return STATUS_WAIT
    if tag == 'setting':
        return STATUS_SETTING
    if tag in ('look', 'version', 'extra', 'language', 'addon', 'recommended', 'required'):
        return STATUS_CHOICE
    return STATUS_INFO


def override_key(mod, group, option):
    return f'{(mod or "").strip().lower()}|{(group or "").strip().lower()}|{(option or "").strip().lower()}'


class Store:
    """Data folder: cache.json (installer index), ignore.txt, settings mirror."""

    def __init__(self, data_dir):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        self.cache_path = os.path.join(data_dir, 'cache.json')
        self.ignore_path = os.path.join(data_dir, 'ignore.txt')
        try:
            self.cache = packed.Index(self.cache_path)
            act('read', self.cache_path, f'Loaded installer index ({len(self.cache)} archives)')
        except Exception:
            self.cache = packed.Index()
        if not os.path.exists(self.ignore_path):
            with open(self.ignore_path, 'w', encoding='utf-8') as f:
                f.write('# Fomod & Config Manager ignore list. One line per option:\n'
                        '#   installer mod name | option name | reason\n'
                        '# Use * as the option to ignore a whole group, e.g.  MCM Helper | * | VR only\n')

    def save_cache(self):
        self.cache.save(self.cache_path)
        act('write', self.cache_path, f'Saved installer index ({len(self.cache)} archives)')

    def ignores(self):
        io_seen('read', self.ignore_path)
        out = []
        with open(self.ignore_path, encoding='utf-8') as f:
            for line in f:
                if line.strip() and not line.lstrip().startswith('#'):
                    parts = [x.strip() for x in line.split('|')]
                    if len(parts) >= 2:
                        out.append((parts[0].lower(), parts[1].lower(), parts[2] if len(parts) > 2 else ''))
        return out

    # ---- your own calls: "this is / isn't a patch", for the cases the rules get wrong
    @property
    def overrides_path(self):
        return os.path.join(self.data_dir, 'patch overrides.json')

    def overrides(self):
        """{'mod|group|option' (lower): 'patch' | 'notpatch'}"""
        if getattr(self, '_ovr', None) is None:
            try:
                with open(self.overrides_path, encoding='utf-8') as f:
                    self._ovr = json.load(f)
                io_seen('read', self.overrides_path)
            except Exception:
                self._ovr = {}
        return self._ovr

    @property
    def community(self):
        """Tags from the community, and what you chose about them (community.py)"""
        if getattr(self, '_community', None) is None:
            from . import community
            self._community = community.Tags(self)
        return self._community

    # NOTE: Saves the tag you picked, for that option in that mod.
    # More: docs/how-it-was-made/wrong-tags.md#your-tag-wins
    def set_override(self, mod, group, option, value):
        ov = self.overrides()
        k = override_key(mod, group, option)
        if value:
            ov[k] = value
        else:
            ov.pop(k, None)
        with open(self.overrides_path, 'w', encoding='utf-8') as f:
            json.dump(ov, f, indent=1, ensure_ascii=False)
        act('write', self.overrides_path, f'{"Set" if value else "Cleared"}: {mod} | {group} | {option}'
                                         + (f' = {value}' if value else ''))
        self.community.touched(mod, group, option)

    # ---- tags you changed, waiting to be reported on GitHub (one report at the next install's summary)
    @property
    def reports_path(self):
        return os.path.join(self.data_dir, 'tag reports.json')

    def pending_reports(self):
        try:
            with open(self.reports_path, encoding='utf-8') as f:
                got = json.load(f)
            return [r for r in got if not r.get('reported')]
        except Exception:
            return []

    def tag_reports(self):
        """(waiting, sent before) for the tags you have set now"""
        try:
            with open(self.reports_path, encoding='utf-8') as f:
                got = json.load(f)
        except Exception:
            return [], []
        ov, last = self.overrides(), {}
        for r in got:                                   # the last one of an option counts
            k = override_key(r['mod'], r['group'], r['option'])
            if ov.get(k) == r.get('yours'):
                last[k] = r
        return [r for r in last.values() if not r.get('reported')], [r for r in last.values() if r.get('reported')]

    def _save_reports(self, items):
        with open(self.reports_path, 'w', encoding='utf-8') as f:
            json.dump(items, f, indent=1, ensure_ascii=False)

    # NOTE: Keeps a changed tag for the next report. If you change your mind, only the last one counts.
    # More: docs/how-it-was-made/wrong-tags.md#one-report-for-all-of-them
    def queue_report(self, entry):
        """entry: mod, step, group, option, auto, yours, needs, desc. A later change to the same option replaces
        it; going back to automatic drops it."""
        try:
            with open(self.reports_path, encoding='utf-8') as f:
                items = json.load(f)
        except Exception:
            items = []
        k = override_key(entry['mod'], entry['group'], entry['option'])
        items = [r for r in items if r.get('reported') or override_key(r['mod'], r['group'], r['option']) != k]
        if entry.get('yours') and entry['yours'] != entry.get('auto'):
            items.append(dict(entry, time=time.strftime('%Y-%m-%d %H:%M')))
        self._save_reports(items)
        act('write', self.reports_path, f'Tag change waiting to be reported: {entry["mod"]} | {entry["option"]}')

    def mark_reported(self, items):
        try:
            with open(self.reports_path, encoding='utf-8') as f:
                allr = json.load(f)
        except Exception:
            allr = []
        keys = {override_key(r['mod'], r['group'], r['option']) for r in items}
        for r in allr:
            if override_key(r['mod'], r['group'], r['option']) in keys:
                r['reported'] = True
        self._save_reports(allr)

    def remove_ignore(self, installer, option):
        """Take an option off the ignore list. False: it isn't on it by name."""
        with open(self.ignore_path, encoding='utf-8') as f:
            lines = f.readlines()
        keep = [x for x in lines if x.startswith('#') or [y.strip().lower() for y in x.split('|')][:2] != [installer.strip().lower(), option.strip().lower()]]
        if len(keep) == len(lines):
            return False
        with open(self.ignore_path, 'w', encoding='utf-8') as f:
            f.writelines(keep)
        act('write', self.ignore_path, f'Removed: {installer} | {option}')
        return True

    def add_ignore(self, installer, option, reason):
        with open(self.ignore_path, 'a', encoding='utf-8') as f:
            f.write(f'{installer} | {option} | {reason}\n')
        act('write', self.ignore_path, f'Added: {installer} | {option} | {reason}')


# --------------------------------------------------------------------------- archives
def _decode(raw):
    for enc in ('utf-8-sig', 'utf-16'):
        try:
            x = raw.decode(enc)
            if '<' in x:
                return x[x.find('<'):]
        except Exception:
            pass
    return None


def _run(cmd):
    flags = 0x08000000 if os.name == 'nt' else 0  # CREATE_NO_WINDOW
    return subprocess.run(cmd, capture_output=True, timeout=300, creationflags=flags)


def walk_set(base):
    """All files and folders under a mod folder, as normalised relative paths."""
    out = set()
    for r, ds, fs in os.walk(base):
        for x in fs + ds:
            out.add(norm(os.path.relpath(os.path.join(r, x), base).replace('\\', '/')))
    return out


SEVENZIP = ''      # 7z.exe chosen on the Paths tab ('' = find it)


def find_extractors():
    """Archive tools to try, in order. Windows 10/11 ship tar.exe (libarchive)."""
    tools = []
    if SEVENZIP and os.path.isfile(SEVENZIP):
        tools.append(('7z', SEVENZIP))
    for exe in ('C:/Program Files/7-Zip/7z.exe', 'C:/Program Files (x86)/7-Zip/7z.exe'):
        if os.path.exists(exe):
            tools.append(('7z', exe))
    for name in ('7z', '7za'):
        p = shutil.which(name)
        if p:
            tools.append(('7z', p))
    p = shutil.which('tar')
    if p:
        tools.append(('tar', p))
    return tools


def _parse_tar_v(text):
    """'tar -tvf' listing -> {name: size} (bsdtar / Windows tar.exe and GNU tar formats)."""
    out = {}
    for line in text.splitlines():
        f = line.split(None, 8)
        try:
            if len(f) >= 6 and '/' in f[1] and f[2].isdigit():          # GNU: perms owner/group size date time name
                g = line.split(None, 5)
                out[g[5]] = int(g[2])
            elif len(f) >= 9 and f[4].isdigit():                        # bsdtar: perms links uid gid size mon day year name
                out[f[8]] = int(f[4])
        except (ValueError, IndexError):
            continue
    return out


def read_moduleconfig_sized(path, extractors):
    """Return (raw bytes or None, error or None, list of names, {name: size})."""
    want = lambda n: norm(n).endswith('fomod/moduleconfig.xml')
    if path.lower().endswith('.zip'):
        try:
            z = zipfile.ZipFile(path)
            infos = z.infolist()
            names = [i.filename for i in infos]
            sizes = {i.filename: i.file_size for i in infos}
            for n in names:
                if want(n):
                    return z.read(n), None, names, sizes
            return None, None, names, sizes
        except Exception as e:
            return None, tr('zip: {e}', e=e), [], {}
    errs = []
    for kind, exe in extractors:
        try:
            if kind == 'tar':
                r = _run([exe, '-tvf', path])
                if r.returncode != 0:
                    errs.append(tr('tar: cannot list')); continue
                sizes = _parse_tar_v(r.stdout.decode('utf-8', 'replace'))
                allnames = list(sizes)
                if not allnames:
                    r2 = _run([exe, '-tf', path])
                    allnames = [n for n in r2.stdout.decode('utf-8', 'replace').splitlines() if not n.endswith('/')]
                names = [n for n in allnames if want(n)]
                if not names:
                    return None, None, allnames, sizes
                r = _run([exe, '-xOf', path, names[0]])
                if r.returncode == 0 and r.stdout:
                    return r.stdout, None, allnames, sizes
                errs.append(tr('tar: cannot extract'))
            else:
                r = _run([exe, 'l', '-slt', '-ba', path])
                if r.returncode != 0:
                    errs.append(tr('7z: cannot list')); continue
                allnames, sizes, cur, dirs = [], {}, None, set()
                for l in r.stdout.decode('utf-8', 'replace').splitlines():
                    if l.startswith('Path = '):
                        cur = l[7:]
                        allnames.append(cur)
                    elif (l.startswith('Folder = +') or (l.startswith('Attributes = ') and 'D' in l[13:].split(' ')[0])) \
                            and cur is not None:
                        dirs.add(cur)            # 7z lists folders too: they aren't files to install or remove
                    elif l.startswith('Size = ') and cur is not None:
                        try:
                            sizes[cur] = int(l[7:])
                        except ValueError:
                            pass
                allnames = [n for n in allnames if n not in dirs]
                names = [n for n in allnames if want(n)]
                if not names:
                    return None, None, allnames, sizes
                r = _run([exe, 'e', '-so', path, names[0]])
                if r.returncode == 0 and r.stdout:
                    return r.stdout, None, allnames, sizes
                errs.append(tr('7z: cannot extract'))
        except Exception as e:
            errs.append(f'{kind}: {e}')
    return None, '; '.join(errs) or tr('no archive tool could read this file (install 7-Zip)'), [], {}


CHECK_EXTS = PLUGIN_EXTS + ('.bsa', '.ini', '.dll', '.json', '.toml')
MAX_PLUGIN_READ = 20_000_000


# NOTE: Many authors don't say what a patch needs. The plugin file does, so it's read inside the download.
# More: docs/how-it-was-made/fomods-tab.md#what-counts-as-a-patch
def read_archive_masters(path, members, extractors, sizes=None):
    """Masters of plugin files inside an archive, without installing it. -> {member (as listed): [masters]}"""
    out = {}
    members = list(members)[:600]
    if not members:
        return out
    if path.lower().endswith('.zip'):
        try:
            z = zipfile.ZipFile(path)
            for n in members:
                try:
                    if z.getinfo(n).file_size <= MAX_PLUGIN_READ:
                        with z.open(n) as f:
                            out[n] = masters_from_bytes(f.read(24 + 65536))
                except KeyError:
                    pass
        except Exception:
            pass
        return out
    if sizes:
        members = [m for m in members if sizes.get(m, 0) <= MAX_PLUGIN_READ]
    for kind, exe in extractors:
        tmp = tempfile.mkdtemp(prefix='pw_')
        try:
            lst = os.path.join(tmp, '_list.txt')
            with open(lst, 'w', encoding='utf-8') as f:
                f.write('\n'.join(members))
            dest = os.path.join(tmp, 'x')
            os.makedirs(dest)
            act('write', tmp, f'Temporary: unpacking {len(members)} plugin files from {os.path.basename(path)} '
                              'to read their masters (deleted right after)')
            if kind == '7z':
                r = _run([exe, 'x', path, f'-o{dest}', '-y', '-scsUTF-8', f'@{lst}'])
            else:
                r = _run([exe, '-xf', path, '-C', dest, '-T', lst])
            for m in members:
                fp = os.path.join(dest, *m.replace('\\', '/').split('/'))
                if os.path.exists(fp):
                    out[m] = plugin_masters(fp)
            if out or r.returncode == 0:
                return out
        except Exception:
            continue
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
            io_seen('delete', tmp)
    return out


# NOTE: Unpacks only the files that are asked for, to a temporary folder that's deleted afterwards.
# More: docs/how-it-was-made/speed.md#not-reading-more-than-needed
def extract_members(path, members, extractors, why='for a patch-only change'):
    """Unpack the given files from an archive into a new temporary folder.
    -> (temp folder, {member: local path}). The caller deletes the folder."""
    members = list(dict.fromkeys(members))
    tmp = tempfile.mkdtemp(prefix='pw_patch_')
    out = {}
    act('write', tmp, f'Temporary: unpacking {len(members)} files from {os.path.basename(path)} {why}')
    if path.lower().endswith('.zip'):
        with zipfile.ZipFile(path) as z:
            real = {n.replace('\\', '/').lower(): n for n in z.namelist()}
            for m in members:
                n = real.get(m.replace('\\', '/').lower())
                if n is None:
                    continue
                dst = os.path.join(tmp, *m.replace('\\', '/').split('/'))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                with z.open(n) as fi, open(dst, 'wb') as fo:
                    shutil.copyfileobj(fi, fo)
                out[m] = dst
        return tmp, out
    for kind, exe in extractors:
        lst = os.path.join(tmp, '_list.txt')
        with open(lst, 'w', encoding='utf-8') as f:
            f.write('\n'.join(members))
        dest = os.path.join(tmp, 'x')
        os.makedirs(dest, exist_ok=True)
        try:
            if kind == '7z':
                _run([exe, 'x', path, f'-o{dest}', '-y', '-scsUTF-8', f'@{lst}'])
            else:
                _run([exe, '-xf', path, '-C', dest, '-T', lst])
        except Exception:
            continue
        idx = {}
        for r, ds, fs in os.walk(dest):
            for x in fs:
                full = os.path.join(r, x)
                idx[os.path.relpath(full, dest).replace('\\', '/').lower()] = full
        for m in members:
            fp = idx.get(m.replace('\\', '/').lower())
            if fp:
                out[m] = fp
        if len(out) == len(members):
            break
    return tmp, out


def _expand_folder(src, dst, names, prefix, exts=CHECK_EXTS, limit=8):
    """Files under an installer folder, mapped to where they land (exts=None: any file)."""
    out = []
    base = (prefix + src).rstrip('/') + '/'
    for n in names:
        nn = norm(n)
        if nn.startswith(base) and not n.endswith(('/', '\\')) and (exts is None or nn.endswith(exts)):
            rel = nn[len(base):]
            if '.' not in rel.split('/')[-1]:
                continue          # probably a folder entry
            out.append(norm(dst + '/' + rel) if dst else rel)
            if len(out) >= limit:
                break
    return out


def _plugin_members(src, kind, names, prefix):
    base = norm(prefix + src)
    if kind == 'file':
        return [base] if base.endswith(PLUGIN_EXTS) else []
    b = base.rstrip('/') + '/' if base else ''
    return [n for n in names if n.startswith(b) and n.endswith(PLUGIN_EXTS) and n.count('/') - b.count('/') <= 1]


_STOP = {'skyrim', 'special', 'edition', 'the', 'and', 'for', 'esp', 'esm', 'esl', 'mod', 'mods', 'version',
         'all', 'sse', 'main', 'plugin', 'plugins', 'patch', 'patches', 'file', 'files', 'data', 'with', 'new', 'old'}


def _words(text):
    """'UniqueBorderGates-All.esp' -> ['unique', 'border', 'gates', 'all', 'esp']."""
    t = re.sub(r'([a-z])([A-Z])', r'\1 \2', text or '')
    return [w for w in re.findall(r'[a-z0-9]+', t.lower()) if not w.isdigit()]


def _named_after(plugin, words_here):
    """Is the option named after this other mod? (Lunar Armory <- PrvtI_LunarArmory.esp)"""
    ws = [w for w in _words(plugin) if len(w) >= 3 and w not in _STOP]
    hits = [w for w in ws if w in words_here]
    return any(len(w) >= 5 for w in hits) or len(hits) >= 2


# NOTE: Needing a plugin isn't enough to be a patch. What the installer brings itself, or nearly every option
# needs, doesn't count.
# More: docs/how-it-was-made/fomods-tab.md#what-counts-as-a-patch
def parse_moduleconfig(raw, names=None, masters=None, sizes=None):
    """masters: {archive member (normalized): [master names]} read from the plugins inside.
    sizes: {archive member: bytes} - lets us tell same-named options apart by file size."""
    masters = masters or {}
    nsizes = {norm(k): v for k, v in (sizes or {}).items()}
    names = [norm(n) for n in (names or [])]
    prefix = ''
    for n in names:   # archives sometimes wrap everything in one top folder
        if n.endswith('fomod/moduleconfig.xml'):
            prefix = n[:-len('fomod/moduleconfig.xml')]
            break
    x = _decode(raw)
    if x is None:
        return {'error': tr('unreadable installer text')}
    x = re.sub(r'\s(xmlns(:\w+)?|\w+:\w+)="[^"]*"', '', x)
    try:
        root = ET.fromstring(x)
    except Exception as e:
        return {'error': tr('xml: {e}', e=e)}
    module = (root.findtext('moduleName') or '').strip()
    shipped = {n.split('/')[-1] for n in names if n.endswith(PLUGIN_EXTS)}   # plugins in this archive
    options, groups = [], []
    want = set()
    for st in root.iter('installStep'):
        hidden = st.find('visible') is not None
        for g in st.iter('group'):
            gname, gtype = g.get('name') or '', g.get('type') or ''
            gentry = {'step': st.get('name') or '', 'group': gname, 'gtype': gtype,
                      'hidden_step': hidden, 'choices': []}
            groups.append(gentry)
            for p in g.iter('plugin'):
                pname = (p.get('name') or '').strip()
                sample = []
                fsz = {}
                deps = sorted({f.get('file') for f in p.iter('fileDependency')
                               if f.get('file') and f.get('state') in ('Active', None)})
                dests = []
                fl = p.find('files')
                pmembers = []
                if fl is not None:
                    for fe in fl:
                        src = norm(fe.get('source'))
                        if fe.tag in ('file', 'folder') and names:
                            pmembers += _plugin_members(src, fe.tag, names, prefix)
                        d = fe.get('destination')
                        if fe.tag == 'file':
                            # missing destination = same path as source; empty = data root
                            d = src if d is None else (norm(d) or src.split('/')[-1])
                            if len(sample) < 40:
                                sample.append(norm(d))
                                sz = nsizes.get(norm(prefix + src))
                                if sz is not None:
                                    fsz[norm(d)] = sz
                        else:
                            d = src if d is None else norm(d)
                            if names and len(sample) < 40:
                                got = _expand_folder(src, d, names, prefix, None, 40 - len(sample))
                                sample.extend(got)
                                if nsizes:
                                    base = norm(prefix + src).rstrip('/') + '/'
                                    for tgt in got:
                                        rel = tgt[len(norm(d)) + 1:] if d and tgt.startswith(norm(d) + '/') else tgt
                                        sz = nsizes.get(base + rel)
                                        if sz is not None:
                                            fsz[tgt] = sz
                            files = _expand_folder(src, d, names, prefix) if names else []
                            if files:
                                dests.extend(files)
                                continue
                            if not d:
                                continue   # folder copied to the data root: can't check by name
                        dests.append(norm(d))
                from_masters = False
                if not deps and pmembers:
                    want.update(pmembers)
                    own = {m.split('/')[-1] for m in pmembers}
                    deps = sorted({x for m in pmembers for x in masters.get(m, [])
                                   if x.lower() not in BASE_PLUGINS and x.lower() not in own})
                    from_masters = bool(deps)
                if from_masters:
                    # The installer declares no condition: the requirements are just the masters of the
                    # option's plugin. That makes it a patch only when it looks like one: called a patch,
                    # or named after the other mod (Lux - Clockwork.esp needs Clockwork.esp). A master
                    # from the mod's own family or shipped in this archive never counts.
                    names_here = ' '.join([st.get('name') or '', gname, pname] + [m.split('/')[-1] for m in pmembers])
                    outside = [d for d in deps if d.lower() not in shipped and not same_family(module, d, '')]
                    here = re.sub(r'[^a-z0-9]', '', names_here.lower())
                    words_here = set(_words(names_here))
                    named = any((len(family_base(d)) >= 4 and family_base(d) in here) or _named_after(d, words_here)
                                for d in outside)
                    # "patch" in the option's or its plugin's own name; a group called "Icon Color Patch"
                    # full of UI themes with no plugin of their own doesn't count
                    patchy = bool(PATCHY.search(' '.join([pname] + [m.split('/')[-1] for m in pmembers])))
                    # no outside master but called a patch: kept as a row (shown as unclear / own extra,
                    # never "Needs patch"), e.g. a patch for a mod with no plugin of its own
                    patch = bool(named or patchy) if outside else patchy
                else:
                    patch = bool(deps or PATCHY.search(gname) or PATCHY.search(pname))
                desc = ' '.join((p.findtext('description') or '').split())[:600]
                img = p.find('image')
                gentry['choices'].append({'option': pname, 'desc': desc,
                                          'image': norm(img.get('path')) if img is not None else '',
                                          'files': sample, 'sizes': fsz, 'deps': deps, 'patch': patch})
                if patch:
                    options.append({'step': st.get('name') or '', 'group': gname, 'gtype': gtype,
                                    'option': pname, 'deps': deps, 'dests': dests,
                                    'hidden_step': hidden, 'desc': desc})
    return {'module': module, 'options': options, 'groups': groups, 'want_masters': sorted(want)}


# --------------------------------------------------------------------------- MO2 files
def read_meta(mod_dir):
    """Minimal meta.ini reader: [General] keys + Fomod & Config Manager's saved choices."""
    out = {'general': {}, 'choices': None}
    path = os.path.join(mod_dir, 'meta.ini')
    if not os.path.exists(path):
        return out
    section = ''
    with open(path, encoding='utf-8', errors='ignore') as f:
        for line in f:
            line = line.rstrip('\r\n')
            if line.startswith('['):
                section = line.strip('[]')
                continue
            if '=' not in line:
                continue
            k, v = line.split('=', 1)
            if section == 'General':
                out['general'][k] = v
            elif section == 'Plugins' and k.replace('%20', ' ').lower() == RECORD_KEY:
                out['choices'] = parse_record(v)
                out['choices_raw'] = v
            elif section == 'Plugins' and k.replace('%20', ' ').lower() == 'fomod plus\\fomod':
                out['fomodplus_raw'] = v                   # choices saved by FOMOD Plus (for importing)
            elif section == 'Plugins' and k.replace('%20', ' ').lower() in OLD_RECORD_KEYS:
                rank = OLD_RECORD_KEYS.index(k.replace('%20', ' ').lower())
                if rank < out.get('_old_rank', 99):
                    out['_old_rank'] = rank
                    out['old_choices'] = parse_record(v)
                    out['old_choices_raw'] = v
    if out['choices'] is None and out.get('old_choices'):
        out['choices'] = out['old_choices']            # saved under an older name
    return out


TRUSTED_SOURCES = ('installer', 'resolved', 'imported')

# the author's description says this option is old, replaced, or only for some setups
CAUTION = re.compile(r"\bold (?:patch|version|plugin)\b|\boutdated\b|\bobsolete\b|\blegacy (?:version|patch|plugin)\b|\bdeprecated\b|"
                     r"no longer (?:needed|required|necessary|supported)|(?:now )?installed by default|"
                     r"\bsuperseded\b|\breplaced by\b|"
                     r"for (?:people|users|those) who (?:don'?t|do not|can'?t|cannot|won'?t|prefer|want)|"
                     r"(?:do not|don'?t) (?:install|use) (?:this|it)|only (?:install|use|needed|required) (?:this )?if",
                     re.I)


# NOTE: Finds the sentence where the author says a patch is old or only for some setups: "Read first".
# More: docs/how-it-was-made/installer.md#giving-every-option-a-tag
def caution(desc):
    """The sentence of an option's description that says it's old / replaced / only for some setups, or ''."""
    if not desc:
        return ''
    for sent in re.split(r'(?<=[.!?])\s+|\n+', desc):
        if CAUTION.search(sent):
            return sent.strip()
    return ''


def record_from_fomodplus_meta(raw):
    """FOMOD Plus's saved choices in a mod's meta.ini ([Plugins] FOMOD Plus\\fomod = {"steps":[{"name",
    "groups":[{"name","plugins":[...],"deselected":[...]}]}]}) -> our record. Our own reader of their
    saved data (no FOMOD Plus code)."""
    try:
        d = json.loads(_unquote_ini(raw))
    except Exception:
        return None
    steps = []
    for st in d.get('steps') or []:
        groups = [{'name': g.get('name') or '', 'selected': [p for p in g.get('plugins') or [] if p]}
                  for g in st.get('groups') or []]
        steps.append({'name': st.get('name') or '', 'groups': groups})
    if not steps:
        return None
    return {'v': 1, 'source': 'imported', 'from': 'FOMOD Plus', 'steps': steps}


# NOTE: Reads choices that FOMOD Plus saved, if you used it. Only its data is read, none of its code is used.
# More: docs/how-it-was-made/installer.md#remembering-your-choices
def load_fomodplus_db(instance_dir):
    """FOMOD Plus's fomod.db (a JSON list in the MO2 instance folder) -> {key: record}, keyed by
    'name:<display name lower>' and 'id:<nexus mod id>'."""
    path = os.path.join(instance_dir, 'fomod.db')
    if not os.path.isfile(path):
        return {}
    try:
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
    except Exception:
        return {}
    act('read', path, 'Read FOMOD Plus choices (for importing)')
    out = {}
    for m in data if isinstance(data, list) else []:
        steps, order = {}, []
        for o in m.get('options') or []:
            sk = o.get('step') or ''
            if sk not in steps:
                steps[sk] = {}
                order.append(sk)
            grp = steps[sk].setdefault(o.get('group') or '', [])
            if o.get('selectionState') == 'Selected' and o.get('name'):
                grp.append(o['name'])
        if not order:
            continue
        rec = {'v': 1, 'source': 'imported', 'from': 'FOMOD Plus',
               'steps': [{'name': sk, 'groups': [{'name': g, 'selected': sel} for g, sel in steps[sk].items()]}
                         for sk in order]}
        if m.get('displayName'):
            out['name:' + m['displayName'].strip().lower()] = rec
        if m.get('modId'):
            out[f'id:{m["modId"]}'] = rec
    return out


MERGED = re.compile(r'merged|all[\s_-]*in[\s_-]*one|\baio\b|combined|\bunified\b', re.I)


def is_merged(name, files=()):
    """Says it's a merged / all-in-one patch. Only those replace single patches: a "combo" patch in
    a patch hub (JK's Skyrim + Thieves Night) is usually installed *as well as* the single ones."""
    return bool(MERGED.search(name or '') or any(MERGED.search(str(f).split('/')[-1]) for f in files or ()))


def addon_to(o, shipped, depcount, shippers=None):
    """Plugins from *other options of the same installer* this option needs (Lux - Vigilant patch.esp for
    "Vigilant weathers"): that makes it an optional tweak on top of a patch, not a patch of its own, as long
    as it brings in no other mod of its own (Heljarchen Creek + Nightgate patches is a real patch).
    Plugins most options need are the installer's base and don't count."""
    mine = {x.split('/')[-1].lower() for x in o.get('dests', [])}
    deps = {d.strip().lower(): d for d in o.get('deps', [])}
    base = [k for k in deps if k in shipped and k not in mine and depcount.get(k, 0) < 3]
    if len(base) != 1:          # none, or a bridge between two patches (needed when you have both)
        return []
    if shippers is not None:
        covered = set().union(*[shippers.get(b, set()) for b in base]) | set(base)
        extra = [k for k in deps if k not in covered and depcount.get(k, 0) < 3 and k not in shipped]
        if extra:
            return []
    return [deps[k] for k in base]


# NOTE: A merged patch can replace several single ones. Those then show as "Covered", not as missing.
# More: docs/how-it-was-made/installer.md#giving-every-option-a-tag
def covered_by(rows):
    """A patch you need is already covered when a merged patch you installed from the same installer needs
    every mod it needs, and more ("Merged patch - All-in-One" covers the single "Dawnstar" patch). Marked as
    the other option picked, with the merged one named."""
    done = [r for r in rows if r['status'] == STATUS_DONE and r.get('_outside')
            and is_merged(r['option'], r.get('dests'))]
    for r in rows:
        if r['status'] != STATUS_TODO or not r.get('_outside'):
            continue
        big = next((d for d in done if d is not r and set(r['_outside']) < set(d['_outside'])), None)
        if big is not None:
            r['status'], r['covered_by'] = STATUS_ALT, big['option']


EVERYTHING = re.compile(r'\beverything\b|\binstall(?:s|ing)? all\b|\b(?:all|every) (?:the )?(?:\w+ )?(?:patch(?:es)?|mods?|options?|files?|'
                        r'descriptions?|plugins?|supported)\b|^\s*all\s*$|^\s*full (?:install(?:ation)?|package)\s*$', re.I)


def covered_by_everything(rows, ch, xml, groups, files, mod_dir, plugin_state):
    """"Install Everything" on the first page puts every patch in without ticking any. A patch the choices say you didn't
    pick isn't needed when
    - its files are all in the mod already, the same size as in the download: another choice brought them, or
    - its page is hidden because of an "everything" option you picked."""
    todo = [r for r in rows if r['status'] == STATUS_TODO and not r.get('override')]     # your own tag wins
    if not todo:
        return
    picked = (ch or {}).get('selected', ())
    sizes, whole, bring = {}, [], {}
    for g in groups or []:
        for c in g['choices']:
            k = (g['group'].lower(), c['option'].lower())
            sizes[(g['step'].lower(),) + k] = c.get('sizes') or {}
            if k in picked:
                for f in c.get('files', []):
                    bring.setdefault(f, c['option'])
                if EVERYTHING.search(c['option']):
                    whole.append((g['step'], g['group'], c['option']))
    left = []
    for r in todo:
        need = [d for d in r.get('dests') or [] if d]
        known = sizes.get((r['step'].lower(), r['group'].lower(), r['option'].lower()), {})

        def there(d):
            if d not in files:
                return False
            if d not in known:
                return bool(whole)                      # can't compare: only when you did pick "everything"
            try:
                return os.path.getsize(os.path.join(mod_dir, *d.split('/'))) == known[d]
            except OSError:                             # upper / lower case differs: the name will do
                return bool(whole)
        if need and r.get('gtype') not in SINGLE and all(there(d) for d in need):
            r['status'], r['covered_how'] = STATUS_ALT, 'files'
            r['covered_by'] = whole[0][2] if whole else bring.get(need[0], '') or tr('another choice')
        else:
            left.append(r)
    if not left or not whole or not xml:
        return
    try:
        from . import fomod as fm
    except ImportError:
        import fomod as fm
    try:
        s = fm.Session(fm.parse(xml), fm.Env(plugin_state))
        for i, st in enumerate(s.m.steps):
            for gi, g in enumerate(st.groups):
                s.sel[(i, gi)] = [p.name for p in g.plugins if (g.name.lower(), p.name.strip().lower()) in picked]
        hidden = {}
        for i, st in enumerate(s.m.steps):
            if s.is_visible(i):
                continue
            for i2, st2 in enumerate(s.m.steps[:i]):
                for gi, g in enumerate(st2.groups):
                    now = s.sel[(i2, gi)]
                    top = next((n for n in now if EVERYTHING.search(n)), None)
                    if not top:
                        continue
                    for p in g.plugins:                 # would another pick there show the page?
                        s.sel[(i2, gi)] = [p.name]
                        if p.name not in now and s.is_visible(i):
                            hidden[(st.name or '').lower()] = top.strip()
                    s.sel[(i2, gi)] = now
    except Exception:
        return
    for r in left:
        top = hidden.get((r['step'] or '').lower())
        if top:
            r['status'], r['covered_by'], r['covered_how'] = STATUS_ALT, top, 'hidden'


def _unquote_ini(v):
    s = v.strip()
    if s.startswith('"') and s.endswith('"') and len(s) >= 2:
        s = s[1:-1]
        s = re.sub(r'\\(.)', lambda m: {'n': '\n', 't': '\t'}.get(m.group(1), m.group(1)), s)
    return s


def parse_record(v):
    """Fomod & Config Manager's own saved choices (JSON in meta.ini) -> dict with a 'selected' set."""
    if isinstance(v, dict):
        rec = v
    else:
        try:
            rec = json.loads(_unquote_ini(v) if isinstance(v, str) else v)
        except Exception:
            return None
    if not isinstance(rec, dict):
        return None
    sel, same, unsure, groups, places = set(), set(), set(), set(), {}
    for st in rec.get('steps', []):
        for g in st.get('groups', []):
            gn = (g.get('name') or '').lower()
            places.setdefault(((st.get('name') or '').lower(), gn), []).append(g)
            groups.add(gn)
            for p in g.get('selected', []):
                sel.add((gn, p.lower()))
            if g.get('identical'):
                same.add(gn)
            if g.get('unsure'):
                unsure.add(gn)
    return {'selected': sel, 'deselected': set(), 'source': rec.get('source', ''), 'rec': rec, 'identical': same,
            'unsure': unsure, 'groups': groups, 'places': {k: v[0] for k, v in places.items() if len(v) == 1}}


# NOTE: No saved choices? Then work them out: an option whose files are all in the mod was probably picked.
# More: docs/how-it-was-made/installer.md#remembering-your-choices, docs/how-it-was-made/preferences.md#which-option-did-you-pick
def infer_record(raw_xml, names, mod_files):
    """Work out which options an already-installed mod was installed with, from its files.
    Returns (record dict, number of groups we couldn't decide)."""
    try:
        from . import fomod as fm
    except ImportError:
        import fomod as fm
    m = fm.parse(raw_xml)
    prefix = ''
    for n in names:
        nn = norm(n)
        if nn.endswith('fomod/moduleconfig.xml'):
            prefix = n.replace('\\', '/')[:len(n) - len('fomod/moduleconfig.xml')]
            break
    have = set(mod_files)

    def present(ops):
        exp = fm.expand(ops, names, prefix)
        tg = [k for k in exp if not k.startswith('fomod/')]
        if not tg:
            return None, 0
        hit = sum(1 for k in tg if k in have or (k.endswith('_kid.ini') and
                                               'keyworditemdistributor/' + k.split('/')[-1] in have))
        return hit == len(tg) or (len(tg) > 10 and hit >= 0.9 * len(tg)), len(tg)

    # flags that conditional installs prove were set (their files are present)
    evidence = set()
    for dep, ops in m.conditional:
        ok, n = present(ops)
        if ok:
            for it in dep.items:
                if isinstance(it, tuple) and it[0] == 'flag':
                    evidence.add((it[1], it[2]))
    steps, unsure = [], 0
    for st in m.steps:
        groups = []
        for g in st.groups:
            scores = []
            for p in g.plugins:
                ok, n = present(p.files)
                if ok is None:      # no files: judge by flags it sets
                    fl = set(p.flags.items())
                    ok = bool(fl) and fl <= evidence
                    n = len(fl) if ok else 0
                scores.append((p.name, bool(ok), n))
            if g.type == 'SelectAll':
                picked = [p.name for p in g.plugins]
            else:
                picked = [nm for nm, ok, n in scores if ok]
                if g.type in ('SelectExactlyOne', 'SelectAtMostOne') and len(picked) > 1:
                    best = max(n for nm, ok, n in scores if ok)
                    top = [nm for nm, ok, n in scores if ok and n == best]
                    if len(top) == 1:
                        picked = top
                    else:
                        picked, unsure = None, unsure + 1
            if picked is None:
                groups.append({'name': g.name, 'selected': [], 'unsure': True})
            else:
                groups.append({'name': g.name, 'selected': picked})
        steps.append({'name': st.name, 'groups': groups})
    import datetime
    return ({'v': 1, 'source': 'scanned', 'date': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
             'steps': steps, 'flags': {}}, unsure)


def fomod_prefix(names):
    """Folder inside the archive that holds fomod/ModuleConfig.xml ('' when it's at the top)."""
    best = None
    for n in names:
        nn = n.replace('\\', '/')
        if nn.lower().endswith('fomod/moduleconfig.xml'):
            pre = nn[:-len('fomod/moduleconfig.xml')]
            if best is None or len(pre) < len(best):
                best = pre
    return best or ''


def _digest(path):
    import hashlib
    h = hashlib.md5()
    try:
        with open(path, 'rb') as f:
            for chunk in iter(lambda: f.read(1 << 20), b''):
                h.update(chunk)
    except OSError:
        return None
    return h.hexdigest()


# NOTE: Two options with the same file names: unpack a few files that differ, and compare them with yours.
# More: docs/how-it-was-made/preferences.md#which-option-did-you-pick
def resolve_unsure(rec, xml, names, archive, mod_dir, extractors, per_group=6):
    """Settle "can't tell" pick-one groups by comparing the *contents* of the installed files with each
    option's files in the download (options that install the same file names with different contents,
    like XPMSSE's animation choices). Returns (new record, decided, identical, still_unsure)."""
    import copy as _copy
    from . import fomod as _fm
    rec = _copy.deepcopy(rec)
    m = _fm.parse(xml.encode('utf-8') if isinstance(xml, str) else xml)
    names = [n.replace('\\', '/') for n in names]
    prefix = fomod_prefix(names)
    have = {}
    for r, ds, fs in os.walk(mod_dir):
        for x in fs:
            full = os.path.join(r, x)
            have[norm(os.path.relpath(full, mod_dir))] = full
    jobs = []                                  # (record group, [(option, {target: source})], targets)
    for st in rec.get('steps', []):
        mst = next((x for x in m.steps if x.name.lower() == (st.get('name') or '').lower()), None)
        for g in st.get('groups', []):
            if not g.get('unsure') or mst is None:
                continue
            mg = next((x for x in mst.groups if x.name.lower() == (g.get('name') or '').lower()), None)
            if mg is None:
                continue
            cands = []
            for p in mg.plugins:
                exp = _fm.expand(p.files, names, prefix)
                if not exp:
                    continue
                present = {t: src for t, (src, tgt) in exp.items() if t in have}
                if len(present) >= max(1, 0.9 * len(exp)):
                    cands.append((p.name, present))
            if not cands:
                continue
            if len(cands) == 1:
                jobs.append((g, cands, []))
                continue
            common = set.intersection(*[set(c[1]) for c in cands])
            diff = [t for t in sorted(common) if len({c[1][t] for c in cands}) > 1][:per_group]
            jobs.append((g, cands, diff))
    srcs = sorted({c[1][t] for g, cands, diff in jobs for c in cands for t in diff})
    tmp, got = (None, {})
    if srcs and archive and os.path.exists(archive):
        tmp, got = extract_members(archive, srcs, extractors)
    decided = identical = still = 0
    try:
        for g, cands, diff in jobs:
            if len(cands) == 1:
                g['selected'], decided = [cands[0][0]], decided + 1
                g.pop('unsure', None)
                continue
            if not diff:                        # every option installs the very same files
                g['selected'], g['identical'] = [cands[0][0]], [c[0] for c in cands]
                g.pop('unsure', None)
                identical += 1
                continue
            score, same_bytes = {c[0]: 0 for c in cands}, True
            for t in diff:
                mine = _digest(have[t])
                dig = {c[0]: _digest(got.get(c[1][t], '')) if got.get(c[1][t]) else None for c in cands}
                if len({v for v in dig.values() if v}) > 1:
                    same_bytes = False
                for o, d in dig.items():
                    if d and d == mine:
                        score[o] += 1
            best = max(score.values())
            top = [o for o, v in score.items() if v == best]
            if best > 0 and len(top) == 1:
                g['selected'], decided = top, decided + 1
                g.pop('unsure', None)
            elif same_bytes and got:
                g['selected'], g['identical'] = [cands[0][0]], [c[0] for c in cands]
                g.pop('unsure', None)
                identical += 1
            else:
                still += 1
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
            io_seen('delete', tmp)
    if decided or identical:
        rec['source'] = 'resolved'
    return rec, decided, identical, still


# NOTE: Every plugin starts with a list of the files it needs. This reads just that part.
# More: docs/how-it-was-made/mod-checks.md#the-four-checks
def plugin_masters(path):
    try:
        with open(path, 'rb') as f:
            return masters_from_bytes(f.read(24 + 65536))
    except Exception:
        return []


def masters_from_bytes(b):
    try:
        if b[:4] != b'TES4':
            return []
        size = struct.unpack_from('<I', b, 4)[0]
        data = b[24:24 + size]
    except Exception:
        return []
    out, o = [], 0
    while o + 6 <= len(data):
        t = data[o:o + 4]
        l = struct.unpack_from('<H', data, o + 4)[0]
        if t == b'MAST':
            out.append(data[o + 6:o + 6 + l].rstrip(b'\0').decode('cp1252', 'replace'))
        o += 6 + l
    return out


# NOTE: A DLL says which game versions it's for in a small block of data. It's read as a file, the DLL never runs.
# More: docs/how-it-was-made/mod-checks.md#the-four-checks
_DLLS = {}                       # path -> (size and date, what it says)


def skse_plugin_info(path):
    """Read the SKSEPlugin_Version export of a DLL. Returns dict or None (not an SKSE plugin)."""
    try:
        st = os.stat(path)
        sig = (st.st_size, st.st_mtime_ns)
        if _DLLS.get(path, (0,))[0] == sig:
            return _DLLS[path][1]
        with open(path, 'rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as d:      # only reads the parts it needs
            info = _plugin_block(d)
    except (OSError, ValueError):
        return None
    _DLLS[path] = (sig, info)
    return info


def _plugin_block(d):
    try:
        pe = struct.unpack_from('<I', d, 0x3C)[0]
        if d[pe:pe + 4] != b'PE\0\0':
            return None
        nsec = struct.unpack_from('<H', d, pe + 6)[0]
        optsize = struct.unpack_from('<H', d, pe + 20)[0]
        opt = pe + 24
        if struct.unpack_from('<H', d, opt)[0] != 0x20B:
            return None
        exp_rva = struct.unpack_from('<I', d, opt + 112)[0]
        secs = []
        for i in range(nsec):
            s = opt + optsize + i * 40
            vsize, va, rsize, rptr = struct.unpack_from('<IIII', d, s + 8)
            secs.append((va, max(vsize, rsize), rptr))

        def off(rva):
            for va, sz, rp in secs:
                if va <= rva < va + sz:
                    return rva - va + rp
            raise ValueError('rva')
        if not exp_rva:
            return {'legacy': True}
        e = off(exp_rva)
        _nfun, nnames, afun, anames, aord = struct.unpack_from('<IIIII', d, e + 20)
        names = {}
        for i in range(nnames):
            nrva = struct.unpack_from('<I', d, off(anames) + 4 * i)[0]
            n = d[off(nrva):off(nrva) + 64].split(b'\0')[0].decode('ascii', 'replace')
            ordi = struct.unpack_from('<H', d, off(aord) + 2 * i)[0]
            names[n] = struct.unpack_from('<I', d, off(afun) + 4 * ordi)[0]
        if 'SKSEPlugin_Version' not in names:
            return {'legacy': 'SKSEPlugin_Query' in names} if 'SKSEPlugin_Load' in names else None
        b = off(names['SKSEPlugin_Version'])
        name = d[b + 8:b + 264].split(b'\0')[0].decode('utf-8', 'replace')
        vie, vi = struct.unpack_from('<II', d, b + 8 + 256 + 256 + 252)
        comp = [c for c in struct.unpack_from('<16I', d, b + 8 + 256 + 256 + 252 + 8) if c]
        rv = lambda v: f'{v >> 24 & 0xff}.{v >> 16 & 0xff}.{v >> 4 & 0xfff}'
        return {'legacy': False, 'name': name, 'indep': vi, 'indep_ex': vie,
                'compat': [rv(c) for c in comp]}
    except Exception:
        return None


# NOTE: Compares that block with your game version: fine, made for another one, or too old to say.
# More: docs/how-it-was-made/mod-checks.md#the-four-checks
def dll_verdict(info, game_version):
    """'ok' / 'bad' / 'legacy' for a DLL against e.g. '1.6.1170'."""
    if info is None:
        return None
    if info.get('legacy'):
        return 'legacy'
    if info['indep'] & 0x3:          # Address Library (0x1) or signature scanning (0x2): any runtime
        return 'ok'
    gv = '.'.join(game_version.split('.')[:3])
    return 'ok' if gv in info['compat'] else 'bad'


# --------------------------------------------------------------------------- context
class Context:
    """Snapshot of the MO2 instance. Built by the plugin (or by tests)."""

    def __init__(self, base_path, mods_path, downloads_path, mods, enabled_mods,
                 plugins, active_plugins, origin, game_version='1.6.1170'):
        self.base_path = base_path
        self.mods_path = mods_path
        self.downloads_path = downloads_path
        self.mods = mods                       # all mod names, priority order
        self.enabled_mods = set(enabled_mods)
        self.plugins = {p.lower() for p in plugins}
        self.active = {p.lower() for p in active_plugins}
        # plugin -> mod name. MO2 calls the game's own Data folder "data": those count as base game / CC
        self.origin = {k.lower(): v for k, v in origin.items() if v and v.lower() != 'data'}
        self.game_data = {k.lower() for k, v in origin.items() if v and v.lower() == 'data'}
        self.game_version = game_version
        self.by_mod = {}                        # mod -> its plugins
        for p, m in self.origin.items():
            self.by_mod.setdefault(m, []).append(p)

    def is_active(self, plugin):
        p = plugin.strip().lower()
        return p in self.active or p in BASE_PLUGINS     # Creation Club plugins count only if you have them


# NOTE: Reading all mods at every start is a waste if nothing changed since last time. This says in one short text how everything is
# now: the mods, their order, the plugins, and the date of every mod and its meta.ini. Is it the same as last time? Then the results
# from last time are still right.
# More: docs/how-it-was-made/speed.md#only-when-something-changed
def fingerprint(ctx, *files):
    """files: others that matter for the results, such as your own tags"""
    h = hashlib.blake2b(digest_size=16)
    say = lambda *x: h.update(repr(x).encode('utf-8', 'surrogatepass'))
    say(ctx.mods, sorted(ctx.enabled_mods), sorted(ctx.plugins), sorted(ctx.active), sorted(ctx.origin.items()), ctx.game_version, lang.CODE[0])
    here = os.path.dirname(os.path.abspath(__file__))
    paths = [os.path.join(ctx.mods_path, m) for m in ctx.mods if m in ctx.enabled_mods and not m.endswith('_separator')]
    paths = [q for p in paths for q in (p, os.path.join(p, 'meta.ini'))]
    for p in paths + [ctx.downloads_path, *files] + [os.path.join(here, n) for n in sorted(os.listdir(here)) if n.endswith(('.py', '.json'))]:
        try:
            st = os.stat(p)
            say(p, st.st_mtime_ns, 0 if os.path.isdir(p) else st.st_size)
        except OSError:
            say(p, None)
    return h.hexdigest()


# --------------------------------------------------------------------------- scanner
# NOTE: While a mod is checked, this writes down every question about your other mods and plugins, with the answer: is this plugin on,
# which mod is it from, is there a mod with this name? At the next check only those questions are asked again. All the same answers
# means the same result, so that mod is skipped. So turning on one plugin only checks the mods that ever asked about it.
# More: docs/how-it-was-made/speed.md#targeted-checks
class Asked:
    def __init__(self, ctx, names, mod):
        self.ctx, self.names, self.mod, self.told = ctx, names, mod, {}

    def _ask(self, kind, x):
        c = self.ctx
        if kind == 'on':
            return c.is_active(x)
        if kind == 'from':
            return c.origin.get(x)
        if kind == 'there':
            return x in c.plugins
        if kind == 'game':
            return x in c.game_data
        if kind == 'name':
            return self.names.get(x)
        return frozenset(c.by_mod.get(self.mod, ()))                # own

    def _tell(self, kind, x=None):
        k = kind, x
        if k not in self.told:
            self.told[k] = self._ask(kind, x)
        return self.told[k]

    def same(self, told):
        return all(self._ask(kind, x) == was for (kind, x), was in told.items())

    def is_active(self, p):
        return self._tell('on', p)

    def origin(self, p):
        return self._tell('from', p)

    def there(self, p):
        return self._tell('there', p)

    def game(self, p):
        return self._tell('game', p)

    def get(self, name):                                # named_mod() uses this as the list of names
        return self._tell('name', name)

    def own(self):
        return set(self._tell('own'))


class Scanner:
    def __init__(self, store, extractors=None):
        self.store = store
        self.extractors = find_extractors() if extractors is None else extractors
        self._walk = {}
        self._ctx = None                # the mod list of the last scan; none before the first one
        self.records = {}
        self._dirty = getattr(store.cache, 'plain', False)      # an older, plain index is saved packed after the scan
        self.walk_gen = 0
        self._cases = {}
        self.walked = 0
        self._kept = {}                 # mod -> (what its result depends on, the questions it asked, its result)
        self._downs, self._stamp = {}, {}
        self.looked = []                # the mods that the last scan checked again

    def save_if_dirty(self):
        if self._dirty:
            self._dirty = False
            from . import saving
            saving.later('cache', self.store.save_cache)

    def _files(self, mods_path, mod):
        if mod not in self._walk:
            base = os.path.join(mods_path, mod)
            s, case = set(), {}
            for r, ds, fs in walk(base):
                for x in fs + ds:
                    rel = r + x
                    n = norm(rel)
                    s.add(n)
                    case[n] = rel
            self._cases[mod] = case                     # first: another thread may look as soon as the other one is there
            self._walk[mod] = s
            self.walked += 1
        return self._walk[mod]

    def real_case(self, mod, rel):
        return self._cases.get(mod, {}).get(rel, rel)

    def forget(self, mod=None):
        """Drop remembered file lists: one mod, or all (mod=None)."""
        self.walk_gen = getattr(self, 'walk_gen', 0) + 1
        if mod is None:
            self._walk.clear()
            self._cases.clear()
            self._kept.clear()
            self._downs.clear()
        else:
            self._walk.pop(mod, None)
            self._cases.pop(mod, None)
            self._stamp[mod] = self._stamp.get(mod, 0) + 1

    def cached(self, path):
        """The cached index for an archive, or None - never reads the archive."""
        try:
            st = os.stat(path)
        except OSError:
            return None
        return self.store.cache.get(f'{os.path.basename(path)}|{st.st_size}')

    # NOTE: Reads a download once and remembers it, until its name or size changes.
    # More: docs/how-it-was-made/speed.md#reading-each-thing-once
    def index_archive(self, path):
        """Cached installer options for one archive (key = file name + size)."""
        st = os.stat(path)
        key = f'{os.path.basename(path)}|{st.st_size}'
        old = self.store.cache.get(key)
        big = st.st_size > 1_200_000_000 and not path.lower().endswith('.zip')
        if old is not None and old.get('v', 1) < CACHE_VERSION and big:
            old['v'] = CACHE_VERSION          # too slow to re-read a huge solid archive: keep patch data
            self.store.cache[key] = old
            self._dirty = True
        if old is not None and old.get('v', 1) < CACHE_VERSION and old.get('xml') and old.get('names') \
                and ('masters' in old or old.get('v', 1) >= 5):      # v5+ stores masters whenever it read any
            res = parse_moduleconfig(old['xml'].encode('utf-8'), old['names'], old.get('masters') or {}, None)   # no archive read needed
            res.pop('want_masters', None)
            for k_ in ('fomod', 'xml', 'names', 'masters', 'masters_read', 'sizes_note'):
                if k_ in old:
                    res[k_] = old[k_]
            sz = {(g.get('step'), g.get('group'), c.get('option')): c.get('sizes')
                  for g in old.get('groups') or [] for c in g.get('choices') or [] if c.get('sizes')}
            for g in res.get('groups') or []:
                for c in g.get('choices') or []:
                    c['sizes'] = sz.get((g.get('step'), g.get('group'), c.get('option'))) or c.get('sizes') or {}
            res['v'] = CACHE_VERSION
            self.store.cache[key] = res
            self._dirty = True
            return res
        if old is None or (old.get('v', 1) < CACHE_VERSION and not old.get('error')
                           and old.get('fomod', bool(old.get('module') or old.get('options')))):
            if old is not None and big:
                old['v'] = CACHE_VERSION
                self.store.cache[key] = old
                return old
            raw, err, names, sizes = read_moduleconfig_sized(path, self.extractors)
            act('read', path, 'Read installer script (ModuleConfig.xml) and file list'
                + (f' — failed: {err}' if err else ''))
            if err:
                res = dict(old, v=CACHE_VERSION) if old else {'error': err}   # keep what we had
            elif raw is None:
                res = {'module': '', 'options': [], 'v': CACHE_VERSION}
            else:
                res = parse_moduleconfig(raw, names, None, sizes)
                want = res.pop('want_masters', [])
                if want and not big:
                    real = {norm(n): n for n in names}
                    got = read_archive_masters(path, [real[w] for w in want if w in real], self.extractors,
                                               getattr(self, '_sizes', {}).get(path))
                    mm = {norm(k): v for k, v in got.items()}
                    if any(mm.values()):
                        res = parse_moduleconfig(raw, names, mm, sizes)
                        res.pop('want_masters', None)
                        res['masters_read'] = len(mm)
                        res['masters'] = {k: v for k, v in mm.items() if v}   # later rule changes re-parse cheaply
                res['fomod'] = True
                res['v'] = CACHE_VERSION
                res['xml'] = _decode(raw) or ''
                res['names'] = [n for n in names if not n.endswith(('/', '\\'))][:20000]
            self.store.cache[key] = res
            self._dirty = True
        return self.store.cache[key]

    def _archive_for(self, ctx, meta):
        inst = meta['general'].get('installationFile', '').strip().strip('"')
        if not inst:
            return None
        cand = inst if os.path.isabs(inst) else os.path.join(ctx.downloads_path, os.path.basename(inst))
        return cand if os.path.exists(cand) else None

    def _same_for_all(self, ctx):
        """What every mod's result depends on, and what you said yourself, per mod: ({mod (lower): [...]}, the rest)"""
        mine = {}
        for m, opt, why in self.store.ignores():
            mine.setdefault(m, []).append((opt, why))
        for k, v in self.store.overrides().items():
            mine.setdefault(k.split('|')[0], []).append((k, v))
        return mine, (ctx.game_version, repr(sorted(self.store.community.d.items(), key=lambda x: x[0])))

    def _key(self, ctx, mod, same):
        """What a mod's result depends on besides the questions in Asked: its own files, its download, and what you said about it"""
        def st(p):
            try:
                x = os.stat(p)
                return x.st_mtime_ns, x.st_size
            except OSError:
                return None
        base = os.path.join(ctx.mods_path, mod)
        meta = st(os.path.join(base, 'meta.ini'))
        name = self._downs.get(mod, (0,))
        if name[0] != meta:
            name = self._downs[mod] = meta, read_meta(base)['general'].get('installationFile', '')
        arch = self._archive_for(ctx, {'general': {'installationFile': name[1]}})
        rec = self.records.get(mod)
        return (meta, st(base), arch, st(arch) if arch else None, self._stamp.get(mod, 0), same[1], tuple(same[0].get(mod.lower(), ())),
                json.dumps(rec, sort_keys=True, default=str) if rec is not None else None)

    # NOTE: Asks every installer you own again: with the mods you have now, is there a patch in here you need?
    # More: docs/how-it-was-made/fomods-tab.md#how-a-scan-works
    def scan(self, ctx):
        t0 = time.perf_counter()
        ign = self.store.ignores()
        rows, problems = [], []
        walked0, n_meta = self.walked, 0
        self.fomods = {}          # every enabled mod installed through a FOMOD: mod -> archive
        self.prefs = {}           # mod -> list of preference groups
        self._ctx = ctx
        names = names_of(ctx)
        same = self._same_for_all(ctx)
        kept, self._kept, self.looked = self._kept, {}, []
        todo_mods = [m for m in ctx.mods if m in ctx.enabled_mods and not m.endswith('_separator')]
        self.progress = (0, len(todo_mods), tr('Reading mods'), '')
        for k, mod in enumerate(todo_mods):
            aside.turn()
            key, old = self._key(ctx, mod, same), kept.get(mod)
            if old is not None and old[0] == key and Asked(ctx, names, mod).same(old[1]):
                self._kept[mod] = old
                again = pickle.loads(old[2])
                rows += again['rows']
                problems += again['problems']
                if again['fomod'] is not None:
                    self.fomods[mod] = again['fomod'][0]
                if again['prefs'] is not None:
                    self.prefs[mod] = again['prefs']
                continue
            self.looked.append(mod)
            asked, n_rows, n_problems = Asked(ctx, names, mod), len(rows), len(problems)
            keep = lambda: self._kept.__setitem__(mod, (key, asked.told, pickle.dumps({
                'rows': rows[n_rows:], 'problems': problems[n_problems:], 'prefs': self.prefs.get(mod),
                'fomod': (self.fomods[mod],) if mod in self.fomods else None}, 4)))
            self.progress = (k, len(todo_mods), tr('Reading mods'), mod)
            mdir = os.path.join(ctx.mods_path, mod)
            meta = read_meta(mdir)
            n_meta += 1
            arch = self._archive_for(ctx, meta)
            options = []
            res = {}
            if arch:
                res = self.index_archive(arch)
                if res.get('error'):
                    problems.append((mod, os.path.basename(arch), res['error']))
                else:
                    options = list(res.get('options', []))
                    if res.get('fomod', bool(res.get('module') or res.get('options'))):
                        self.fomods[mod] = arch
            if meta['choices'] or mod in self.records:
                self.fomods.setdefault(mod, arch)
            ch = meta['choices']
            if mod in self.records:               # saved this session, meta.ini may not be written yet
                ch = parse_record(self.records[mod])
            fp = ch if ch and ch.get('source') in TRUSTED_SOURCES else None   # trusted record
            if res.get('groups'):
                self.prefs[mod] = self._prefs_for(ctx, mod, res['groups'], fp)
            if not options:
                keep()
                continue
            files = None
            installed = {}
            for o in options:
                k = (o['group'].lower(), o['option'].lower())
                if fp and k in fp['selected']:
                    installed[k] = True
                    continue
                if fp and k[0] in fp.get('groups', ()) and k[0] not in fp.get('unsure', ()):
                    installed[k] = False   # the record says what you picked in this group: trust it, not
                    continue               # files another option happens to share
                if files is None:
                    files = self._files(ctx.mods_path, mod)
                d = [x for x in o.get('dests', []) if x]
                installed[k] = bool(d) and all(
                    x in files or 'keyworditemdistributor/' + x.split('/')[-1] in files for x in d)
            groups_done = {k[0] for k, v in installed.items() if v}
            if fp:      # options that aren't patches (Core Files…) aren't in `options`: the record knows them
                groups_done |= {g for g, _o in fp['selected']}
            # plugins that nearly every option needs (e.g. Lux.esp for the Lux patch hub) are the
            # installer's own requirements, not the mod a patch is *for*
            from collections import Counter
            gmap = ({(g.get('step', '').lower(), g['group'].lower()): g for g in (res.get('groups') or [])}
                    if arch and isinstance(res, dict) else {})
            freq = Counter(d.strip().lower() for o in options for d in set(o['deps']))
            baseline = {d for d, c in freq.items() if len(options) >= 4 and c >= 0.6 * len(options)}
            # plugins this installer ships itself (any option): needing one never makes a patch
            shipped = {x.split('/')[-1].lower() for oo in options for x in oo.get('dests', [])
                       if x and x.lower().endswith(PLUGIN_EXTS) and '/' not in x.strip('/')}
            depcount = Counter(d.strip().lower() for oo in options for d in set(oo['deps']))
            shippers = {}
            for oo in options:
                for x in oo.get('dests', []):
                    if x and x.lower().endswith(PLUGIN_EXTS) and '/' not in x.strip('/'):
                        shippers.setdefault(x.split('/')[-1].lower(), set()).update(
                            d.strip().lower() for d in oo['deps'])
            mine = []
            own = asked.own() | shipped       # this mod's own plugins
            for o in options:
                o['deps'] = [d.strip() for d in o['deps'] if d.strip()]   # some installers add stray spaces
                k = (o['group'].lower(), o['option'].lower())
                row = {'installer': mod, 'archive': arch, 'step': o['step'], 'group': o['group'],
                       'option': o['option'], 'deps': o['deps'], 'hidden_step': o.get('hidden_step', False),
                       'triggers': [], 'reason': '', 'gtype': o.get('gtype', ''),
                       'dests': o.get('dests', []), 'desc': o.get('desc', ''),
                       'picked': [oo['option'] for oo in options
                                  if oo['group'].lower() == k[0] and oo is not o
                                  and installed.get((oo['group'].lower(), oo['option'].lower()))]}
                igm = next((r for m, opt, r in ign if m == mod.lower() and opt in (k[1], '*', k[0])), None)
                outside = [d for d in o['deps'] if d.lower() not in own and d.lower() not in baseline
                           and not same_family(mod, d, asked.origin(d.lower()))]
                g = gmap.get(((o.get('step') or '').lower(), k[0]))
                look = is_look_choice(o.get('gtype'), o['option'], o.get('dests', []),
                                      g['choices'] if g else [], f"{o.get('step', '')} {o['group']}")
                # the game's own files first: they can sit in a mod too, like cleaned ones
                row['triggers'] = sorted({tr('Base game / Creation Club') if is_always_active(d) or asked.game(d.lower())
                                          else asked.origin(d.lower()) or d for d in outside}) if outside else []
                named = named_mod(o['option'], asked, mod) if not o['deps'] and not look else ''
                if named:
                    row['triggers'] = [named]
                if igm is not None:
                    row['status'], row['reason'] = STATUS_IGNORED, igm
                elif picks_nothing(o):
                    row['status'], row['reason'] = STATUS_CHOICE, tr('You pick this if you don\'t use what the group is about. Nothing to patch.')
                elif installed[k] and look and any(PEOPLE.search(x) for x in o.get('dests', [])):
                    row['status'], row['reason'] = STATUS_CHOICE, tr('How a character looks, not a patch: see Preferences.')
                elif installed[k]:
                    row['status'] = STATUS_DONE
                    miss = [d for d in outside if not asked.is_active(d) and not is_always_active(d)]
                    # Installers often list "use the other patch if you have X" conditions next to the real
                    # target, so one missing name isn't proof. Count it only when the patch's own plugin needs it
                    # as a master (that one really breaks), or when none of its targets are active.
                    if miss and any(asked.is_active(d) for d in outside):      # some of its mods are here
                        need_m = set()
                        for dst in o.get('dests', []):
                            if dst.lower().endswith(PLUGIN_EXTS):
                                fp = os.path.join(mdir, *dst.split('/'))
                                try:
                                    need_m |= {m_.lower() for m_ in plugin_masters(fp)} if os.path.isfile(fp) else set()
                                except Exception:
                                    pass
                        miss = [d for d in miss if d.lower() in need_m]
                    if miss and not look:
                        row['status'] = STATUS_UNNEEDED  # ticked, but the mod it patches is gone or disabled
                        row['missing'] = miss
                        row['reason'] = (tr("Installed, but you don't have {miss} active, so you can untick it (reinstall).", miss=", ".join(miss)))
                elif look:
                    row['status'] = STATUS_CHOICE        # swaps a look (e.g. an outfit from another mod)
                elif outside and STANDALONE.search(o.get('desc', '')):
                    row['status'] = STATUS_CHOICE        # a standalone variant made for another mod, not a patch
                    row['reason'] = (tr('A standalone version made for ') + ', '.join(row['triggers'] or outside)
                                     + tr(', not a patch. Tick it if you want it.'))
                elif addon_to(o, shipped, depcount, shippers):
                    row['status'] = STATUS_CHOICE        # a tweak on top of another patch from this installer
                    row['reason'] = (tr('An optional add-on to {addon_to} (another patch from this installer). Tick it only if you want what it '
                                        'describes.', addon_to=", ".join(addon_to(o, shipped, depcount, shippers))))
                elif not o['deps'] and RETIRED.search(o.get('desc', '')):
                    row['status'] = STATUS_CHOICE
                    row['reason'] = tr('The installer says this patch isn\'t needed or supported any more.')
                elif named and not caution(o.get('desc', '')):
                    single = o.get('gtype') in SINGLE
                    row['status'] = STATUS_ALT if single and k[0] in groups_done else STATUS_TODO
                    row['reason'] = tr('The option is named after {mod}, which you have.', mod=named)
                elif not o['deps'] and is_setting(o['option'], o.get('desc', ''), o.get('dests', [])):
                    row['status'] = STATUS_SETTING
                    row['reason'] = tr('Changes how the mod itself works, not a patch for another mod. Your choice.')
                elif not o['deps'] or not outside:
                    row['status'] = STATUS_INFO          # no condition, or only the mod's own plugins
                    if o['deps'] and MANUAL.search(o.get('desc', '')):
                        row['reason'] = (tr('Can\'t be detected: the mod it\'s for has no plugin. '
                                            'Tick it yourself if you have that mod.'))
                    elif o['deps'] and own_extra(o):
                        row['status'] = STATUS_SETTING
                        row['reason'] = (tr("Only needs {mod}'s own plugins ({deps}): an optional extra, not a patch for another mod.", mod=mod, deps=", ".join(o["deps"])))
                    elif o['deps']:
                        row['reason'] = tr('The text says it\'s for another mod, but the installer doesn\'t check if you have that one.')
                elif all(asked.is_active(d) for d in o['deps']):
                    single = o.get('gtype') in ('SelectExactlyOne', 'SelectAtMostOne')
                    only_base = all(is_always_active(d) for d in outside)
                    if single and k[0] in groups_done:
                        row['status'] = STATUS_ALT
                    elif single and only_base:
                        row['status'] = STATUS_CHOICE    # a pick-one style choice, not a patch
                    elif caution(o.get('desc', '')):
                        row['status'] = STATUS_INFO      # the author says it's old / only for some setups
                        row['reason'] = tr('The installer says: "{caution}" Tick it only if that fits you.', caution=caution(o.get("desc", "")))
                    else:
                        row['status'] = STATUS_TODO
                else:
                    row['status'] = STATUS_WAIT
                    row['missing'] = [d for d in o['deps'] if not asked.is_active(d)]
                row['_outside'] = sorted({d.lower() for d in outside})
                row['auto_status'] = row['status']
                ovr, by = self.store.community.get(mod, o['group'], o['option'], str(meta['general'].get('modid', '')).strip('" '))
                if ovr:
                    row['override'], row['override_by'] = ovr, by
                    name = TAG_NAMES.get(ovr, ovr)
                    if ovr in PATCH_TAGS:
                        if row['status'] in (STATUS_INFO, STATUS_CHOICE, STATUS_SETTING, STATUS_ALT):
                            row['status'], row['reason'] = STATUS_TODO, tr('You marked this as a patch you need.') if by == 'you' else tr('The community marked this as a patch.')
                    elif row['status'] not in (STATUS_IGNORED,):
                        if row['status'] == STATUS_DONE and ovr == 'unneeded':
                            row['status'] = STATUS_UNNEEDED
                        elif row['status'] != STATUS_DONE:
                            row['status'] = tag_status(ovr)
                        row['reason'] = tr('You tagged this "{name}".', name=name) if by == 'you' else tr('Tagged "{name}" by the community.', name=name)
                rows.append(row)
                mine.append(row)
            covered_by(mine)
            covered_by_everything(mine, ch, res.get('xml'), res.get('groups'), self._files(ctx.mods_path, mod), mdir,
                                  lambda p: 'Active' if asked.is_active(p) else
                                  'Inactive' if asked.there(p.strip().lower()) else 'Missing')
            for r in mine:
                if r.get('covered_how'):
                    r['auto_status'] = r['status']
            keep()
        self.save_if_dirty()
        act('read', ctx.mods_path, f'Scan: read {n_meta} meta.ini files; file lists of {self.walked - walked0} '
                                   f'mods re-read (others remembered); checked {len(self.looked)} mods again; {len(self.fomods)} FOMOD mods. Took {time.perf_counter() - t0:.1f} s')
        io_seen('read', ctx.downloads_path)
        # same option name repeated in several groups (e.g. per-NPC pages): keep one row
        seen, out = set(), []
        for r in rows:
            k = (r['installer'], r['option'].lower(), r['status'])
            if k not in seen:
                seen.add(k)
                out.append(r)
        return out, problems

    # ------------------------------------------------------------- preferences
    def _prefs_for(self, ctx, mod, groups, fp):
        out = []
        files = None
        for g in groups:
            if g['gtype'] == 'SelectAll':
                continue
            single = g['gtype'] in SINGLE
            ch = [c for c in g['choices']
                  if not c['patch'] or (single and c['deps'] and all(is_always_active(d) for d in c['deps']))
                  or is_look_choice(g['gtype'], c['option'], c.get('files', []), g['choices'],
                                    f"{g.get('step', '')} {g['group']}")]
            if not ch or (len(ch) == 1 and single):
                continue
            picked, how = [], None
            identical = False
            own = (fp or {}).get('places', {}).get(((g.get('step') or '').lower(), g['group'].lower()))
            if own is not None:                     # pages can have groups with the same name: this is the one on its own page
                how = 'unknown' if own.get('unsure') else 'record'
                have = {str(x).lower() for x in own.get('selected') or []} if how == 'record' else ()
                picked, identical = [c['option'] for c in ch if c['option'].lower() in have], bool(own.get('identical')) and how == 'record'
            elif fp and g['group'].lower() in fp.get('unsure', ()):
                how = 'unknown'
            elif fp:
                how = 'record'
                picked = [c['option'] for c in ch if (g['group'].lower(), c['option'].lower()) in fp['selected']]
                identical = g['group'].lower() in fp.get('identical', ())
            else:
                if files is None:
                    files = self._files(ctx.mods_path, mod)
                how = 'files'
                for c in ch:
                    fl = [f for f in c['files'] if not f.startswith('fomod/')]
                    if fl and all(f in files for f in fl[:10]):
                        picked.append(c['option'])
                if single and len(picked) > 1:
                    # several pick-one options install the same file names: compare file sizes
                    best = self._by_size(ctx, mod, [c for c in ch if c['option'] in picked])
                    if best:
                        picked, how = [best], 'size'
                    else:
                        picked, how = [], 'unknown'
            used = used_by(ch)
            out.append({'step': g['step'], 'group': g['group'], 'gtype': g['gtype'], 'how': how,
                        'choices': ch, 'picked': picked, 'used_by': used,
                        'category': used or next((c for c in (guess_category(g['group']), guess_category(g['step']),
                                                              guess_category(*[c['option'] for c in ch[:4]]))
                                                  if c != 'Other'), 'Other'),
                        'overridden': None, 'identical': identical, 'undo': bool(own and own.get('was'))})
        return out

    # NOTE: Compares file sizes first. That's quick, because the download's file list already has them.
    # More: docs/how-it-was-made/preferences.md#which-option-did-you-pick
    def _by_size(self, ctx, mod, cands):
        """Which candidate's files match the installed files' sizes (only files whose size differs between
        candidates count). Returns the option name, or None if still undecided."""
        base = os.path.join(ctx.mods_path, mod)
        score = {c['option']: 0 for c in cands}
        targets = set()
        for c in cands:
            targets.update((c.get('sizes') or {}).keys())
        for t in targets:
            per = {c['option']: (c.get('sizes') or {}).get(t) for c in cands}
            if len({v for v in per.values() if v is not None}) < 2:
                continue                         # same size in every option: no information
            try:
                have = os.path.getsize(os.path.join(base, *self.real_case(mod, t).split('/')))
            except OSError:
                continue
            for o, v in per.items():
                if v == have:
                    score[o] += 1
        top = max(score.values()) if score else 0
        win = [o for o, v in score.items() if v == top]
        return win[0] if top > 0 and len(win) == 1 else None

    # NOTE: Your pick only counts if the game loads it. This looks for mods later in your list with the same
    # files.
    # More: docs/how-it-was-made/preferences.md#which-copy-does-the-game-load
    def check_overrides(self, ctx=None):
        """For each picked preference, list later mods (higher priority) that replace its files.
        Cached until a mod's files change or the mod order changes."""
        ctx = ctx or self._ctx
        order = [m for m in ctx.mods if m in ctx.enabled_mods and not m.endswith('_separator')]
        key = (tuple(order), self.walk_gen)
        if getattr(self, '_ov_key', None) == key:
            owner = self._ov_owner                 # who provides which file: reused until something changes
        else:
            owner = {}
            for i, m in enumerate(order):
                for f in self._files(ctx.mods_path, m):
                    if '.' in f[f.rfind('/') + 1:] and not f.startswith('fomod/') and f != 'meta.ini':
                        owner.setdefault(f, []).append(i)
            self._ov_key, self._ov_owner = key, owner
        self._ov_order = order
        flagged = self.store.cache.get('__expected__', {})
        pos = {m: i for i, m in enumerate(order)}
        generated = {i for i, m in enumerate(order) if GENERATED.search(m)}
        fw = {}
        for kind, marks in FRAMEWORKS.items():
            hit, ends = set(), tuple('/' + mk for mk in marks)
            starts = tuple(mk for mk in marks if mk.endswith('/'))
            for f, idx in owner.items():
                if f.endswith(ends) or f.startswith(starts) or f in marks:
                    hit.update(order[i] for i in idx)
            fw[kind] = sorted(hit, key=lambda m: pos[m])
        fw['Skeleton'] = fw['Animations']
        for mod, groups in self.prefs.items():
            mine = self._files(ctx.mods_path, mod)
            for g in groups:
                over, expected, winners = {}, {}, []
                for c in g['choices']:
                    if c['option'] not in g['picked']:
                        continue
                    for f in c['files']:
                        if f in mine and f in owner:
                            later = [j for j in owner[f] if j > pos.get(mod, 1 << 30)]
                            if not later:
                                continue
                            w = max(later)                       # highest priority wins
                            exp = w in generated or f in flagged.get(mod, ())
                            (expected if exp else over).setdefault(order[w], []).append(f)
                            if len(winners) < 25:
                                winners.append({'file': f, 'real': self.real_case(order[w], f), 'mine': mod,
                                                'mine_real': self.real_case(mod, f), 'winner': order[w],
                                                'expected': exp})
                kind = g.get('used_by')
                users = list(fw.get(kind, [])) if kind else []
                deps = {d.strip().lower() for c in g['choices'] if c['option'] in g['picked'] for d in c.get('deps', [])}
                for d in sorted(deps):
                    o = ctx.origin.get(d)
                    who = o if o and o.lower() != 'data' else (tr('Base game / Creation Club') if is_always_active(d) else None)
                    if who and who not in users:
                        users.append(who)
                g['used_mods'] = users
                g['used_missing'] = bool(kind in FRAMEWORKS and not fw.get(kind))
                g['all_files'] = sorted({f for c in g['choices'] if c['option'] in g['picked'] for f in c['files']
                                         if f in mine})
                g['overridden'] = {m: sorted(set(fs))[:5] for m, fs in over.items()}
                g['expected'] = {m: sorted(set(fs))[:5] for m, fs in expected.items()}
                g['winners'] = winners
        return self.prefs

    # NOTE: Every mod's copy of one file, in your mod order. The last one is what the game loads.
    # More: docs/how-it-was-made/preferences.md#which-copy-does-the-game-load
    def copies(self, f, mods_path):
        """Every enabled mod's copy of file f, lowest priority first: [{mod, real, path, hidden}].
        The last one that isn't hidden is the one that loads."""
        order = getattr(self, '_ov_order', None) or []
        owner = getattr(self, '_ov_owner', None) or {}
        out = []
        for key, hidden in ((f, False), (f + '.mohidden', True)):
            for i in owner.get(key, []):
                m = order[i]
                real = self.real_case(m, key)
                out.append({'mod': m, 'prio': i, 'real': real, 'hidden': hidden,
                            'path': os.path.join(mods_path, m, *real.split('/'))})
        out.sort(key=lambda c: (c['prio'], c['hidden']))
        return out

    def flag_expected(self, mod, f, on):
        flagged = self.store.cache.setdefault('__expected__', {})
        cur = set(flagged.get(mod, []))
        (cur.add if on else cur.discard)(f)
        if cur:
            flagged[mod] = sorted(cur)
        else:
            flagged.pop(mod, None)
        self._dirty = True
        self.save_if_dirty()

    def is_flagged(self, mod, f):
        return f in self.store.cache.get('__expected__', {}).get(mod, ())


# --------------------------------------------------------------------------- install checks
CHECK_INFO = {
    'master': (tr('Missing masters'), tr('A plugin needs another plugin you don\'t have → the game crashes on launch.')),
    'dll': (tr('SKSE DLL version'), tr('A DLL built for a different Skyrim version → it silently won\'t load.')),
    'kid': (tr('KID file folder'), tr('_KID.ini outside KeywordItemDistributor\\ → KID 5 ignores it.')),
    'installer': (tr('Installer read'), tr('Fomod & Config Manager couldn\'t open the download → its patches can\'t be tracked.')),
}


# NOTE: The slow half of a check: read the files. The result is remembered.
# More: docs/how-it-was-made/mod-checks.md#details
def check_mod_facts(ctx, mod):
    """(slow part) Read what the checks need from one mod's folder: plugins + masters, DLL verdicts, KID files."""
    base = os.path.join(ctx.mods_path, mod)
    facts = {'plugins': {}, 'kid_bad': [], 'kid_ok': 0, 'dll': []}
    ends, todo = PLUGIN_EXTS + ('.dll', '_kid.ini'), {}
    for x in [r + f for r, _ds, fs in walk(base) for f in fs]:
        if x.lower().endswith(ends):
            r, _, f = x.rpartition('/')
            todo.setdefault(r, []).append(f)
    for r, fs in sorted(todo.items()):
        rel = norm(r)
        for f in sorted(fs):
            fl = f.lower()
            full = os.path.join(base, *(r.split('/') if r else ()), f)
            if fl.endswith('_kid.ini'):
                if 'keyworditemdistributor' not in rel.split('/'):
                    facts['kid_bad'].append(full)
                else:
                    facts['kid_ok'] += 1
            elif fl.endswith(PLUGIN_EXTS) and rel == '' and os.path.isfile(full):
                facts['plugins'][f] = [full, plugin_masters(full)]
            elif fl.endswith('.dll') and 'skse/plugins' in rel:
                info = skse_plugin_info(full)
                v = dll_verdict(info, ctx.game_version)
                any_ver = bool(info and info.get('indep', 0) & 0x3)
                facts['dll'].append([f, full, v, any_ver])
    return facts


# NOTE: The quick half: judge what was read. It runs again whenever your plugin list changes.
# More: docs/how-it-was-made/mod-checks.md#details
def check_rows_from_facts(ctx, mod, facts, problems=()):
    """(fast part) Turn facts into check rows against the current plugin list."""
    rows = []
    known = ctx.plugins | {p.lower() for p in BASE_PLUGINS}
    mine = {f.lower() for f in facts['plugins']}
    for full in facts['kid_bad']:
        f = os.path.basename(full)
        rows.append(dict(mod=mod, kind='kid', ok=False, data=full, detail=tr('{f} is in the wrong folder', f=f),
                         todo=tr('Move it into KeywordItemDistributor\\ (Fix button)')))
    for f, (full, masters) in facts['plugins'].items():
        miss = [m for m in masters if m.lower() not in known and m.lower() not in mine and m.lower() not in BASE_PLUGINS]
        if miss:
            rows.append(dict(mod=mod, kind='master', ok=False, data=full, miss=miss, detail=tr('{f} needs {miss}', f=f, miss=", ".join(miss)),
                             todo=tr('Install the mod that provides {miss}, or disable {f}', miss=", ".join(miss), f=f)))
    dll_ok = []
    for f, full, v, any_ver in facts['dll']:
        if v == 'bad':
            rows.append(dict(mod=mod, kind='dll', ok=False, data=full, detail=tr('{f} is built for another game version', f=f),
                             todo=tr('Download the file for {game_version} from the mod page', game_version=ctx.game_version)))
        elif v == 'legacy':
            rows.append(dict(mod=mod, kind='dll', ok=False, data=full, detail=tr('{f} is an old-style SKSE plugin', f=f),
                             todo=tr('Look for a newer version of this mod')))
        else:
            dll_ok.append(f'{f}: {tr("any version (Address Library)") if any_ver else ctx.game_version}')
    kinds = {r['kind'] for r in rows}
    n_plug, n_kid = len(facts['plugins']), facts['kid_ok']
    if n_plug and 'master' not in kinds:
        rows.append(dict(mod=mod, kind='master', ok=True, data=None, todo='',
                         detail=tr('{n_plug} plugin{s}, all masters present', n_plug=n_plug, s="s" * (n_plug != 1))))
    if dll_ok and 'dll' not in kinds:
        rows.append(dict(mod=mod, kind='dll', ok=True, data=None, todo='', detail='; '.join(dll_ok)))
    if n_kid and 'kid' not in kinds:
        rows.append(dict(mod=mod, kind='kid', ok=True, data=None, todo='',
                         detail=tr('{n_kid} KID file{s} in the right folder', n_kid=n_kid, s="s" * (n_kid != 1))))
    for m, arch, err in problems:
        if m == mod:
            rows.append(dict(mod=mod, kind='installer', ok=False, data=None, detail=f'{arch}: {err}',
                             todo=tr('Install 7-Zip, then Rescan (or download the file again)')))
    return rows


def check_mod(ctx, mod):
    """Checks for a freshly installed mod. Returns list of (kind, message, data)."""
    out = []
    base = os.path.join(ctx.mods_path, mod)
    known = ctx.plugins | {p.lower() for p in BASE_PLUGINS}
    for r, ds, fs in walk(base):
        rel = norm(r)
        for f in fs:
            fl = f.lower()
            full = os.path.join(base, *r.split('/')[:-1], f)
            if fl.endswith('_kid.ini') and 'keyworditemdistributor' not in rel.split('/'):
                out.append(('kid', tr('{f} is outside KeywordItemDistributor\\ - KID 5 will not read it', f=f), full))
            elif fl.endswith(PLUGIN_EXTS) and rel == '':
                mine = {x.lower() for x in fs if x.lower().endswith(PLUGIN_EXTS)}
                miss = [m for m in plugin_masters(full)
                        if m.lower() not in known and m.lower() not in mine and m.lower() not in BASE_PLUGINS]
                if miss:
                    out.append(('master', tr('{f} needs {miss} - not installed (game will crash on launch)', f=f, miss=", ".join(miss)), full))
            elif fl.endswith('.dll') and 'skse/plugins' in rel:
                v = dll_verdict(skse_plugin_info(full), ctx.game_version)
                if v == 'bad':
                    out.append(('dll', tr('{f} is built for a different game version (not {game_version})', f=f, game_version=ctx.game_version), full))
                elif v == 'legacy':
                    out.append(('dll', tr('{f} is an old-style SKSE plugin - SKSE may refuse it on {game_version}', f=f, game_version=ctx.game_version), full))
    return out


# NOTE: KID only reads its own folder. This moves the file there, and keeps one that's in the way under another
# name.
# More: docs/how-it-was-made/mod-checks.md#the-four-checks
def move_kid_file(path):
    """Move a misplaced _KID.ini into its mod's KeywordItemDistributor folder. Returns what was done:
    {'file', 'from', 'to', 'note'} with folders relative to the mod (from '' = the mod's main folder)."""
    root = folder = os.path.dirname(path)
    while not os.path.exists(os.path.join(root, 'meta.ini')):       # up to the mod's own folder
        parent = os.path.dirname(root)
        if parent == root:
            root = folder
            break
        root = parent
    name, dest, note = os.path.basename(path), os.path.join(root, 'KeywordItemDistributor'), ''
    target = os.path.join(dest, name)
    os.makedirs(dest, exist_ok=True)
    if os.path.exists(target):
        with open(path, 'rb') as f1, open(target, 'rb') as f2:
            same = f1.read() == f2.read()
        if same:
            os.remove(path)
            note = tr('the same file was already there, so the extra copy was removed')
        else:
            n = 1
            while os.path.exists(f'{target}.old{n}'):
                n += 1
            os.rename(target, f'{target}.old{n}')
            note = tr('the file already there was kept as {name}.old{n}', name=name, n=n)
    if os.path.exists(path):
        shutil.move(path, target)
    act('move', path, f'Moved into {dest} (KID 5 only reads that folder)' + (f'; {note}' if note else ''))
    rel = os.path.relpath(folder, root).replace('/', '\\')
    return {'file': name, 'from': '' if rel == '.' else rel, 'to': 'KeywordItemDistributor', 'note': note}


# --------------------------------------------------------------------------- history
LAST_ERROR = None        # the plugin's own last error, for "Report an issue…" (set by crashlog.py)
ON_ERROR = None          # crashlog.from_history


# NOTE: The history is a plain text file, newest entry first, so you can read it without the plugin.
# More: docs/how-it-was-made/storage.md#history
class History:
    def __init__(self, path, title):
        self.path = path
        self.title = title

    def add(self, heading, lines):
        if ON_ERROR and re.search(r'\berror\b|could not', heading):
            ON_ERROR(heading, lines)
        stamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
        block = f'## {stamp}\n**{heading}**\n' + ''.join(f'- {l}\n' for l in lines) + '\n'
        old = ''
        if os.path.exists(self.path):
            with open(self.path, encoding='utf-8') as f:
                old = f.read()
        head = f'# Fomod & Config Manager History — {self.title}\n\nNewest first.\n\n'
        body = old.split('\n\n', 2)[2] if old.startswith(('# Fomod & Config Manager History', '# FOMOD Manager History', '# Patch Watch History')) \
            and old.count('\n\n') >= 2 else old
        tmp = self.path + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            f.write(head + block + body)
        os.replace(tmp, self.path)
        io_seen('write', self.path)

    def read(self):
        try:
            with open(self.path, encoding='utf-8') as f:
                return f.read()
        except Exception:
            return tr('*No history yet.*')


def day_name(day, short=False):
    """'2026-12-23' -> 'Wednesday, December 23, 2026' (short: 'Wed, Dec 23, 2026')."""
    try:
        d = datetime.date(*map(int, day.split('-')))
    except Exception:
        return day
    if lang.CODE[0] != lang.ENGLISH:
        return lang.date(d, 'ddd, d MMM yyyy' if short else 'dddd, d MMMM yyyy')
    return f'{d:%a}, {d:%b} {d.day}, {d.year}' if short else f'{d:%A}, {d:%B} {d.day}, {d.year}'


def history_days(text):
    """The history file by day, newest first: [(day, [(time, body), ...]), ...]."""
    days = {}
    for b in re.split(r'(?m)^## (?=\d{4}-\d\d-\d\d)', text or '')[1:]:
        head, _, body = b.partition('\n')
        days.setdefault(head[:10], []).append((head[10:].strip(), body.strip('\n')))
    return sorted(days.items(), reverse=True)


def diff_choices(before, after):
    b = before['selected'] if before else set()
    a = after['selected'] if after else set()
    return sorted(a - b), sorted(b - a)


# --------------------------------------------------------------------------- activity log (transparency)
import threading as _threading

ACTIVITY = None


# NOTE: The list of every file the plugin touches. Things that happen thousands of times become one line.
# More: docs/how-it-was-made/storage.md#files-it-uses
class Activity:
    """Every file Fomod & Config Manager reads or writes: kept in memory for the Storage tab and appended to a
    Markdown log file. `log` writes a line; `seen` only updates last-read/last-write times."""

    def __init__(self, path, title):
        self.path = path
        self.title = title
        self.lock = _threading.Lock()
        self.entries = []          # this session, oldest first: (time, action, target, detail)
        self.unsaved = []          # not in the file yet
        self.stats = {}            # target -> {'read': time, 'write': time}

    @staticmethod
    def _now(full=False):
        return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S' if full else '%H:%M:%S')

    def seen(self, action, target):
        t = self._now()
        with self.lock:
            st = self.stats.setdefault(os.path.normcase(os.path.normpath(target)), {})
            st['write' if action in ('write', 'move', 'backup', 'delete', 'restore', 'save') else 'read'] = t

    def log(self, action, target, detail=''):
        self.seen(action, target)
        t = self._now(True)
        e = (t, action, target, detail)
        with self.lock:
            self.entries.append(e)
            self.unsaved.append(e)
            if len(self.entries) > 5000:
                del self.entries[:1000]
        from . import saving
        saving.later('activity', self.save)

    def save(self):
        with self.lock:
            es, self.unsaved = self.unsaved, []
            if not es:
                return
            try:
                new = not os.path.exists(self.path)
                with open(self.path, 'a', encoding='utf-8') as f:
                    if new:
                        f.write(f'# Fomod & Config Manager Activity — {self.title}\n\nEvery file Fomod & Config Manager read or '
                                f'wrote (oldest first).\n\n| Time | Action | Target | Detail |\n|---|---|---|---|\n')
                    f.write(''.join('| ' + ' | '.join(str(x).replace('|', '/').replace('\n', ' ') for x in e) + ' |\n' for e in es))
            except Exception:
                pass

    def last(self, location):
        """Latest read/write time for a file or anything inside a folder."""
        loc = os.path.normcase(os.path.normpath(location))
        r = w = ''
        with self.lock:
            for k, st in self.stats.items():
                if k == loc or k.startswith(loc + os.sep):
                    r = max(r, st.get('read', ''))
                    w = max(w, st.get('write', ''))
        return r, w

    def by_day(self):
        """Every entry in the log file (all sessions) by day, newest day first: [(day, entries oldest first)]."""
        self.save()
        try:
            st = os.stat(self.path)
            key = (st.st_mtime_ns, st.st_size)
        except OSError:
            return []
        if getattr(self, '_days_key', None) == key:
            return self._days
        days = {}
        try:
            with open(self.path, encoding='utf-8') as f:
                for l in f:
                    if l.startswith('| 20'):
                        parts = [p.strip() for p in l.strip().strip('|').split(' | ')]
                        if len(parts) >= 4:
                            days.setdefault(parts[0][:10], []).append(tuple(parts[:3] + [' | '.join(parts[3:])]))
        except Exception:
            return []
        self._days_key, self._days = key, sorted(days.items(), reverse=True)
        return self._days


ON_ACT = None            # crashlog.py: what the plugin did just before an error


# NOTE: Everything that reads or writes a file calls this, so the list in the Storage tab is complete.
# More: docs/how-it-was-made/storage.md#files-it-uses
def act(action, target, detail=''):
    if ON_ACT:
        ON_ACT(action, target, detail)
    if ACTIVITY is not None:
        ACTIVITY.log(action, target, detail)


def io_seen(action, target):
    if ACTIVITY is not None:
        ACTIVITY.seen(action, target)


# --------------------------------------------------------------------------- config files
CONFIG_EXTS = ('.ini', '.json', '.toml', '.yaml', '.yml', '.cfg', '.txt', '.xml', '.jslot', '.properties')
ALWAYS_CONFIG = ('.ini', '.toml', '.yaml', '.yml', '.cfg')
DISTRIBUTOR = re.compile(r'(_kid|_distr|_swap|_flm|_spid|_desc|_ini|_anio|_obody|_bos)\.ini$|^skypatcher', re.I)
PLUGIN_SPLIT = re.compile(r'[|~,=\[\]()"+;:\t<>{}]')
# NOTE: Without this limit, a few big mods with thousands of data files would flood the list.
# More: docs/how-it-was-made/config-files.md#which-files-are-settings
DATA_PACK = 30          # a folder with more json/xml/txt files than this is data (animations etc.), not settings
SKIP_NAMES = ('meta.ini', 'desktop.ini', 'readme', 'license', 'changelog', 'credits')
SETTINGS_EXTS = ('.ini', '.toml', '.yaml', '.yml', '.cfg')
CBPC_TXT = re.compile(r'^cbp(c)?(master)?config.*\.txt$', re.I)


def config_type(rel, mod_files=()):
    """What a config file is, in plain words."""
    r = rel.lower().replace('\\', '/')
    name = r.split('/')[-1]
    m = DISTRIBUTOR.search(name)
    if name.endswith('.ini') and m:
        kinds = {'_kid': tr('KID rules'), '_distr': tr('SPID rules'), '_flm': tr('FLM rules'), '_swap': tr('Base Object Swapper rules'),
                 '_desc': tr('Description rules'), '_anio': tr('Animation rules'), '_obody': tr('OBody rules'), '_bos': tr('BOS rules')}
        return kinds.get((m.group(1) or '').lower(), tr('Distributor rules'))
    if CBPC_TXT.match(name):
        return tr('CBPC physics')
    if r.startswith('mcm/settings/'):
        return tr('MCM settings')
    if r.startswith('mcm/config/'):
        return tr('MCM menu layout')
    if r.startswith('shaders/features/'):
        return tr('Community Shaders feature')
    if r.startswith('skse/plugins/'):
        if name.endswith(('.ini', '.toml', '.yaml', '.yml', '.cfg')):
            return tr('SKSE plugin settings')
        if name.endswith('.jslot'):
            return tr('RaceMenu preset')
        return tr('SKSE plugin data')
    if r.startswith('interface/translations/'):
        return tr('Translation')
    if r.startswith('interface/'):
        return tr('Interface settings')
    if r.startswith('nemesis_engine/'):
        return tr('Nemesis')
    if '/' not in r and name.endswith('.ini'):
        stem = name[:-4]
        if any(stem + e in mod_files for e in ('.esp', '.esm', '.esl')):
            return tr('Plugin INI (loads with its .esp)')
        return tr('Mod settings')
    if name.endswith('.json'):
        return tr('Data (JSON)')
    if name.endswith('.xml'):
        return tr('Data (XML)')
    return tr('Settings') if name.endswith(SETTINGS_EXTS) else 'Other'


def config_section(rel):
    """'Settings', 'Distributor rules' or 'Other' (data files most users never edit)."""
    name = rel.lower().split('/')[-1]
    if name.endswith('.ini') and DISTRIBUTOR.search(name):
        return 'Distributor rules'
    if name.endswith(SETTINGS_EXTS) or CBPC_TXT.match(name):
        return 'Settings'
    return 'Other'


# NOTE: The file type alone isn't enough: a .json only counts in places where settings live.
# More: docs/how-it-was-made/config-files.md#which-files-are-settings
def _is_config(rel):
    r = rel.lower()
    name = r.split('/')[-1]
    if r.startswith('fomod/') or name.startswith(SKIP_NAMES) or not name.endswith(CONFIG_EXTS):
        return False
    if name.endswith(ALWAYS_CONFIG):
        return True
    # json / txt / xml: only where configs live (not docs, not animation/data packs)
    return r.startswith(('skse/', 'interface/', 'mcm/', 'seq/', 'nemesis_engine/mod/', 'configs/', 'config/')) \
        or 'config' in name or 'settings' in name or name.endswith('.jslot')


class ConfigIndex:
    """Config files in every enabled mod (and Overwrite), and which mods they affect."""

    def __init__(self):
        self._refs = {}            # path -> (mtime, [plugin names found in the file])
        self._of = {}              # mod -> (its list of files, what's in there that matters here)
        self.hidden = []           # copies that MO2 leaves out (.mohidden), like the ones build() returns

    # NOTE: Reads the rules in a file and collects the plugins they name. Comments are skipped.
    # More: docs/how-it-was-made/config-files.md#what-does-a-file-affect
    def _plugins_in(self, path):
        try:
            mt = os.path.getmtime(path)
        except OSError:
            return []
        c = self._refs.get(path)
        if c and c[0] == mt:
            return c[1]
        found = []
        try:
            with open(path, 'rb') as f:
                txt = f.read(400_000).decode('utf-8', 'replace')
            seen_ = set()
            for line in txt.splitlines():
                ls = line.strip()
                if not ls or ls[0] in ';#':
                    continue                     # comments often list mods as "Name [plugin.esp]"
                for tok in PLUGIN_SPLIT.split(ls):
                    n = tok.strip().strip("'").strip()
                    nl = n.lower()
                    if nl.endswith(PLUGIN_EXTS) and 4 < len(n) <= 80 and '/' not in n and '\\' not in n \
                            and nl not in seen_ and nl not in BASE_PLUGINS:
                        seen_.add(nl)
                        found.append(n)
        except Exception:
            pass
        self._refs[path] = (mt, found)
        return found

    # NOTE: Lists the settings files of every mod, what each one affects, and which copy wins if two mods have it.
    # More: docs/how-it-was-made/config-files.md#what-does-a-file-affect
    def build(self, ctx, scanner, overwrite_path=None):
        t0 = time.perf_counter()
        order = [m for m in ctx.mods if m in ctx.enabled_mods and not m.endswith('_separator')]
        pos = {m: i for i, m in enumerate(order)}
        files = {m: scanner._files(ctx.mods_path, m) for m in order}
        cases = {m: scanner._cases.get(m, {}) for m in order}
        if overwrite_path and os.path.isdir(overwrite_path):
            s, case = set(), {}
            for r, ds, fs in walk(overwrite_path):
                for x in fs:
                    rel = r + x
                    s.add(norm(rel))
                    case[norm(rel)] = rel
            files['Overwrite'] = s
            cases['Overwrite'] = case
            pos['Overwrite'] = len(order)
        dll, mcm, owner, cfg = {}, {}, {}, {}

        def tree_key(f):
            parts = f.split('/')
            return '/'.join(parts[:3]) if len(parts) > 3 else (f.rsplit('/', 1)[0] if '/' in f else '')

        def exempt(f):
            name = f.split('/')[-1]
            return DISTRIBUTOR.search(name) or f.startswith('mcm/settings/') or \
                (f.startswith('skse/plugins/') and f.count('/') == 2)

        def of(fs):
            """(settings files, dlls, menus) of one mod. A folder with lots of config-looking files is data: animations, NPCs…"""
            out, cnt = [f for f in fs if f.endswith(CONFIG_EXTS) and _is_config(f)], {}
            for f in out:
                if not exempt(f):
                    cnt[tree_key(f)] = cnt.get(tree_key(f), 0) + 1
            return ([f for f in out if exempt(f) or cnt.get(tree_key(f), 0) <= DATA_PACK],
                    [f.split('/')[-1][:-4] for f in fs if f.startswith('skse/plugins/') and f.endswith('.dll') and f.count('/') == 2],
                    list(dict.fromkeys(f.split('/')[2] for f in fs if f.startswith('mcm/config/') and f.count('/') >= 3)),
                    [f[:-9] for f in fs if f.endswith('.mohidden') and f[:-9] not in fs and f[:-9].endswith(CONFIG_EXTS) and _is_config(f[:-9])])
        looked, away = 0, {}
        for m, fs in files.items():
            if self._of.get(m, (None,))[0] is not fs:           # the list of files is made again when something in the mod changed
                self._of[m] = fs, of(fs)
                looked += len(fs)
            cfg[m], dlls, menus, away[m] = self._of[m][1]
            if m != 'Overwrite':
                dll.update(dict.fromkeys(dlls, m))
                for x in menus:
                    mcm.setdefault(x, m)
        for m, fs in cfg.items():
            for f in fs:
                owner.setdefault(f, []).append(m)
        origin = {k.lower(): v for k, v in ctx.origin.items()}
        out, hidden = [], []
        for m, fs in cfg.items():
            base = overwrite_path if m == 'Overwrite' else os.path.join(ctx.mods_path, m)
            gone = set(away[m])
            for f in sorted(gone.union(fs)):
                real = cases.get(m, {}).get(f, f) if f not in gone else cases.get(m, {}).get(f + '.mohidden', f + '.mohidden')[:-9]
                parts = real.split('/')
                name = parts[-1]
                stem = name.rsplit('.', 1)[0]
                aff = []                                  # (mod, why)
                if f.startswith('skse/plugins/'):
                    key = (parts[2] if len(parts) > 3 else stem).lower()
                    tgt = dll.get(key) or dll.get(stem.lower())
                    if tgt:
                        aff.append((tgt, tr("settings for {tgt}'s {key}.dll", tgt=tgt, key=key)))
                if f.startswith('mcm/settings/'):
                    tgt = mcm.get(stem.lower())
                    if tgt:
                        aff.append((tgt, tr('MCM settings for {tgt}', tgt=tgt)))
                missing = []
                if DISTRIBUTOR.search(name):
                    full = os.path.join(base, *parts) + '.mohidden' * (f in gone)
                    for pl in self._plugins_in(full):
                        tgt = origin.get(pl.lower())
                        if tgt and tgt not in [a for a, _ in aff]:
                            aff.append((tgt, tr('names {pl}', pl=pl)))
                        elif not tgt:
                            missing.append(pl)
                others = [o for o in owner.get(f, []) if o != m]
                win = max(owner.get(f, [m]), key=lambda x: pos.get(x, -1))
                aff = [(a, w) for a, w in aff if a != m]

                def path_in(o):
                    b = overwrite_path if o == 'Overwrite' else os.path.join(ctx.mods_path, o)
                    return os.path.join(b, *cases.get(o, {}).get(f, real).split('/'))
                conflict = None
                if others and f not in gone:
                    conflict = ({'wins': True, 'over': [(o, path_in(o)) for o in others]} if win == m else
                                {'wins': False, 'to': (win, path_in(win))})
                folder = '/'.join(parts[:-1])
                (hidden if f in gone else out).append({'mod': m, 'rel': real, 'name': parts[-1], 'at': pos[m], 'hidden': f in gone, 'location': folder + '/' if folder else tr('(mod root)'),
                            'path': os.path.join(base, *parts), 'affects': aff, 'not_installed': missing,
                            'section': config_section(real), 'type': config_type(real, files.get(m, ())),
                            'conflict': conflict, 'wins': win == m and f not in gone, 'overridden_by': None if win == m else win})
        self.hidden = hidden
        act('read', ctx.mods_path, f'Config files: looked through {looked} files ({sum(map(len, files.values())) - looked} remembered). Took {time.perf_counter() - t0:.1f} s')
        return out


def fill_missing_tips(root):
    """Give Qt's own small buttons (search clear, tab scroll arrows) a tooltip."""
    try:
        from PyQt6.QtWidgets import QAbstractButton, QLineEdit, QTabBar
    except Exception:
        return
    for b in root.findChildren(QAbstractButton):
        if b.toolTip().strip():
            continue
        par = b.parent()
        if isinstance(par, QLineEdit):
            b.setToolTip(tr('Clear'))
        elif isinstance(par, QTabBar):
            b.setToolTip(tr('Scroll the tabs'))
