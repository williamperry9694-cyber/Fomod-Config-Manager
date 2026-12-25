#!/usr/bin/env python3
"""Makes lang/test.json: English with accents, in ⟦ ⟧. Whatever still looks like plain English in the window can't be translated yet."""
import json
import os
import re

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fomod_config_manager', 'lang')
MARK = str.maketrans('aeiouyAEIOUY', 'áéíóúýÁÉÍÓÚÝ')


def change(s):
    left, right = s[:len(s) - len(s.lstrip())], s[len(s.rstrip()):]
    out = ''.join(p if re.match(r'[{<&]', p) else p.translate(MARK) for p in re.split(r'(\{[^{}]*\}|<[^<>]*>|&\w+;)', s.strip()))
    return left + '⟦' + out + '⟧' + right


with open(os.path.join(OUT, '_template.json'), encoding='utf-8') as f:
    d = json.load(f)
d['language'], d['translator'] = 'Test (⟦shows what can be translated⟧)', 'nobody'
d['text'] = {p: {x: change(x) for x in t} for p, t in d['text'].items()}
with open(os.path.join(OUT, 'test.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(d, f, ensure_ascii=False, indent=1)
print('lang/test.json:', sum(map(len, d['text'].values())), 'texts')
