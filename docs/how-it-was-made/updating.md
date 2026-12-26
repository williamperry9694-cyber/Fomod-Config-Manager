# How it was made: Only what changed

<!-- navigator -->

| ← [Updates](updates.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Wrong tags and reports](wrong-tags.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Is it an update?](#is-it-an-update) · [Comparing three things](#comparing-three-things) · [Seeing what's changing](#seeing-whats-changing) · [Putting your changes back](#putting-your-changes-back) · [Doing it, and undoing it](#doing-it-and-undoing-it) · [Mod Organizer's own notes](#mod-organizers-own-notes) · [What went wrong first](#what-went-wrong-first) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · **Only what changed** (you are here) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** when you install a newer version of a mod you already have, it asks if you only want what changed, and shows how many files that is.

## The idea

A new version of a mod often has just a few different files. Mod Organizer asks whether to merge or replace, and both write everything again. A real example: Community Shaders 2.1.2 has 390 files. 298 of them were exactly the same as in 2.0.8.

Mods with a FOMOD installer already had **Swap** for this. This does the same for all other mods.

| Button | What it does |
|---|---|
| **Update** | Puts in the files that are different or new, and takes out the ones the old version had and the new one doesn't. Files you changed stay as they are |
| **Update + my changes** | The same, and your changes go into the new version of those files |
| **Replace everything** | Clears the mod and installs all files. Nothing of yours is kept |
| **Keep both** | Leaves the mod alone and installs the new one as a separate mod |

The first version of this window had four big numbers, three buttons, a tick and a list. A design with even more in it was turned down, because it had too many ifs and ands. Then it went one step too far: buttons that didn't apply were hidden, so the window looked different every time. Now all four are always there. One that doesn't apply is grey, and says why.

**See what's changing** shows any file as you have it now, next to the one from the update. There's also a button for Mod Organizer's own question, and a tick in Settings to turn this off.

![Updating a mod, step by step](../images/update-a-mod.png)

## Is it an update?

The question only comes up if the download is from the same page as a mod you have, and its file has the same name with another number. A patch from the same page has another name, so it's installed as usual. If two of your mods fit, the plugin doesn't guess: Mod Organizer asks.

If it isn't clear which folder of the download goes into the mod, for example with numbered folders to choose from, Mod Organizer does the install too.

## Comparing three things

It compares the version you had, the new one, and what's in the mod now. Archives keep a checksum of every file, so nothing has to be unpacked for that.

| In the mod now | The update | Then |
|---|---|---|
| As it came | has the same file | not touched |
| As it came | has another one | replaced |
| As it came | doesn't have it | taken out |
| Changed by you | doesn't change it | stays as you have it |
| Changed by you | changes it too | depends on the button |
| Deleted by you | doesn't change it | stays deleted |
| Never came with the mod | | not touched |

If the old download is gone, it can't tell what you changed yourself. It says so, takes nothing out, and still keeps the files you edited in the config editor.

## Seeing what's changing

First there are two lists: the files you have, and the files of the update. The same file is on the same line, and what's different is on top. Click one, and the two lists swap to what's in that file: your current copy on the left, and the update on the right. They scroll together, and **Next change** jumps to the next difference.

- **Red** is what the update changes.
- **Blue** is what you changed yourself.

The two files alone can't tell who changed a line. So there's a third one behind it: the file as the old version came with it. If your line is different from that, it's yours.

## Putting your changes back

If you keep your old settings file, you miss the settings that the update added. If you take the new one, your settings are gone. **Update + my changes** does neither:

1. It reads three files: the one the old version came with, yours, and the new one. What differs between the first two is what you changed.
2. Where the update left that part alone, your lines go in as they are.
3. Where it didn't, the setting is looked up by its name and its section, and only your value is taken.

After that, a list shows each file and how much went in. **Check in the editor** opens the file with the one from the update next to it, and your changes marked.

What it can't do, and says so:

- Textures, meshes and DLLs can't be combined. Your own file stays.
- If you and the update changed the same setting, yours is used, and it's listed.
- A setting that doesn't exist any more is left out, and it's listed.
- If the result wouldn't be a working JSON, TOML or XML file, your own file stays.
- Without the old download, it can't tell what you changed.

It was tested with 3,000 made-up settings files, shuffled at random. The first try got one of them wrong: "k1=1" was in two sections, and the change went to the wrong one. That's why the section has to be the same too.

## Doing it, and undoing it

Everything that's replaced or taken out is backed up first, also with **Replace everything**. **Undo update** in the Updates tab puts the files and the old version number back.

The question says so before you choose. And a mod you updated stays in the list for a week, as **Updated**, with the undo button next to it. At first it left the list right away, because there was nothing to do any more, and the button left with it. Mod Organizer's own question makes no backup, so that one can't be undone.

## Mod Organizer's own notes

Mod Organizer keeps a note with each mod: its version, and which download and file number it came from. The Updates page goes by that file number.

The first real update went in fine, but the page still said "Ready to install". A plugin can change the version in that note, but not the file. The function I used for it doesn't exist for plugins. My tests passed, because my stand-in for Mod Organizer did have it. Swap had the same gap, without an error.

So the file and its number are now written into the mod's `meta.ini`:

1. Mod Organizer keeps these notes in memory and writes them all at once, so it's made to save first.
2. Then the lines about the file are changed, and nothing else.
3. The refresh right after makes Mod Organizer read them again.

What the note said before is kept with the change, so undoing an update puts it back too. If a note still names the old download after an update, the Updates page sets it right. The stand-in now works the way Mod Organizer's own code does.

## What went wrong first

- **Still called outdated.** Mod Organizer only writes down which file a mod came from during its own install. So right after an update, the Updates tab still saw the old file. Now it goes by the download the mod says it came from.
- **Undo out of reach.** Undoing was only possible in the FOMODs tab, which doesn't list mods without an installer. That's why the Updates tab has its own button.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Is it an update?](#is-it-an-update) | [`PatchWatchInstaller._is_update`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/installer.py#L2245-L2254)<br><sub>installer.py</sub> | Is this download another version of a mod you have? Then the question "only what changed?" comes up. |
|  | [`find`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/updating.py#L30-L54)<br><sub>updating.py</sub> | A download is an update if you have a mod from the same page, made from a file with the same name but another number. |
| [Comparing three things](#comparing-three-things) | [`compare`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/updating.py#L122-L168)<br><sub>updating.py</sub> | Compares three things: the version you had, the new one, and what's in the mod now. What you changed yourself is therefore known, and a file the old version didn't bring is never touched. |
| [Seeing what's changing](#seeing-whats-changing) | [`colors`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/updating.py#L182-L192)<br><sub>updating.py</sub> | A line is yours if it's different from the file the old version came with. Everything else that's different is the update's. |
| [Putting your changes back](#putting-your-changes-back) | [`merge`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/merging.py#L90-L151)<br><sub>merging.py</sub> | Where the update left the lines around your change alone, your lines go in as they are. Where it didn't, the setting is looked up by its name and only its value is taken. |
|  | [`CheckDialog`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/updating.py#L742-L848)<br><sub>updating.py</sub> | Your changes are in, and this lists them, so you can check each file in the editor. Next to it is the file as the update brought it. |
| [Doing it, and undoing it](#doing-it-and-undoing-it) | [`PatchWatch.update_files`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L1667-L1693)<br><sub>\_\_init\_\_.py</sub> | Puts an update into the mod: the files that are different, and the new version number. The old number is kept with the backup, so undoing brings it back too. |
| [Mod Organizer's own notes](#mod-organizers-own-notes) | [`PatchWatch.fix_notes`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L1716-L1728)<br><sub>\_\_init\_\_.py</sub> | The mod has the new version, but MO2's note still names the old download. Then the note is set right. |
|  | [`_write`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/modnotes.py#L38-L57)<br><sub>modnotes.py</sub> | MO2 keeps these notes in memory, and writes all of them when one changes. So it saves first, then the file is changed, and the refresh right after makes MO2 read it again. |

<!-- /code -->

<!-- timeline -->

## Timeline

6 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;24,&nbsp;19:55](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/fe93967) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Asks if you only want what changed when you install a newer version of a mod | Asked by the user. Community Shaders 2.1.2: 298 of 390 files are the same |
| [Dec&nbsp;24,&nbsp;23:34](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/626c930?short_path=0dc9ad3#diff-0dc9ad3bba348ed5739bd5467c6374a70d575faeece69c32475632155a9f06e8) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Update + my changes: your settings go into the new version, and you can check them in the editor | Keeping the old file missed new settings, taking the new one lost yours |
| [Dec&nbsp;24,&nbsp;23:34](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/626c930?short_path=0dc9ad3#diff-0dc9ad3bba348ed5739bd5467c6374a70d575faeece69c32475632155a9f06e8) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | A simpler question, with a button to see what is changing | It had too many ifs and ands |
| [Dec&nbsp;24,&nbsp;23:47](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/02868f1?short_path=0dc9ad3#diff-0dc9ad3bba348ed5739bd5467c6374a70d575faeece69c32475632155a9f06e8) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | See what is changing: your copy and the update side by side, in red and blue | You could only see which files, not what is different in them |
| [Dec&nbsp;25,&nbsp;00:10](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/92c17a1?short_path=0dc9ad3#diff-0dc9ad3bba348ed5739bd5467c6374a70d575faeece69c32475632155a9f06e8) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | A mod you updated stays in the list for a week, with Undo update. The question says that you can undo it | The undo button left the list together with the mod |
| [Dec&nbsp;25,&nbsp;00:36](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/8db65f3?short_path=0dc9ad3#diff-0dc9ad3bba348ed5739bd5467c6374a70d575faeece69c32475632155a9f06e8) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | An updated mod still said "Ready to install". Mod Organizer's note named the old download | Found with the first real update |

<!-- /timeline -->

## What isn't certain

- If an author renames the file a lot, it isn't seen as an update, and Mod Organizer asks its own question.
- With **Replace everything**, files that a tool made in the mod's folder are taken out too. The window says how many.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>__init__.py</code> (2 parts)</summary>

**`PatchWatch.update_files`**: Puts an update into the mod: the files that are different, and the new version number. The old number is kept with the backup, so undoing brings it back too. [Lines 1667 to 1693](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L1667-L1693)

```python
def update_files(self, info, add, remove, fetch, same, archive, parent, label, lines=(), keep=True):
    mod = info['mod']
    mdir = os.path.normpath(os.path.join(self._org.modsPath(), mod))
    rec = SHARED['records'].get(mod)
    lines = [f'{info["before"] or "?"} → {info["version"] or "?"}'] + list(lines)
    try:
        change = patcher.apply(mdir, mod, add, remove, fetch, self._changes, label, rec, rec, lines, keep)
    except Exception as e:
        self._history.add(tr('{kind} failed: {mod}', kind=label, mod=mod), [str(e)])
        QMessageBox.warning(parent, label, tr("Couldn't {kind}:\n{e}", kind=label.lower(), e=e))
        return False
    if change is not None:
        items = self._changes.list(mod)
        items[-1]['meta'] = {'version': info['before'], 'file': info['old'], 'to': info['version']}
        self._changes.save(mod, items)
    self._now_from(mod, change, info['version'], archive)
    change = change or {'added': [], 'replaced': [], 'removed': [], 'plugins': []}

    def listing(sign, items):
        return [f'{sign} {x}' for x in items]
    self._history.add(f'{label}: {mod}', lines + [
        (tr('{n} added, {n2} updated (old copies backed up), {n3} removed (backed up), {same} unchanged and left alone. No reinstall.', n=len(change['added']), n2=len(change['replaced']), n3=len(change['removed']), same=same) if keep else
         tr('{n} added, {n2} updated, {n3} removed, {same} unchanged and left alone. No reinstall.', n=len(change['added']), n2=len(change['replaced']), n3=len(change['removed']), same=same))]
        + listing('➕', change['added']) + listing('↺', change['replaced']) + listing('➖', change['removed'])
        + [tr('Undo: Updates page → select the mod → Undo update.') if keep else tr('No backup, as you chose')])
    self._after_patch(mod, change['plugins'], on=True)
    return True
```

**`PatchWatch.fix_notes`**: The mod has the new version, but MO2's note still names the old download. Then the note is set right. [Lines 1716 to 1728](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L1716-L1728)

```python
def fix_notes(self, rows):
    """True if a note was wrong and is right now, so the rows have to be read again."""
    fixed = []
    for r in rows:
        c = next((c for c in reversed(self._changes.list(r['mod'])) if c.get('meta')), None) if r['got'] and r['mod'] not in self._fixed_notes else None
        if c and not c.get('reverted') and c['meta']['file'].lower() == r['file'].lower() and c['meta'].get('to') and \
                updates._plain(c['meta']['to']) == updates._plain(r['version']) == updates._plain(r['got']['version']):
            self._fixed_notes.add(r['mod'])
            if modnotes.set_file(self._org, r['mod'], r['version'], os.path.join(self._org.downloadsPath(), r['got']['file'])):
                fixed.append(r['mod'])
    if fixed:
        self._org.refresh(True)
    return bool(fixed)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py)

</details>

<details><summary><code>installer.py</code> (1 part)</summary>

**`PatchWatchInstaller._is_update`**: Is this download another version of a mod you have? Then the question "only what changed?" comes up. [Lines 2245 to 2254](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/installer.py#L2245-L2254)

```python
def _is_update(self):
    if self._update is False:
        self._update = None
        try:
            if not self._reinstall and SHARED.get('tool') is not None and str(self._org.pluginSetting(self.name(), 'ask_updates')).lower() not in ('false', '0'):
                from . import updating
                self._update = updating.find(self._org, self._archive)
        except Exception as e:
            crashlog.log('Error looking for the mod this updates', repr(e))
    return self._update
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/installer.py)

</details>

<details><summary><code>merging.py</code> (1 part)</summary>

**`merge`**: Where the update left the lines around your change alone, your lines go in as they are. Where it didn't, the setting is looked up by its name and only its value is taken. [Lines 90 to 151](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/merging.py#L90-L151)

<details><summary>Show all 62 lines</summary>

```python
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
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/merging.py)

</details>

<details><summary><code>modnotes.py</code> (1 part)</summary>

**`_write`**: MO2 keeps these notes in memory, and writes all of them when one changes. So it saves first, then the file is changed, and the refresh right after makes MO2 read it again. [Lines 38 to 57](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/modnotes.py#L38-L57)

```python
def _write(org, mod, version, change):
    """change(the open meta.ini) after MO2 has saved what it had. Returns True if it was written. Refresh MO2 afterwards."""
    path = os.path.join(org.modsPath(), mod, 'meta.ini')
    try:
        m = org.modList().getMod(mod)
        if m is not None:
            if version:
                m.setVersion(mobase.VersionInfo(version))
            m.setPluginSetting(FLUSH, 'x', 1)           # a plugin setting is the one thing MO2 saves right away
        q = _open(path)
        q.remove(f'Plugins/{FLUSH}')
        change(q)
        q.sync()
        if q.status() != QSettings.Status.NoError:
            raise OSError(f'{path}: {q.status()}')
        engine.act('write', path, 'Which file and version the mod is')
        return True
    except Exception as e:
        crashlog.log('Error saving which file a mod came from', repr(e))
        return False
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/modnotes.py)

</details>

<details><summary><code>updating.py</code> (4 parts)</summary>

**`find`**: A download is an update if you have a mod from the same page, made from a file with the same name but another number. [Lines 30 to 54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/updating.py#L30-L54)

```python
def find(org, archive):
    """{'mod', 'old', 'version', 'before'} if this download is another version of a mod you have, or None."""
    if not archive or not os.path.isfile(archive + '.meta'):
        return None
    g = updates.ini(archive + '.meta').get('general', {})
    mid, fid = g.get('modid', ''), g.get('fileid', '')
    if not (mid.isdigit() and fid.isdigit() and int(mid) > 0 and int(fid) > 0):
        return None
    ml, found = org.modList(), []
    for name in ml.allMods():
        m = ml.getMod(name)
        if m is None or m.nexusId() != int(mid):
            continue
        meta = updates.ini(os.path.join(org.modsPath(), name, 'meta.ini'))
        old = os.path.basename((meta.get('general', {}).get('installationfile') or '').replace('\\', '/'))
        om = updates.ini(os.path.join(os.path.dirname(archive), old + '.meta')).get('general', {}) if old else {}
        fids = [int(v) for k, v in meta.get('installedfiles', {}).items() if k.endswith('\\fileid') and v.isdigit()]
        ofid = int(om['fileid']) if (om.get('fileid') or '').isdigit() else (fids or [0])[0]
        oname = om.get('name') or re.sub(rf'[- ]{mid}[- ].*$', '', old)
        if not old or not ofid or ofid == int(fid) or updates.key(oname) != updates.key(g.get('name') or os.path.basename(archive)):
            continue
        found.append({'mod': name, 'old': old, 'before': meta['general'].get('version', ''), 'version': g.get('version', ''),
                      'older': int(fid) < ofid, 'on': bool(ml.state(name) & mobase.ModState.ACTIVE), 'fid': ofid})
    # the same file installed twice, as two mods: which one isn't known, so MO2 asks
    return found[0] if len(found) == 1 else next((f for f in found if f['on']), None) if sum(f['on'] for f in found) == 1 else None
```

**`compare`**: Compares three things: the version you had, the new one, and what's in the mod now. What you changed yourself is therefore known, and a file the old version didn't bring is never touched. [Lines 122 to 168](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/updating.py#L122-L168)

```python
def compare(mdir, new, old, step=lambda done, total: None, edited=()):
    """{'same', 'changed', 'added', 'gone', 'yours', 'kept', 'extra'}: lists of paths in the mod. old = None: not known, then
    only the files in edited (changed in the config editor) count as yours."""
    have = {}
    for r, _ds, fs in os.walk(mdir):
        for f in fs:
            p = os.path.relpath(os.path.join(r, f), mdir).replace('\\', '/')
            if p.lower() != 'meta.ini':
                have[p.lower()] = p
    out = {k: [] for k in ('same', 'changed', 'added', 'gone', 'yours', 'kept', 'extra')}
    todo = sorted(set(have) | set(new))
    for i, k in enumerate(todo):
        if i % 10 == 0:
            step(i, len(todo))
        n, o = new.get(k), (old or {}).get(k)
        if k not in have:
            if o and o[2:] == n[2:]:                    # you deleted it, and it's still the same file
                out['kept'].append(n[1])
            else:
                out['added'].append(n[1])
            continue
        if not n and not o:
            out['extra'].append(have[k])                # yours, or made by a tool
            continue
        full = os.path.join(mdir, *have[k].split('/'))
        size, crc = os.path.getsize(full), None

        def is_(x):
            nonlocal crc
            if x[2] != size:
                return False
            crc = checksum(full) if crc is None else crc
            return crc == x[3]
        if n and is_(n):
            out['same'].append(have[k])
        elif not n:
            out['gone' if is_(o) else 'kept'].append(have[k])       # not used any more, unless you changed it
        elif not o and k in edited:
            out['yours'].append(have[k])
        elif not o or is_(o):
            out['changed'].append(have[k])
        elif o[2:] == n[2:]:
            out['kept'].append(have[k])                 # you changed it, the update doesn't
        else:
            out['yours'].append(have[k])                # both changed it
    step(len(todo), len(todo))
    return out
```

**`colors`**: A line is yours if it's different from the file the old version came with. Everything else that's different is the update's. [Lines 182 to 192](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/updating.py#L182-L192)

```python
def colors(now, new, old=None):
    """Which lines to color: ({line of now: 'mine' or 'update'}, {line of new: …}, blocks). old = None: nothing is known to be yours."""
    a, c, o = ((x or '').split('\n') for x in (now, new, now if old is None else old))
    mine = {j for t, _i1, _i2, j1, j2 in editor.line_changes(o, a) if t != 'equal' for j in range(j1, j2)}
    theirs = {j for t, _i1, _i2, j1, j2 in editor.line_changes(o, c) if t != 'equal' for j in range(j1, j2)}
    blocks, left, right = editor.line_changes(a, c), {}, {}
    for t, i1, i2, j1, j2 in blocks:
        if t != 'equal':
            left.update((i, 'mine' if i in mine else 'update') for i in range(i1, i2))
            right.update((j, 'update' if j in theirs else 'mine') for j in range(j1, j2))
    return left, right, blocks
```

**`CheckDialog`**: Your changes are in, and this lists them, so you can check each file in the editor. Next to it is the file as the update brought it. [Lines 742 to 848](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/updating.py#L742-L848)

<details><summary>Show all 107 lines</summary>

```python
class CheckDialog(QDialog):
    def __init__(self, parent, tool, mod, version, results):
        super().__init__(parent)
        self.tool, self.mod, self.version = tool, mod, version
        self.setWindowTitle(tr('Check your changes: {mod}', mod=mod))
        self.setStyleSheet(look.sheet(look.accent()))
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 16, 20, 14)
        lay.setSpacing(12)
        good = [r for r in results if 'file' in r]
        look_at = any(r.get('both') or r.get('left') or 'why' in r for r in results)
        head = QLabel('<span style="font-size:15pt"><b>' + (tr('Updated. Your changes are back in.') if good else tr('Updated. Your files stayed as they are.')) + '</b></span>')
        lay.addWidget(head)
        t = QLabel(tr('Some of it needs a look.') if look_at else tr('Everything went in. You can still check it in the editor.'))
        t.setWordWrap(True)
        lay.addWidget(t)
        self.list = QTreeWidget()
        self.list.setRootIsDecorated(False)
        self.list.setHeaderLabels([tr('File'), tr('What happened')])
        self.list.setStyleSheet(look.ROWS)
        self.list.setMinimumHeight(170)
        for r in results:
            text, ok, tip = self._line(r)
            it = QTreeWidgetItem([r['rel'], text])
            it.setData(0, Qt.ItemDataRole.UserRole, r)
            it.setForeground(1, QBrush(QColor('#7ddc8a' if ok else look.WARN)))
            it.setToolTip(0, r['rel'])
            it.setToolTip(1, tip or text)
            self.list.addTopLevelItem(it)
        self.list.setColumnWidth(0, 300)
        self.list.header().setStretchLastSection(True)
        self.list.itemDoubleClicked.connect(lambda _i, _c: self.edit())
        self.list.currentItemChanged.connect(lambda _a, _b: self._details())
        lay.addWidget(self.list, 1)
        self.text = QLabel()
        self.text.setWordWrap(True)
        self.text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        lay.addWidget(self.text)
        row = QHBoxLayout()
        self.b_edit = look.style(QPushButton(tr('Check in the editor')), 'main')
        self.b_edit.setToolTip(tr('Opens the selected file, next to the one from the update. What\'s different is marked. A double-click does the same'))
        self.b_edit.clicked.connect(lambda: self.edit())
        self.b_undo = look.style(QPushButton(tr('Undo update')), 'quiet')
        self.b_undo.setToolTip(tr('Puts back the files and the version from before the update'))
        self.b_undo.clicked.connect(self._undo)
        self.b_undo.setVisible(tool.last_update(mod) is not None)
        b_ok = look.style(QPushButton(tr('Done')), 'quiet')
        b_ok.setToolTip(tr('Close this. The files stay as they are now'))
        b_ok.clicked.connect(self.accept)
        row.addWidget(self.b_edit)
        row.addStretch()
        row.addWidget(self.b_undo)
        row.addWidget(b_ok)
        lay.addLayout(row)
        self.resize(780, 440)
        if results:
            bad = [i for i, r in enumerate(results) if not self._line(r)[1]]
            self.list.setCurrentItem(self.list.topLevelItem(bad[0] if bad else 0))
        crashcatch.watch(self, tr('the list of your changes'))
        from .installer import wrap_tips
        wrap_tips(self)
        sweep.everywhere(self)

    @staticmethod
    def _line(r):
        """(text, is it all fine, tooltip)"""
        if 'why' in r:
            return tr('Your own file stayed: {why}', why=r['why']), False, ''
        parts = [tr('{put} of {n} change{s} put back', put=r['put'], n=r['n'], s='s' * (r['n'] != 1))]
        if r['both']:
            parts.append(tr('{n} also changed by the update', n=len(r['both'])))
        if r['left']:
            parts.append(tr('{n} left out', n=len(r['left'])))
        return ', '.join(parts), not (r['both'] or r['left']), ''

    def _cur(self):
        it = self.list.currentItem()
        return it.data(0, Qt.ItemDataRole.UserRole) if it is not None else None

    def _details(self):
        r, e = self._cur(), html.escape
        out = []
        for k, head in (('both', tr('The update changed these too. Yours is used (theirs is in brackets):')), ('left', tr('Left out, because the new file doesn\'t have it, or has it somewhere else:'))):
            if r and r.get(k):
                out.append(f'<b>{e(head)}</b><br>' + '<br>'.join(e(x) for x in r[k][:6]) + (tr('<br>… and {n} more', n=len(r[k]) - 6) if len(r[k]) > 6 else ''))
        self.text.setText('<br>'.join(out))
        self.text.setVisible(bool(out))
        self.b_edit.setEnabled(bool(r) and merging.can(r['rel']))

    def edit(self):
        r = self._cur()
        if not r or not merging.can(r['rel']):
            return
        path = os.path.join(self.tool._org.modsPath(), self.mod, *r['rel'].split('/'))
        if not os.path.isfile(path):
            return
        dlg = editor.EditorDialog(self, path, self.mod, r['rel'], self.tool._data_dir, (), self.tool._history,
                                  base=(r['theirs'], tr('<b>From the update</b> ({version}), without your changes', version=html.escape(self.version or '?'))) if 'theirs' in r else None)
        dlg.exec()
        self.tool.refresh_edited([self.mod])

    def _undo(self):
        c = self.tool.last_update(self.mod)
        if c:
            self.tool.revert_change(self.mod, c)
            if self.tool.last_update(self.mod) is None:
                self.accept()
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/updating.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
