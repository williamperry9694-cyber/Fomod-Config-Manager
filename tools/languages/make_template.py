#!/usr/bin/env python3
"""Makes the English template from the code, and brings the language files up to date with it.

    python3 tools/languages/make_template.py             write lang/_template.json
    python3 tools/languages/make_template.py ru uk       also update lang/ru.json and lang/uk.json (made if they don't exist)

Translations are kept. New texts are added empty (they show in English until they're translated), and texts that aren't in the
plugin any more move to "old", so nothing is lost."""
import ast
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.normpath(os.path.join(HERE, '..', '..', 'fomod_config_manager'))
OUT = os.path.join(PKG, 'lang')

PARTS = {'installer': 'Installer', 'instlook': 'Installer', 'finder': 'Installer: finding a missing mod', 'fomod': 'Installer', 'filekinds': 'Installer: what files do',
         'entry': 'Badges and buttons in MO2', 'editor': 'Config editor', 'detect': 'Config files', 'whichfile': 'Config files', 'newversion': 'Updates tab', 'creator': 'Make a FOMOD',
         'forms': 'Forms tab', 'fomodpage': 'FOMODs tab', 'modspage': 'Mods page', 'modmanage': 'Mods page: managing mods', 'dragging': 'Main window', 'askpage': 'Mods page', 'tags': 'Tags', 'unavailpage': 'Unavailable page', 'configpage': 'Config files tab', 'sayversion': 'Updates', 'yourtags': 'Tags', 'catpage': 'Categories page', 'authorpage': 'Author support', 'makerpage': 'Make a FOMOD', 'sweep': 'Main window', 'prefpage': 'Preferences tab', 'loadorder': 'Load order tab', 'memory': 'Storage tab', 'patcher': 'Changes to a mod',
         'crashcatch': 'Messages and reports', 'report': 'Messages and reports', 'engine': 'Patches: reasons and names'}
MAIN = [(r'update|asked|ask_nexus|_ago', 'Updates tab'), (r'settings|language|set_|_set$|defaults|version', 'Settings tab'), (r'path|tool|edited_data', 'Paths tab'),
        (r'pref|choice|used|physics|contents', 'Preferences tab'), (r'cfg|config|copy|copies|detect|edits?$|external|compare', 'Config files tab'),
        (r'load|sort_|loot|moves|order', 'Load order tab'), (r'form', 'Forms tab'), (r'mem|storage|activity|DayPicker', 'Storage tab'),
        (r'check|kid', 'Mod checks tab'), (r'Conflicts', 'Conflicts window'),
        (r'reinstall|patch|swap|merge|revert|change|ask|after', 'Changes to a mod')]
ORDER = ['Installer', 'Installer: what files do', 'Installer: finding a missing mod', 'Main window', 'Patches: reasons and names', 'Changes to a mod',
         'Preferences tab', 'Tags', 'Unavailable page', 'Config files tab', 'Config files', 'Config editor', 'Conflicts window', 'Mod checks tab', 'Load order tab', 'Mods page', 'Updates tab', 'Forms tab',
         'Storage tab', 'Settings tab', 'Paths tab', 'Badges and buttons in MO2', 'Messages and reports', 'Make a FOMOD']


