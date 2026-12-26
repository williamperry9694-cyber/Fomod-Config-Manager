# How it was made: Managing mods

<!-- navigator -->

| ← [Mods: your whole list](mods-page.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Tags](tags.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Moving](#moving) · [Conflicts while you drag](#conflicts-while-you-drag) · [What it wins and loses](#what-it-wins-and-loses) · [How it knows](#how-it-knows) · [Separators](#separators) · [Undo and backups](#undo-and-backups) · [What went wrong first](#what-went-wrong-first) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · **Managing mods** (you are here) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** move mods, and add or change separators, right on the [Mods page](mods-page.md). While you drag, you see which files would come from another mod.

## The idea

The Mods page used to be only for looking. If you noticed there that a mod was in the wrong place, you had to go back to Mod Organizer to move it. Now you can do it here.

Mod Organizer still makes every change itself. The plugin asks it to, and then checks that the list really is the way it should be. If it isn't, everything goes back, and you're told.

## Moving

Drag a mod, or several selected ones, to another place. It looks the same as [in the load order](load-order.md#what-you-see-while-dragging): the mods lift off, a gap shows where they land, and the others slide out of the way. Over a separator, they go into it.

**Drag a separator, and its mods come along.** All separators close while you do that. Otherwise you'd have to cross every mod in between.

For longer ways, there's **Move to separator** in the right-click menu.

You can't drag while a search or a tag hides a part of the list, because you wouldn't see what's between two mods. Files of the game stay where they are.

## Conflicts while you drag

If two mods have the same file, the game uses the one from the mod further down. So moving a mod can change files in others. In Mod Organizer you only see that afterwards.

The column **Conflicts** shows it while you're dragging, on both mods:

| | While you drag | The rest of the time |
|---|---|---|
| Green ▲ | It now wins these files, and over which mod. The row turns green | Over how many mods it wins |
| Red ▼ | It now loses these files, and to which mod. The row turns red | To how many mods it loses |

Point at an arrow to see which mods, and how many files. A panel on the right has the whole list while you're dragging. It closes when you let go, and what was open there before comes back.

In the first version this was gray and yellow text, like "loses 2 files to SkyUI". You had to read it to know if something was good or bad, and nobody reads while dragging.

## What it wins and loses

A click on an arrow opens a panel about that mod's conflicts. On top it says how many of its files the game really uses. Below that are the mods it loses to and wins over, with the number of files. Click one to see exactly which files, or go straight to that mod.

While the panel is open, those mods light up in the list too: **green** for the ones it wins over, **red** for the ones it loses to. A closed separator lights up if one of them is inside.

The numbers per mod are about the two of them. If three mods have the same file, only the last one counts, and that's in the line on top.

## How it knows

Which mods share files is looked up before, beside Mod Organizer. While you drag, only places are compared, so it takes no time.

It only counts loose files. What's packed in a `.bsa` goes by the load order, not by the order of the mods.

## Separators

The button **New separator** makes one above the selected mod. A right-click on a separator renames it, turns all its mods on or off, or removes it. Its mods always stay: they go under the separator above.

## Undo and backups

Every move and every change to a separator has an **Undo** below the list. Before the first change of the day, there's also a backup of your order. It's made the way Mod Organizer makes them, so its own **Restore backup** button finds it.

**Remove mod** can't be undone, because Mod Organizer deletes the folder. So it asks first, and says which mods need it.

## What went wrong first

To move a row, it's taken out of the list for a moment. Qt then selects the row next to it by itself. So the neighbor was moved along with the mod. A test that compares the whole order after every move found it. The same mistake was in the list before, and could leave two mods selected.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Moving](#moving) | [`ModTree.put`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modmanage.py#L137-L162)<br><sub>modmanage.py</sub> | The rows really move while you drag, like in the load order. Only the dragged ones are touched. |
| [Conflicts while you drag](#conflicts-while-you-drag) | [`shared_files`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modmanage.py#L36-L49)<br><sub>modmanage.py</sub> | Which mods have the same files, and how many. Only loose files, because those are what the order of the mods decides. What's packed in a .bsa goes by the load order. Mods that are off don't count. |
|  | [`ModManager._mm_told`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modmanage.py#L444-L448)<br><sub>modmanage.py</sub> | This runs on every row you pass. It only compares places: which mods share files was looked up before. |
| [What it wins and loses](#what-it-wins-and-loses) | [`ModManager._mm_light`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modmanage.py#L242-L265)<br><sub>modmanage.py</sub> | The rows get the same color as in the panel: green for a mod that this one wins over, red for a mod that it loses to. A closed separator gets the color of what's inside it, else you'd see nothing. |
|  | [`ModManager._mm_fight_html`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modmanage.py#L282-L312)<br><sub>modmanage.py</sub> | Per mod it says how many files the two have in common. The line on top is about what the game really uses: with three mods that have the same file, only the last one counts. |
| [Undo and backups](#undo-and-backups) | [`ModManager._mm_backup`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modmanage.py#L511-L523)<br><sub>modmanage.py</sub> | The first change of the day makes a backup the way MO2 does it itself, so MO2's own "Restore backup" button finds it. |

<!-- /code -->

<!-- timeline -->

## Timeline

8 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;25,&nbsp;18:31](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/232c083) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Drag mods and separators on the Mods page, and add, rename or remove separators | You saw a mod in the wrong place there, but had to go back to MO2 to move it |
| [Dec&nbsp;25,&nbsp;18:31](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/232c083) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A column that shows which files change hands while you drag | MO2 only shows conflicts after you moved something |
| [Dec&nbsp;25,&nbsp;18:40](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/e0bc846) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Conflicts are green and red arrows, and the rows light up while you drag | As text, you had to read it to know if it was good or bad |
| [Dec&nbsp;25,&nbsp;18:40](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/e0bc846) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The Moving panel closes when you let go | It stayed open and took room from the list |
| [Dec&nbsp;25,&nbsp;18:42](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/1da153c) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Click an arrow: which mods it wins over and loses to, and exactly which files | The arrows only say how many |
| [Dec&nbsp;25,&nbsp;18:48](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/9e59bdc) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | With a mod's conflicts open, the mods it wins over are green in the list and the ones it loses to are red | You had to look them up by name |
| [Dec&nbsp;25,&nbsp;21:58](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b28c06c) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | While you drag, a teal copy stays where the mod or plugin was. Orange shows where it lands | You could no longer see where it came from |
| [Dec&nbsp;25,&nbsp;21:58](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b28c06c) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Near the end of the list, the name of the row you hold no longer moves to the left | It took the indent of another row |

<!-- /timeline -->

## What isn't certain

- Renaming a mod isn't possible here yet. Your tags, config copies and backups are kept under its name, so they'd have to be renamed with it.
- "Loses 2 files" is about the two mods. If a third one has the same file further down, the game uses that one.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>modmanage.py</code> (6 parts)</summary>

**`shared_files`**: Which mods have the same files, and how many. Only loose files, because those are what the order of the mods decides. What's packed in a .bsa goes by the load order. Mods that are off don't count. [Lines 36 to 49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modmanage.py#L36-L49)

```python
def shared_files(files):
    """files: {mod: {its files, in small letters}}. {mod: {other mod: how many files they share}}"""
    who, out = {}, {}
    for mod, fs in files.items():
        for f in fs:
            who.setdefault(f, []).append(mod)
    for mods in who.values():
        if len(mods) > 1:
            for a in mods:
                to = out.setdefault(a, {})
                for b in mods:
                    if b != a:
                        to[b] = to.get(b, 0) + 1
    return out
```

**`ModTree.put`**: The rows really move while you drag, like in the load order. Only the dragged ones are touched. [Lines 137 to 162](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modmanage.py#L137-L162)

```python
def put(self, items, parent, at):
    """These rows, one after the other, to this place. at: counted without them"""
    bar, y, was = self.verticalScrollBar(), self.verticalScrollBar().value(), self._places()
    self.blockSignals(True)
    self.setUpdatesEnabled(False)
    try:
        opened, cur, picked = [(x, x.isExpanded()) for x in items], self.currentItem(), self.selectedItems()
        for x in items:
            (x.parent() or self.invisibleRootItem()).removeChild(x)
        to = parent or self.invisibleRootItem()
        to.insertChildren(at, items)
        for x, on in opened:
            x.setExpanded(on)
            if x.data(0, SEP_NAME):
                x.setFirstColumnSpanned(True)
        # taking a row out makes Qt select the one next to it, and then that one would be moved along
        if cur is not None:
            self.setCurrentItem(cur, 0, QItemSelectionModel.SelectionFlag.NoUpdate)
        self.selectionModel().clearSelection()
        for x in picked:
            x.setSelected(True)
    finally:
        self.setUpdatesEnabled(True)
        self.blockSignals(False)
    bar.setValue(y)
    self._make_room(was)
```

**`ModManager._mm_light`**: The rows get the same color as in the panel: green for a mod that this one wins over, red for a mod that it loses to. A closed separator gets the color of what's inside it, else you'd see nothing. [Lines 242 to 265](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modmanage.py#L242-L265)

```python
def _mm_light(self):
    """While the conflicts of a mod are open: the mods it's about, in green and red"""
    t, a = self.modlist, self.asker
    if a.kind == 'move' or t.columnCount() <= FIGHT:
        return                                      # while you drag, _mm_fights does it
    win, lose = getattr(self, '_mm_who', {}).get(a.mod, ((), ())) if a.kind == 'fight' else ((), ())
    color = {n: TINTS[k] for k, x in enumerate((win, lose)) for n, _files in x}
    if not color and not getattr(self, '_mm_lit', False):
        return
    self._mm_lit = bool(color)
    for it, _p in ui()._walk_items(t):
        if it.data(0, SEP_NAME):
            has = [color[k] for k in (t.key(it.child(i)) for i in range(it.childCount())) if k in color] if not it.isExpanded() else []
            now = max(has, key=TINTS.index) if has else None
            if it.data(0, WAS) is None:
                if now is None:
                    continue
                it.setData(0, WAS, [it.background(c) for c in range(t.columnCount())])
            for c, old in enumerate(it.data(0, WAS)):
                it.setBackground(c, QBrush(QColor(now)) if now else old)
        elif t.key(it):
            now = color.get(t.key(it))
            for c in range(t.columnCount()):
                it.setBackground(c, QBrush(QColor(now)) if now else QBrush())
```

**`ModManager._mm_fight_html`**: Per mod it says how many files the two have in common. The line on top is about what the game really uses: with three mods that have the same file, only the last one counts. [Lines 282 to 312](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modmanage.py#L282-L312)

```python
def _mm_fight_html(self, mod, first=None):
    e, sc, base = html.escape, self.p._scanner, self.p._org.modsPath()
    if self._mm_shares is None:
        return tr('<p>⏳ Still reading which mods have the same files…</p>')
    with_ = self._mm_shares.get(mod, {})
    if not with_:
        return tr('<p style="color:#6fd083">✓ No other mod has the same files.</p>')
    place = {n: i for i, n in enumerate(self._mm_tree_order())}
    files = lambda n: only_files(sc._files(base, n))
    mine = files(mod)
    after = [n for n in with_ if n in place and place[n] > place.get(mod, 0)]
    others = {n: mine & files(n) for n in with_}
    lost = set().union(*(others[n] for n in after)) if after else set()
    out = ['<p>' + (tr('The game uses all of its {n} files.', n=len(mine)) if not lost else
                    tr('The game uses <b>{used}</b> of its {n} files. The rest ({lost}) comes from the mods it loses to.', used=len(mine) - len(lost), n=len(mine), lost=len(lost))) + '</p>']
    opened, self._mm_listed = getattr(self, '_mm_unfold', set()), sorted(with_, key=str.lower)
    for key in ('win', 'lose') if first == 'win' else ('lose', 'win'):
        some = sorted((n for n in with_ if n in place and (n in after) == (key == 'lose')), key=lambda n: (-len(others[n]), n.lower()))
        if not some:
            continue
        out.append(f'<p style="margin-bottom:2px"><b style="color:{WIN if key == "win" else LOSE}">{"▲" if key == "win" else "▼"} ' + (
            tr('Wins over {n} mod{s}', n=len(some), s=PL(len(some))) if key == 'win' else tr('Loses to {n} mod{s}', n=len(some), s=PL(len(some)))) + '</b><br><span style="color:#9b9b9b">'
            + (tr('Further up in the list') if key == 'win' else tr('Further down in the list')) + '</span></p>')
        for n in some:
            i, on = self._mm_listed.index(n), n in opened
            out.append(f'<p style="margin-top:4px; margin-bottom:0"><a href="fight:files:{i}" style="text-decoration:none">{"▾" if on else "▸"} <b>{e(n)}</b></a> · '
                       + tr('{n} file{s}', n=len(others[n]), s=PL(len(others[n]))) + f' · <a href="fight:go:{i}">{tr("Go to it")}</a></p>')
            if on:
                names = sorted((sc.real_case(mod, f) for f in others[n]), key=str.lower)
                out.append('<p style="margin:0 0 4px 16px; color:#b9b9bd">' + '<br>'.join(e(f) for f in names[:MANY]) + (tr('<br>… and {n} more', n=len(names) - MANY) if len(names) > MANY else '') + '</p>')
    return ''.join(out)
```

**`ModManager._mm_told`**: This runs on every row you pass. It only compares places: which mods share files was looked up before. [Lines 444 to 448](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modmanage.py#L444-L448)

```python
def _mm_told(self):
    d = self._mdrag
    d['flips'] = flips(self._mm_shares or {}, d['place'], {n: i for i, n in enumerate(d['now'])}, {n for n in d['names'] if not n.endswith(SEP)})
    self._mm_fights(d['flips'])
    self._mm_say()
```

**`ModManager._mm_backup`**: The first change of the day makes a backup the way MO2 does it itself, so MO2's own "Restore backup" button finds it. [Lines 511 to 523](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modmanage.py#L511-L523)

```python
def _mm_backup(self):
    path = os.path.join(self.p._org.profilePath(), 'modlist.txt')
    now = datetime.datetime.now()
    try:
        if any(re.fullmatch(r'modlist\.txt\.' + now.strftime('%Y_%m_%d') + r'(_\d\d){3}', n) for n in os.listdir(os.path.dirname(path))):
            return True
        to = f'{path}.{now:%Y_%m_%d_%H_%M_%S}'
        shutil.copy2(path, to)
        engine.act('backup', to, 'Your mod order, before the first change of the day')
        return True
    except OSError as e:
        QMessageBox.warning(self, tr('Mods'), tr('Nothing was changed, because the backup of your mod order couldn\'t be made: {e}', e=e))
        return False
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modmanage.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
