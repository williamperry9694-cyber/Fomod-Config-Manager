# How it was made: Patch-only changes, with undo

<!-- navigator -->

| ← [Unavailable](unavailable.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Make a FOMOD (experimental)](make-a-fomod.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Installing twice on paper](#installing-twice-on-paper) · [Swap, Merge and Rename](#swap-merge-and-rename) · [Undo](#undo) · [Without a backup](#without-a-backup) · [What went wrong first](#what-went-wrong-first) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · **Patch-only changes, with undo** (you are here) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** it works out which files change, writes only those, and keeps what was there.

## The idea

To add one patch, you had to reinstall the whole mod, and then answer "Merge or Replace?". Merge can leave old files behind. Replace throws away anything you changed. But one patch is often a single file.

## Installing twice on paper

The [installer's reader](installer.md#reading-the-installer) can say which files a set of ticks installs, without installing anything. So it's asked twice:

```mermaid
flowchart LR
    A[Your choices now] --> C[File list 1]
    B[Your choices + the patch] --> D[File list 2]
    C --> E{Difference}
    D --> E
    E --> F[Files to add]
    E --> G[Files to remove]
```

![Two file lists that differ in one file each](../images/making/patch-diff.png)

*Mock-up. The mod and its files are made up.*

Only the difference is applied. Using the installer's own rules matters, because one tick can change other pages too.

![Install needed patches asks first, and says how many files change](../images/install-needed-patches.png)

*One file is added. Nothing else in the mod changes.*

## Swap, Merge and Rename

The same method works for a new version of a mod:

- **Swap** compares each file's contents, and writes only the ones that really differ. It removes only files that the *old version* installed and the new one doesn't have. A file you added yourself isn't on that list, so it stays.
- **Merge** writes the new files and removes nothing.
- **Rename** installs it as a separate mod.

![Four files, and what Swap does with each](../images/making/swap-lists.png)

*Mock-up. The mod and its files are made up.*

![The Swap, Merge or Rename window](../images/swap-merge-rename.png)

For Swap to know what the old version installed, its file list is remembered, even after you delete the old download. If that isn't known, nothing is removed.

**Files you edited in the config editor** are never replaced silently. You choose between yours and the new one, and the other is backed up.

## Undo

Each change gets a folder with every file it replaced or removed, and a list of what it added. **Revert change** puts them back, and removes what was added. Your earlier choices are restored with it. If something else changed one of those files in the meantime, you're told first.

## Without a backup

Every question that makes a backup has a **Make a backup** box: updating a mod, Swap and Merge, adding or taking out patches, the form converter, and two questions in the config editor.

- It's ticked each time the question opens. Unticking it counts for that one time.
- **Settings → Backups** has the lasting switch. It decides how the boxes start.
- The buttons' descriptions and tooltips follow the box: "The old files are backed up first." or "The old files aren't kept."
- The old files are still held until the change is in, and only then deleted.
- Undoing goes from the newest change back. So after a change without a backup, the earlier changes to that mod can't be undone either. You're told if you try.

## What went wrong first

- **"Permission denied".** Some files in downloads are marked read-only, and Windows then refuses to replace them. 7-Zip also lists folders as if they were files. Both are handled now. darkphoenixff4 reported it.
- **Mod Organizer still showed the download as not installed.** Swap and Merge finish without its own install step, so the plugin now marks it itself. BoinkDonk and darkphoenixff4 reported it.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Installing twice on paper](#installing-twice-on-paper) | [`PatchWatch.install_needed`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L1383-L1468)<br><sub>\_\_init\_\_.py</sub> | Works out the file list with and without the patch, and applies only the difference. |
|  | [`session_from_record`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/patcher.py#L33-L44)<br><sub>patcher.py</sub> | Goes through the installer on paper with your saved choices. Nothing is installed. |
|  | [`diff`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/patcher.py#L54-L58)<br><sub>patcher.py</sub> | Compares two file lists: what to add, and what to remove. |
| [Swap, Merge and Rename](#swap-merge-and-rename) | [`PatchWatch._edited_files`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L1495-L1501)<br><sub>\_\_init\_\_.py</sub> | Files you edited yourself are never replaced silently: you get asked. |
|  | [`PatchWatch.swap_or_merge`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L1506-L1565)<br><sub>\_\_init\_\_.py</sub> | Swap compares contents and writes only what differs. It never removes a file the old version didn't install. |
|  | [`ExistsDialog`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/installer.py#L266-L353)<br><sub>installer.py</sub> | Shown when the mod is already installed: Swap, Merge or Rename. |
| [Undo](#undo) | [`PatchWatch.revert_change`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L1742-L1806)<br><sub>\_\_init\_\_.py</sub> | Puts one change back. If something else touched those files since, you're told first. |
|  | [`apply`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/patcher.py#L340-L394)<br><sub>patcher.py</sub> | Changes the mod's files, and first keeps a copy of everything it replaces or removes. |
|  | [`modified_since`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/patcher.py#L415-L422)<br><sub>patcher.py</sub> | Did something else change these files after us? Then undoing could throw that away. |
|  | [`revert`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/patcher.py#L427-L435)<br><sub>patcher.py</sub> | Puts the old files back, removes the added ones, and brings back your earlier choices. |
| [Without a backup](#without-a-backup) | [`box`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/backups.py#L14-L19)<br><sub>backups.py</sub> | Each question has its own box, and it's ticked every time the question opens. Unticking counts once, for that question. Settings has the lasting switch: it decides how the boxes start. |
| [What went wrong first](#what-went-wrong-first) | [`mark_download_installed`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/installer.py#L169-L183)<br><sub>installer.py</sub> | Swap and Merge skip MO2's own install step, so MO2 has to be told that the download is used. |
|  | [`_unlock`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/patcher.py#L212-L218)<br><sub>patcher.py</sub> | Some downloads have read-only files, which Windows won't replace. This caused "Permission denied". |

<!-- /code -->

<!-- timeline -->

## Timeline

7 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;22,&nbsp;19:08](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/785d46f?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | Add needed patches without reinstalling, with a list of changes and Revert change | One patch is often one file |
| [Dec&nbsp;22,&nbsp;19:13](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/5ca9011?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | "Open in installer" goes to the patch's page | For when you want to look first |
| [Dec&nbsp;22,&nbsp;19:40](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/3def47e?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | Swap, Merge and Rename instead of Mod Organizer's question | Merge leaves old files, and Replace deletes your own |
| [Dec&nbsp;22,&nbsp;22:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/284130d?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | Remove unneeded patches, with Revert | The other half of adding them |
| [Dec&nbsp;23,&nbsp;08:45](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/9463f1e) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | Swap failed with "Permission denied". Downloads weren't marked as installed | Reported by darkphoenixff4 and BoinkDonk |
| [Dec&nbsp;23,&nbsp;10:16](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7fc8be2?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Each change opens up to show its files | "3 files changed" makes you ask which ones |
| [Dec&nbsp;25,&nbsp;00:23](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/e8770ef?short_path=a0d668b#diff-a0d668bc0033b76b6166c7976046adf09becdbfa50d24b97170d3223fe3e3113) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A "Make a backup" box in every question that makes one, and a setting for how it starts | Some people would rather save the space |

<!-- /timeline -->

## What isn't certain

- It follows the installer's own rules. If the installer has a mistake in it, so does the result.
- If your old choices or the old file list aren't known, it can't tell which files are left over. Then it removes nothing, and old files can stay behind.
- Undo covers the mod's files. It can't undo what a patch already did to a **saved game**.

**What it's meant to do:** Add or remove a patch without reinstalling, and with a way back.

**What to expect:** Only the files that differ change, and **Revert change** brings the old ones back. Take care with patches in the middle of a playthrough, as with any plugin.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>__init__.py</code> (4 parts)</summary>

**`PatchWatch.install_needed`**: Works out the file list with and without the patch, and applies only the difference. [Lines 1383 to 1468](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L1383-L1468)

<details><summary>Show all 86 lines</summary>

```python
def install_needed(self, mod, remove=False):
    """Add just the needed patches to a mod already installed (or, with remove, take out the ones that
    aren't needed): no reinstall."""
    from .installer import make_env, find_fomod
    parent = self._dialog or self._parentWidget()
    title = tr('Remove unneeded patches') if remove else tr('Install needed patches')
    rows = [r for r in self._rows if r['installer'] == mod and r['status'] ==
            (engine.STATUS_UNNEEDED if remove else engine.STATUS_TODO)]
    if not rows:
        QMessageBox.information(parent, title, tr('{mod} has no {what} patches.', mod=mod, what=tr("unneeded") if remove else tr("needed")))
        return
    stuck = [r for r in rows if remove and r.get('gtype') == 'SelectExactlyOne']
    rows = [r for r in rows if r not in stuck]

    def fallback(why):
        r = QMessageBox.question(parent, title,
                                 tr('{why}\n\nReinstall {mod} through its installer instead?', why=why, mod=mod))
        if r == QMessageBox.StandardButton.Yes:
            self.reinstall(mod)
    mdir = os.path.normpath(os.path.join(self._org.modsPath(), mod))
    meta = engine.read_meta(mdir)
    arch = self._scanner._archive_for(self._context(), meta)
    if not stuck and not rows:
        return
    if not rows:
        return fallback(tr('These patches are in "pick one" groups, so one of them has to stay picked: ')
                        + ', '.join(f'"{r["option"]}"' for r in stuck) + '.')
    if not arch:
        QMessageBox.warning(parent, title,
                            tr('The original download for "{mod}" is not in your downloads folder.', mod=mod))
        return
    rec = SHARED['records'].get(mod) or ((meta.get('choices') or {}).get('rec'))
    if not rec:
        return fallback(tr('Fomod & Config Manager doesn\'t know what you picked last time.'))
    if patcher.has_unsure(rec):
        return fallback(tr('Some of your earlier choices for this mod couldn\'t be told apart from its files, '
                           'so adding files on top could mix versions.'))
    res = self._scanner.index_archive(arch)
    names = [n.replace('\\', '/') for n in (res.get('names') or [])]
    if not res.get('xml') or not names or len(names) >= 20000:
        return fallback(tr('The download\'s file list isn\'t available.'))
    module = fm.parse(res['xml'].encode('utf-8'))
    prefix = find_fomod(names)[0] or ''
    env = make_env(self._org)
    old_map = patcher.plan_map(patcher.session_from_record(module, env, rec), names, prefix)
    new_s = patcher.session_from_record(module, env, (patcher.without_options if remove else
                                                      patcher.with_options)(rec, rows))
    still = patcher.picked_in(new_s, rows)
    got = [r for r in rows if r not in still] if remove else still
    if not got:
        return fallback(tr('The installer wouldn\'t accept ') + (tr('taking these patches out') if remove else
                                                              tr('these patches')) + tr(' with your other choices.'))
    new_rec = new_s.record(os.path.basename(arch))
    add, rem = patcher.diff(old_map, patcher.plan_map(new_s, names, prefix))
    skipped = [r['option'] for r in rows if r not in got] + [r['option'] for r in stuck]
    msg = (f'{tr("Remove from") if remove else tr("Add to")} {mod}:\n' + '\n'.join(f'  • {r["option"]}' for r in got)
           + (tr('\n\nNot possible with your other choices: {skipped}', skipped=", ".join(skipped)) if skipped and not remove else '')
           + (tr('\n\nCan\'t be taken out this way (a "pick one" group, or your other choices need it): {skipped}. Use Open '
                 'in installer for those.', skipped=", ".join(skipped)) if skipped and remove else '')
           + (tr('\n\n{n} file{s} removed', n=len(rem), s="s" * (len(rem) != 1)) + (tr(', {n} added or updated', n=len(add)) if add else '')
              if remove else tr('\n\n{n} file{s} added or updated', n=len(add), s="s" * (len(add) != 1))
              + (tr(', {n} removed', n=len(rem)) if rem else ''))
           + tr('. Nothing else in the mod changes.'))
    answer = self._ask_patch(parent, msg, title)
    if answer == 'open':
        first = got[0]
        SHARED['jump_to'] = (first.get('step') or '', first['group'], first['option'])
        self.reinstall(mod)
        return
    if answer not in ('yes', 'yes, no backup'):
        return
    tmp = {}

    def fetch(srcs):
        folder, out = engine.extract_members(arch, srcs, self._scanner.extractors)
        tmp['dir'] = folder
        return out
    try:
        self.apply_patch_change(mod, add, rem, fetch, rec, new_rec,
                                (tr('Removed ') if remove else tr('Added ')) + ', '.join(f'"{r["option"]}"' for r in got),
                                [f'{"➖" if remove else "➕"} "{r["option"]}" ({r["group"]})' for r in got],
                                len(old_map), keep=answer == 'yes')
    finally:
        if tmp.get('dir'):
            shutil.rmtree(tmp['dir'], ignore_errors=True)
            engine.io_seen('delete', tmp['dir'])
```

</details>

**`PatchWatch._edited_files`**: Files you edited yourself are never replaced silently: you get asked. [Lines 1495 to 1501](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L1495-L1501)

```python
def _edited_files(self, mod):
    """Files of the mod you changed in the config editor (they have editor backups)."""
    base = os.path.join(self._data_dir, cfg_editor.FOLDER, cfg_editor.safe(mod))
    try:
        return {d.replace('__', '/').lower() for d in os.listdir(base)}
    except OSError:
        return set()
```

**`PatchWatch.swap_or_merge`**: Swap compares contents and writes only what differs. It never removes a file the old version didn't install. [Lines 1506 to 1565](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L1506-L1565)

```python
def swap_or_merge(self, mod, new_map, remove, fetch, prev_rec, new_rec, kind, lines=(), parent=None,
                  archive='', version='', keep=True):
    """Swap: write only files that really differ, delete only what the old version/choices had.
    Merge: write every differing file, delete nothing. Both backed up and revertable."""
    parent = parent or self._dialog or self._parentWidget()
    mdir = os.path.normpath(os.path.join(self._org.modsPath(), mod))
    got = fetch([src for src, _ in new_map.values()])
    add, same = {}, 0
    for k, (src, tgt) in new_map.items():
        lp = got.get(src)
        if not lp:
            continue
        dst = os.path.join(mdir, *tgt.split('/'))
        if os.path.exists(dst) and patcher._same(dst, lp):
            same += 1
            continue
        add[k] = (src, tgt)
    edited = self._edited_files(mod)
    clash = [v[1] for k, v in add.items() if k in edited and os.path.exists(os.path.join(mdir, *v[1].split('/')))]
    clash += [v for k, v in remove.items() if k in edited]
    if clash:
        box = QMessageBox(parent)
        box.setIcon(QMessageBox.Icon.Question)
        box.setWindowTitle(kind)
        box.setText(tr('You edited these files in the config editor, and the new files are different:\n')
                    + '\n'.join(f'  • {c}' for c in clash[:15])
                    + tr('\n\nKeep your versions, or take the new ones?')
                    + (tr(' (What\'s replaced is backed up.)') if keep else '\n\n' + backups.cant()))
        mine = box.addButton(tr('Keep mine'), QMessageBox.ButtonRole.AcceptRole)
        box.addButton(tr('Take the new ones'), QMessageBox.ButtonRole.DestructiveRole)
        box.exec()
        if box.clickedButton() is mine:
            low = {c.lower() for c in clash}
            add = {k: v for k, v in add.items() if k not in low}
            remove = {k: v for k, v in remove.items() if k not in low}
    try:
        change = patcher.apply(mdir, mod, add, remove, lambda srcs: got, self._changes, kind, prev_rec,
                               new_rec, lines, keep)
    except Exception as e:
        self._history.add(tr('{kind} failed: {mod}', kind=kind, mod=mod), [str(e)])
        QMessageBox.warning(parent, kind, tr("Couldn't {kind}:\n{e}", kind=kind.lower(), e=e))
        return False
    self._save_record(mod, new_rec)
    self._now_from(mod, change, version, archive)
    if change is None:
        self._history.add(f'{kind}: {mod}', list(lines) + [tr('Nothing to change: all {same} files already match.', same=same)])
        QMessageBox.information(parent, kind, tr('{mod} already has these exact files. Nothing changed.', mod=mod))
        self._after_patch(mod, [], on=True)
        return True

    def listing(sign, items):
        return [f'{sign} {x}' for x in items]
    self._history.add(f'{kind}: {mod}' + (f' {version}' if version else ''), list(lines) + [
        (tr('{n} added, {n2} updated (old copies backed up), {n3} removed (backed up), {same} unchanged and left alone. No reinstall.', n=len(change["added"]), n2=len(change["replaced"]), n3=len(change["removed"]), same=same) if keep else
         tr('{n} added, {n2} updated, {n3} removed, {same} unchanged and left alone. No reinstall.', n=len(change["added"]), n2=len(change["replaced"]), n3=len(change["removed"]), same=same))]
        + listing('➕', change['added']) + listing('↺', change['replaced']) + listing('➖', change['removed'])
        + ([tr('Plugins switched on: {plugins}', plugins=", ".join(change["plugins"]))] if change['plugins'] else [])
        + [tr('Undo: FOMODs tab → Changes to this mod → Revert change.') if keep else tr('No backup, as you chose')])
    self._after_patch(mod, change.get('plugins', []), on=True)
    return True
```

**`PatchWatch.revert_change`**: Puts one change back. If something else touched those files since, you're told first. [Lines 1742 to 1806](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L1742-L1806)

<details><summary>Show all 65 lines</summary>

```python
def revert_change(self, mod, change):
    parent = self._dialog or self._parentWidget()
    items = self._changes.list(mod)
    ids = [c.get('id') for c in items]
    if change.get('id') not in ids or change.get('kind') != 'patch' or change.get('reverted'):
        return
    later = items[ids.index(change['id']) + 1:]
    if any(c.get('kind') == 'full' for c in later):
        QMessageBox.information(parent, tr('Revert change'),
                                tr('The mod was fully reinstalled after this change, which rewrote its files, '
                                   'so this change can\'t be reverted any more.'))
        return
    if change.get('nobackup') or any(c.get('nobackup') for c in later):
        QMessageBox.information(parent, tr('Revert change'),
                                tr('You released the backup of this change on {date}, so it can\'t be undone.', date=change['released']) if change.get('released') else
                                tr('This change was made without a backup, so it can\'t be undone.') if change.get('nobackup') else
                                tr('A later change to this mod was made without a backup, so this one can\'t be undone any more.'))
        return
    newer = [c for c in later if c.get('kind') == 'patch' and not c.get('reverted')]
    if newer:
        r = QMessageBox.question(parent, tr('Revert change'),
                                 tr('{n} newer change{s} must be reverted first:\n', n=len(newer), s="s" * (len(newer) != 1))
                                 + '\n'.join(f'  • {c["time"]}: {c["label"]}' for c in reversed(newer))
                                 + tr('\n\nRevert them all, newest first?'))
        if r != QMessageBox.StandardButton.Yes:
            return
    mdir = os.path.normpath(os.path.join(self._org.modsPath(), mod))
    todo = list(reversed(newer)) + [change]
    touched = [t for c in todo for t in patcher.modified_since(mdir, c)]
    if touched:
        r = QMessageBox.question(parent, tr('Revert change'),
                                 tr('These files were changed after the patch went in (e.g. in the config editor):\n')
                                 + '\n'.join(f'  • {t}' for t in touched[:12])
                                 + tr('\n\nRevert anyway? Your later edits to them are lost.'))
        if r != QMessageBox.StandardButton.Yes:
            return
    elif not newer and QMessageBox.question(
            parent, tr('Revert change'), tr('Undo "{label}" ({time}) in {mod}?\n\nRemoves {n} added file(s), restores {n2} backed-up file(s) and your '
                                        'earlier choices.', label=change["label"], time=change["time"], mod=mod, n=len(change.get("added", [])), n2=len(change.get("replaced", [])) + len(change.get("removed", [])))) != QMessageBox.StandardButton.Yes:
        return
    plugins, rec = [], None
    try:
        for c in todo:
            rec = patcher.revert(mdir, mod, c, self._changes)
            plugins += c.get('plugins', [])
    except Exception as e:
        self._history.add(tr('Revert failed: {mod}', mod=mod), [str(e)])
        QMessageBox.warning(parent, tr('Revert change'), tr("Couldn't revert:\n{e}", e=e))
        return
    self._save_record(mod, rec)
    for c in todo:
        if c.get('notes'):
            modnotes.put_back(self._org, mod, c['notes'])
        elif c.get('meta'):                         # from before the notes were kept
            old = os.path.join(self._org.downloadsPath(), c['meta']['file'])
            modnotes.set_file(self._org, mod, c['meta']['version'], old if os.path.exists(old) else c['meta']['file'])
        for t in [rel for _t, rel in next(iter(self.edited_files(mod).values()), [])] if c.get('meta') else []:
            bk = cfg_editor.Backups(self._data_dir, mod, t)
            if any(e.get('note', '').startswith(cfg_editor.UPDATE) for e in bk.index()):
                bk.undone(os.path.join(mdir, *t.split('/')), mod, t)
    self._history.add(tr('Reverted: {mod}', mod=mod), [tr('↩ {time}: {label} (removed {n} added file(s), restored {n2} from backup)', time=c["time"], label=c["label"], n=len(c.get("added", [])), n2=len(c.get("replaced", [])) + len(c.get("removed", []))) for c in todo]
                      + [tr('Your choices from before the change were restored.')])
    self._after_patch(mod, plugins, on=False)
    if any(c.get('meta') or c.get('notes') for c in todo):
        self._new_downloads()                       # the Updates page shows the old version again
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py)

</details>

<details><summary><code>backups.py</code> (1 part)</summary>

**`box`**: Each question has its own box, and it's ticked every time the question opens. Unticking counts once, for that question. Settings has the lasting switch: it decides how the boxes start. [Lines 14 to 19](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/backups.py#L14-L19)

```python
def box(parent=None):
    b = QCheckBox(tr('Make a backup'), parent)
    b.setChecked(bool(STARTS[0]()))
    b.setToolTip(tr('Ticked: the old files are kept, so you can undo this.\nUnticked: saves space, but this can\'t be undone, and neither can earlier changes to the same mod.\n'
                    'It counts for this one time. How the box starts is in Settings.'))
    return b
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/backups.py)

</details>

<details><summary><code>installer.py</code> (2 parts)</summary>

**`mark_download_installed`**: Swap and Merge skip MO2's own install step, so MO2 has to be told that the download is used. [Lines 169 to 183](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/installer.py#L169-L183)

```python
def mark_download_installed(archive):
    """Swap and Merge finish without MO2's own install step, so tell MO2's Downloads pane the download is
    installed the way MO2 itself does: installed=true in the download's .meta file."""
    if not archive or not os.path.isfile(archive):
        return False
    try:
        from PyQt6.QtCore import QSettings
        qs = QSettings(archive + '.meta', QSettings.Format.IniFormat)
        qs.setValue('installed', True)
        qs.setValue('uninstalled', False)
        qs.sync()
        engine.act('write', archive + '.meta', 'Marked the download as installed (after Swap / Merge)')
        return qs.status() == QSettings.Status.NoError
    except Exception:
        return False
```

**`ExistsDialog`**: Shown when the mod is already installed: Swap, Merge or Rename. [Lines 266 to 353](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/installer.py#L266-L353)

<details><summary>Show all 88 lines</summary>

```python
class ExistsDialog(QDialog):
    """The mod is already installed: Swap / Merge / Rename. The window's X cancels."""
    SWAP, MERGE, RENAME = 11, 12, 13

    def __init__(self, parent, mod, n_new, n_remove, can_remove, mods_path, options=()):
        super().__init__(parent)
        self.setWindowTitle(tr('{mod} is already installed', mod=mod))
        self.mods_path = mods_path
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel(tr('<b>{mod}</b> is already installed. What should the installer do with your choices?', mod=html.escape(mod))))
        grid = QGridLayout()
        grid.setColumnStretch(1, 1)

        def row(r, label, tip, text, code):
            b = QPushButton(label)
            b.setToolTip(tip)
            b.setMinimumWidth(90)
            b.clicked.connect(lambda: self._pick(code))
            grid.addWidget(b, r, 0, Qt.AlignmentFlag.AlignTop)
            t = QLabel(text)
            t.setWordWrap(True)
            t.setMinimumWidth(470)
            t.setMinimumHeight(t.heightForWidth(470))
            grid.addWidget(t, r, 1)
            rows.append((b, tip, t, text))
            return b
        rows = []
        rem = (tr('removes {n_remove} file{s} only the old version or your old choices had', n_remove=n_remove, s="s" * (n_remove != 1))
               if can_remove else tr('can\'t tell what you had before, so it only adds and updates'))
        self.b_swap = row(0, tr('Swap'), tr('Change only what\'s different; leave everything else in the mod alone'),
                          tr('Put in only what changed: checks {n_new} file{s} and writes just the ones that differ; {rem}. '
                             'Everything else stays. <i>(recommended)</i>', n_new=n_new, s="s" * (n_new != 1), rem=rem), self.SWAP)
        row(1, tr('Merge'), tr('Copy every file from your choices over the mod; delete nothing'),
            tr('Copy every file from your choices over the mod, overwriting existing ones. Nothing is deleted.'),
            self.MERGE)
        nb = QHBoxLayout()
        free = self._free(f'{mod} (2)')
        opts = [free] + [o for o in options if o.lower() != mod.lower()
                         and not os.path.isdir(os.path.join(mods_path, o))]
        self.name_box = _name_box(opts, free, tr('Name of the new, separate mod. Pick a suggestion or type your own.'))
        self.new_name = self.name_box.lineEdit()
        nb.addWidget(QLabel(tr('Install as a separate mod:')))
        nb.addWidget(self.name_box, 1)
        w = QWidget()
        w.setLayout(nb)
        rb = QPushButton(tr('Rename'))
        rb.setToolTip(tr('Install as a new, separate mod with the name on the right; the existing mod is not touched'))
        rb.setMinimumWidth(90)
        rb.clicked.connect(lambda: self._pick(self.RENAME))
        grid.addWidget(rb, 2, 0)
        grid.addWidget(w, 2, 1)
        lay.addLayout(grid)
        note = QLabel()
        note.setWordWrap(True)
        note.setMinimumHeight(note.fontMetrics().height() * 2 + 4)
        self.keep = backups.box()

        def say(on):
            for b, tip, t, text in rows:                # each button says what happens to the old files
                b.setToolTip(tip + '.\n' + backups.tail(on, False))
                t.setText(text + ' ' + backups.tail(on))
                t.setMinimumHeight(t.heightForWidth(470))
            note.setText('<i>' + (tr('↩ You can undo Swap and Merge with <b>Revert change</b> in the FOMODs tab.') if on else
                                  f'<span style="color:#f0c04a">{backups.cant()}</span>') + ' ' + tr('Close this window (X) to cancel.') + '</i>')
            self.adjustSize()
        self.keep.toggled.connect(say)
        say(self.keep.isChecked())
        lay.addWidget(self.keep)
        lay.addWidget(note)
        self.b_swap.setDefault(True)
        self.setFixedWidth(640)
        self.adjustSize()
        wrap_tips(self)

    def _free(self, name):
        base, n = name, 2
        while os.path.exists(os.path.join(self.mods_path, name)):
            n += 1
            name = f'{base.rsplit(" (", 1)[0]} ({n})'
        return name

    def _pick(self, code):
        if code == self.RENAME:
            n = self.new_name.text().strip()
            if not n or os.path.exists(os.path.join(self.mods_path, n)):
                QMessageBox.warning(self, tr('Rename'), tr('That name is empty or already taken. Pick another one.'))
                return
        self.done(code)
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/installer.py)

</details>

<details><summary><code>patcher.py</code> (6 parts)</summary>

**`session_from_record`**: Goes through the installer on paper with your saved choices. Nothing is installed. [Lines 33 to 44](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/patcher.py#L33-L44)

```python
def session_from_record(module, env, rec):
    """A Session with the choices in `rec` applied page by page (later pages can depend on earlier ones)."""
    s = fm.Session(module, env, fm.previous_from_record(rec), fm.own_from_record(rec))
    done = set()
    while True:
        todo = [k for k in s.visible_steps() if k not in done]
        if not todo:
            return s
        k = todo[0]
        s.defaults(k)
        s.visited.add(k)
        done.add(k)
```

**`diff`**: Compares two file lists: what to add, and what to remove. [Lines 54 to 58](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/patcher.py#L54-L58)

```python
def diff(old_map, new_map):
    """(add, remove): add = {tgt_lower: (src, tgt)} new or from a different source; remove = {tgt_lower: tgt}."""
    add = {k: v for k, v in new_map.items() if k not in old_map or old_map[k][0] != v[0]}
    remove = {k: v[1] for k, v in old_map.items() if k not in new_map}
    return add, remove
```

**`_unlock`**: Some downloads have read-only files, which Windows won't replace. This caused "Permission denied". [Lines 212 to 218](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/patcher.py#L212-L218)

```python
def _unlock(path):
    """Clear the read-only mark (copied files keep it, and Windows then refuses to overwrite or delete)."""
    try:
        if os.path.exists(path) and not os.access(path, os.W_OK):
            os.chmod(path, stat.S_IREAD | stat.S_IWRITE)
    except OSError:
        pass
```

**`apply`**: Changes the mod's files, and first keeps a copy of everything it replaces or removes. [Lines 340 to 394](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/patcher.py#L340-L394)

```python
def apply(mod_dir, mod, add, remove, fetch, changes, label, prev_rec, new_rec, lines=(), keep=True):
    """Copy `add` into the mod folder and delete `remove`, backing up whatever gets overwritten or
    deleted. fetch([source paths]) -> {source: local file}. Returns the saved change (or None if
    nothing needed doing). Without `keep` the old files are only held until everything is in, then deleted: no undo."""
    cid = _stamp()
    bdir = os.path.join(changes.dir(mod), cid)
    got = fetch([src for src, _ in add.values()]) if add else {}
    missing = [src for src, _ in add.values() if not got.get(src) or not os.path.exists(got[src])]
    if missing:
        raise RuntimeError(tr('{n} file(s) could not be read from the download, e.g. {missing}', n=len(missing), missing=missing[0]))
    change = {'id': cid, 'time': _now(), 'kind': 'patch', 'label': label, 'lines': list(lines),
              'added': [], 'replaced': [], 'removed': [], 'after': {}, 'plugins': [],
              'prev_record': prev_rec, 'new_record': new_rec}
    for key, (src, tgt) in sorted(add.items()):
        if os.path.isdir(got[src]):
            continue
        dst = os.path.join(mod_dir, *tgt.replace('\\', '/').split('/'))
        if os.path.exists(dst):
            if _same(dst, got[src]):
                continue
            b = os.path.join(bdir, 'replaced', *tgt.replace('\\', '/').split('/'))
            os.makedirs(os.path.dirname(b), exist_ok=True)
            shutil.copy2(dst, b)
            change['replaced'].append(tgt)
        else:
            change['added'].append(tgt)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        _put(got[src], dst)
        change['after'][tgt] = _stat(dst)
        if tgt.lower().endswith(engine.PLUGIN_EXTS) and '/' not in tgt.replace('\\', '/'):
            change['plugins'].append(tgt)
    for key, tgt in sorted(remove.items()):
        dst = os.path.join(mod_dir, *tgt.replace('\\', '/').split('/'))
        if not os.path.exists(dst) or os.path.isdir(dst):
            continue                 # folders (7z lists them) aren't removed as files; empty ones are pruned
        b = os.path.join(bdir, 'removed', *tgt.replace('\\', '/').split('/'))
        os.makedirs(os.path.dirname(b), exist_ok=True)
        shutil.copy2(dst, b)
        _delete(dst)
        _prune(mod_dir, dst)
        change['removed'].append(tgt)
    if not (change['added'] or change['replaced'] or change['removed']):
        shutil.rmtree(bdir, ignore_errors=True)
        return None
    if not keep:
        shutil.rmtree(bdir, ignore_errors=True)
        change['nobackup'] = True
    change['bytes'] = _bytes(bdir)
    changes.add(mod, change)
    for t in change['added'] + change['replaced']:
        engine.io_seen('write', os.path.join(mod_dir, t))
    engine.act('write', mod_dir, f'Patch-only change "{label}": +{len(change["added"])} added, '
                                 f'{len(change["replaced"])} replaced, −{len(change["removed"])} removed '
                                 + (f'(backups in {bdir})' if keep else '(no backup, as you chose)'))
    return change
```

**`modified_since`**: Did something else change these files after us? Then undoing could throw that away. [Lines 415 to 422](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/patcher.py#L415-L422)

```python
def modified_since(mod_dir, change):
    """Files of the change that something else changed afterwards."""
    out = []
    for t, st in (change.get('after') or {}).items():
        now = _stat(os.path.join(mod_dir, *t.replace('\\', '/').split('/')))
        if now is not None and st is not None and now != st:
            out.append(t)
    return out
```

**`revert`**: Puts the old files back, removes the added ones, and brings back your earlier choices. [Lines 427 to 435](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/patcher.py#L427-L435)

```python
def revert(mod_dir, mod, change, changes):
    """Undo one patch-only change. Returns the choice record from before it."""
    with LOCK:                                          # not while it's being packed
        bdir, tmp = unpacked(changes, mod, change)
        try:
            return _revert(mod_dir, mod, change, changes, bdir)
        finally:
            if tmp:
                shutil.rmtree(tmp, ignore_errors=True)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/patcher.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
