# How it was made: Preferences

<!-- navigator -->

| ← [Make a FOMOD (experimental)](make-a-fomod.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Config files](config-files.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [The page](#the-page) · [Which option did you pick?](#which-option-did-you-pick) · [Which copy does the game load?](#which-copy-does-the-game-load) · [Used by](#used-by) · [Changing the winner](#changing-the-winner) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** **Preferences** (you are here) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** it works out which style, size or body you picked, and whether that's really what the game loads.

## The idea

Picking "2K textures" doesn't mean you see them. Another mod lower in your list can replace the same files. Mod Organizer shows conflicts per mod, but not "the choice you made in that installer has no effect".

![The Preferences tab, with an overridden choice and its files](../images/preferences.png)

*The finished tab. At the bottom: your copy of each file, and the one the game loads.*

## The page

The first page had one table with six columns, a second table below it, and a row of nine buttons. Most columns were too narrow to read, so the real answer was in the tooltips.

Now it's built like the FOMODs page: your mods, then what you picked, then a panel that explains the selected choice. The other options, who uses the files and what the game loads are written out there. The files that were replaced are below your choices. If there are none, that list folds down to its heading.

Only the buttons that can do something are shown, and the one that makes the most sense is orange.

## Which option did you pick?

For mods installed with this plugin, that's saved. For the rest, it's worked out from the files, one step at a time:

1. **Names.** Are the option's files in the mod?
2. **Sizes.** Two options have the same file names? Compare the file sizes. That's quick, because the download's file list has them.
3. **Contents.** Still the same? A few of the files that differ are unpacked, and compared with yours by checksum.
4. **Really the same.** If the files are identical, it doesn't matter which one you picked. It says **Either (identical)**.
5. **Which one?** The files don't show it. The panel on the right lists the options, and you click the one you picked.

This used to have the tag **Please Define**, and a click on it opened a small window. But Please Define means the plugin doesn't know what an option *is*. Here it knows the options, only not which one is yours. So it has its own tag, and no window.

If something is wrong, **Set my choice** lets you pick again in the same place, and **Undo** (or Ctrl+Z) goes back to what it was before. What it was is kept with your answer, so that still works after a restart. Only what the plugin remembers changes. If nothing was remembered for the mod yet, all its other answers on the page are written down too. Without that, one answer made all the others say **Not chosen**.

![Names, sizes, contents, identical](../images/making/pref-ladder.png)

*Mock-up. The texture, its sizes and the checksums are made up. The real case behind step 3 was XPMSSE, where several animation choices install files with the same names.*

## Which copy does the game load?

Every enabled mod's file list is put together in priority order, so each file has a list of owners. The last one wins. If that isn't the mod you made the choice in, the choice is marked as overridden, with both files next to each other.

![Three mods with the same file: the last one wins](../images/making/pref-stack.png)

*Mock-up. The mods and their numbers are made up.*

**Not every override is a problem.** BodySlide, Pandora, DynDOLOD and similar tools are supposed to replace files, so their output counts as expected. You can mark others as expected too.

## Used by

Physics settings do nothing without a mod that reads them. The type of file says what kind of tool it's for (`cbpc` settings, skeletons, animations...). The tool itself is found by a file that only it has, like `cbp.dll` for CBPC. If nothing on your list has it, the entry turns red.

## Changing the winner

**Make mine win** and **Hide** use what Mod Organizer already has: the order of your mods, and hidden files (`.mohidden`). So everything can also be seen and undone in Mod Organizer itself.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [The page](#the-page) | [`PrefPage._pref_html`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/prefpage.py#L184-L223)<br><sub>prefpage.py</sub> | What used to be in six columns and their tooltips: what you picked, what else there was, who reads it, and what the game loads. |
| [Which option did you pick?](#which-option-did-you-pick) | [`infer_record`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L1196-L1259)<br><sub>engine.py</sub> | No saved choices? Then work them out: an option whose files are all in the mod was probably picked. |
|  | [`resolve_unsure`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L1288-L1370)<br><sub>engine.py</sub> | Two options with the same file names: unpack a few files that differ, and compare them with yours. |
|  | [`Scanner._by_size`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L2014-L2035)<br><sub>engine.py</sub> | Compares file sizes first. That's quick, because the download's file list already has them. |
|  | [`PrefPage._pref_say`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/prefpage.py#L292-L301)<br><sub>prefpage.py</sub> | You say which option you picked. Only what the plugin remembers changes, and the page shows it right away. |
| [Which copy does the game load?](#which-copy-does-the-game-load) | [`ConflictsDialog.toggle_expected`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L6856-L6864)<br><sub>\_\_init\_\_.py</sub> | For replacements you're fine with: they stop showing up as a problem. |
|  | [`GENERATED`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L164-L165)<br><sub>engine.py</sub> | Mods with names like these are output of tools. They're supposed to replace files, so it isn't a problem. |
|  | [`Scanner.check_overrides`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L2040-L2102)<br><sub>engine.py</sub> | Your pick only counts if the game loads it. This looks for mods later in your list with the same files. |
|  | [`Scanner.copies`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L2106-L2119)<br><sub>engine.py</sub> | Every mod's copy of one file, in your mod order. The last one is what the game loads. |
| [Used by](#used-by) | [`used_by`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L170-L183)<br><sub>engine.py</sub> | The kind of file says what reads it. Physics settings, for example, do nothing without a physics mod. |
|  | [`FRAMEWORKS`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L189-L195)<br><sub>engine.py</sub> | How a tool is recognized: by a file that only that tool has. |
| [Changing the winner](#changing-the-winner) | [`ConflictsDialog.make_mine_win`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L6772-L6807)<br><sub>\_\_init\_\_.py</sub> | Moves your mod below the other one in MO2's list, so you can see and undo it there. |
|  | [`ConflictsDialog.toggle_hide`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L6820-L6852)<br><sub>\_\_init\_\_.py</sub> | Hides a copy the way MO2 does it, by adding .mohidden to the name. Click again to undo. |

<!-- /code -->

<!-- timeline -->

## Timeline

11 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;22,&nbsp;14:25 | 🟢&nbsp;New | [1.1](TIMELINE.md#11-more-than-patches) | First version: choices that aren't patches, and whether another mod overrides them | The scan already knew every option, so it could answer this too |
| [Dec&nbsp;22,&nbsp;20:18](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/77dd28e?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | "Can't tell" is settled by comparing file contents. You can also set it yourself | Some options install files with the same names |
| [Dec&nbsp;22,&nbsp;20:18](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/77dd28e?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | The conflicts window, and Used by | Seeing a problem isn't much use if you can't fix it there |
| [Dec&nbsp;23,&nbsp;18:13](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/cd5d5cd?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟠&nbsp;Fix | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Opening Preferences before the first scan no longer logs an error | It asked for a mod list that wasn't there yet |
| [Dec&nbsp;25,&nbsp;07:31](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/dbaa337) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Replaced instead of Overridden, and no legend | The same word on every page |
| [Dec&nbsp;25,&nbsp;08:02](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/3f27317) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The same layout: your choices, the replaced files below, and a panel that explains the choice | Six columns that were too narrow to read, and nine buttons |
| [Dec&nbsp;25,&nbsp;22:29](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/3c18e6a?short_path=f5d7836#diff-f5d7836672ce9a36e1b3aeb7dce7d0a252e84278a6d62f70785cceb296205486) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | An option you haven't told it about has the tag Which one?. You click your answer in the panel, without a window | Please Define means something else: the plugin doesn't know what an option is |
| [Dec&nbsp;25,&nbsp;22:29](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/3c18e6a?short_path=f5d7836#diff-f5d7836672ce9a36e1b3aeb7dce7d0a252e84278a6d62f70785cceb296205486) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | One answer no longer turns the other answers of that mod into Not chosen | Only that one answer was saved, if nothing was remembered for the mod yet |
| [Dec&nbsp;25,&nbsp;22:29](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/3c18e6a?short_path=f5d7836#diff-f5d7836672ce9a36e1b3aeb7dce7d0a252e84278a6d62f70785cceb296205486) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Questions with the same name on different pages each keep their own answer | They were looked up by name only |
| [Dec&nbsp;25,&nbsp;22:34](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/9c34e4a?short_path=f5d7836#diff-f5d7836672ce9a36e1b3aeb7dce7d0a252e84278a6d62f70785cceb296205486) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Undo for an answer you set, also after a restart | A wrong click could only be answered again, not taken back |
| [Dec&nbsp;25,&nbsp;22:34](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/9c34e4a?short_path=f5d7836#diff-f5d7836672ce9a36e1b3aeb7dce7d0a252e84278a6d62f70785cceb296205486) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | The list stays on the row you were on when the page is filled again | It jumped to the first one |

<!-- /timeline -->

## What isn't certain

- For mods installed before this plugin, your pick is worked out from the files. If you changed those files yourself, it can be wrong.
- "Used by" goes by the type of file and known tools. A tool it doesn't know shows as missing.
- Which file wins is certain. Whether that's what you *wanted* is up to you.

**What it's meant to do:** Show whether a choice you made really reaches the game.

**What to expect:** Most picks are filled in or marked as identical. Some stay on "Can't tell" until you set them.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>__init__.py</code> (3 parts)</summary>

**`ConflictsDialog.make_mine_win`**: Moves your mod below the other one in MO2's list, so you can see and undo it there. [Lines 6772 to 6807](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L6772-L6807)

```python
def make_mine_win(self):
    w, mine = self._winner(), self._copy_of(self.mod)
    if not (w and mine) or w['mod'] == self.mod:
        return
    ml = self.p._org.modList()
    try:
        cur, target = ml.priority(self.mod), ml.priority(w['mod'])
    except Exception:
        cur, target = mine['prio'], w['prio']
    f = self.sc.real_case(self.mod, self._cur()['file'])
    others = [c['mod'] for c in self._copies() if not c['hidden'] and c['prio'] > mine['prio']
              and c['mod'] != w['mod']]
    r = QMessageBox.question(
        self, tr('Make mine win'),
        tr('Move "{mod}" from priority {cur} to {target}, just after "{mod2}".\n\nThen your copy of {f} loads. The '
           'mods in between move up one place.\n', mod=self.mod, cur=cur, target=target, mod2=w["mod"], f=f)
        + (tr('\nOther mods with this file between them: {others}', others=", ".join(others)) if others else '')
        + tr('\n\nThis can change which copy wins for other files too. Move it?'),
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
    if r != QMessageBox.StandardButton.Yes:
        return
    try:
        ok = ml.setPriority(self.mod, target)
    except Exception as e:
        ok, err = False, str(e)
    else:
        err = ''
    if ok is False:
        QMessageBox.warning(self, tr('Make mine win'), tr("MO2 didn't move the mod. {err}", err=err))
        return
    engine.act('write', os.path.join(self.p._org.profilePath(), 'modlist.txt'),
               f'Moved {self.mod} from priority {cur} to {target} (after {w["mod"]})')
    self.p._history.add(tr('Made a preference win a file conflict'),
                        [tr('{mod}: priority {cur} → {target}, now loads after {mod2}', mod=self.mod, cur=cur, target=target, mod2=w["mod"]),
                         tr('File: {f}', f=f), tr('To undo: move {mod} back to priority {cur}', mod=self.mod, cur=cur)])
    self._rescan_then_fill((self._cur()['file'], self.mod))
```

**`ConflictsDialog.toggle_hide`**: Hides a copy the way MO2 does it, by adding .mohidden to the name. Click again to undo. [Lines 6820 to 6852](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L6820-L6852)

```python
def toggle_hide(self):
    d = self._cur()
    if not d or not d.get('copy') or d['copy']['mod'] == self.mod:
        return
    c = d['copy']
    src = c['path']
    dst = src[:-len('.mohidden')] if c['hidden'] else src + '.mohidden'
    verb = tr('Unhide') if c['hidden'] else tr('Hide')
    if os.path.exists(dst):
        QMessageBox.warning(self, verb, tr("Can't {verb}: this already exists:\n{dst}", verb=verb.lower(), dst=dst))
        return
    if not c['hidden']:
        r = QMessageBox.question(self, tr('Hide this copy'),
                                 tr('Hide {mod}\'s copy of\n{file}\n\nIt is renamed to .mohidden, the way MO2\'s own "Hide" does, so the game '
                                    "doesn't see it. Unhide puts it back.", mod=c["mod"], file=d["file"]),
                                 QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if r != QMessageBox.StandardButton.Yes:
            return
    try:
        os.rename(src, dst)
    except OSError as e:
        QMessageBox.warning(self, verb, tr("Couldn't {verb} it:\n{e}", verb=verb.lower(), e=e))
        return
    engine.act('rename', src, f'{verb} → {os.path.basename(dst)}')
    self.p._history.add(tr('{verb} a conflicting file', verb=verb), [f'{c["mod"]}: {c["real"]} → {os.path.basename(dst)}',
                                                       tr('(for {mod}: {group})', mod=self.mod, group=self.g["group"])])
    self.p._scanner.forget(c['mod'])
    try:
        self.p._org.refresh(True)
    except Exception:
        pass
    self.fill(keep=(d['file'], c['mod']))
    self._rescan_then_fill((d['file'], c['mod']))
```

**`ConflictsDialog.toggle_expected`**: For replacements you're fine with: they stop showing up as a problem. [Lines 6856 to 6864](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L6856-L6864)

```python
def toggle_expected(self):
    d = self._cur()
    if not d:
        return
    on = not self.sc.is_flagged(self.mod, d['file'])
    self.sc.flag_expected(self.mod, d['file'], on)
    self.p._history.add(tr('Marked a replaced file as expected') if on else tr('Flagging a replaced file again'),
                        [f'{self.mod}: {self.sc.real_case(self.mod, d["file"])}'])
    self.fill(keep=(d['file'], (d.get('copy') or {}).get('mod')))
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py)

</details>

<details><summary><code>engine.py</code> (8 parts)</summary>

**`GENERATED`**: Mods with names like these are output of tools. They're supposed to replace files, so it isn't a problem. [Lines 164 to 165](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L164-L165)

```python
GENERATED = re.compile(r'output|bodyslide|pandora|nemesis|fnis|dyndolod|texgen|parallaxgen|synthesis|xlodgen|'
                       r'overwrite', re.I)
```

**`used_by`**: The kind of file says what reads it. Physics settings, for example, do nothing without a physics mod. [Lines 170 to 183](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L170-L183)

```python
def used_by(choices):
    """What reads these files: BodySlide, CBPC/SMP physics, a skeleton or animations (else None)."""
    fs = [f for c in choices for f in c.get('files', [])]
    if any(f.startswith('calientetools/bodyslide/') for f in fs):
        return 'BodySlide'
    if any(('cbpc' in f or 'cbpconfig' in f.split('/')[-1]) and f.endswith(('.txt', '.ini')) for f in fs):
        return 'CBPC physics'
    if any(f.endswith('.xml') and (f.startswith('meshes/') or 'hdt' in f or 'smp' in f) for f in fs):
        return 'SMP physics'
    if any(f.split('/')[-1].startswith('skeleton') and f.endswith(('.hkx', '.nif')) for f in fs):
        return 'Skeleton'
    if any('/animations/' in f and f.endswith('.hkx') for f in fs):
        return 'Animations'
    return None
```

**`FRAMEWORKS`**: How a tool is recognized: by a file that only that tool has. [Lines 189 to 195](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L189-L195)

```python
FRAMEWORKS = {
    'SMP physics': ('skse/plugins/hdtsmp64.dll',),
    'CBPC physics': ('skse/plugins/cbp.dll',),
    'BodySlide': ('calientetools/bodyslide/bodyslide x64.exe', 'calientetools/bodyslide/bodyslide.exe'),
    'Animations': ('skse/plugins/openanimationreplacer.dll', 'nemesis_engine/', 'tools/generatefnis_for_users/',
                   'pandora_engine/', 'pandora behaviour engine+.exe', 'pandora behaviour engine.exe'),
}
```

**`infer_record`**: No saved choices? Then work them out: an option whose files are all in the mod was probably picked. [Lines 1196 to 1259](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L1196-L1259)

<details><summary>Show all 64 lines</summary>

```python
def infer_record(raw_xml, names, mod_files):
    """Work out which options an already-installed mod was installed with, from its files.
    Returns (record dict, number of groups we couldn't decide)."""
    try:
        from . import fomod as fm
    except ImportError:
        import fomod as fm
    m = fm.parse(raw_xml)
    prefix = ''
    for n in names:
        nn = norm(n)
        if nn.endswith('fomod/moduleconfig.xml'):
            prefix = n.replace('\\', '/')[:len(n) - len('fomod/moduleconfig.xml')]
            break
    have = set(mod_files)

    def present(ops):
        exp = fm.expand(ops, names, prefix)
        tg = [k for k in exp if not k.startswith('fomod/')]
        if not tg:
            return None, 0
        hit = sum(1 for k in tg if k in have or (k.endswith('_kid.ini') and
                                               'keyworditemdistributor/' + k.split('/')[-1] in have))
        return hit == len(tg) or (len(tg) > 10 and hit >= 0.9 * len(tg)), len(tg)

    # flags that conditional installs prove were set (their files are present)
    evidence = set()
    for dep, ops in m.conditional:
        ok, n = present(ops)
        if ok:
            for it in dep.items:
                if isinstance(it, tuple) and it[0] == 'flag':
                    evidence.add((it[1], it[2]))
    steps, unsure = [], 0
    for st in m.steps:
        groups = []
        for g in st.groups:
            scores = []
            for p in g.plugins:
                ok, n = present(p.files)
                if ok is None:      # no files: judge by flags it sets
                    fl = set(p.flags.items())
                    ok = bool(fl) and fl <= evidence
                    n = len(fl) if ok else 0
                scores.append((p.name, bool(ok), n))
            if g.type == 'SelectAll':
                picked = [p.name for p in g.plugins]
            else:
                picked = [nm for nm, ok, n in scores if ok]
                if g.type in ('SelectExactlyOne', 'SelectAtMostOne') and len(picked) > 1:
                    best = max(n for nm, ok, n in scores if ok)
                    top = [nm for nm, ok, n in scores if ok and n == best]
                    if len(top) == 1:
                        picked = top
                    else:
                        picked, unsure = None, unsure + 1
            if picked is None:
                groups.append({'name': g.name, 'selected': [], 'unsure': True})
            else:
                groups.append({'name': g.name, 'selected': picked})
        steps.append({'name': st.name, 'groups': groups})
    import datetime
    return ({'v': 1, 'source': 'scanned', 'date': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
             'steps': steps, 'flags': {}}, unsure)
```

</details>

**`resolve_unsure`**: Two options with the same file names: unpack a few files that differ, and compare them with yours. [Lines 1288 to 1370](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L1288-L1370)

<details><summary>Show all 83 lines</summary>

```python
def resolve_unsure(rec, xml, names, archive, mod_dir, extractors, per_group=6):
    """Settle "can't tell" pick-one groups by comparing the *contents* of the installed files with each
    option's files in the download (options that install the same file names with different contents,
    like XPMSSE's animation choices). Returns (new record, decided, identical, still_unsure)."""
    import copy as _copy
    from . import fomod as _fm
    rec = _copy.deepcopy(rec)
    m = _fm.parse(xml.encode('utf-8') if isinstance(xml, str) else xml)
    names = [n.replace('\\', '/') for n in names]
    prefix = fomod_prefix(names)
    have = {}
    for r, ds, fs in os.walk(mod_dir):
        for x in fs:
            full = os.path.join(r, x)
            have[norm(os.path.relpath(full, mod_dir))] = full
    jobs = []                                  # (record group, [(option, {target: source})], targets)
    for st in rec.get('steps', []):
        mst = next((x for x in m.steps if x.name.lower() == (st.get('name') or '').lower()), None)
        for g in st.get('groups', []):
            if not g.get('unsure') or mst is None:
                continue
            mg = next((x for x in mst.groups if x.name.lower() == (g.get('name') or '').lower()), None)
            if mg is None:
                continue
            cands = []
            for p in mg.plugins:
                exp = _fm.expand(p.files, names, prefix)
                if not exp:
                    continue
                present = {t: src for t, (src, tgt) in exp.items() if t in have}
                if len(present) >= max(1, 0.9 * len(exp)):
                    cands.append((p.name, present))
            if not cands:
                continue
            if len(cands) == 1:
                jobs.append((g, cands, []))
                continue
            common = set.intersection(*[set(c[1]) for c in cands])
            diff = [t for t in sorted(common) if len({c[1][t] for c in cands}) > 1][:per_group]
            jobs.append((g, cands, diff))
    srcs = sorted({c[1][t] for g, cands, diff in jobs for c in cands for t in diff})
    tmp, got = (None, {})
    if srcs and archive and os.path.exists(archive):
        tmp, got = extract_members(archive, srcs, extractors)
    decided = identical = still = 0
    try:
        for g, cands, diff in jobs:
            if len(cands) == 1:
                g['selected'], decided = [cands[0][0]], decided + 1
                g.pop('unsure', None)
                continue
            if not diff:                        # every option installs the very same files
                g['selected'], g['identical'] = [cands[0][0]], [c[0] for c in cands]
                g.pop('unsure', None)
                identical += 1
                continue
            score, same_bytes = {c[0]: 0 for c in cands}, True
            for t in diff:
                mine = _digest(have[t])
                dig = {c[0]: _digest(got.get(c[1][t], '')) if got.get(c[1][t]) else None for c in cands}
                if len({v for v in dig.values() if v}) > 1:
                    same_bytes = False
                for o, d in dig.items():
                    if d and d == mine:
                        score[o] += 1
            best = max(score.values())
            top = [o for o, v in score.items() if v == best]
            if best > 0 and len(top) == 1:
                g['selected'], decided = top, decided + 1
                g.pop('unsure', None)
            elif same_bytes and got:
                g['selected'], g['identical'] = [cands[0][0]], [c[0] for c in cands]
                g.pop('unsure', None)
                identical += 1
            else:
                still += 1
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
            io_seen('delete', tmp)
    if decided or identical:
        rec['source'] = 'resolved'
    return rec, decided, identical, still
```

</details>

**`Scanner._by_size`**: Compares file sizes first. That's quick, because the download's file list already has them. [Lines 2014 to 2035](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L2014-L2035)

```python
def _by_size(self, ctx, mod, cands):
    """Which candidate's files match the installed files' sizes (only files whose size differs between
    candidates count). Returns the option name, or None if still undecided."""
    base = os.path.join(ctx.mods_path, mod)
    score = {c['option']: 0 for c in cands}
    targets = set()
    for c in cands:
        targets.update((c.get('sizes') or {}).keys())
    for t in targets:
        per = {c['option']: (c.get('sizes') or {}).get(t) for c in cands}
        if len({v for v in per.values() if v is not None}) < 2:
            continue                         # same size in every option: no information
        try:
            have = os.path.getsize(os.path.join(base, *self.real_case(mod, t).split('/')))
        except OSError:
            continue
        for o, v in per.items():
            if v == have:
                score[o] += 1
    top = max(score.values()) if score else 0
    win = [o for o, v in score.items() if v == top]
    return win[0] if top > 0 and len(win) == 1 else None
```

**`Scanner.check_overrides`**: Your pick only counts if the game loads it. This looks for mods later in your list with the same files. [Lines 2040 to 2102](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L2040-L2102)

<details><summary>Show all 63 lines</summary>

```python
def check_overrides(self, ctx=None):
    """For each picked preference, list later mods (higher priority) that replace its files.
    Cached until a mod's files change or the mod order changes."""
    ctx = ctx or self._ctx
    order = [m for m in ctx.mods if m in ctx.enabled_mods and not m.endswith('_separator')]
    key = (tuple(order), self.walk_gen)
    if getattr(self, '_ov_key', None) == key:
        owner = self._ov_owner                 # who provides which file: reused until something changes
    else:
        owner = {}
        for i, m in enumerate(order):
            for f in self._files(ctx.mods_path, m):
                if '.' in f[f.rfind('/') + 1:] and not f.startswith('fomod/') and f != 'meta.ini':
                    owner.setdefault(f, []).append(i)
        self._ov_key, self._ov_owner = key, owner
    self._ov_order = order
    flagged = self.store.cache.get('__expected__', {})
    pos = {m: i for i, m in enumerate(order)}
    generated = {i for i, m in enumerate(order) if GENERATED.search(m)}
    fw = {}
    for kind, marks in FRAMEWORKS.items():
        hit, ends = set(), tuple('/' + mk for mk in marks)
        starts = tuple(mk for mk in marks if mk.endswith('/'))
        for f, idx in owner.items():
            if f.endswith(ends) or f.startswith(starts) or f in marks:
                hit.update(order[i] for i in idx)
        fw[kind] = sorted(hit, key=lambda m: pos[m])
    fw['Skeleton'] = fw['Animations']
    for mod, groups in self.prefs.items():
        mine = self._files(ctx.mods_path, mod)
        for g in groups:
            over, expected, winners = {}, {}, []
            for c in g['choices']:
                if c['option'] not in g['picked']:
                    continue
                for f in c['files']:
                    if f in mine and f in owner:
                        later = [j for j in owner[f] if j > pos.get(mod, 1 << 30)]
                        if not later:
                            continue
                        w = max(later)                       # highest priority wins
                        exp = w in generated or f in flagged.get(mod, ())
                        (expected if exp else over).setdefault(order[w], []).append(f)
                        if len(winners) < 25:
                            winners.append({'file': f, 'real': self.real_case(order[w], f), 'mine': mod,
                                            'mine_real': self.real_case(mod, f), 'winner': order[w],
                                            'expected': exp})
            kind = g.get('used_by')
            users = list(fw.get(kind, [])) if kind else []
            deps = {d.strip().lower() for c in g['choices'] if c['option'] in g['picked'] for d in c.get('deps', [])}
            for d in sorted(deps):
                o = ctx.origin.get(d)
                who = o if o and o.lower() != 'data' else (tr('Base game / Creation Club') if is_always_active(d) else None)
                if who and who not in users:
                    users.append(who)
            g['used_mods'] = users
            g['used_missing'] = bool(kind in FRAMEWORKS and not fw.get(kind))
            g['all_files'] = sorted({f for c in g['choices'] if c['option'] in g['picked'] for f in c['files']
                                     if f in mine})
            g['overridden'] = {m: sorted(set(fs))[:5] for m, fs in over.items()}
            g['expected'] = {m: sorted(set(fs))[:5] for m, fs in expected.items()}
            g['winners'] = winners
    return self.prefs
```

</details>

**`Scanner.copies`**: Every mod's copy of one file, in your mod order. The last one is what the game loads. [Lines 2106 to 2119](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L2106-L2119)

```python
def copies(self, f, mods_path):
    """Every enabled mod's copy of file f, lowest priority first: [{mod, real, path, hidden}].
    The last one that isn't hidden is the one that loads."""
    order = getattr(self, '_ov_order', None) or []
    owner = getattr(self, '_ov_owner', None) or {}
    out = []
    for key, hidden in ((f, False), (f + '.mohidden', True)):
        for i in owner.get(key, []):
            m = order[i]
            real = self.real_case(m, key)
            out.append({'mod': m, 'prio': i, 'real': real, 'hidden': hidden,
                        'path': os.path.join(mods_path, m, *real.split('/'))})
    out.sort(key=lambda c: (c['prio'], c['hidden']))
    return out
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py)

</details>

<details><summary><code>prefpage.py</code> (2 parts)</summary>

**`PrefPage._pref_html`**: What used to be in six columns and their tooltips: what you picked, what else there was, who reads it, and what the game loads. [Lines 184 to 223](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/prefpage.py#L184-L223)

```python
def _pref_html(self, r):
    m, e, g, st = ui(), html.escape, r['g'], r['st']
    grey = lambda x: f'<span style="color:#a9a9ad">{x}</span>'
    few = lambda xs, n=12: '<br>'.join('&nbsp;&nbsp;' + e(x) for x in xs[:n]) + (f'<br>&nbsp;&nbsp;{tr("and {n} more", n=len(xs) - n)}' if len(xs) > n else '')
    short = lambda x: e(x[:300].rstrip() + '…' if len(x) > 300 else x)
    about = {c['option']: ' '.join((c.get('desc') or '').split()) for c in g['choices']}
    out = [f'<p><b>{e(g["group"])}</b> {grey("(" + e(engine.GROUP_TYPES.get(g["gtype"], g["gtype"])) + ")")}<br>{grey(e(tr("in {mod}", mod=r["mod"])))}</p>']
    out.append(f'<p>{e(tr("A physics preset (CBPC / SMP).") if st == "physics" else " ".join(m.PREF_STYLE[st][3].split()))}</p>')

    asks = self._pref_asks(r)
    if asks:
        out.append(f'<p><b>{e(tr("Which one did you pick?"))}</b><br>{grey(e(tr("Click it. Only what the plugin remembers changes. No files are touched.")))}</p>')
        out.extend(f'<p>{"✓ " * (c["option"] in g["picked"])}<a href="pick:{i}">{e(c["option"])}</a>' + (f'<br>{grey(short(about[c["option"]]))}' if about.get(c['option']) else '') + '</p>'
                   for i, c in enumerate(g['choices']))
    else:
        out.append(tr('<p><b>You picked:</b><br>') + ('<br>'.join('&nbsp;&nbsp;' + e(o) + (f'<br>{grey(short(about[o]))}' if about.get(o) else '') for o in g['picked'])
                   or '&nbsp;&nbsp;' + (tr('nothing') if st == 'notchosen' else tr('not known yet'))) + '</p>')
    if g['how'] in ('files', 'size') and g['picked']:
        out.append(f'<p>{grey(e(tr("Nothing was saved for this mod, so this was worked out from the sizes of its files.") if g["how"] == "size" else tr("Nothing was saved for this mod, so this was worked out from its files.")))}</p>')
    others = [c['option'] for c in g['choices'] if c['option'] not in g['picked']]
    if asks:
        others = []
    if others:
        out.append(tr('<p><b>Other options:</b><br>') + few(others) + '</p>')

    if st in OVER or st == 'expected':
        by = {}
        for w in g.get('winners') or []:
            by[w['winner']] = by.get(w['winner'], 0) + 1
        if by:
            out.append(tr('<p><b>What the game loads:</b><br>') + '<br>'.join('&nbsp;&nbsp;' + e(tr('{n} file{s} from {m}', n=n, s='s' * (n != 1), m=x)) for x, n in by.items()) + '</p>')

    ub, users = g.get('used_by'), g.get('used_mods') or []
    if ub or users:
        base = m.USED_BY_STYLE.get(ub)
        out.append(tr('<p><b>Used by:</b> ') + (e(base[0]) if base else '') + (f'<br>{grey(e(base[3]))}' if base and base[3] else '') + (f'<br>{few(users, 8)}' if users else '') + '</p>')
        if g.get('used_missing'):
            out.append('<p style="color:#ff6b5e">' + e(tr('Nothing in your load order reads these files. Install {why}.', why=engine.FRAMEWORK_NEEDS.get(ub, ''))) + '</p>')
    out.append(tr('<p><b>Where it is:</b><br>page "{step}", group "{group}"</p>', step=e(g['step']), group=e(g['group'])))
    return ''.join(out)
```

**`PrefPage._pref_say`**: You say which option you picked. Only what the plugin remembers changes, and the page shows it right away. [Lines 292 to 301](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/prefpage.py#L292-L301)

```python
def _pref_say(self, r, v):
    g, rec = r['g'], self._pref_record(r['mod'])
    x = self._pref_group(rec, g)
    if x.get('selected') == [v] and not x.get('unsure'):        # it already says that
        self._p_ask = None
        return self._fill_pref_files()
    was = dict(x)
    x.clear()
    x.update(name=was.get('name') or g['group'], selected=[v], set_by_user=True, was=was)
    self._pref_keep(r, rec, x, tr('Set a choice by hand'))
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/prefpage.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
