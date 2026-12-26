# How it was made: Paths: every folder in one place

<!-- navigator -->

| ← [Built-in config editor](config-editor.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Mod checks](mod-checks.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Asking instead of guessing](#asking-instead-of-guessing) · [Moving the files](#moving-the-files) · [What went wrong first](#what-went-wrong-first) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · **Paths: every folder in one place** (you are here)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** Mod Organizer is asked for its folders, instead of guessing where they are.

## The idea

Everyone's setup is different: portable or not, downloads on another drive, several instances. A plugin that assumes a certain layout works for its author and breaks for others.

## Asking instead of guessing

Mod Organizer tells plugins where its folders are: the instance, mods, downloads, overwrite, profile and game. The tab shows those answers with an **Open** button. They're read-only here, because they belong to Mod Organizer.

The plugin's own things can be changed: where it keeps its files, the history file, and which 7-Zip, BodySlide and text editor it uses. An empty box means automatic, and shows what was found.

![The Paths tab: Mod Organizer's folders at the top, the plugin's own below](../images/paths.png)

## Moving the files

If you pick another folder, the plugin offers to move what it has. If a file with the same name is already there, it isn't overwritten. Both stay where they are, and you're told.

## What went wrong first

The first idea was one folder per instance, inside that instance. It sounded tidy, but it was undone the same day: with several instances, each would have to read every download again. Now they share one folder, and only the parts that belong to one instance carry its name.

![First a folder for each instance, now one shared folder](../images/making/paths-shared.png)

*Mock-up. Three instances are only an example.*

The plugin has also had two other names. Files from under the old names are moved over once, so nobody lost their history.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Asking instead of guessing](#asking-instead-of-guessing) | [`PatchWatch.mo2_paths`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L621-L640)<br><sub>\_\_init\_\_.py</sub> | Asks MO2 where its folders are, so any setup works. |
| [Moving the files](#moving-the-files) | [`PatchWatch.set_paths`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L720-L777)<br><sub>\_\_init\_\_.py</sub> | Moves the plugin's files to another folder. A file that's already there is never overwritten. |
| [What went wrong first](#what-went-wrong-first) | [`PatchWatch._migrate`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L205-L261)<br><sub>\_\_init\_\_.py</sub> | The plugin had other names before. This moves the files from under those names, once. |

<!-- /code -->

<!-- timeline -->

## Timeline

3 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;22,&nbsp;17:46](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2f996af?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | Folders come from Mod Organizer. The plugin's own files go in a folder inside each instance | Guessing a folder layout only works for the person who wrote it |
| [Dec&nbsp;22,&nbsp;17:55](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/8fd02c4?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | The Paths tab: every folder in one place, and you can change the plugin's own | So you can see what it uses, and fix it |
| [Dec&nbsp;22,&nbsp;17:55](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/8fd02c4?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | ⚪&nbsp;Undone | [2.1](TIMELINE.md#21-getting-the-tags-right) | The folder inside each instance, after nine minutes. All instances share one again | Otherwise each one keeps its own copy of the same information |

<!-- /timeline -->

## What isn't certain

- Mod Organizer's own folders are as sure as its answer. 7-Zip and BodySlide are looked for in the usual places, so an unusual one may not be found.
- Several instances sharing one folder is the default. It was built for one setup with five instances.

**What it's meant to do:** Work with any folder layout, without you having to set anything up.

**What to expect:** Most people never need this tab. If a tool isn't found, point to it here once.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>__init__.py</code> (3 parts)</summary>

**`PatchWatch._migrate`**: The plugin had other names before. This moves the files from under those names, once. [Lines 205 to 261](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L205-L261)

```python
def _migrate(self, data, hist, project, inst):
    """One-time move from older names (FOMOD Manager, Patch Watch): data files, history, activity log."""
    moved = []
    keep = ('cache.json', 'ignore.txt', 'backups')
    for old in engine.OLD_NAMES:
        old_data = os.path.join(os.path.dirname(data), old)
        if os.path.isdir(old_data) and os.path.normcase(old_data) != os.path.normcase(data):
            os.makedirs(data, exist_ok=True)
            for n in os.listdir(old_data):
                if n in keep or (n.startswith(('results - ', 'ui - ')) and n.endswith('.json')):
                    src, dst = os.path.join(old_data, n), os.path.join(data, n)
                    if not os.path.exists(dst):
                        shutil.move(src, dst)
                        moved.append((src, dst))
            try:
                os.rmdir(old_data)          # only removes the old folder if nothing else is left in it
            except OSError:
                pass
        for kind in ('History', 'Activity'):
            new = hist if kind == 'History' else os.path.join(project, f'{engine.KEY} Activity - {inst}.md')
            src = os.path.join(os.path.dirname(new), f'{old} {kind} - {inst}.md')
            if os.path.exists(src) and not os.path.exists(new):
                with open(src, encoding='utf-8') as f:
                    txt = f.read()
                txt = txt.replace(f'# {old} {kind}', f'# {engine.NAME} {kind}', 1)
                with open(new, 'w', encoding='utf-8') as f:
                    f.write(txt)
                os.remove(src)
                moved.append((src, new))
    # a short-lived build kept everything in <instance>\Fomod and Config Manager\: bring it back
    inst_dir = os.path.join(self._org.basePath(), engine.KEY) if self._org else ''
    if inst_dir and os.path.isdir(inst_dir) and os.path.normcase(os.path.abspath(inst_dir)) != os.path.normcase(os.path.abspath(data)):
        back = {f'results - {inst}.json': os.path.join(data, f'results - {inst}.json'),
                f'ui - {inst}.json': os.path.join(data, f'ui - {inst}.json'),
                f'History - {inst}.md': hist,
                f'Activity - {inst}.md': os.path.join(project, f'{engine.KEY} Activity - {inst}.md'),
                'cache.json': os.path.join(data, 'cache.json'),
                'ignore.txt': os.path.join(data, 'ignore.txt'),
                'backups': os.path.join(data, 'backups')}
        for n, dst in back.items():
            src = os.path.join(inst_dir, n)
            if not os.path.exists(src):
                continue
            if not os.path.exists(dst):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.move(src, dst)
                moved.append((src, dst))
            elif n in ('cache.json', 'ignore.txt') or (n.endswith('.md') and os.path.getmtime(src) <= os.path.getmtime(dst)):
                os.remove(src)                # an extra copy of a file that's still in place
            elif n.endswith('.md') or n.endswith('.json'):
                os.replace(src, dst)          # the newer copy wins
                moved.append((src, dst))
        try:
            os.rmdir(inst_dir)
        except OSError:
            pass
    return moved
```

**`PatchWatch.mo2_paths`**: Asks MO2 where its folders are, so any setup works. [Lines 621 to 640](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L621-L640)

```python
def mo2_paths(self):
    """Folders MO2 itself reports: (label, path, what it's used for)."""
    org = self._org
    out = [(tr('MO2 instance'), org.basePath(), tr('Where ModOrganizer.ini lives. Plugin settings are saved there.')),
           (tr('Mods'), org.modsPath(), tr('Scanned for installed files and saved choices (meta.ini).')),
           (tr('Downloads'), org.downloadsPath(), tr('FOMOD installers are read from here, never changed.')),
           ('Overwrite', getattr(org, 'overwritePath', lambda: os.path.join(org.basePath(), 'overwrite'))(),
            tr('Config files here are listed and editable.'))]
    try:
        out.append((tr('Profile'), org.profilePath(), tr('Active mod list and plugin list.')))
    except Exception:
        pass
    try:
        g = org.managedGame()
        out.append((tr('Game'), g.gameDirectory().absolutePath(), tr('The game folder MO2 runs.')))
        out.append((tr('Game Data'), g.dataDirectory().absolutePath(),
                    tr('Base game and Creation Club plugins are read from here.')))
    except Exception:
        pass
    return out
```

**`PatchWatch.set_paths`**: Moves the plugin's files to another folder. A file that's already there is never overwritten. [Lines 720 to 777](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L720-L777)

```python
def set_paths(self, data_setting, hist_setting, move):
    """Change where the plugin keeps its own files. '' = default. move=True carries the files over.
    Returns a list of lines describing what happened."""
    old_data, old_hist, inst = self._paths()
    saving.now()
    old_act = self._activity.path
    self._org.setPluginSetting(self.name(), 'data_folder', data_setting or '')
    self._org.setPluginSetting(self.name(), 'history_file', hist_setting or '')
    data, hist, inst = self._paths()
    act_path = os.path.join(os.path.dirname(hist), os.path.basename(old_act))
    done = []
    os.makedirs(data, exist_ok=True)
    os.makedirs(os.path.dirname(hist), exist_ok=True)
    if move:
        pairs = []
        if os.path.normcase(os.path.abspath(old_data)) != os.path.normcase(os.path.abspath(data)):
            for n in ('cache.json', 'ignore.txt', cfg_editor.FOLDER, 'patch backups', 'crash log.txt', f'results - {inst}.json', f'ui - {inst}.json',
                      f'edited files - {inst}.json', f'load orders - {inst}.json', f'locked plugins - {inst}.json', f'unavailable - {inst}.json', f'config labels - {inst}.json', f'config picks - {inst}.json', f'category changes - {inst}.json', 'plugin ties.json', f'updates - {inst}.json', f'converted plugins - {inst}.json', 'Converted plugins'):
                pairs.append((os.path.join(old_data, n), os.path.join(data, n)))
        pairs += [(old_hist, hist), (old_act, act_path)]
        for src, dst in pairs:
            if os.path.normcase(os.path.abspath(src)) == os.path.normcase(os.path.abspath(dst)):
                continue
            if os.path.exists(src) and not os.path.exists(dst):
                shutil.move(src, dst)
                done.append(tr('Moved {src} → {dst}', src=src, dst=dst))
            elif os.path.exists(src):
                done.append(tr('Kept {dst} (already there); {src} left where it was', dst=dst, src=src))
    cache = self._store.cache
    self._data_dir = data
    crashlog.set_dir(data)
    if crashcatch.path():
        crashcatch.stop(remove=True)
        crashcatch.start(data, inst)
    chosen, self._store = self._store.community.d, engine.Store(data)
    if not os.path.exists(self._store.community.path):
        self._store.community.d = chosen
        self._store.community._read()
    self._changes = patcher.Changes(data)
    if not self._store.cache:
        self._store.cache = cache            # nothing at the new place yet: keep what's in memory
    self._scanner.store = self._store
    self._results_path = os.path.join(data, f'results - {inst}.json')
    self._ui_path = os.path.join(data, f'ui - {inst}.json')
    self.edits = detect.State(os.path.join(data, f'edited files - {inst}.json'))
    self.form_log = forms.Log(data, inst)
    self.orders, self.locks = loadorder.Orders(data, inst), loadorder.Locks(data, inst)
    self.ties = ties.Ties(os.path.join(data, 'plugin ties.json'))
    self.answers = updates.Answers(data, inst)
    self._history.path = hist
    self._activity.path = act_path
    self._save_results()
    self._write_ui()
    engine.act('write', os.path.join(self._org.basePath(), 'ModOrganizer.ini'),
               f'Paths saved: data folder {data}, history {hist}')
    self._history.add(tr('Changed where the plugin keeps its files'),
                      [tr('Data folder: {old_data} → {data}', old_data=old_data, data=data), tr('History file: {old_hist} → {hist}', old_hist=old_hist, hist=hist)] + done)
    return done
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
