# How it was made: Doesn't slow MO2 down

<!-- navigator -->

| ← [The window: columns, tooltips and settings](window.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [The installer](installer.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [In the background](#in-the-background) · [Reading each thing once](#reading-each-thing-once) · [Not reading more than needed](#not-reading-more-than-needed) · [What went wrong first](#what-went-wrong-first) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · **Doesn't slow MO2 down** (you are here)

</details>

<!-- /navigator -->

**In short:** read things once, in the background, and remember them.

## The idea

The plugin wants to know what's in every mod and every installer. With hundreds of mods that's a lot of files, and Mod Organizer should never freeze because of it.

## In the background

A scan starts by asking Mod Organizer for your mod and plugin list. That has to happen in the main program, and it's quick. The slow part, reading files, runs next to it. When it's done, the window is updated. Until then you see the last results, which are saved between starts.

![Mod Organizer only does the two short parts, the rest runs next to it](../images/making/speed-lanes.png)

*Mock-up. The lengths are not measured. They only show what waits for what.*

## Reading each thing once

| What | Read again when |
|---|---|
| Installer script and file list of a download | its name or size changes |
| File list of a mod | the mod was changed or installed, you press Rescan, or Mod Organizer restarts |
| Whether a config file was edited | the file or its download changes |
| The same installer after an update of this plugin | never: the script itself is remembered, so new rules run on the saved copy |

The last row made a big difference while building this. Every better rule for "is this a patch?" could be used on all installers at once, without opening the downloads again.

![Saved scripts can be checked again without opening a download](../images/making/speed-reread.png)

*Mock-up. The left side never existed. It shows what would have been needed otherwise.*

## Not reading more than needed

- Only the script and file list are read from a download, plus a few files when they're needed (like plugins, to see what they depend on). They're unpacked to a temporary folder and deleted right after.
- Zip files store a checksum of each file, so many comparisons need no unpacking.
- Archives over about 1.2 GB that aren't zips are skipped, because reading them can take very long. Their choices are saved the next time you install them.

## What went wrong first

The installer used to stall when you changed pages. The cause wasn't the reading: each coloured tag had a style of its own, and the window had to work them all out again. With one shared style, the stall was gone.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. From the next update on, the same notes are in the code too, above each part.

| Section | Code | What happens there |
|---|---|---|
| [In the background](#in-the-background) | [`PatchWatch._context`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L329-L337)<br><sub>__init__.py</sub> | Asks MO2 for your mods and plugins. It has to happen in the main program, and it's quick. |
|  | [`PatchWatch.run_bg`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L343-L365)<br><sub>__init__.py</sub> | Runs a slow job beside MO2, then hands the result back to the window. |
|  | [`PatchWatch._load_results`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L412-L425)<br><sub>__init__.py</sub> | Shows the results from last time, until the new scan is done. |
|  | [`PatchWatch._start_scan`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L722-L751)<br><sub>__init__.py</sub> | The slow part of a scan runs beside MO2, so MO2 doesn't freeze. |
| [Reading each thing once](#reading-each-thing-once) | [`Scanner.index_archive`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L1379-L1435)<br><sub>engine.py</sub> | Reads a download once and remembers it, until its name or size changes. |
| [Not reading more than needed](#not-reading-more-than-needed) | [`list_archive`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/detect.py#L54-L82)<br><sub>detect.py</sub> | Reads the checksums a download already has, so most files are compared without unpacking. |
|  | [`extract_members`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L583-L627)<br><sub>engine.py</sub> | Unpacks only the files that are asked for, to a temporary folder that's deleted afterwards. |

<!-- /code -->

<!-- timeline -->

## Timeline

4 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;22,&nbsp;13:40 | 🟢&nbsp;New | [1.0](TIMELINE.md#10-patch-watch) | What's inside each download is remembered | Reading 241 downloads at every start would take far too long |
| Dec&nbsp;22,&nbsp;15:20 | 🔵&nbsp;Better | [2.0](TIMELINE.md#20-its-own-installer) | Results are saved, scans run in the background, and tabs load when you open them | The window should open right away |
| [Dec&nbsp;22,&nbsp;21:58](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/695601c?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | A progress bar for scans in the background | So you know that something is still running |
| [Dec&nbsp;22,&nbsp;22:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/122a0a4) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | New rules run on the saved installers, without opening the downloads | The rules changed several times that evening |

<!-- /timeline -->

## What isn't certain

- There are no measured times on this page. How fast a scan is depends on your drive, your mods and your downloads.
- The first scan reads everything, so it's slower than the ones after it.

**What it's meant to do:** Never make Mod Organizer wait for this plugin.

**What to expect:** The window opens with the last results, and new ones follow. You may notice the drive being busy during the first scan or a full rescan.

---

Code: [`engine.py`](../../fomod_config_manager/engine.py) · [`__init__.py`](../../fomod_config_manager/__init__.py)

[← All features](README.md) · [Main page](../../README.md)
