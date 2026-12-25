#!/usr/bin/env python3
"""Checks a language file for mistakes:   python3 tools/languages/check_language.py ru"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.normpath(os.path.join(HERE, '..', '..', 'fomod_config_manager'))
sys.path.insert(0, PKG)
import lang                                                               # noqa: E402  (only the one file, so MO2 isn't needed)


def main(code):
    path = code if code.endswith('.json') else os.path.join(PKG, 'lang', code + '.json')
    try:
        d = lang.read(path)
    except (OSError, ValueError) as e:
        print(f'This file can\'t be read: {e}')
        return 2
    with open(os.path.join(PKG, 'lang', '_template.json'), encoding='utf-8') as f:
        known = {x for p in json.load(f)['text'].values() for x in p}
    bad = 0
    for en, to in d['text'].items():
        wrong = lang.check(en, to)
        if en not in known:
            wrong.append('this English text isn\'t in the plugin (was it changed?)')
        if wrong:
            bad += 1
            print(f'\n{en!r}\n  → {to!r}')
            for w in wrong:
                print(f'  ✗ {w}')
    print(f'\n{len(known & set(d["text"]))} of {len(known)} translated. ' + (f'{bad} to look at.' if bad else 'No mistakes found.'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(max(map(main, sys.argv[1:] or [n[:-5] for n in sorted(os.listdir(os.path.join(PKG, 'lang')))
                                             if n.endswith('.json') and not n.startswith('_')]), default=0))