def from_variables():
    """Texts that tr() gets from a variable: names the code also looks things up by, so they're English in the code."""
    t = ast.parse(open(os.path.join(PKG, 'forms.py'), encoding='utf-8').read())
    kinds = next(ast.literal_eval(n.value) for n in t.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'NAMES')
    scope = {}
    exec(compile(ast.Module([n for n in t.body if isinstance(n, ast.FunctionDef) and n.name == 'many'], []), 'forms.py', 'exec'), scope)
    t = ast.parse(open(os.path.join(PKG, 'engine.py'), encoding='utf-8').read())
    cats = next(n.value for n in t.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'CATEGORIES')
    return {'Forms tab': [x for k in sorted(set(kinds.values())) for x in (f'1 {k}', scope['many'](k))]
            + ['What changes', 'What was changed', 'What stays the same', 'What stayed the same'],
            'Preferences tab': [c.elts[0].value for c in cats.elts] + ['Other', 'BodySlide', 'CBPC physics', 'SMP physics', 'Skeleton', 'Animations'],
            'Load order tab': ['First start of the day', 'Before sorting', 'Before going back', 'Before moving plugins', 'Turned on {name}', 'Turned on {n} plugins', 'Turned on {n} plugin{s}', 'Turned off {name}', 'Turned off {n} plugins', 'Turned off {n} plugin{s}', 'Moved {name}', 'Moved {n} plugins', 'Moved {n} plugin{s} in the load order'],
            'Storage tab': ['Last page', 'Column widths', 'Installer index', 'Edited files check', 'Last scan results', 'History', 'Activity log', 'Crash log',
                            'favourite', 'write', 'What Nexus said'],
            'Config editor': ['original (first backup)', "original (from the mod's download)", 'before your edit', 'before putting your copy back', 'your copy until now',
                              'Found in the folder', 'Before opening in an external program'],
            'Installer': ['inactive', 'missing']}


def part(name, owners):
    if name != '__init__':
        return PARTS.get(name, 'Main window')
    for o in owners:
        for rx, p in MAIN:
            if re.search(rx, o):
                return p
    return 'Main window'


def collect():
    """{part: [texts]}, each text once."""
    found = {}
    for p in sorted(glob.glob(os.path.join(PKG, '*.py'))):
        b = os.path.basename(p)[:-3]
        if b == 'lang':
            continue

        def walk(n, owners):
            for c in ast.iter_child_nodes(n):
                own = [c.name] + owners if isinstance(c, (ast.FunctionDef, ast.ClassDef)) and c.name != 'PatchWatchDialog' else owners
                if isinstance(c, ast.Call) and getattr(c.func, 'id', '') == 'tr' and c.args and isinstance(c.args[0], ast.Constant):
                    found.setdefault(part(b, owners), []).append((b, c.lineno, c.col_offset, c.args[0].value))
                walk(c, own)
        walk(ast.parse(open(p, encoding='utf-8').read()), [])
    out, seen = {}, set()
    extra = from_variables()
    for k in ORDER + sorted(set(found) - set(ORDER)):
        texts = [x[3] for x in sorted(found.get(k, []))] + extra.get(k, [])
        new = [x for x in dict.fromkeys(texts) if x not in seen]
        seen.update(new)
        if new:
            out[k] = new
    return out


def write(path, d):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')


def update(code, texts, folder=OUT):
    path = os.path.join(folder, code + '.json')
    d, have = {'language': code, 'translator': '', 'text': {}}, {}
    if os.path.exists(path):
        with open(path, encoding='utf-8-sig') as f:
            d = json.load(f)
        have = {en: to for p in list(d['text'].values()) + [d.get('old', {})] for en, to in p.items() if to}
    now = {x for t in texts.values() for x in t}
    new = {'language': d.get('language', code), 'translator': d.get('translator', ''),
           'text': {p: {x: have.get(x, '') for x in t} for p, t in texts.items()}}
    old = {x: to for x, to in have.items() if x not in now}
    if old:
        new['old'] = old
    write(path, new)
    done = sum(x in have for x in now)
    print(f'{code}: {done} of {len(now)} translated, {len(now) - done} to do' + (f', {len(old)} not used any more' if old else ''))


if __name__ == '__main__':
    texts = collect()
    os.makedirs(OUT, exist_ok=True)
    write(os.path.join(OUT, '_template.json'), {'language': 'Name of the language, in that language', 'translator': 'Your name',
                                                'text': {p: {x: '' for x in t} for p, t in texts.items()}})
    print(f'_template.json: {sum(map(len, texts.values()))} texts in {len(texts)} parts')
    for p, t in texts.items():
        print(f'  {len(t):5}  {p}')
    for code in sys.argv[1:]:
        update(code, texts)
