# How it was made: Mod checks

<!-- navigator -->

| ← [Paths: every folder in one place](paths.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Load order](load-order.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [The four checks](#the-four-checks) · [Details](#details) · [Limits](#limits) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** **Mod checks** (you are here) · [Load order](load-order.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** four checks right after each install, for mistakes that otherwise show up as a crash, or as a mod that does nothing.

## The idea

You install ten mods, start the game, and it crashes. Which one was it? The answer is usually in the files already, so it can be checked while you still remember what you installed.

Each check had to be something the files can **prove**. "This might be a problem" would only teach people to ignore the list.

![The Mod checks tab, with no problems found](../images/mod-checks.png)

## The four checks

**Missing masters.** Every plugin starts with a list of the files it needs. That list is read and compared with your plugins. One missing file can crash the game at launch.

**SKSE DLLs for another game version.** A DLL for SKSE can say which game versions it's for. That's stored in a small block of data inside the file. The plugin finds the block and reads it, **without running the DLL**:

- works with any version (Address Library): fine
- made for a list of versions: is yours on it?
- no such block: an old-style DLL that newer versions may refuse

![Three DLLs: any version, made for another version, and old-style](../images/making/check-dll.png)

*Mock-up. The three DLLs are made up. The real block is raw data, written out here so you can read it.*

**KID files in the wrong folder.** KID 5 only reads files in the `KeywordItemDistributor` folder. Anywhere else, the file does nothing, and nothing tells you. The **Fix** button moves it. If a different file with that name is already there, that one is kept under another name.

![The KID file moves from the mod's main folder into KeywordItemDistributor](../images/making/check-kid.png)

*Mock-up. The mod is made up. The folder name is the real one.*

**Installers that can't be read.** Then that mod's patches can't be checked, and you should know that.

## Details

- **Reading and judging are separate.** Reading a mod's files is the slow part, so that's remembered. Judging runs again whenever your plugin list changes.
- **Passed checks are shown too,** so you can see that a mod was checked, and not skipped.
- **A missing master is given a name:** the check uses [the same lookup](missing-mod.md) as the installer.

## Limits

It can't find a mod that's broken in itself, or two mods that don't get along. For load order, use LOOT.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. From the next update on, the same notes are in the code too, above each part.

| Section | Code | What happens there |
|---|---|---|
| [The four checks](#the-four-checks) | [`plugin_masters`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L1216-L1221)<br><sub>engine.py</sub> | Every plugin starts with a list of the files it needs. This reads just that part. |
|  | [`skse_plugin_info`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L1242-L1287)<br><sub>engine.py</sub> | A DLL says which game versions it's for in a small block of data. It's read as a file, the DLL never runs. |
|  | [`dll_verdict`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L1290-L1299)<br><sub>engine.py</sub> | Compares that block with your game version: fine, made for another one, or too old to say. |
|  | [`move_kid_file`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L1901-L1930)<br><sub>engine.py</sub> | KID only reads its own folder. This moves the file there, and keeps one that's in the way under another name. |
| [Details](#details) | [`PatchWatchDialog._find_missing`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L3942-L3945)<br><sub>__init__.py</sub> | Gives a missing file a name: which mod it's from, and where to get it. |
|  | [`check_mod_facts`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L1804-L1825)<br><sub>engine.py</sub> | The slow half of a check: read the files. The result is remembered. |
|  | [`check_rows_from_facts`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L1828-L1866)<br><sub>engine.py</sub> | The quick half: judge what was read. It runs again whenever your plugin list changes. |

<!-- /code -->

<!-- timeline -->

## Timeline

2 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;22,&nbsp;14:25 | 🟢&nbsp;New | [1.1](TIMELINE.md#11-more-than-patches) | Missing masters, DLL version, KID folder, and installers that can't be read | These mistakes only show up when the game crashes, or not at all |
| [Dec&nbsp;23,&nbsp;10:35](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b7945cf?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟠&nbsp;Fix | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | A KID file you fixed no longer comes back as a problem. The Fix button says what it changed | The check used what it remembered from before the fix |

<!-- /timeline -->

## What isn't certain

- Passing all four checks doesn't mean a mod works. They only cover these four mistakes.
- The DLL check reads what the DLL *says* about itself. An author can have filled that in wrong.
- It was made for Skyrim Special Edition. Other games are untested.

**What it's meant to do:** Catch a few common mistakes while you still remember what you installed.

**What to expect:** A problem it reports is worth fixing before you play. "No problems found" means none of these four were found, not that nothing is wrong.

---

Code: [`engine.py`](../../fomod_config_manager/engine.py)

[← All features](README.md) · [Main page](../../README.md)
