#!/usr/bin/env python3
"""Puts reported tags in the list that comes with the plugin (community_tags.json).

    python3 tools/tags/add_tags.py report.txt [more.txt …]      shows what would change
    python3 tools/tags/add_tags.py --save report.txt            and saves it

report.txt: the text of a "Tag changes" report from GitHub. Check a report before you add it: everybody gets these tags.
Rows without a Nexus number are left out, because the plugin finds a mod by that number."""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIST = os.path.join(ROOT, 'fomod_config_manager', 'community_tags.json')


def names():
    """'Needs patch' -> 'need', read from the plugin itself"""
    with open(os.path.join(ROOT, 'fomod_config_manager', 'engine.py'), encoding='utf-8') as f:
        block = re.search(r'TAG_NAMES = \{(.*?)\}', f.read(), re.S)[1]
    return {m[1].lower(): m[0] for m in re.findall(r"'(\w+)': tr\([\"'](.*?)[\"']\)", block)}


def rows(text, tags):
    """The rows of a report's table: (tag or None, why not)"""
    head = None
    for line in text.splitlines():
        if not line.strip().startswith('|'):
            head = None
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if head is None:
            head = [c.lower() for c in cells]
            continue
        if set(''.join(cells)) <= set('-: '):
            continue
        r = dict(zip(head, cells))
        if 'should be' not in r or 'option' not in r:
            continue
        tag, page = tags.get(r['should be'].lower()), r.get('nexus', '')
        group = r.get('page → group', '').split(' → ', 1)[-1]
        why = 'no Nexus number' if not page.isdigit() else f'unknown tag "{r["should be"]}"' if not tag else ''
        yield {'page': page, 'mod': r.get('installer', ''), 'group': group, 'option': r['option'], 'tag': tag}, why


def main(args):
    save, files = '--save' in args, [a for a in args if a != '--save']
    if not files:
        return print(__doc__)
    with open(LIST, encoding='utf-8') as f:
        data = json.load(f)
    key = lambda t: (t['page'], t['group'].lower(), t['option'].lower())
    have, tags = {key(t): t for t in data['tags']}, names()
    for p in files:
        with open(p, encoding='utf-8') as f:
            for t, why in rows(f.read(), tags):
                old = have.get(key(t))
                print(('left out (' + why + ')') if why else 'the same' if old and old['tag'] == t['tag'] else f'{old["tag"]} -> {t["tag"]}' if old else f'new: {t["tag"]}',
                      '|', t['mod'], '|', t['group'], '|', t['option'])
                if not why:
                    have[key(t)] = t
    if save:
        data['tags'] = [have[k] for k in sorted(have)]
        with open(LIST, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=1, ensure_ascii=False)
            f.write('\n')
        print('Saved:', len(have), 'tags')


if __name__ == '__main__':
    main(sys.argv[1:])
