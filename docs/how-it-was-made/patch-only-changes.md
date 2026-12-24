# How it was made: Patch-only changes, with undo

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

## What went wrong first

- **"Permission denied".** Some files in downloads are marked read-only, and Windows then refuses to replace them. 7-Zip also lists folders as if they were files. Both are handled now. darkphoenixff4 reported it.
- **Mod Organizer still showed the download as not installed.** Swap and Merge finish without its own install step, so the plugin now marks it itself. BoinkDonk and darkphoenixff4 reported it.

## What isn't certain

- It follows the installer's own rules. If the installer has a mistake in it, so does the result.
- If your old choices or the old file list aren't known, it can't tell which files are left over. Then it removes nothing, and old files can stay behind.
- Undo covers the mod's files. It can't undo what a patch already did to a **saved game**.

**What it's meant to do:** Add or remove a patch without reinstalling, and with a way back.

**What to expect:** Only the files that differ change, and **Revert change** brings the old ones back. Take care with patches in the middle of a playthrough, as with any plugin.

---

Code: [`patcher.py`](../../fomod_config_manager/patcher.py) · [`installer.py`](../../fomod_config_manager/installer.py)

[← All features](README.md) · [Main page](../../README.md)
