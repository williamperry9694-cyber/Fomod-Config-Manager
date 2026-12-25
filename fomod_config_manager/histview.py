"""How an entry of the history is shown: long lists of files are one line that opens and closes."""
import re
import zlib

from .lang import tr

FOLD = 'fold:'
SHORT = 5               # a list this short is just shown
PLAIN = 12              # other lines, such as the moves of a sorted load order
KINDS = {'➕': 'added', '↺': 'replaced', '➖': 'removed'}
CUT = re.compile(r'^(➕|↺|➖) …')        # "➕ … and 2 more": how long lists were written until this was added


def _title(sign, n):
    s = 's' * (n != 1)
    return {'➕': tr('{n} file{s} added', n=n, s=s), '↺': tr('{n} file{s} replaced', n=n, s=s), '➖': tr('{n} file{s} removed', n=n, s=s)}.get(
        sign, tr('{n} line{s}', n=n, s=s))


def runs(body):
    """The text of an entry -> [(sign or '', [lines without '- '])], in order. '#' = not a list line."""
    out = []
    for l in body.split('\n'):
        if l.startswith('- '):
            t = l[2:]
            sign = next((k for k in KINDS if t.startswith(k + ' ')), '')
        else:
            t, sign = l, '#'
        if out and out[-1][0] == sign:
            out[-1][1].append(t)
        else:
            out.append((sign, [t]))
    return out


# NOTE: Until this was added, a list stopped after 25 files. The change itself was saved with all of them, so an old entry
# gets the full list from there: the change with the same mod, and the same first files.
# More: docs/how-it-was-made/storage.md#history
def whole(sign, lines, body, changes):
    """The full list for one that was cut off, or None if the change isn't saved any more."""
    names = [l[len(sign) + 1:] for l in lines if not CUT.match(l)]
    head = body.split('\n', 1)[0]
    for mod in changes.mods():
        if mod in head:
            for c in changes.list(mod):
                full = c.get(KINDS[sign]) or []
                if len(full) > len(names) and full[:len(names)] == names:
                    return [f'{sign} {x}' for x in full]
    return None


def entry(day, time, body, is_open, words, changes):
    """The markdown of one entry. is_open(key, found) -> show the whole list? found = a word you
    search for is in it."""
    out, seen = [], {}
    for sign, lines in runs(body):
        if sign == '#':
            out += lines
            continue
        if sign and (len(lines) == 25 or CUT.match(lines[-1])):
            lines = whole(sign, lines, body, changes) or lines
        if len(lines) <= (SHORT if sign else PLAIN):
            out += [f'- {l}' for l in lines]
            continue
        seen[sign] = seen.get(sign, 0) + 1
        key = f'{zlib.crc32(f"{day} {time} {body}".encode()):08x}-{ord(sign[0]) if sign else 0:x}-{seen[sign]}'
        cut = CUT.match(lines[-1])
        more = re.findall(r'\d+', lines[-1]) if cut else []
        n = len(lines) - 1 + int(more[0]) if more else len(lines)
        found = bool(words) and any(w in l.lower() for w in words for l in lines) and not all(w in body.split('\n', 1)[0].lower() for w in words)
        opened = is_open(key, found)
        out.append(f'- [{"▾" if opened else "▸"} {sign + " " if sign else ""}{_title(sign, n)}]({FOLD}{key})')
        if opened:
            # lines in one paragraph: as a list, Qt needs seconds for thousands of files
            out += ['', '  ' + '  \n  '.join(l[len(sign):].strip() for l in lines), '']
    return '\n'.join(out)
