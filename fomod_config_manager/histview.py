"""How an entry of the history is shown: a long list stops with "… and 2 more", and a click shows the rest."""
import re
import zlib

from .lang import tr

FOLD = 'fold:'
SHOWN = 25              # so many files are shown at first
PLAIN = 60              # and so many other lines, such as the moves of a sorted load order
KINDS = {'➕': 'added', '↺': 'replaced', '➖': 'removed'}
CUT = re.compile(r'^(➕|↺|➖) …')        # "➕ … and 2 more": how long lists were written until this was added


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


def filled(body, changes, done={}):
    """The text of an entry, with the lists that were cut off made whole."""
    if ' … ' not in body and body.count('\n- ') < 25:
        return body
    if body not in done:
        out = []
        for sign, lines in runs(body):
            if sign in KINDS and (len(lines) == 25 or CUT.match(lines[-1])):
                lines = whole(sign, lines, body, changes) or lines
            out += lines if sign == '#' else [f'- {l}' for l in lines]
        done[body] = '\n'.join(out)
    return done[body]


def _bullets(lines):
    """Qt needs seconds for one list of thousands of lines. Another bullet character starts a new list. The
    window gives them all the same dot."""
    return [f'{"-*"[i // 500 % 2]} {l}' for i, l in enumerate(lines)]


def entry(day, time, body, is_open, words):
    """The markdown of one entry. is_open(key, found) -> show the whole list? found = a word you
    search for is in it."""
    out, seen = [], {}
    for sign, lines in runs(body):
        if sign == '#':
            out += lines
            continue
        most, seen[sign] = SHOWN if sign else PLAIN, seen.get(sign, 0) + 1
        if len(lines) <= most or CUT.match(lines[-1]):
            out += _bullets(lines)
            continue
        key = f'{zlib.crc32(f"{day} {time} {body}".encode()):08x}-{ord(sign[0]) if sign else 0:x}-{seen[sign]}'
        found = any(w in l.lower() for w in words for l in lines[most:]) and not all(w in body.split('\n', 1)[0].lower() for w in words)
        opened = is_open(key, found)
        out += _bullets(lines if opened else lines[:most])
        out.append(f'- {sign + " " if sign else ""}[{tr("… show less") if opened else tr("… and {n} more", n=len(lines) - most)}]({FOLD}{key})')
    return '\n'.join(out)
