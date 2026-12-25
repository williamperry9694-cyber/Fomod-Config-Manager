"""Puts your changes in a settings file back into the new version of that file.

It compares three texts: the file as the old version had it, yours, and the new one. What differs between the first two is
yours, and only that goes into the new one. No window in here, only text.
"""
import re
import xml.etree.ElementTree as ET

from . import editor

TEXT = ('.ini', '.json', '.toml', '.yaml', '.yml', '.cfg', '.txt', '.xml', '.properties')
_KEY = re.compile(r'''^(\s*)(?:"([^"]+)"|'([^']+)'|([^\s=:#;/<>"'\[\]{},][^=:<>"']*?))(\s*[=:]\s*)(.*)$''')
_TAG = re.compile(r'^(\s*)<([\w:.-]+)((?:\s+[\w:.-]+="[^"]*")*)\s*>([^<]*)</\2>(.*)$')


def can(rel):
    return rel.lower().endswith(TEXT)


def _value(x):
    """(the value, what comes after it: a comma or a comment)"""
    m = re.match(r'(.*?\S)(\s*,?\s*|\s*,?\s+(?:;|\#|//)[^"\']*)$', x)
    return (m[1], m[2]) if m else (x, '')


def _key(line):
    """('name', 'value') if this line sets something"""
    m = _TAG.match(line)
    if m:
        return m[2] + m[3], m[4]
    if line.lstrip()[:1] in '#;' or line.lstrip().startswith('//'):
        return None
    m = _KEY.match(line)
    return ((m[2] or m[3] or m[4]).strip().lower(), _value(m[6])[0]) if m else None


def _keyed(lines):
    """{(section, names it's inside of, name): [line numbers]}. Inside of: by how far a line is indented (json, yaml, xml)."""
    out, section, stack, places = {}, '', [], []         # places: which section each line is in, and its name
    for i, x in enumerate(lines):
        s = x.strip()
        m = re.fullmatch(r'\[+([^\[\]]+)\]+\s*(?:[#;].*)?', s)
        if m:
            section, stack = m[1].strip().lower(), []
        places.append((section, None))
        if m or not s:
            continue
        deep = len(x) - len(x.lstrip())
        while stack and stack[-1][0] >= deep:
            stack.pop()
        k = _key(x)
        name = k[0] if k else None
        if name is not None:
            places[-1] = (section, tuple(n for _d, n in stack), name)
            out.setdefault(places[-1], []).append(i)
        elif re.match(r'<[\w:.-]+', s):
            name = s.rstrip('>')
        if name is not None:
            stack.append((deep, name))
    return out, places


def _with(line, mine):
    """The new line with your value in it. Its own indent, spelling, comma and comment stay as the new version has them."""
    a, b = _TAG.match(line), _TAG.match(mine)
    if a and b:
        return line[:a.start(4)] + b[4] + line[a.end(4):]
    a, b = _KEY.match(line), _KEY.match(mine)
    return line[:a.start(6)] + _value(b[6])[0] + _value(a[6])[1]


def _show(line):
    return re.sub(r'\s+', ' ', line).strip().rstrip(',')[:90]


def broken(rel, text):
    """What's wrong with the file, or None"""
    if rel.lower().endswith('.xml'):
        try:
            ET.fromstring(text.encode('utf-8') if text.lstrip().startswith('<?xml') and 'utf-16' not in text[:80].lower() else re.sub(r'^\s*<\?xml[^>]*\?>', '', text))
        except ET.ParseError as e:
            return str(e)
        return None
    return editor.validate(rel, text)


# NOTE: Where the update left the lines around your change alone, your lines go in as they are. Where it didn't, the setting is
# looked up by its name and only its value is taken.
# More: docs/how-it-was-made/updating.md#putting-your-changes-back
def merge(rel, old, mine, new):
    """{'text', 'n': your changes, 'put': how many are in, 'both': [the update changed these too, yours is used],
    'left': [couldn't be put in]}, or None if the result wouldn't be a working file."""
    a, b, c = old.split('\n'), mine.split('\n'), new.split('\n')
    where = {}                                          # line of the old file -> the same line in the new one
    for tag, i1, i2, j1, _j2 in editor.line_changes(a, c):
        if tag == 'equal':
            where.update((i, j1 + i - i1) for i in range(i1, i2))
    (names_a, in_a), (names_c, in_c) = _keyed(a), _keyed(c)
    # the same text can be in another section: that's not the same line
    where = {i: j for i, j in where.items() if in_a[i] == in_c[j]}
    where[-1], where[len(a)] = -1, len(c)
    at_a = {i: k for k, lines in names_a.items() if len(lines) == 1 for i in lines}
    put, drop, add = {}, set(), {}                      # new line number -> text / gone / lines that go before it
    n, done, both, left = 0, 0, [], []
    for tag, i1, i2, j1, j2 in editor.line_changes(a, b):
        if tag == 'equal':
            continue
        took, gave = a[i1:i2], b[j1:j2]
        size = max(sum(1 for x in took if x.strip()), sum(1 for x in gave if x.strip())) or 1
        n += size
        spots = [where.get(i) for i in range(i1, i2)]
        around = where.get(i1 - 1), where.get(i2)
        if took and None not in spots and spots[-1] - spots[0] == len(spots) - 1 or not took and None not in around and around[1] - around[0] == 1:
            first = spots[0] if took else around[1]     # nothing changed here: your lines, as they are
            for k in range(max(len(took), len(gave))):
                if k < len(took) and k < len(gave):
                    put[first + k] = gave[k]
                elif k < len(took):
                    drop.add(first + k)
                else:
                    add.setdefault(first + len(took), []).append(gave[k])
            done += size
            continue
        if len(took) != len(gave):                      # not line for line, and the update changed this part too
            left += [_show(x) for x in (gave or took) if x.strip()]
            continue
        for k, (x, y) in enumerate(zip(took, gave)):
            if x == y or not (x.strip() or y.strip()):
                continue
            name, kx, ky = at_a.get(i1 + k), _key(x), _key(y)
            spot = names_c.get(name) or []
            if where.get(i1 + k) is not None:
                put[where[i1 + k]] = y
            elif name and kx and ky and kx[0] == ky[0] and len(spot) == 1:
                now = _key(c[spot[0]])
                put[spot[0]] = _with(c[spot[0]], y)
                if now[1] not in (kx[1], ky[1]):
                    both.append(f'{_show(y)}  ({now[1][:40]})')
            else:
                left.append(_show(y or x))
                continue
            done += 1
    out = []
    for i in range(len(c) + 1):
        out += add.get(i, [])
        if i < len(c) and i not in drop:
            out.append(put.get(i, c[i]))
    text = '\n'.join(out)
    if broken(rel, text) and not broken(rel, new):
        return None
    return {'text': text, 'n': n, 'put': done, 'both': both, 'left': left}
