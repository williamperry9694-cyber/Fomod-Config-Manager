"""The "In the code" table on each feature's page. It's made from the notes in the code:

    # NOTE: what happens here, in a sentence or two
    # More: docs/how-it-was-made/<page>.md#<section>
    def something(...):

The links go to one fixed state of the code on GitHub (ONLINE), so the line numbers stay right when the code changes.
timeline.py runs this. After pushing code, put the new commit in ONLINE and run timeline.py again."""
import ast
import os
import re
import subprocess
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
CODE = 'fomod_config_manager'
ONLINE = 'db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74'
BLOB = f'https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/{ONLINE}/{CODE}/'
CA, CB = '<!-- code -->', '<!-- /code -->'
PA, PB = '<!-- code parts -->', '<!-- /code parts -->'
LONG = 60                  # a part with more lines than this gets its own dropdown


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
    out['source'] = src
    out['notes'] = any('# NOTE: ' in s for s in src.values())
    return out


def block(page, headings, slug, all_notes, there):
    """The table for one page. headings: the page's sections, in order."""
    mine = [n for n in all_notes if n[0] == page]
    known = {slug(h): h for h in headings}
    lost = [n for n in mine if n[1] not in known]
    assert not lost, f'{page}: no such section: {lost}'
    out = [CA, '', '## In the code', '', 'The parts that do the work. The links open the exact lines on GitHub. '
           + ('The same notes are in the code, above each part.' if there['notes'] else 'From the next update on, the same notes are in the code too, above each part.'), '',
           '| Section | Code | What happens there |', '|---|---|---|']
    last = None
    for s in known:
        for _p, sec, f, name, text in mine:
            if sec != s:
                continue
            got = there.get(f, {}).get(name)
            code = f'[`{name}`]({BLOB}{f}#L{got[0]}-L{got[1]})' if got else f'`{name}` <sub>not&nbsp;out&nbsp;yet</sub>'
            out.append(f'| {f"[{known[s]}](#{s})" if s != last else ""} | {code}<br><sub>{f.replace('_', chr(92) + '_')}</sub> | {text} |')
            last = s
    return '\n'.join(out + ['', CB, '', ''])


def parts(page, s, all_notes, there):
    """The bottom of the page: each code file opens to show the parts of it that belong to this page, as they are online."""
    files = {}
    for _p, _s, f, name, text in (n for n in all_notes if n[0] == page):
        files.setdefault(f, []).append((name, text))
    out, waiting = [], []
    for f, mine in files.items():
        shown, later = [], []
        for name, text in mine:
            got = there.get(f, {}).get(name)
            if not got:
                later.append(f'`{name}`')
                continue
            code = textwrap.dedent('\n'.join(there['source'][f].split('\n')[got[0] - 1:got[1]]))
            fence = '````' if '```' in code else '```'
            x = ['', f'**`{name}`**: {text} [Lines {got[0]} to {got[1]}]({BLOB}{f}#L{got[0]}-L{got[1]})', '', fence + 'python', code, fence]
            n = got[1] - got[0] + 1
            if n > LONG:
                x[3:3] = [f'<details><summary>Show all {n} lines</summary>', '']
                x += ['', '</details>']
            shown.append((got[0], x))
        if not shown:
            waiting.append(f'`{f}`')
            continue
        n = len(shown)
        out += [f'<details><summary><code>{f}</code> ({n} part{"" if n == 1 else "s"})</summary>']
        for _line, x in sorted(shown):
            out += x
        if later:
            out += ['', 'Not out yet: ' + ', '.join(later) + '. The code shows up here with the next update.']
        out += ['', f'[Open the whole file on GitHub]({BLOB}{f})', '', '</details>', '']
    if not files:
        return s
    if out:
        out[:0] = ['**Code:** click a file to see the parts of it that make this work. This is the real code of the version that\'s out now.', '']
    if waiting:
        out += [('The parts in ' if out else '**Code:** the parts in ') + ' and '.join(waiting) + " aren't out yet. They show up here with the next update.", '']
    new = '\n'.join([PA, ''] + out + [PB])
    s, n = re.subn(r'(?m)^Code: .*$|' + re.escape(PA) + r'(?s:.*?)' + re.escape(PB), lambda _m: new, s)
    if not n:                                           # a page without a "Code:" line: right above the links at its end
        s, n = re.subn(r'(?m)^(?:---\n\n)?(\[← .+\n*)\Z', lambda m: '---\n\n' + new + '\n\n' + m[1], s)
    assert n == 1, (page, n)
    return s
