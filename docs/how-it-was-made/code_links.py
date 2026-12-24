"""The dropdowns with code on each feature's page. They're made from the notes in the code:

    # NOTE: what happens here, in a sentence or two
    # More: docs/how-it-was-made/<page>.md#<section>
    def something(...):

The links go to one fixed state of the code on GitHub (ONLINE), so the line numbers stay right when the code changes.
timeline.py runs this. After pushing code, put the new commit in ONLINE and run timeline.py again."""
import ast
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
CODE = 'fomod_config_manager'
ONLINE = '57ba6b08fff94ebe7b193ac432b1176f3b8a7630'
BLOB = f'https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/{ONLINE}/{CODE}/'
CA, CB = '<!-- code -->', '<!-- /code -->'


def places(source):
    """{name: (first line, last line)} of every function, class and named value. Methods are 'Class.method'."""
    out = {}

    def look(node, prefix=''):
        for c in ast.iter_child_nodes(node):
            if isinstance(c, (ast.FunctionDef, ast.ClassDef)):
                out.setdefault(prefix + c.name, (min([c.lineno] + [d.lineno for d in c.decorator_list]), c.end_lineno))
                look(c, prefix + c.name + '.')
            elif isinstance(c, ast.Assign) and not prefix:
                for t in c.targets:
                    for e in (t.elts if isinstance(t, ast.Tuple) else [t]):
                        if isinstance(e, ast.Name):
                            out.setdefault(e.id, (c.lineno, c.end_lineno))
    look(ast.parse(source))
    return out


def notes():
    """[(page, section, file, name, note)] from the notes in the code."""
    out = []
    for f in sorted(x for x in os.listdir(os.path.join(ROOT, CODE)) if x.endswith('.py')):
        with open(os.path.join(ROOT, CODE, f), encoding='utf-8') as h:
            src = h.read()
        lines, at = src.split('\n'), places(src)
        for m in re.finditer(r'(?m)^( *)# NOTE: ((?:.*\n)(?:\1# (?!More: ).*\n)*)\1# More: (.+)$', src):
            i = src.count('\n', 0, m.end()) + 1
            while lines[i].strip().startswith('#'):
                i += 1
            name = next(k for k, v in at.items() if v[0] == i + 1)
            text = ' '.join(x.strip().lstrip('#').strip() for x in m[2].strip().split('\n'))
            for where in m[3].split(', '):
                page, section = re.fullmatch(r'docs/(?:how-it-was-made/)?([\w-]+)\.md#([\w-]+)', where).groups()
                out.append((page, section, f, name, text))
    return out


def online():
    """{file: places} of the code on GitHub."""
    git = lambda *a: subprocess.run(['git', '-C', ROOT, *a], capture_output=True, check=True).stdout.decode('utf-8')
    src = {os.path.basename(p): git('show', f'{ONLINE}:{p}')
           for p in git('ls-tree', '--name-only', ONLINE, CODE + '/').split() if p.endswith('.py')}
    out = {f: places(s) for f, s in src.items()}
    out['notes'] = any('# NOTE: ' in s for s in src.values())
    return out


def put_in(page, text, slug, all_notes, there):
    """The page with a dropdown at the end of each section that has code. It holds only the code of that section."""
    mine = [n for n in all_notes if n[0] == page]
    parts = re.split(r'(?m)^(?=## )', text)
    seen = set()
    for i, part in enumerate(parts):
        m = re.match(r'## (.+)', part)
        rows = [n for n in mine if m and n[1] == slug(m[1])]
        if not rows:
            continue
        seen.add(rows[0][1])
        out = [CA, '<details><summary>The code for this part</summary>', '', '| Code | What happens there |', '|---|---|']
        for _p, _s, f, name, note in rows:
            got = there.get(f, {}).get(name)
            shown = f.replace('_', '\\_')                  # or __init__ turns bold
            code = f'[`{name}`]({BLOB}{f}#L{got[0]}-L{got[1]})' if got else f'`{name}` <sub>not&nbsp;out&nbsp;yet</sub>'
            out.append(f'| {code}<br><sub>{shown}</sub> | {note} |')
        parts[i] = part.rstrip('\n') + '\n\n' + '\n'.join(out + ['', '</details>', CB]) + '\n\n'
    lost = [n for n in mine if n[1] not in seen]
    assert not lost, f'{page}: no such section: {lost}'
    return ''.join(parts)
