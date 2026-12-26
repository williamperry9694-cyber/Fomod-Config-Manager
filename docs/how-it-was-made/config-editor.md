# How it was made: Built-in config editor

<!-- navigator -->

| ← [Config files](config-files.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Paths: every folder in one place](paths.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Every version is an ordinary file](#every-version-is-an-ordinary-file) · [Saving safely](#saving-safely) · [Show original](#show-original) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · **Built-in config editor** (you are here) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** a small editor that never saves without keeping what was there before.

## The idea

Editing a setting is easy. Getting back to how it was, two weeks later, isn't. So the editor was built around its history, not the other way round.

![The editor: original, yours, and history](../images/config-editor.png)

*The finished editor, with two changed lines.*

## Every version is an ordinary file

Before the first save, the original is copied. Every save after that adds another version. They're plain files with a date as their name, in a folder called `Config Changes`:

```
Config Changes\<mod>\<file>\
    2026-12-23 14-05-10.ini        an older version
    2026-12-23 14-20-31.ini        a newer one
    your copy - Instance 1.ini     your latest version
```

You can open them with any program, even without the plugin. If you delete one by hand, it leaves the history. Put it back, and it's listed again. The folder *is* the history, so the two can't disagree.

## Saving safely

- **JSON and TOML are checked before saving,** because one missing comma can make a mod ignore the whole file.
- **The file's text encoding and line endings are kept.** Some mods can't read a file if those change.
- **Restoring is a save too,** so you can undo it.

## Show original

The original is on the left, yours is in the middle, and the history is on the right. The changes show up in the original as you type.

- **Where the texts differ** is worked out with a standard line comparison. The parts at the top and bottom that are the same are skipped first, so typing stays quick in long files.
- **Your new value is written behind the old line,** so you see both without comparing two places.
- **The panes scroll together,** also when you added or removed lines.

![First yours, original, history. Now original, yours, history](../images/making/editor-layout.png)

*Mock-up. Drawn from the two real versions of the window, with a made-up file.*

Yours was on the left at first. Having it in the middle makes the order natural: before, now, history.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Every version is an ordinary file](#every-version-is-an-ordinary-file) | [`UPDATE`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py#L156-L156)<br><sub>editor.py</sub> | The history of one file: ordinary files with a date as their name. The folder is the history. |
| [Saving safely](#saving-safely) | [`write_text`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py#L30-L35)<br><sub>editor.py</sub> | Writes the file with the same encoding and line endings it had. Some mods need that. |
|  | [`validate`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py#L40-L54)<br><sub>editor.py</sub> | Checks JSON and TOML before saving. One missing comma can make a mod ignore the whole file. |
|  | [`save_file`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py#L493-L521)<br><sub>editor.py</sub> | Keeps the version from before, then saves. |
|  | [`EditorDialog._restore`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py#L970-L989)<br><sub>editor.py</sub> | Going back to an old version is a save too, so you can undo that as well. |
| [Show original](#show-original) | [`line_changes`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py#L408-L422)<br><sub>editor.py</sub> | Finds which lines differ. Equal parts at the top and bottom are skipped, so typing stays quick. |
|  | [`OriginalView`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py#L441-L466)<br><sub>editor.py</sub> | The original, with your new value written behind each line you changed. |

<!-- /code -->

<!-- timeline -->

## Timeline

4 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;22,&nbsp;15:20 | 🟢&nbsp;New | [2.0](TIMELINE.md#20-its-own-installer) | An editor that backs up before every save, with history and compare | Editing is easy, getting back isn't |
| [Dec&nbsp;23,&nbsp;17:00](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/4add82f?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | The history is an ordinary folder, "Config Changes". A trash can deletes one version | So the folder and the list can't disagree |
| [Dec&nbsp;23,&nbsp;17:14](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/f9426af?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Show original, with your changes shown in it as you type | So you see what you replaced without looking it up |
| [Dec&nbsp;23,&nbsp;17:28](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/f525ff0?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Yours moves to the middle: original, yours, history | It follows the order in which things happened |

<!-- /timeline -->

## What isn't certain

- The check covers how JSON and TOML are written, not whether a value makes sense to the mod. Other file types aren't checked.
- If a file was edited before the plugin first saw it, its "original" is that edited version, unless the scan found the real one in the download.

**What it's meant to do:** Let you try settings without being afraid of losing the old ones.

**What to expect:** Any version you saved here can be put back. Whether a setting does what you hoped still has to be tried in the game.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>editor.py</code> (7 parts)</summary>

**`write_text`**: Writes the file with the same encoding and line endings it had. Some mods need that. [Lines 30 to 35](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py#L30-L35)

```python
def write_text(path, text, enc, nl):
    data = text.replace('\n', nl)
    tmp = path + '.fmtmp'
    with open(tmp, 'w', encoding=enc, newline='') as f:
        f.write(data)
    os.replace(tmp, path)
```

**`validate`**: Checks JSON and TOML before saving. One missing comma can make a mod ignore the whole file. [Lines 40 to 54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py#L40-L54)

```python
def validate(path, text):
    """-> None if fine, else a message."""
    p = path.lower()
    try:
        if p.endswith('.json'):
            json.loads(text)
        elif p.endswith('.toml'):
            try:
                import tomllib
            except ImportError:
                return None
            tomllib.loads(text)
    except Exception as e:
        return f'{e}'
    return None
```

**`UPDATE`**: The history of one file: ordinary files with a date as their name. The folder is the history. [Lines 156 to 156](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py#L156-L156)

```python
UPDATE = 'from the update'                              # how the note of such a version starts
```

**`line_changes`**: Finds which lines differ. Equal parts at the top and bottom are skipped, so typing stays quick. [Lines 408 to 422](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py#L408-L422)

```python
def line_changes(old, new):
    """[(tag, i1, i2, j1, j2)] between two lists of lines, like difflib. The same lines at the start and end are skipped
    first, so typing in a long file stays quick."""
    a, n = 0, min(len(old), len(new))
    while a < n and old[a] == new[a]:
        a += 1
    b = 0
    while b < n - a and old[-1 - b] == new[-1 - b]:
        b += 1
    mid = difflib.SequenceMatcher(None, old[a:len(old) - b], new[a:len(new) - b], autojunk=len(old) > 3000)
    out = [('equal', 0, a, 0, a)] if a else []
    out += [(t, i1 + a, i2 + a, j1 + a, j2 + a) for t, i1, i2, j1, j2 in mid.get_opcodes()]
    if b:
        out.append(('equal', len(old) - b, len(old), len(new) - b, len(new)))
    return out
```

**`OriginalView`**: The original, with your new value written behind each line you changed. [Lines 441 to 466](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py#L441-L466)

```python
class OriginalView(CodeEdit):
    """The original file, read-only. What you change in the editor is written behind the line it replaces."""

    def __init__(self):
        super().__init__()
        self.setReadOnly(True)
        self.notes = {}                                 # line number: (text, colour)

    def paintEvent(self, ev):
        super().paintEvent(ev)
        p = QPainter(self.viewport())
        p.setFont(self.font())
        fm, off = self.fontMetrics(), self.contentOffset()
        block = self.firstVisibleBlock()
        while block.isValid():
            r = self.blockBoundingGeometry(block).translated(off)
            if r.top() > ev.rect().bottom():
                break
            note = self.notes.get(block.blockNumber())
            if note:
                line = block.layout().lineAt(0)
                x = r.left() + (line.x() + line.naturalTextWidth() if line.isValid() else 0) + 22
                p.setPen(QColor(note[1]))
                p.drawText(int(x), int(r.top()) + fm.ascent(), note[0])
            block = block.next()
        p.end()
```

**`save_file`**: Keeps the version from before, then saves. [Lines 493 to 521](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py#L493-L521)

```python
def save_file(parent, path, mod, rel, bk, opened, new, enc, nl, history=None):
    """Both editors save through this. False: you changed your mind."""
    err = validate(path, new)
    if err and QMessageBox.warning(
            parent, tr('Config editor'), tr('This file has a syntax error:\n\n{err}\n\nThe mod may fail to read it. Save anyway?', err=err), QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Cancel
    ) != QMessageBox.StandardButton.Save:
        return False
    try:
        current, _, _ = read_text(path)
    except Exception:
        current = opened
    keep = True
    if current != opened:
        yes, keep = backups.question(parent, tr('Config editor'), tr('This file was changed by something else since you opened it.\nSave anyway?'),
                                     tr('↩ You can undo this. The version that\'s there now is backed up first.'))
        if not yes:
            return False
    first = not bk.index() and bk.master() is None
    added, removed = diff_counts(current, new)
    if keep:
        bk.add(path, 'original (first backup)' if first else 'before your edit', added, removed)
    write_text(path, new, enc, nl)
    bk.set_master(path, mod, rel)
    engine.act('save', path, f'Saved in the config editor (+{added} −{removed} lines)')
    if history:
        history.add(tr('Edited config: {mod} · {rel}', mod=mod, rel=rel),
                    [tr('+{added} −{removed} lines', added=added, removed=removed),
                     tr('Backup of the previous version: {dir}', dir=bk.dir) if keep else tr('No backup, as you chose')])
    return True
```

**`EditorDialog._restore`**: Going back to an old version is a save too, so you can undo that as well. [Lines 970 to 989](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py#L970-L989)

```python
def _restore(self):
    item = self.hist.currentItem()
    if item is None:
        return
    yes, keep = backups.question(self, tr('Config editor'), tr('Restore the version from {item}?', item=item.text(0)),
                                 tr('↩ You can undo this. The current file is backed up first.'))
    if not yes:
        return
    p = item.data(0, Qt.ItemDataRole.UserRole)
    old, _, _ = read_text(p)
    current, _, _ = read_text(self.path)
    added, removed = diff_counts(current, old)
    if keep:
        self.bk.add(self.path, f'before restoring {item.text(0)}', added, removed)
    write_text(self.path, old, self.enc, self.nl)
    self.bk.set_master(self.path, self.mod, self.rel)
    engine.act('restore', self.path, f'Restored the version from {item.text(0)} ({p})')
    if self.history:
        self.history.add(tr('Restored config: {mod} · {rel}', mod=self.mod, rel=self.rel), [tr('Version from {item}', item=item.text(0))])
    self._load()
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/editor.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
