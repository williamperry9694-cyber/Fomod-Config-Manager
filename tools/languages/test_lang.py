#!/usr/bin/env python3
"""Tests of lang.py:   python3 tools/languages/test_lang.py"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fomod_config_manager'))
import lang                                                               # noqa: E402
from lang import tr                                                       # noqa: E402

d = tempfile.mkdtemp()


def put(name, text):
    with open(os.path.join(d, name), 'w', encoding='utf-8') as f:
        f.write(text if isinstance(text, str) else json.dumps(text, ensure_ascii=False))


put('ru.json', {'language': 'Русский', 'translator': 'x', 'text': {'A': {
    'Close': 'Закрыть', 'Save': '', '{n} file{s}': {'one': '{n} файл', 'few': '{n} файла', 'many': '{n} файлов'}, '{n:,} weapons': '{n:,} шт.',
    'In {mod}: {what}': '{what} — {mod}', 'Bad {n}': 'Плохо {m}', 'Broken {n}': 'Плохо {n', 'Status': 'Статус', 'Hidden {n}': '{n.__class__.__mro__}'}}})
put('de.json', '{"language": "Deutsch", "text": {')
put('list.json', [1])
put('_template.json', {'text': {'A': {'Close': ''}}})
langs = lang.available(d)
assert list(langs) == ['ru'] and [n for n, _ in lang.PROBLEMS] == ['de.json', 'list.json'], (langs, lang.PROBLEMS)
lang.use('ru', langs)
assert tr('Close') == 'Закрыть' and tr('Save') == 'Save' and tr('Not there {x}') == 'Not there {x}'
assert [tr('{n} file{s}', n=n, s='s' * (n != 1)) for n in (1, 2, 5, 11, 12, 21, 22, 25, 111, 0)] == [
    f'{n} файл{e}' for n, e in ((1, ''), (2, 'а'), (5, 'ов'), (11, 'ов'), (12, 'ов'), (21, ''), (22, 'а'), (25, 'ов'), (111, 'ов'), (0, 'ов'))]
assert tr('{n:,} weapons', n=1234) == '1,234 шт.'
assert tr('Bad {n}', n=1) == 'Bad 1' and tr('Broken {n}', n=1) == 'Broken 1', 'a mistake in the file falls back to English'
assert lang.english(tr('In {mod}: {what}', mod='X', what=tr('Status'))) == 'In X: Status'
assert lang.english('Статус | Закрыть') == 'Status | Close' and lang.english('My mod') == 'My mod'
assert lang.check('{n} file{s}', '{n} файл') == [] and len(lang.check('{n} <b>x</b> ', '{m} x')) == 4, lang.check('{n} <b>x</b> ', '{m} x')
assert tr('Hidden {n}', n=1) == 'Hidden 1', 'a language file only gets plain values'
lang.use('xx', langs)
assert lang.CODE == ['en'] and tr('Close') == 'Close' and tr('{n} file{s}', n=1, s='') == '1 file'

ini = os.path.join(d, 'ModOrganizer.ini')
for text, want in (('[General]\nlanguage=no\n[Settings]\nlanguage=ru\n', ('', 'ru')),
                   ('[Settings]\nlanguage=ru\n[Plugins]\nOther\\language=de\nFomod%20and%20Config%20Manager\\language=en\n', ('en', 'ru')), ('', ('', ''))):
    put('ModOrganizer.ini', text)
    assert lang.wanted(ini) == want, lang.wanted(ini)
assert lang.wanted(None) == ('', '')
P = lambda own, mo2: lang.pick(own, mo2, ['ru', 'pt', 'zh_CN'])
assert (P('', 'ru'), P('en', 'ru'), P('', 'pt_BR'), P('', 'zh-cn'), P('', 'fr'), P('fr', 'ru'), P('', '')) == ('ru', 'en', 'pt', 'zh_CN', 'en', 'en', 'en')
print('all good')
