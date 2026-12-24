# How it was made: Patch-only changes, with undo

<!-- navigator -->

| ← [FOMODs tab and All patch options](fomods-tab.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Make a FOMOD (experimental)](make-a-fomod.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Installing twice on paper](#installing-twice-on-paper) · [Swap, Merge and Rename](#swap-merge-and-rename) · [Undo](#undo) · [What went wrong first](#what-went-wrong-first) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · **Patch-only changes, with undo** (you are here) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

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

## What went wrong first

- **"Permission denied".** Some files in downloads are marked read-only, and Windows then refuses to replace them. 7-Zip also lists folders as if they were files. Both are handled now. darkphoenixff4 reported it.
- **Mod Organizer still showed the download as not installed.** Swap and Merge finish without its own install step, so the plugin now marks it itself. BoinkDonk and darkphoenixff4 reported it.

<!-- timeline -->

## Timeline

6 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;22,&nbsp;19:08](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/785d46f) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | Add needed patches without reinstalling, with a list of changes and Revert change | One patch is often one file |
| [Dec&nbsp;22,&nbsp;19:13](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/5ca9011) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | "Open in installer" goes to the patch's page | For when you want to look first |
| [Dec&nbsp;22,&nbsp;19:40](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/3def47e) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | Swap, Merge and Rename instead of Mod Organizer's question | Merge leaves old files, and Replace deletes your own |
| [Dec&nbsp;22,&nbsp;22:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/284130d) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | Remove unneeded patches, with Revert | The other half of adding them |
| [Dec&nbsp;23,&nbsp;08:45](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/9463f1e) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | Swap failed with "Permission denied". Downloads weren't marked as installed | Reported by darkphoenixff4 and BoinkDonk |
| [Dec&nbsp;23,&nbsp;10:16](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7fc8be2) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Each change opens up to show its files | "3 files changed" makes you ask which ones |

<!-- /timeline -->

## What isn't certain

- It follows the installer's own rules. If the installer has a mistake in it, so does the result.
- If your old choices or the old file list aren't known, it can't tell which files are left over. Then it removes nothing, and old files can stay behind.
- Undo covers the mod's files. It can't undo what a patch already did to a **saved game**.

**What it's meant to do:** Add or remove a patch without reinstalling, and with a way back.

**What to expect:** Only the files that differ change, and **Revert change** brings the old ones back. Take care with patches in the middle of a playthrough, as with any plugin.

---

Code: [`patcher.py`](../../fomod_config_manager/patcher.py) · [`installer.py`](../../fomod_config_manager/installer.py)

[← All features](README.md) · [Main page](../../README.md)
