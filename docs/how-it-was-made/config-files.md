# How it was made: Config files

<!-- navigator -->

| ← [Preferences](preferences.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Built-in config editor](config-editor.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Which files are settings?](#which-files-are-settings) · [What does a file affect?](#what-does-a-file-affect) · [The page](#the-page) · [In use](#in-use) · [Which file is used](#which-file-is-used) · [The two tabs](#the-two-tabs) · [The small editor](#the-small-editor) · [Finding edits made in another program](#finding-edits-made-in-another-program) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · **Config files** (you are here) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** all settings files from all your mods in one list, what they belong to, and which ones you changed.

## The idea

Settings are spread over hundreds of folders, and the file name often doesn't say what it does. And if you edit one, nothing keeps track of it: a mod update can quietly put the default back.

![The Config files tab](../images/config-files.png)

## Which files are settings?

- `.ini`, `.toml`, `.yaml` and `.cfg` nearly always are.
- `.json`, `.xml` and `.txt` only in places where settings live, like `SKSE\Plugins` or `MCM`.
- A folder with more than 30 such files is treated as data (animations, for example) and left out. Without that rule, a few big mods flood the list.

## What does a file affect?

- **SKSE settings** are matched with the `.dll` of the same name.
- **MCM settings** are matched with the mod that owns the menu.
- **Distributor files** (KID, SPID and others) are read, and the plugins named in their rules are looked up. Comments are skipped, because authors often list mods there that the rule doesn't use.

![Matched by DLL name, by menu name, or by the plugins in the rules](../images/making/config-links.png)

*Mock-up. The file names are made up. The folders are the real ones.*

If two mods have the same file, both are shown: the one that wins, and the one that loses.

## The page

The first page was a table with six columns, and a second view called "Current projects" for the files you edited. Now it's one list with the files under their mod. Edited is a tag, so a click on it shows what "Current projects" did.

When you save, the plugin keeps **its own copy** of your version, outside the mod. If an update replaces the file, it sees the difference, and **Put my copy back** restores yours.

The tags above the lists filter the one in the middle. Files that probably aren't settings are hidden until you click **Other files**. Your own [labels](tags.md#labels) are there too.

## In use

If several mods have the same file, the game only reads one of them. That one has a green, glowing tag: **In use**. The others say **Replaced**. A file that only one mod has gets neither, because nearly every file would be green then.

## Which file is used

If two mods have the same settings file, the mod order decided which one you got. To get the other one, you had to move a whole mod, and every other file in it moved along. Now the list on the left shows each file that more than one mod has, with those mods under it. Click a mod, and the game uses its copy. Your mod order stays the same.

The copies that would win over it are hidden the way MO2 does it: `.mohidden` is added to the name. Nothing is deleted. The strongest copy is at the top. If you pick another one later, the copies that this list hid come back as soon as they're not in the way. Copies you hid yourself in MO2 stay hidden until you pick them. **Right-click > Go by the mod order again** takes your pick back.

- It's all or nothing. If one file can't be renamed, the others go back.
- If an update brings a hidden copy back, your choice gets the tag **Your pick**. Click it to use it again. The older hidden copy is kept with `.old1` in its name.
- Files of which the game reads every copy, such as KID rules with different names, don't belong here. They only show up if two mods have exactly the same file.

The tags and labels used to be where this list is. They're in a row above it now.

## The two tabs

Above the text are two tabs: **This mod**, and **In use** with the name of the mod the game takes the file from. Before, you had to look for the other mod in the list to see what's really in effect. You can change the text in both, and the place in the text stays the same, so you see what's different when you go back and forth. If the game already uses the file you're looking at, the second tab says so and is greyed out.

## The small editor

Most edits are one number in one file. So the file opens next to the list, and you can change it right there. It saves the same way as the [big editor](config-editor.md), with a backup of the version before it. If you go to another file with something not saved, it asks first.

## Finding edits made in another program

Notepad doesn't tell the plugin anything, and a file's date doesn't say *who* changed it. But the original is still in the download. So each settings file is compared with it:

```mermaid
flowchart LR
    A[Your file] --> B{Same as any version<br>in the download?}
    B -->|yes| C[Not edited]
    B -->|no| D{Written by Swap,<br>Merge or a patch?}
    D -->|yes| C
    D -->|no| E[Edited outside]
```

![Your file compared with every version of it in the download](../images/making/edit-detect.png)

*Mock-up. A made-up settings file.*

What made this reliable:

- **Any version counts.** A FOMOD can have five variants of the same file. Matching one of them means you picked it, not that you edited it.
- **Differences that aren't edits are ignored,** like line endings and spaces at the end of a line.
- **Checksums first.** Zip files store one for each file, and 7-Zip lists them too. Most files match right away, without unpacking anything.
- **More than 20 differing files in one mod?** Then it probably isn't from that download, and nothing is listed.
- **Files the download doesn't have** are skipped, since mods make those themselves.

On the first real mod list, it found changed files in three mods. If it's wrong about a file, **Not my edit** takes it off the list for good.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Which files are settings?](#which-files-are-settings) | [`DATA_PACK`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L2461-L2461)<br><sub>engine.py</sub> | Without this limit, a few big mods with thousands of data files would flood the list. |
|  | [`_is_config`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L2520-L2529)<br><sub>engine.py</sub> | The file type alone isn't enough: a .json only counts in places where settings live. |
| [What does a file affect?](#what-does-a-file-affect) | [`ConfigIndex._plugins_in`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L2542-L2569)<br><sub>engine.py</sub> | Reads the rules in a file and collects the plugins they name. Comments are skipped. |
|  | [`ConfigIndex.build`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L2573-L2670)<br><sub>engine.py</sub> | Lists the settings files of every mod, what each one affects, and which copy wins if two mods have it. |
| [The page](#the-page) | [`PatchWatchDialog._cfg_put_back`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L6322-L6339)<br><sub>\_\_init\_\_.py</sub> | Puts your version of the file back after a mod update replaced it. |
|  | [`Backups.set_master`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py#L276-L289)<br><sub>editor.py</sub> | Keeps your version outside the mod, so an update can't take it away. |
| [Which file is used](#which-file-is-used) | [`plan`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/whichfile.py#L51-L55)<br><sub>whichfile.py</sub> | Only the copies above the one you want are hidden, and only as long as that's needed: the ones this list hid before come back as soon as they're not in the way any more. What you hid yourself in MO2 stays hidden, unless you pick it. |
|  | [`WhichFile._use_pick`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/whichfile.py#L269-L301)<br><sub>whichfile.py</sub> | The window shows the new state at once. MO2 and the other pages follow a moment later, in the background. |
| [The two tabs](#the-two-tabs) | [`ConfigPage._cfg_tabs`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/configpage.py#L477-L494)<br><sub>configpage.py</sub> | Two tabs above the text: the file of this mod, and the one the game really uses. You can change either one. The place in the text stays the same, so that you see what's different when you go back and forth. |
| [The small editor](#the-small-editor) | [`ConfigPage._cfg_leave`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/configpage.py#L418-L434)<br><sub>configpage.py</sub> | Going to another file with unsaved changes asks first. Nothing you typed gets lost by a click. |
| [Finding edits made in another program](#finding-edits-made-in-another-program) | [`PatchWatch.not_my_edit`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L1096-L1107)<br><sub>\_\_init\_\_.py</sub> | Takes a wrongly found file off the list, and remembers that for later scans. |
|  | [`MANY`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/detect.py#L23-L23)<br><sub>detect.py</sub> | This many differing files usually means another download, not a lot of editing. |
|  | [`plain`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/detect.py#L45-L47)<br><sub>detect.py</sub> | Leaves out differences that aren't edits, like line endings. |
|  | [`list_archive`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/detect.py#L61-L89)<br><sub>detect.py</sub> | Reads the checksums a download already has, so most files are compared without unpacking. |
|  | [`find`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/detect.py#L219-L295)<br><sub>detect.py</sub> | Finds settings files you edited in another program, by comparing them with the mod's download. |
|  | [`_compare`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/detect.py#L300-L324)<br><sub>detect.py</sub> | Is your file the same as any version in the download? Then you picked it, and didn't edit it. |

<!-- /code -->

<!-- timeline -->

## Timeline

12 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;22,&nbsp;15:20 | 🟢&nbsp;New | [2.0](TIMELINE.md#20-its-own-installer) | All settings files in one list, linked to the mods they affect | Settings are spread over hundreds of folders |
| [Dec&nbsp;22,&nbsp;20:32](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2e7b149) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | Selecting a conflict highlights the other mod, and one click goes to the winning file | The two copies can be far apart in the list |
| [Dec&nbsp;23,&nbsp;13:24](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/bc6dbaf?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Current projects: only the files you edited, from all mods | Those are the ones you come back to |
| [Dec&nbsp;23,&nbsp;13:32](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/84b89f6?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Your copy of every edited file is always kept | A mod update can replace your file without a word |
| [Dec&nbsp;23,&nbsp;13:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/5f56fa6?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | The file names get their own panel, with edited files at the top | Long names were cut off |
| [Dec&nbsp;23,&nbsp;13:51](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/10e43aa) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Smaller sideways steps, and it stops at the end of the text | It scrolled too far |
| [Dec&nbsp;23,&nbsp;17:25](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/192825b?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Edits made in other programs are found by comparing with the download. Not my edit | Not everyone edits in this window |
| [Dec&nbsp;25,&nbsp;07:31](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/dbaa337) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | New Config files page: one list, your own labels, and an editor next to it. Edited is a tag instead of Current projects | Six columns, and a second view for the same files |
| [Dec&nbsp;25,&nbsp;17:12](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/6da70e9) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A green tag for the file the game uses | Replaced only said which ones it does not use |
| [Dec&nbsp;25,&nbsp;17:12](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/6da70e9) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Two tabs above the text: this mod, and the one in use | To see and change what is really in effect without searching for it |
| [Dec&nbsp;25,&nbsp;22:17](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/de5f353?short_path=bebd67a#diff-bebd67a6784e7530b53182b3d018d517f3f8d7419d5becc06a043dbdbe3134bc) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A list of the files that more than one mod has. Click a mod to use its copy | You had to move the whole mod to get one file from it |
| [Dec&nbsp;25,&nbsp;22:17](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/de5f353?short_path=bebd67a#diff-bebd67a6784e7530b53182b3d018d517f3f8d7419d5becc06a043dbdbe3134bc) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The tags and labels are in a row above the lists | That list took their place |

<!-- /timeline -->

## What isn't certain

- A hidden file is not in the mod as far as an installer can tell. If an option consists of only that file, the plugin can think you didn't pick it.

- "Edited outside" means the file differs from the download. It doesn't prove that *you* changed it: a tool or the game could have.
- It needs the original download. Without it, outside edits can't be found.
- Links to mods are made by name, so an unusual file name can have no link.

**What it's meant to do:** Gather your settings and your edits in one place, and make sure an update can't lose them.

**What to expect:** Edits made in the plugin are always listed. Most outside edits are found by the next scan. For a wrong one, use **Not my edit**.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>__init__.py</code> (2 parts)</summary>

**`PatchWatch.not_my_edit`**: Takes a wrongly found file off the list, and remembers that for later scans. [Lines 1096 to 1107](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L1096-L1107)

```python
def not_my_edit(self, rows):
    """Take files the scan found off the list for good. The files in the mods stay as they are."""
    from . import memory
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    for r in rows:
        folder = cfg_editor.Backups(self._data_dir, r['mod'], r['rel']).dir
        if os.path.isdir(folder):
            memory._Copies(folder).remove()
        self.edits.not_mine[detect.key(r['mod'], r['rel'])] = {'mod': r['mod'], 'rel': r['rel'], 'time': now}
    self.edits.save()
    self._history.add(tr('Not your edit'), [f'{r["mod"]}: {r["rel"]}' for r in rows])
    self.refresh_edited([r['mod'] for r in rows])
```

**`PatchWatchDialog._cfg_put_back`**: Puts your version of the file back after a mod update replaced it. [Lines 6322 to 6339](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L6322-L6339)

```python
def _cfg_put_back(self, rows):
    rows = [r for r in rows if self._cfg_state.get(os.path.normcase(r['path'])) in ('changed', 'missing')]
    done, bad = [], []
    for r in rows:
        try:
            cfg_editor.Backups(self.p._data_dir, r['mod'], r['rel']).put_back(r['path'])
            done.append(f'{r["mod"]}: {r["rel"]}')
        except OSError as e:
            bad.append(f'{r["mod"]}: {r["rel"]} ({e.strerror or e})')
    if done:
        self.p._history.add(tr('Put your copy of a config file back'), done)
    self._fill_configs()
    if bad:
        QMessageBox.warning(self, tr('Put my copy back'), tr('Couldn\'t replace:\n\n') + '\n'.join(bad)
                            + tr('\n\nYour copies are still kept.'))
    elif done:
        self.status.setText(tr('Put back: {done}', done=done[0].split(": ", 1)[1]) + (tr(' and {n} more', n=len(done) - 1) if len(done) > 1
                                                                         else '') + tr('. Your copy is still kept.'))
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py)

</details>

<details><summary><code>configpage.py</code> (2 parts)</summary>

**`ConfigPage._cfg_leave`**: Going to another file with unsaved changes asks first. Nothing you typed gets lost by a click. [Lines 418 to 434](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/configpage.py#L418-L434)

```python
def _cfg_leave(self):
    """True: you can go on. False: stay with this file."""
    if not self._cfg_dirty():
        return True
    name = self._cfile['r']['rel'].split('/')[-1]
    box = QMessageBox(QMessageBox.Icon.Question, tr('Config files'), tr('You changed {name}, but didn\'t save it.', name=name), parent=self)
    yes = box.addButton(tr('Save'), QMessageBox.ButtonRole.AcceptRole)
    no = box.addButton(tr('Don\'t save'), QMessageBox.ButtonRole.DestructiveRole)
    box.addButton(QMessageBox.StandardButton.Cancel)
    box.setDefaultButton(yes)
    box.exec()
    if box.clickedButton() is yes:
        return self._cfg_save(refill=False)
    if box.clickedButton() is no:
        self.cf_ed.document().setModified(False)
        return True
    return False
```

**`ConfigPage._cfg_tabs`**: Two tabs above the text: the file of this mod, and the one the game really uses. You can change either one. The place in the text stays the same, so that you see what's different when you go back and forth. [Lines 477 to 494](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/configpage.py#L477-L494)

```python
def _cfg_tabs(self):
    r, b = self._cfg_current(), self.cf_tabs
    used = self._cfg_used(r)
    b.setVisible(r is not None)
    b.blockSignals(True)
    if r is None or r['path'] != self._cfg_seen:        # another file: begin with its own text
        b.setCurrentIndex(0)
    self._cfg_seen = r['path'] if r else None
    if r is not None:
        b.setTabText(0, tr('This mod').replace('&', '&&'))
        b.setTabToolTip(0, tags.small(tr('The file from {mod}', mod=r['mod'])))
        b.setTabEnabled(1, used is not None)
        if used is None:
            b.setCurrentIndex(0)
        b.setTabText(1, (tr('✓ In use: {mod}', mod=used['mod']) if used else tr('✓ In use: this one')).replace('&', '&&'))
        b.setTabToolTip(1, tags.small(tr('The game uses the copy from {mod}. This is the one to change.', mod=used['mod']) if used else tr('The game uses the file of this mod.')))
        b.setTabTextColor(1, QColor('#6fd083') if b.currentIndex() == 0 else QColor())      # green can't be read on the colour of the open tab
    b.blockSignals(False)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/configpage.py)

</details>

<details><summary><code>detect.py</code> (5 parts)</summary>

**`MANY`**: This many differing files usually means another download, not a lot of editing. [Lines 23 to 23](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/detect.py#L23-L23)

```python
MANY = 20                # more edited files than this in one mod: it's not from this download, so nothing is listed
```

**`plain`**: Leaves out differences that aren't edits, like line endings. [Lines 45 to 47](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/detect.py#L45-L47)

```python
def plain(raw):
    """The text without what isn't an edit: line endings, spaces at the end of a line, empty lines at the end."""
    return '\n'.join(x.rstrip() for x in decode(raw)[0].split('\n')).strip()
```

**`list_archive`**: Reads the checksums a download already has, so most files are compared without unpacking. [Lines 61 to 89](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/detect.py#L61-L89)

```python
def list_archive(path, extractors):
    """{file in the archive: (size, checksum or None)}, or None if it can't be read."""
    if path.lower().endswith('.zip'):
        try:
            with zipfile.ZipFile(path) as z:
                return {i.filename: (i.file_size, i.CRC) for i in z.infolist() if not i.is_dir()}
        except Exception:
            pass
    for kind, exe in extractors:
        try:
            if kind == 'tar':
                r = engine._run([exe, '-tvf', path])
                got = {n: (s, None) for n, s in engine._parse_tar_v(r.stdout.decode('utf-8', 'replace')).items()
                       if not n.endswith('/')}
            else:
                r = engine._run([exe, 'l', '-slt', '-ba', '-sccUTF-8', path])
                got, cur, size = {}, None, 0
                for line in r.stdout.decode('utf-8', 'replace').splitlines():
                    if line.startswith('Path = '):
                        cur, size = line[7:], 0
                    elif line.startswith('Size = '):
                        size = int(line[7:] or 0)
                    elif line.startswith('CRC = ') and cur is not None:
                        got[cur] = (size, int(line[6:], 16) if line[6:].strip() else None)
            if r.returncode == 0 and got:
                return got
        except Exception:
            continue
    return None
```

**`find`**: Finds settings files you edited in another program, by comparing them with the mod's download. [Lines 219 to 295](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/detect.py#L219-L295)

<details><summary>Show all 77 lines</summary>

```python
def find(ctx, rows, scanner, changes, state, tracked):
    """(background thread) Compare what's new or changed since last time.
    tracked(row) -> 'yours' (leave it alone), 'found' (found before, compare again) or None.
    -> {'found': [...], 'seen': {...}, 'many': [(mod, how many)], 'errors': [...]}"""
    out = {'found': [], 'seen': {}, 'many': [], 'errors': [], 'checked': 0}
    by = {}
    for r in rows:
        if r['mod'] != 'Overwrite' and r['path'].lower().endswith(engine.CONFIG_EXTS):
            by.setdefault(r['mod'], []).append(r)
    metas = {m: engine.read_meta(os.path.join(ctx.mods_path, m))['general'] for m in ctx.mods if not m.endswith('_separator')}
    first = lambda g: os.path.basename(g.get('installationFile', '').strip().strip('"').replace('\\', '/'))
    others = None
    todo = []
    for mod, rs in by.items():
        arch = scanner._archive_for(ctx, {'general': metas.get(mod, {})})
        if not arch:
            continue
        need = []
        for r in rs:
            k = key(mod, r['rel'])
            if k in state.not_mine:
                continue
            try:
                sig = _sig(r['path'], arch)
            except OSError:
                continue
            if state.seen.get(k) != sig and sig[0] <= MAX_SIZE:
                need.append((r, k, sig))
        if need:
            todo.append((mod, arch, need))
    for n, (mod, arch, need) in enumerate(todo):
        aside.turn()
        scanner.progress = (n, len(todo), tr('Looking for edited config files'), mod)
        try:
            left, seen, edits = [], {}, []
            for r, k, sig in need:
                if tracked(r) == 'yours':
                    continue
                seen[k] = sig
                rel = engine.norm(r['rel'])
                if _written(changes, mod, rel, r['path']):
                    continue
                with open(r['path'], 'rb') as f:
                    left.append((r, rel, f.read()))
            out['checked'] += len(left)
            more = [(c.get('new_record') or {}).get('archive') for c in changes.list(mod) if not c.get('reverted')]
            more = [os.path.join(ctx.downloads_path, a) for a in dict.fromkeys(more) if a]
            queue, closest = [arch], {}
            while left and queue is not None:
                for path in queue:
                    if not left or not os.path.isfile(path):
                        continue
                    a = _Archive(path, scanner.extractors, scanner.index_archive(path).get('xml'))
                    if a.files is None:
                        if path == arch:
                            raise OSError(tr("{path} can't be read", path=os.path.basename(path)))
                        continue
                    left = _compare(a, left, closest)
                if more is None:
                    queue = None
                else:                                   # not settled: anything else that went into this mod?
                    if others is None and left:
                        others = _other_downloads(ctx.downloads_path, {first(g).lower() for g in metas.values()})
                    mid = str(metas.get(mod, {}).get('modid', '')).strip().strip('"')
                    queue, more = [p for p in more if p != arch] + (others or {}).get(mid, []), None
            for r, rel, raw in left:
                if r['path'] in closest:
                    _, orig, member, path = closest[r['path']]
                    edits.append({'row': r, 'original': orig, 'member': member, 'archive': path})
            if len(edits) > MANY:
                out['many'].append((mod, len(edits)))
            else:
                out['found'] += edits
            out['seen'].update(seen)
        except Exception as e:
            out['errors'].append(f'{mod}: {e}')
    return out
```

</details>

**`_compare`**: Is your file the same as any version in the download? Then you picked it, and didn't edit it. [Lines 300 to 324](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/detect.py#L300-L324)

```python
def _compare(a, left, closest):
    """The ones that aren't in this download as they are. closest: path -> the version in there that's most like it."""
    rest, want = [], set()
    for r, rel, raw in left:
        named = set(a.same_name(rel)) | set(a.places(rel))
        crc = zlib.crc32(raw)
        if any(a.files[n] == (len(raw), crc) for n in named):
            continue
        rest.append((r, rel, raw, named))
        want |= named
    got = a.read(sorted(want))
    out = []
    for r, rel, raw, named in rest:
        text = plain(raw)
        if any(n in got and (got[n] == raw or plain(got[n]) == text) for n in named):
            continue
        mine = Counter(text.split('\n'))
        for n in a.places(rel):
            if n in got and len(got[n]) <= MAX_SIZE:
                theirs = Counter(plain(got[n]).split('\n'))
                like = 2 * sum((theirs & mine).values()) / max(1, sum(theirs.values()) + sum(mine.values()))
                if r['path'] not in closest or like > closest[r['path']][0]:
                    closest[r['path']] = (like, got[n], n, a.path)
        out.append((r, rel, raw))
    return out
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/detect.py)

</details>

<details><summary><code>editor.py</code> (1 part)</summary>

**`Backups.set_master`**: Keeps your version outside the mod, so an update can't take it away. [Lines 276 to 289](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py#L276-L289)

```python
def set_master(self, path, mod, rel, when=None, external=None, found=None):
    """Make the file as it is now your copy. A copy it replaces goes to the history first if it isn't there yet.
    found: the download it was compared with, when the scan found the edit."""
    os.makedirs(self.dir, exist_ok=True)
    if os.path.isfile(self.master_path) and not filecmp.cmp(self.master_path, path, shallow=False):
        kept = [os.path.join(self.dir, e['file']) for e in self.index()]
        if not any(os.path.isfile(p) and filecmp.cmp(p, self.master_path, shallow=False) for p in kept):
            self.add(self.master_path, 'your copy until now')
    tmp = self.master_path + '.tmp'
    shutil.copyfile(path, tmp)
    os.replace(tmp, self.master_path)
    self._save_info({'time': when or datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'mod': mod, 'rel': rel,
                     'external': external, 'found': found})
    engine.act('write', self.master_path, f'Kept your copy of {mod}: {rel}')
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py)

</details>

<details><summary><code>engine.py</code> (4 parts)</summary>

**`DATA_PACK`**: Without this limit, a few big mods with thousands of data files would flood the list. [Lines 2461 to 2461](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L2461-L2461)

```python
DATA_PACK = 30          # a folder with more json/xml/txt files than this is data (animations etc.), not settings
```

**`_is_config`**: The file type alone isn't enough: a .json only counts in places where settings live. [Lines 2520 to 2529](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L2520-L2529)

```python
def _is_config(rel):
    r = rel.lower()
    name = r.split('/')[-1]
    if r.startswith('fomod/') or name.startswith(SKIP_NAMES) or not name.endswith(CONFIG_EXTS):
        return False
    if name.endswith(ALWAYS_CONFIG):
        return True
    # json / txt / xml: only where configs live (not docs, not animation/data packs)
    return r.startswith(('skse/', 'interface/', 'mcm/', 'seq/', 'nemesis_engine/mod/', 'configs/', 'config/')) \
        or 'config' in name or 'settings' in name or name.endswith('.jslot')
```

**`ConfigIndex._plugins_in`**: Reads the rules in a file and collects the plugins they name. Comments are skipped. [Lines 2542 to 2569](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L2542-L2569)

```python
def _plugins_in(self, path):
    try:
        mt = os.path.getmtime(path)
    except OSError:
        return []
    c = self._refs.get(path)
    if c and c[0] == mt:
        return c[1]
    found = []
    try:
        with open(path, 'rb') as f:
            txt = f.read(400_000).decode('utf-8', 'replace')
        seen_ = set()
        for line in txt.splitlines():
            ls = line.strip()
            if not ls or ls[0] in ';#':
                continue                     # comments often list mods as "Name [plugin.esp]"
            for tok in PLUGIN_SPLIT.split(ls):
                n = tok.strip().strip("'").strip()
                nl = n.lower()
                if nl.endswith(PLUGIN_EXTS) and 4 < len(n) <= 80 and '/' not in n and '\\' not in n \
                        and nl not in seen_ and nl not in BASE_PLUGINS:
                    seen_.add(nl)
                    found.append(n)
    except Exception:
        pass
    self._refs[path] = (mt, found)
    return found
```

**`ConfigIndex.build`**: Lists the settings files of every mod, what each one affects, and which copy wins if two mods have it. [Lines 2573 to 2670](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L2573-L2670)

<details><summary>Show all 98 lines</summary>

```python
def build(self, ctx, scanner, overwrite_path=None):
    t0 = time.perf_counter()
    order = [m for m in ctx.mods if m in ctx.enabled_mods and not m.endswith('_separator')]
    pos = {m: i for i, m in enumerate(order)}
    files = {m: scanner._files(ctx.mods_path, m) for m in order}
    cases = {m: scanner._cases.get(m, {}) for m in order}
    if overwrite_path and os.path.isdir(overwrite_path):
        s, case = set(), {}
        for r, ds, fs in walk(overwrite_path):
            for x in fs:
                rel = r + x
                s.add(norm(rel))
                case[norm(rel)] = rel
        files['Overwrite'] = s
        cases['Overwrite'] = case
        pos['Overwrite'] = len(order)
    dll, mcm, owner, cfg = {}, {}, {}, {}

    def tree_key(f):
        parts = f.split('/')
        return '/'.join(parts[:3]) if len(parts) > 3 else (f.rsplit('/', 1)[0] if '/' in f else '')

    def exempt(f):
        name = f.split('/')[-1]
        return DISTRIBUTOR.search(name) or f.startswith('mcm/settings/') or \
            (f.startswith('skse/plugins/') and f.count('/') == 2)

    def of(fs):
        """(settings files, dlls, menus) of one mod. A folder with lots of config-looking files is data: animations, NPCs…"""
        out, cnt = [f for f in fs if f.endswith(CONFIG_EXTS) and _is_config(f)], {}
        for f in out:
            if not exempt(f):
                cnt[tree_key(f)] = cnt.get(tree_key(f), 0) + 1
        return ([f for f in out if exempt(f) or cnt.get(tree_key(f), 0) <= DATA_PACK],
                [f.split('/')[-1][:-4] for f in fs if f.startswith('skse/plugins/') and f.endswith('.dll') and f.count('/') == 2],
                list(dict.fromkeys(f.split('/')[2] for f in fs if f.startswith('mcm/config/') and f.count('/') >= 3)),
                [f[:-9] for f in fs if f.endswith('.mohidden') and f[:-9] not in fs and f[:-9].endswith(CONFIG_EXTS) and _is_config(f[:-9])])
    looked, away = 0, {}
    for m, fs in files.items():
        if self._of.get(m, (None,))[0] is not fs:           # the list of files is made again when something in the mod changed
            self._of[m] = fs, of(fs)
            looked += len(fs)
        cfg[m], dlls, menus, away[m] = self._of[m][1]
        if m != 'Overwrite':
            dll.update(dict.fromkeys(dlls, m))
            for x in menus:
                mcm.setdefault(x, m)
    for m, fs in cfg.items():
        for f in fs:
            owner.setdefault(f, []).append(m)
    origin = {k.lower(): v for k, v in ctx.origin.items()}
    out, hidden = [], []
    for m, fs in cfg.items():
        base = overwrite_path if m == 'Overwrite' else os.path.join(ctx.mods_path, m)
        gone = set(away[m])
        for f in sorted(gone.union(fs)):
            real = cases.get(m, {}).get(f, f) if f not in gone else cases.get(m, {}).get(f + '.mohidden', f + '.mohidden')[:-9]
            parts = real.split('/')
            name = parts[-1]
            stem = name.rsplit('.', 1)[0]
            aff = []                                  # (mod, why)
            if f.startswith('skse/plugins/'):
                key = (parts[2] if len(parts) > 3 else stem).lower()
                tgt = dll.get(key) or dll.get(stem.lower())
                if tgt:
                    aff.append((tgt, tr("settings for {tgt}'s {key}.dll", tgt=tgt, key=key)))
            if f.startswith('mcm/settings/'):
                tgt = mcm.get(stem.lower())
                if tgt:
                    aff.append((tgt, tr('MCM settings for {tgt}', tgt=tgt)))
            missing = []
            if DISTRIBUTOR.search(name):
                full = os.path.join(base, *parts) + '.mohidden' * (f in gone)
                for pl in self._plugins_in(full):
                    tgt = origin.get(pl.lower())
                    if tgt and tgt not in [a for a, _ in aff]:
                        aff.append((tgt, tr('names {pl}', pl=pl)))
                    elif not tgt:
                        missing.append(pl)
            others = [o for o in owner.get(f, []) if o != m]
            win = max(owner.get(f, [m]), key=lambda x: pos.get(x, -1))
            aff = [(a, w) for a, w in aff if a != m]

            def path_in(o):
                b = overwrite_path if o == 'Overwrite' else os.path.join(ctx.mods_path, o)
                return os.path.join(b, *cases.get(o, {}).get(f, real).split('/'))
            conflict = None
            if others and f not in gone:
                conflict = ({'wins': True, 'over': [(o, path_in(o)) for o in others]} if win == m else
                            {'wins': False, 'to': (win, path_in(win))})
            folder = '/'.join(parts[:-1])
            (hidden if f in gone else out).append({'mod': m, 'rel': real, 'name': parts[-1], 'at': pos[m], 'hidden': f in gone, 'location': folder + '/' if folder else tr('(mod root)'),
                        'path': os.path.join(base, *parts), 'affects': aff, 'not_installed': missing,
                        'section': config_section(real), 'type': config_type(real, files.get(m, ())),
                        'conflict': conflict, 'wins': win == m and f not in gone, 'overridden_by': None if win == m else win})
    self.hidden = hidden
    act('read', ctx.mods_path, f'Config files: looked through {looked} files ({sum(map(len, files.values())) - looked} remembered). Took {time.perf_counter() - t0:.1f} s')
    return out
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py)

</details>

<details><summary><code>whichfile.py</code> (2 parts)</summary>

**`plan`**: Only the copies above the one you want are hidden, and only as long as that's needed: the ones this list hid before come back as soon as they're not in the way any more. What you hid yourself in MO2 stays hidden, unless you pick it. [Lines 51 to 55](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/whichfile.py#L51-L55)

```python
def plan(copies, want, mine):
    """want: the row to use. mine: the mods whose copy was hidden by this list. -> ([rows to show], [rows to hide])"""
    at = next(i for i, r in enumerate(copies) if r is want)
    return ([r for i, r in enumerate(copies) if r.get('hidden') and (i == at or i < at and r['mod'] in mine)],
            [r for r in copies[at + 1:] if not r.get('hidden')])
```

**`WhichFile._use_pick`**: The window shows the new state at once. MO2 and the other pages follow a moment later, in the background. [Lines 269 to 301](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/whichfile.py#L269-L301)

```python
def _use_pick(self, r, back=False):
    """The game uses this copy from now on. back: the one your mod order says, and nothing is hidden for it any more."""
    k = key(r)
    copies, L = self._uses.get(k) or (), self._use_picks()
    want = next((x for x in copies if x['path'] == r['path']), None)
    if want is None or not self._cfg_leave():
        return self._use_follow()
    mine = set((L.of.get(k) or {}).get('hid', []))
    show, hide = plan(copies, want, mine)
    if back:
        show, hide = [x for x in copies if x.get('hidden') and x['mod'] in mine], []
    try:
        rename(show, hide)
    except OSError as e:
        QMessageBox.warning(self, tr('Config files'), tr('It couldn\'t be changed. Nothing is different.\n\n{e}', e=e))
        return self._use_follow()
    shown = {x['path'] for x in show}
    new = settle([{**x, 'hidden': x['path'] not in shown and (bool(x.get('hidden')) or x in hide)} for x in copies])
    win = winner(new)
    hid = [x['mod'] for x in new if x['hidden'] and (x['mod'] in mine or any(x['path'] == y['path'] for y in hide))]
    if hid:
        L.of[k] = {'mod': win['mod'], 'hid': hid}
    else:
        L.of.pop(k, None)
    try:
        L.save()
    except OSError as e:
        QMessageBox.warning(self, tr('Config files'), tr('It couldn\'t be saved: {e}', e=e))
    self.p.config_moved(k, new, {x['mod'] for x in show + hide})
    self.p._history.add(tr('Picked which settings file is used'), [tr('{file}: the copy from {mod}', file=win['name'], mod=win['mod'])]
                        + [tr('Hidden: the copy from {mod}', mod=x['mod']) for x in hide] + [tr('Back: the copy from {mod}', mod=x['mod']) for x in show])
    self._use_show(win)
    QTimer.singleShot(0, self._use_tell)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/whichfile.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
