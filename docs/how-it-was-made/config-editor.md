# How it was made: Built-in config editor

<!-- navigator -->

| ← [Config files and Current projects](config-files.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Paths: every folder in one place](paths.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Every version is an ordinary file](#every-version-is-an-ordinary-file) · [Saving safely](#saving-safely) · [Show original](#show-original) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · **Built-in config editor** (you are here) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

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
| [Every version is an ordinary file](#every-version-is-an-ordinary-file) | [`Backups`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/editor.py#L153-L305)<br><sub>editor.py</sub> | The history of one file: ordinary files with a date as their name. The folder is the history. |
| [Saving safely](#saving-safely) | [`write_text`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/editor.py#L30-L35)<br><sub>editor.py</sub> | Writes the file with the same encoding and line endings it had. Some mods need that. |
|  | [`validate`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/editor.py#L40-L54)<br><sub>editor.py</sub> | Checks JSON and TOML before saving. One missing comma can make a mod ignore the whole file. |
|  | [`EditorDialog.save`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/editor.py#L786-L817)<br><sub>editor.py</sub> | Keeps the version from before, then saves. |
|  | [`EditorDialog._restore`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/editor.py#L888-L905)<br><sub>editor.py</sub> | Going back to an old version is a save too, so you can undo that as well. |
| [Show original](#show-original) | [`line_changes`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/editor.py#L393-L407)<br><sub>editor.py</sub> | Finds which lines differ. Equal parts at the top and bottom are skipped, so typing stays quick. |
|  | [`OriginalView`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/editor.py#L426-L451)<br><sub>editor.py</sub> | The original, with your new value written behind each line you changed. |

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

**`write_text`**: Writes the file with the same encoding and line endings it had. Some mods need that. [Lines 30 to 35](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/editor.py#L30-L35)

```python
def write_text(path, text, enc, nl):
    data = text.replace('\n', nl)
    tmp = path + '.fmtmp'
    with open(tmp, 'w', encoding=enc, newline='') as f:
        f.write(data)
    os.replace(tmp, path)
```

**`validate`**: Checks JSON and TOML before saving. One missing comma can make a mod ignore the whole file. [Lines 40 to 54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/editor.py#L40-L54)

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

**`Backups`**: The history of one file: ordinary files with a date as their name. The folder is the history. [Lines 153 to 305](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/editor.py#L153-L305)

<details><summary>Show all 153 lines</summary>

```python
class Backups:
    """Versions of one file, kept in <data>/Config Changes/<mod>/<path with __>/. The files in that folder are the
    history; index.json only adds what each one is."""

    def __init__(self, data_dir, mod, rel):
        self.dir = os.path.join(data_dir, FOLDER, safe(mod), safe(rel.replace('\\', '/').replace('/', '__')))
        self.index_path = os.path.join(self.dir, 'index.json')
        self.ext = os.path.splitext(rel)[1] or '.txt'

    def index(self):
        """Every version in the folder, oldest first. Deleted by hand: gone from here too. Put back: listed again."""
        try:
            with open(self.index_path, encoding='utf-8') as f:
                idx = json.load(f)
        except Exception:
            idx = []
        try:
            files = set(os.listdir(self.dir))
        except OSError:
            return []
        known = {e.get('file') for e in idx}
        idx = [e for e in idx if e.get('file') in files]
        for n in files - known:
            m = re.match(r'(\d{4}-\d\d-\d\d) (\d\d)-(\d\d)-(\d\d)', n)
            if m and n.lower().endswith(self.ext.lower()):
                idx.append({'time': f'{m[1]} {m[2]}:{m[3]}:{m[4]}', 'file': n, 'note': 'Found in the folder',
                            'added': 0, 'removed': 0})
        return sorted(idx, key=lambda e: e.get('time', ''))

    def remove(self, name):
        """Take one version out of the history. The file goes to the recycle bin."""
        from .memory import trash
        trash(os.path.join(self.dir, name))
        self._save_index([e for e in self.index() if e['file'] != name])

    def _save_index(self, idx):
        os.makedirs(self.dir, exist_ok=True)
        with open(self.index_path, 'w', encoding='utf-8') as f:
            json.dump(idx, f, indent=1)

    def add(self, src_path, note, added=0, removed=0):
        """Copy the file as it is now into the backups. Returns the backup path."""
        os.makedirs(self.dir, exist_ok=True)
        stamp = datetime.datetime.now().strftime('%Y-%m-%d %H-%M-%S')
        dest = os.path.join(self.dir, stamp + self.ext)
        n = 1
        while os.path.exists(dest):
            dest = os.path.join(self.dir, f'{stamp} ({n}){self.ext}')
            n += 1
        idx = self.index()                              # before the copy, or the folder would list it twice
        shutil.copy2(src_path, dest)
        idx.append({'time': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'file': os.path.basename(dest), 'note': note, 'added': added, 'removed': removed,
                    'inst': INSTANCE[0]})
        self._save_index(idx)
        engine.act('backup', dest, f'{note} (copy of {src_path})')
        return dest

    def add_original(self, raw, note, when, added, removed):
        """The file as the mod shipped it, read from its download. Only for a history that's still empty."""
        os.makedirs(self.dir, exist_ok=True)
        t = datetime.datetime.fromtimestamp(when)
        dest = os.path.join(self.dir, t.strftime('%Y-%m-%d %H-%M-%S') + self.ext)
        with open(dest, 'wb') as f:
            f.write(raw)
        self._save_index([{'time': t.strftime('%Y-%m-%d %H:%M:%S'), 'file': os.path.basename(dest), 'note': note,
                           'added': added, 'removed': removed, 'inst': INSTANCE[0]}])
        engine.act('backup', dest, f'{note}')

    def mine(self):
        """The versions saved from this MO2 instance (older ones don't say, so they count)."""
        return [e for e in self.index() if e.get('inst', INSTANCE[0]) == INSTANCE[0]]

    # ---- your copy (the master file): your version of the file, kept here whatever happens in the mod folder
    @property
    def master_path(self):
        return os.path.join(self.dir, f'your copy - {safe(INSTANCE[0])}{self.ext}')

    @property
    def _master_info(self):
        return os.path.join(self.dir, f'your copy - {safe(INSTANCE[0])}.info')

    def master(self):
        """{'time', 'mod', 'rel', 'external', 'found'} of your copy, or None if there isn't one."""
        if not os.path.isfile(self.master_path):
            return None
        try:
            with open(self._master_info, encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {'time': datetime.datetime.fromtimestamp(os.path.getmtime(self.master_path)).strftime(
                '%Y-%m-%d %H:%M:%S')}

    @classmethod
    def at(cls, folder):
        """The one that lives in this folder, when only the folder is known."""
        b = cls.__new__(cls)
        b.dir, b.index_path = folder, os.path.join(folder, 'index.json')
        names = os.listdir(folder)
        b.ext = next((os.path.splitext(n)[1] for n in names if n not in ('index.json',) and not n.endswith('.info')), '.txt')
        return b

    def _save_info(self, m):
        with open(self._master_info, 'w', encoding='utf-8') as f:
            json.dump(m, f, indent=1)

    # NOTE: Keeps your version outside the mod, so an update can't take it away.
    # More: docs/how-it-was-made/config-files.md#current-projects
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

    def master_state(self, path):
        """'none' (no copy kept) | 'same' (your copy is in place) | 'changed' | 'missing'"""
        m = self.master()
        if m is None:
            return 'none'
        if not os.path.isfile(path):
            return 'missing'
        if filecmp.cmp(self.master_path, path, shallow=False):
            return 'same'
        ext = m.get('external')             # you opened it in another program: a save within a day is your edit
        if ext and ext <= os.path.getmtime(path) <= ext + 86400:
            self.set_master(path, m.get('mod', ''), m.get('rel', ''), external=ext)
            return 'same'
        return 'changed'

    def put_back(self, path):
        """Replace the file with your copy. The replaced file is backed up; your copy stays where it is."""
        if os.path.isfile(path):
            self.add(path, 'before putting your copy back')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + '.fmtmp'
        shutil.copyfile(self.master_path, tmp)
        os.replace(tmp, path)
        engine.act('restore', path, f'Put your copy back ({self.master_path} is kept)')

    def note_save(self, added, removed):
        idx = self.index()
        if idx:
            idx[-1]['next_change'] = f'+{added} −{removed}'
            self._save_index(idx)
```

</details>

**`line_changes`**: Finds which lines differ. Equal parts at the top and bottom are skipped, so typing stays quick. [Lines 393 to 407](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/editor.py#L393-L407)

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

**`OriginalView`**: The original, with your new value written behind each line you changed. [Lines 426 to 451](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/editor.py#L426-L451)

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

**`EditorDialog.save`**: Keeps the version from before, then saves. [Lines 786 to 817](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/editor.py#L786-L817)

```python
def save(self):
    if self.read_only or not self.ed.document().isModified():
        return True
    new = self.ed.toPlainText()
    err = validate(self.path, new)
    if err and QMessageBox.warning(
            self, tr('Config editor'), tr('This file has a syntax error:\n\n{err}\n\nThe mod may fail to read it. Save anyway?', err=err), QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Cancel
    ) != QMessageBox.StandardButton.Save:
        return False
    try:
        current, _, _ = read_text(self.path)
    except Exception:
        current = self.text
    if current != self.text and QMessageBox.question(
            self, tr('Config editor'), tr('This file was changed by something else since you opened it.\n'
               'Save anyway? (Its current version is backed up first either way.)')) != QMessageBox.StandardButton.Yes:
        return False
    first = not self.bk.index()
    added, removed = diff_counts(current, new)
    self.bk.add(self.path, 'original (first backup)' if first else 'before your edit', added, removed)
    write_text(self.path, new, self.enc, self.nl)
    self.bk.set_master(self.path, self.mod, self.rel)
    engine.act('save', self.path, f'Saved in the config editor (+{added} −{removed} lines)')
    if self.history:
        self.history.add(tr('Edited config: {mod} · {rel}', mod=self.mod, rel=self.rel),
                         [tr('+{added} −{removed} lines', added=added, removed=removed), tr('Backup of the previous version: {dir}', dir=self.bk.dir)])
    self.text = new
    self.ed.document().setModified(False)
    self._fill_history()
    self._changed()
    self._show_changes()
    return True
```

**`EditorDialog._restore`**: Going back to an old version is a save too, so you can undo that as well. [Lines 888 to 905](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/editor.py#L888-L905)

```python
def _restore(self):
    item = self.hist.currentItem()
    if item is None:
        return
    if QMessageBox.question(self, tr('Config editor'), tr('Restore the version from {item}?\n\nThe current file is backed up first, so you can undo this.', item=item.text(0))) \
            != QMessageBox.StandardButton.Yes:
        return
    p = item.data(0, Qt.ItemDataRole.UserRole)
    old, _, _ = read_text(p)
    current, _, _ = read_text(self.path)
    added, removed = diff_counts(current, old)
    self.bk.add(self.path, f'before restoring {item.text(0)}', added, removed)
    write_text(self.path, old, self.enc, self.nl)
    self.bk.set_master(self.path, self.mod, self.rel)
    engine.act('restore', self.path, f'Restored the version from {item.text(0)} ({p})')
    if self.history:
        self.history.add(tr('Restored config: {mod} · {rel}', mod=self.mod, rel=self.rel), [tr('Version from {item}', item=item.text(0))])
    self._load()
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/editor.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
