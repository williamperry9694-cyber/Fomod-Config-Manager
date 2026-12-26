# How the form converter works

<!-- navigator -->

| ← [Storage: nothing hidden](how-it-was-made/storage.md) | [All features](how-it-was-made/README.md) · [Main timeline](how-it-was-made/TIMELINE.md) | [Mods: your whole list](how-it-was-made/mods-page.md) → |
|:---|:---:|---:|

**On this page:** [What a form number is](#what-a-form-number-is) · [What's really different](#whats-really-different) · [What it changes](#what-it-changes) · [What it leaves alone, and why](#what-it-leaves-alone-and-why) · [When it says "Won't convert"](#when-it-says-wont-convert) · [What happens when you press Convert](#what-happens-when-you-press-convert) · [How it was tested](#how-it-was-tested) · [What it can't do](#what-it-cant-do) · [In the code](#in-the-code) · [Timeline](#timeline) · [Check it yourself](#check-it-yourself) · [Sources](#sources)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](how-it-was-made/installer.md) · [Missing a mod? It tells you which one](how-it-was-made/missing-mod.md) · [FOMODs](how-it-was-made/fomods-tab.md) · [Unavailable](how-it-was-made/unavailable.md) · [Patch-only changes, with undo](how-it-was-made/patch-only-changes.md) · [Make a FOMOD (experimental)](how-it-was-made/make-a-fomod.md)
- **Settings and files:** [Preferences](how-it-was-made/preferences.md) · [Config files](how-it-was-made/config-files.md) · [Built-in config editor](how-it-was-made/config-editor.md) · [Paths: every folder in one place](how-it-was-made/paths.md)
- **Checking and fixing:** [Mod checks](how-it-was-made/mod-checks.md) · [Load order](how-it-was-made/load-order.md) · [Updates](how-it-was-made/updates.md) · [Only what changed](how-it-was-made/updating.md) · [Wrong tags and reports](how-it-was-made/wrong-tags.md) · [Storage: nothing hidden](how-it-was-made/storage.md) · **Form converter (experimental)** (you are here)
- **The window and MO2:** [Mods: your whole list](how-it-was-made/mods-page.md) · [Managing mods](how-it-was-made/managing-mods.md) · [Tags](how-it-was-made/tags.md) · [Categories](how-it-was-made/categories.md) · [Badges, filter and the F button](how-it-was-made/badges.md) · [The window: columns, tooltips and settings](how-it-was-made/window.md) · [Doesn't slow MO2 down](how-it-was-made/speed.md)

</details>

<!-- /navigator -->

This page explains what the **Forms** tab does to a plugin, why, and how it was tested. The converter is **experimental**. The code is in [`forms.py`](../fomod_config_manager/forms.py), and the tables it checks against are in [`forms_layout.py`](../fomod_config_manager/forms_layout.py).

**In short:** a plugin is a long row of numbers, and each one has a fixed place. A few places moved between the 2011 Skyrim and Special Edition. The converter moves only those, and proves that nothing else changed.

- [What a form number is](#what-a-form-number-is)
- [What's really different](#whats-really-different)
- [What it changes](#what-it-changes)
- [What it leaves alone, and why](#what-it-leaves-alone-and-why)
- [When it says "Won't convert"](#when-it-says-wont-convert)
- [What happens when you press Convert](#what-happens-when-you-press-convert)
- [How it was tested](#how-it-was-tested)
- [What it can't do](#what-it-cant-do)
- [Check it yourself](#check-it-yourself)
- [Sources](#sources)

## What a form number is

Every plugin, and every entry in it (a weapon, a quest, a placed object), carries a number that says which layout it was written in. **43** is the last one of the 2011 game, **44** is Special Edition.

Mod Organizer warns about plugins with 43 or lower in their header. Most of them work, because the game can still read old entries. The trouble is in the few kinds it can't read properly.

## What's really different

Two things were measured in Special Edition's own files (game version 1.6.1170).

**1. Which old entries does Bethesda still ship?** All entries in Skyrim, Update, Dawnguard, HearthFires and Dragonborn were counted:

| | Entries |
|---|---|
| In a format older than 44 | 1,097,857 |
| In format 44 | 80,790 |
| **Old weapons** | **0** |
| **Old ammo** | **0** |

So the game reads old entries all the time: placed objects, characters, quests, weather and about 90 other kinds. Weapons and ammo are among the kinds Bethesda converted completely.

**2. How big is each field?** The fields of up-to-date weapons and ammo were measured, in the game's files and in about 200 plugins from mods:

| Field | 2011 game | Special Edition | Measured in |
|---|---|---|---|
| Weapon: critical hit data (`CRDT`) | 16 bytes | 24 bytes | 7,128 weapons, all 24 |
| Ammo: `DATA` | 16 bytes, no weight | 20 bytes, with weight | 142 ammo entries, all 20 |

The sizes in the 2011 game come from UESP's documentation of the file format (see [Sources](#sources)).

## What it changes

### 1. The form number in the header

One number, nothing else in the header. This is the start of a real plugin, before and after:

```
Before  54 45 53 34 c3 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 2b 00 00 00
After   54 45 53 34 c3 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 2c 00 00 00
                                                                    ^^ 43 -> 44
```

`2b` is how a file writes 43, and `2c` is 44. For a plugin without weapons or ammo, this is the only byte that changes.

### 2. The critical hit data of weapons

In the old layout, the critical effect sits at byte 12. Special Edition looks for it at byte 16, so it doesn't find it and the effect is lost. The converter puts it where the game looks:

![An old weapon's critical hit data before and after](images/form-converter-weapon.svg)

Damage, multiplier and flag stay where they were. The weapon is marked as form 44, since it now has that layout.

This is also why changing 43 to 44 by hand isn't enough: the number would be right, and the effect would still be in the wrong place.

### 3. The weight of ammo

Special Edition added a weight to ammo, and the 2011 game had none. Old ammo gets **0.1**, because that's what 85 of the 87 kinds of ammo in Bethesda's files have. (The exceptions are bound arrows, with 0, and one Creation Club arrow, with 0.2. The converter can't reliably tell a mod's bound arrows apart, so those get 0.1 too.)

In normal play, ammo weighs nothing whatever this number is. With Survival Mode it depends on your game version: Bethesda has changed how it handles arrow weight.

### The sizes around them

A repaired weapon is 8 bytes longer. The file stores the size of every entry, and of every group an entry sits in, so those are updated too. Otherwise everything after it would be read from the wrong place.

## What it leaves alone, and why

Every other entry stays byte for byte the same, **its own older form number included**. Relabelling it would claim a layout that nobody checked. An entry is only left like that if one of these is true:

- **Bethesda's files have old ones of the same kind.** The game reads those, so it can read these.
- **Every field in it is known, and has the size Special Edition uses.** This is for kinds Bethesda left no old ones of, like books and spells. It's a check of the layout, not a guarantee.

The tab lists which of your entries fall under which.

## When it says "Won't convert"

The converter doesn't guess. It leaves the whole file alone, and says why, if:

- an entry has a field it doesn't know, or one with another size than in form 44
- critical hit data or ammo data has a size that neither game uses
- the file is damaged, or its groups and entries don't fit together
- a weapon needs repair in a plugin that also has a world with a position table (`OFST`), because the repair would move what the table points at
- the file is bigger than 300 MB

**You can teach it.** **Report it…** in the Forms tab opens a GitHub issue, filled in with the entries that didn't fit: their fields, sizes, and the first 32 bytes of the odd ones. A layout gets added once it's checked against Bethesda's own files. You see the whole report before you submit it.

Until then, look for a Special Edition version of the mod, or save the plugin in the Creation Kit with [Creation Kit Platform Extended](https://www.nexusmods.com/skyrimspecialedition/mods/71371). Without a fix like that, the Creation Kit can erase the critical effects of old weapons.

## What happens when you press Convert

1. **You read the plan:** every change, what stays the same, and the risks. Convert only works after you tick that you've read it.
2. **The file is read again.** If it changed since you looked, it stops.
3. **The new version is made in memory** and compared with the original:
   - the rest of the header is identical
   - every entry is there, in the same order, with the same ID
   - every entry that wasn't repaired is byte for byte the same
   - every repaired entry has the same values as before, plus the weight for ammo
4. **If one check fails, it stops here.** Nothing has been written.
5. **The original is copied** to the plugin's data folder, and the copy is checked.
6. **The new file is written,** read back, and compared once more. If that goes wrong, the original is put back.
7. **A report is saved** next to the original, with everything that was done and the checksums from before and after.

The plugin stays in the Forms tab afterwards. **Put original back…** restores the exact file, after checking that the kept copy is still the one from before.

## How it was tested

| Test | Result |
|---|---|
| **There and back with real mods.** The weapons and ammo of 24 real plugins were put in the old layout, converted, and compared with the real files. | 23 plugins, 2,742 weapons and 40 ammo entries: every value matched. The unofficial patch was refused, because of its position table. |
| **Damaged files.** A test plugin was damaged at random 4,000 times. | No crash and no wrong conversion. It refused the ones it couldn't read. |
| **A real form 43 plugin** (a copy of the one in A Quality World Map). | One byte changed: 43 to 44. |
| **Made-up plugins** for each reason to refuse, compressed entries, very large fields, and nested groups. | Converted or refused as intended, and refused files stayed untouched. |
| **Put original back,** and mods that were updated, changed or removed after converting. | The original came back exactly, and the list showed the right status. |

**Not tested:** how converted mods behave in the game, across many different mods. That's why it's marked experimental. Try a converted mod before you save over a save you care about.

## What it can't do

- It converts **the plugin file only**. Meshes, textures, animations and scripts made for the 2011 game aren't checked or changed, and they cause more crashes than the form number does.
- It can't tell whether a mod was ported well in other ways.
- **A Special Edition version of a mod is always better** than converting an old one.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [What it changes](#what-it-changes) | [`fix_weapon`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L154-L168)<br><sub>forms.py</sub> | Moves a weapon's critical hit data to the new layout. The values stay the same. |
|  | [`fix_ammo`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L173-L181)<br><sub>forms.py</sub> | Adds the weight that Special Edition's ammo has. |
| [What it leaves alone, and why](#what-it-leaves-alone-and-why) | [`plan`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L189-L246)<br><sub>forms.py</sub> | Works out everything converting would do, without writing anything. This is what you read first. |
| [When it says "Won't convert"](#when-it-says-wont-convert) | [`_odd_fields`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L255-L268)<br><sub>forms.py</sub> | If a field has a size it doesn't know, it says so and leaves the file alone. No guessing. |
| [What happens when you press Convert](#what-happens-when-you-press-convert) | [`walk`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L91-L110)<br><sub>forms.py</sub> | Goes through every entry in the plugin, and checks that everything fits exactly. |
|  | [`build`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L313-L348)<br><sub>forms.py</sub> | Makes the new file in memory. Nothing is written yet. |
|  | [`verify`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L353-L374)<br><sub>forms.py</sub> | Reads the result back and compares it with the original, entry by entry. |
|  | [`Log.convert`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L476-L539)<br><sub>forms.py</sub> | The real conversion: check, keep the original, write, and check again. |
|  | [`Log.put_back`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L549-L564)<br><sub>forms.py</sub> | Puts the exact original back, after checking that it's still the same file. |

<!-- /code -->

<!-- timeline -->

## Timeline

3 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;23,&nbsp;19:10](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/57ba6b0?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [next](how-it-was-made/TIMELINE.md#next-version) | The Forms tab: finds plugins from the 2011 game and converts the ones it safely can | Mod Organizer warns about them, but doesn't say what to do |
| [Dec&nbsp;23,&nbsp;19:24](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/f6e1598?short_path=cc3cc4d#diff-cc3cc4d5609420920de8310ccb959b891a62e3856bfbcc7b41b3eaba263af0c5) | 🔵&nbsp;Better | [next](how-it-was-made/TIMELINE.md#next-version) | Converted ammo weighs 0.1 instead of nothing | That's what nearly all of Bethesda's ammo weighs in Special Edition |
| [Dec&nbsp;23,&nbsp;19:33](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/a7495fa?short_path=cc3cc4d#diff-cc3cc4d5609420920de8310ccb959b891a62e3856bfbcc7b41b3eaba263af0c5) | 🟢&nbsp;New | [next](how-it-was-made/TIMELINE.md#next-version) | "Report it…" for plugins it won't convert, with the fields it didn't recognize | So it can be taught new layouts, after each one is checked |

<!-- /timeline -->

## Check it yourself

- Open the **original** (in the plugin's data folder, under `Converted plugins`) and the converted plugin next to each other in xEdit, or in any program that compares files byte by byte.
- The `report.txt` next to the original lists every repaired weapon by name and ID, so you know where to look.

Found something wrong? Please [open an issue](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/issues) and attach the report.

## Sources

- David J. Cobb, [Form versions 43 and 44](https://davidjcobb.github.io/skyrim-writings/articles/form-versions-43-and-44.html): why the critical effect is lost, and what the Creation Kit does with it.
- UESP, file format of [weapons](https://en.uesp.net/wiki/Skyrim_Mod:Mod_File_Format/WEAP) and [ammo](https://en.uesp.net/wiki/Skyrim_Mod:Mod_File_Format/AMMO): both layouts, old and new.
- The comments on [Check old form version](https://www.nexusmods.com/skyrimspecialedition/mods/6847?tab=posts) on Nexus, with a list of the entries that differ between the games.
- Special Edition's own files, for the counts and sizes on this page. The converter has no code from other tools.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>forms.py</code> (9 parts)</summary>

**`walk`**: Goes through every entry in the plugin, and checks that everything fits exactly. [Lines 91 to 110](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L91-L110)

```python
def walk(buf, start=0, end=None, path=()):
    """Every record, in file order. Checks that groups and records fit exactly in what holds them."""
    end = len(buf) if end is None else end
    pos = start
    while pos < end:
        if pos + 24 > end:
            raise CantConvert(tr("the file isn't put together the way it should be (at byte {pos:,})", pos=pos))
        sig, size = bytes(buf[pos:pos + 4]), struct.unpack_from('<I', buf, pos + 4)[0]
        if sig == b'GRUP':
            if size < 24 or pos + size > end:
                raise CantConvert(tr('a group in the file has the wrong size (at byte {pos:,})', pos=pos))
            yield from walk(buf, pos + 24, pos + size, path + (pos,))
            pos += size
        else:
            if not all(48 <= c <= 90 or c == 95 for c in sig) or pos + 24 + size > end:
                raise CantConvert(tr("something in the file can't be read (at byte {pos:,})", pos=pos))
            r = Rec(buf, pos)
            r.head = path
            yield r
            pos += 24 + size
```

**`fix_weapon`**: Moves a weapon's critical hit data to the new layout. The values stay the same. [Lines 154 to 168](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L154-L168)

```python
def fix_weapon(d, what):
    """Critical hit data in the 16 byte layout -> (new data, sentence), or None if it's in the new one already."""
    for sig, at, size in fields(d, what):
        if sig != 'CRDT':
            continue
        if size == 24:
            return None
        if size != 16:
            raise CantConvert(tr('{what}: its critical hit data has a size nobody uses ({size} bytes)', what=what, size=size))
        dmg, u1, mult, flags, effect = struct.unpack_from('<HHfB3xI', d, at)
        new = struct.pack('<HHfB7xI4x', dmg, u1, mult, flags, effect)
        said = (tr('critical damage {dmg}, multiplier {mult:g}, ', dmg=dmg, mult=mult)
                + (tr('effect {effect:08X} kept (the game would have lost it)', effect=effect) if effect else tr('no critical effect')))
        return d[:at - 2] + struct.pack('<H', 24) + new + d[at + 16:], said
    return None
```

**`fix_ammo`**: Adds the weight that Special Edition's ammo has. [Lines 173 to 181](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L173-L181)

```python
def fix_ammo(d, what):
    for sig, at, size in fields(d, what):
        if sig == 'DATA':
            if size == 20:
                return None
            if size != 16:
                raise CantConvert(tr('{what}: its DATA field has a size nobody uses ({size} bytes)', what=what, size=size))
            return d[:at - 2] + struct.pack('<H', 20) + d[at:at + 16] + AMMO_WEIGHT + d[at + 16:], tr('weight 0.1 added')
    return None
```

**`plan`**: Works out everything converting would do, without writing anything. This is what you read first. [Lines 189 to 246](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L189-L246)

```python
def plan(path):
    """Read the plugin and work out exactly what converting would do. Nothing is written.
    -> dict: form, version, entries, kinds, old {kind: {'n', 'why'}}, changes [{'pos','sig','id','name','said','data'}], stop (why
    it can't be converted, or '')"""
    size = os.path.getsize(path)
    if size > MAX_SIZE:
        raise CantConvert(tr('the file is too big ({size:.0f} MB)', size=size / 1e6))
    with open(path, 'rb') as f:
        buf = f.read()
    if buf[:4] != b'TES4':
        raise CantConvert(tr('this isn\'t a Skyrim plugin'))
    out = {'path': path, 'size': size, 'md5': hashlib.md5(buf).hexdigest(), 'form': struct.unpack_from('<H', buf, 20)[0],
           'version': header(path)[1], 'kinds': {}, 'old': {}, 'changes': [], 'stop': '', 'entries': 0}
    kinds, old, bad, grows, ofst = collections.Counter(), {}, {}, False, False
    try:
        for r in walk(buf):
            if r.sig == 'TES4':
                continue
            kinds[r.sig] += 1
            fix = FIXES.get(r.sig)
            if r.sig == 'WRLD' and not ofst:
                ofst = any(s == 'OFST' for s, _a, _n in fields(r.data(buf), f'WRLD {r.id:08X}'))
            if fix is None and (r.ver >= NEW or r.sig in AS_IS):
                if r.ver < NEW:
                    old.setdefault(r.sig, {'n': 0, 'why': 'bethesda'})['n'] += 1
                continue
            d = r.data(buf)
            what = f'{NAMES.get(r.sig, r.sig)} {editor_id(d) or f"{r.id:08X}"}'
            if fix is not None:
                got = fix(d, what)
                odd = _odd_fields(r.sig, d, what) if got else ''
                if odd:
                    bad.setdefault(r.sig, []).append((what, odd))
                    continue
                if got:
                    grows = True
                    out['changes'].append({'pos': r.pos, 'sig': r.sig, 'id': f'{r.id:08X}', 'name': editor_id(d), 'said': got[1],
                                           'data': got[0], 'ver': r.ver})
                    continue
                if r.ver >= NEW:
                    continue
            odd = _odd_fields(r.sig, d, what)
            if odd:
                bad.setdefault(r.sig, []).append((what, odd))
            old.setdefault(r.sig, {'n': 0, 'why': 'layout'})['n'] += 1
    except CantConvert as e:
        out['stop'] = str(e)[0].upper() + str(e)[1:] + '.'
    out['kinds'], out['old'], out['entries'] = dict(kinds), old, sum(kinds.values())
    if bad and not out['stop']:
        sig, xs = next(iter(bad.items()))
        n = sum(len(v) for v in bad.values())
        what, it = (tr('1 entry isn\'t'), 'it') if n == 1 else (tr("{n:,} entries aren't", n=n), 'them')
        out['stop'] = (tr('{what} laid out like in Special Edition, so converting could break {it}. First one: {xs} ({xs2}).', what=what, it=it, xs=xs[0][0], xs2=xs[0][1]))
    if ofst and grows and not out['stop']:
        out['stop'] = (tr('The plugin has a world with a position table (OFST), and repairing its weapons would move what the table '
                          'points at.'))
    out['needed'] = out['form'] < NEW or bool(out['changes'])
    return out
```

**`_odd_fields`**: If a field has a size it doesn't know, it says so and leaves the file alone. No guessing. [Lines 255 to 268](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L255-L268)

```python
def _odd_fields(sig, d, what):
    """'' if each field has a size that form 44 entries of this kind have too, else which one doesn't."""
    known = LAYOUT.get(sig)
    if known is None:
        return tr("there's nothing to compare a {sig} entry with", sig=sig)
    for name, _at, size in fields(d, what):
        if name in TEXT:
            continue
        sizes = known.get(name)
        if sizes is None:
            return tr("field {name} isn't in any form 44 entry of this kind", name=name)
        if sizes and size != sizes:
            return tr("field {name} is {size} bytes, in form 44 it's {sizes}", name=name, size=size, sizes=sizes)
    return ''
```

**`build`**: Makes the new file in memory. Nothing is written yet. [Lines 313 to 348](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L313-L348)

```python
def build(buf, changes):
    """The converted plugin's bytes."""
    todo = {c['pos']: c['data'] for c in changes}
    buf = bytes(buf)
    out = [bytes(buf[:20]) + struct.pack('<H', max(NEW, struct.unpack_from('<H', buf, 20)[0])) + bytes(buf[22:24])]
    first = 24 + struct.unpack_from('<I', buf, 4)[0]
    out.append(buf[24:first])

    def group(start, end):
        parts, pos, flat = [], start, start             # flat: start of a stretch that's copied as it is
        hits = [p for p in todo if start <= p < end]
        if not hits:
            return buf[start:end]
        while pos < end:
            size = struct.unpack_from('<I', buf, pos + 4)[0]
            if buf[pos:pos + 4] == b'GRUP':
                stop = pos + size
                if any(pos <= p < stop for p in hits):
                    inner = group(pos + 24, stop)
                    parts += [buf[flat:pos], b'GRUP', struct.pack('<I', len(inner) + 24), buf[pos + 8:pos + 24], inner]
                    flat = stop
                pos = stop
            else:
                stop = pos + 24 + size
                if pos in todo:
                    d = todo[pos]
                    if struct.unpack_from('<I', buf, pos + 8)[0] & COMPRESSED:
                        d = struct.pack('<I', len(d)) + zlib.compress(d, 9)
                    parts += [buf[flat:pos], buf[pos:pos + 4], struct.pack('<I', len(d)), buf[pos + 8:pos + 20],
                              struct.pack('<H', NEW), buf[pos + 22:pos + 24], d]
                    flat = stop
                pos = stop
        parts.append(buf[flat:end])
        return b''.join(parts)
    out.append(group(first, len(buf)))
    return b''.join(out)
```

**`verify`**: Reads the result back and compares it with the original, entry by entry. [Lines 353 to 374](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L353-L374)

```python
def verify(old, new, changes):
    """Read the converted bytes back and compare them with the original, entry by entry. -> [(ok, what was checked)]"""
    todo = {c['pos']: c for c in changes}
    a, b = list(walk(old)), list(walk(new))
    checks = [(struct.unpack_from('<H', new, 20)[0] >= NEW, tr('The header says form {unpack_from}', unpack_from=struct.unpack_from("<H", new, 20)[0])),
              (old[:20] == new[:20] and old[22:24 + a[0].size] == new[22:24 + b[0].size],
               tr('The rest of the header (author, masters, flags) is identical')),
              (len(a) == len(b) and [(x.sig, x.id, x.flags) for x in a] == [(x.sig, x.id, x.flags) for x in b],
               tr('All {n:,} entries are there, in the same order, with the same IDs', n=len(a) - 1))]
    same = fixed = wrong = 0
    for x, y in zip(a[1:], b[1:]):
        if x.pos in todo:
            good = y.data(new) == todo[x.pos]['data'] and y.ver == NEW and _same_values(x.sig, x.data(old), y.data(new))
            fixed, wrong = fixed + good, wrong + (not good)
        elif old[x.pos:x.pos + 24 + x.size] == new[y.pos:y.pos + 24 + y.size]:
            same += 1
        else:
            wrong += 1
    checks.append((not wrong and same + fixed == len(a) - 1, tr('{same:,} entries are byte for byte the same as before', same=same)))
    if changes:
        checks.append((fixed == len(changes), tr('{fixed:,} repaired entr{end} read back, and the values are the same as before', fixed=fixed, end="y was" if fixed == 1 else "ies were")))
    return checks
```

**`Log.convert`**: The real conversion: check, keep the original, write, and check again. [Lines 476 to 539](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L476-L539)

<details><summary>Show all 64 lines</summary>

```python
def convert(self, path, mod, expect_md5=None, keep=True):
    """Back up, convert, check, write. Returns the entry for the list. Raises CantConvert / RuntimeError, and then the
    plugin is as it was. Without `keep`, the original is deleted once the new file has passed every check."""
    name = os.path.basename(path)
    p = plan(path)
    if p['stop']:
        raise CantConvert(p['stop'])
    if expect_md5 and p['md5'] != expect_md5:
        raise CantConvert(tr('The file changed since the check. Look at it again before converting.'))
    if not p['needed']:
        raise CantConvert(tr('It doesn\'t need converting.'))
    with open(path, 'rb') as f:
        old = f.read()
    new = build(old, p['changes'])
    checks = verify(old, new, p['changes'])
    if not all(ok for ok, _w in checks):
        raise CantConvert(tr('The converted file didn\'t pass this check, so nothing was changed: ')
                          + '; '.join(w for ok, w in checks if not ok))
    now = datetime.datetime.now()
    folder = os.path.join(self.root, patcher._safe(mod), f'{name} {now:%Y-%m-%d %H-%M-%S}')
    n = 1
    while os.path.exists(folder):
        n += 1
        folder = os.path.join(self.root, patcher._safe(mod), f'{name} {now:%Y-%m-%d %H-%M-%S} ({n})')
    os.makedirs(folder)
    backup = os.path.join(folder, name)
    patcher._put(path, backup)
    with open(backup, 'rb') as f:
        if hashlib.md5(f.read()).hexdigest() != p['md5']:
            raise CantConvert(tr('The copy of the original isn\'t identical, so nothing was changed.'))
    engine.act('backup', backup, f'Original of {mod}: {name}, before converting')
    tmp = os.path.join(folder, name + '.new')
    with open(tmp, 'wb') as f:
        f.write(new)
    try:
        patcher._put(tmp, path)
        with open(path, 'rb') as f:
            written = f.read()
        if written != new:
            raise RuntimeError(tr('The file in the mod isn\'t what was written.'))
    except Exception:
        patcher._put(backup, path)                  # as it was
        raise
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass
    checks.append((True, tr('The file in the mod was read back after saving, and it\'s what was checked')))
    item = {'mod': mod, 'name': name, 'time': f'{now:%Y-%m-%d %H:%M:%S}', 'from': p['form'], 'to': max(NEW, p['form']),
            'weapons': sum(c['sig'] == 'WEAP' for c in p['changes']), 'ammo': sum(c['sig'] == 'AMMO' for c in p['changes']),
            'entries': p['entries'], 'size': [len(old), len(new)], 'md5': [p['md5'], hashlib.md5(new).hexdigest()],
            'folder': os.path.relpath(folder, self.root).replace('\\', '/'), 'did': describe(p, name),
            'checks': [w for _ok, w in checks], 'back': ''}
    if not keep:
        os.remove(backup)
        item['nobackup'] = True
    with open(os.path.join(folder, 'report.txt'), 'w', encoding='utf-8') as f:
        f.write(self.report(item))
    self.items = [x for x in self.items if not (x['mod'].lower() == mod.lower() and x['name'].lower() == name.lower()
                                                and x.get('md5', ['', ''])[0] == item['md5'][0])] + [item]
    self.save()
    engine.act('write', path, f'Converted from form {p["form"]} to {NEW}. ' + (f'Original: {backup}' if keep else 'No copy of the original, as you chose'))
    return item
```

</details>

**`Log.put_back`**: Puts the exact original back, after checking that it's still the same file. [Lines 549 to 564](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py#L549-L564)

```python
def put_back(self, item, path):
    """The exact file from before converting. Refuses if the copy isn't that file any more."""
    src = self.original(item)
    try:
        with open(src, 'rb') as f:
            ok = hashlib.md5(f.read()).hexdigest() == item['md5'][0]
    except OSError:
        raise RuntimeError(tr('The copy of the original is gone:\n{src}', src=src))
    if not ok:
        raise RuntimeError(tr("The copy of the original was changed, so it isn't used:\n{src}", src=src))
    patcher._put(src, path)
    for x in self.items:                            # the table hands out copies of the entries
        if x['folder'] == item['folder']:
            x['back'] = f'{datetime.datetime.now():%Y-%m-%d %H:%M:%S}'
    self.save()
    engine.act('restore', path, 'Put the plugin\'s original back')
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/forms.py)

</details>

<!-- /code parts -->

[← Back to the main page](../README.md)
