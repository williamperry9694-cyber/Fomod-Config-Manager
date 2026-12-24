# How it was made: Config files and Current projects

<!-- navigator -->

| ← [Preferences](preferences.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Built-in config editor](config-editor.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Which files are settings?](#which-files-are-settings) · [What does a file affect?](#what-does-a-file-affect) · [Current projects](#current-projects) · [Finding edits made in another program](#finding-edits-made-in-another-program) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · **Config files and Current projects** (you are here) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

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

## Current projects

When you save in the editor, the plugin keeps **its own copy** of your version, outside the mod. If an update replaces the file, it sees the difference, and **Put my copy back** restores yours.

![Current projects: files edited in the plugin and outside it](../images/current-projects.png)

*Current projects. The blue ones were edited in another program, and found by the comparison below.*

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

The parts that do the work. The links open the exact lines on GitHub. From the next update on, the same notes are in the code too, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Which files are settings?](#which-files-are-settings) | [`DATA_PACK`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L2092-L2092)<br><sub>engine.py</sub> | Without this limit, a few big mods with thousands of data files would flood the list. |
|  | [`_is_config`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L2149-L2158)<br><sub>engine.py</sub> | The file type alone isn't enough: a .json only counts in places where settings live. |
| [What does a file affect?](#what-does-a-file-affect) | [`ConfigIndex._plugins_in`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L2167-L2194)<br><sub>engine.py</sub> | Reads the rules in a file and collects the plugins they name. Comments are skipped. |
|  | [`ConfigIndex.build`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L2196-L2286)<br><sub>engine.py</sub> | Lists the settings files of every mod, what each one affects, and which copy wins if two mods have it. |
| [Current projects](#current-projects) | [`PatchWatchDialog._cfg_put_back`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L5234-L5251)<br><sub>__init__.py</sub> | Puts your version of the file back after a mod update replaced it. |
|  | [`Backups.set_master`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/editor.py#L245-L258)<br><sub>editor.py</sub> | Keeps your version outside the mod, so an update can't take it away. |
| [Finding edits made in another program](#finding-edits-made-in-another-program) | [`PatchWatch.not_my_edit`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L953-L964)<br><sub>__init__.py</sub> | Takes a wrongly found file off the list, and remembers that for later scans. |
|  | [`MANY`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/detect.py#L20-L20)<br><sub>detect.py</sub> | This many differing files usually means another download, not a lot of editing. |
|  | [`plain`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/detect.py#L40-L42)<br><sub>detect.py</sub> | Leaves out differences that aren't edits, like line endings. |
|  | [`list_archive`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/detect.py#L54-L82)<br><sub>detect.py</sub> | Reads the checksums a download already has, so most files are compared without unpacking. |
|  | [`find`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/detect.py#L210-L285)<br><sub>detect.py</sub> | Finds settings files you edited in another program, by comparing them with the mod's download. |
|  | [`_compare`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/detect.py#L288-L312)<br><sub>detect.py</sub> | Is your file the same as any version in the download? Then you picked it, and didn't edit it. |

<!-- /code -->

<!-- timeline -->

## Timeline

7 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;22,&nbsp;15:20 | 🟢&nbsp;New | [2.0](TIMELINE.md#20-its-own-installer) | All settings files in one list, linked to the mods they affect | Settings are spread over hundreds of folders |
| [Dec&nbsp;22,&nbsp;20:32](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2e7b149) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | Selecting a conflict highlights the other mod, and one click goes to the winning file | The two copies can be far apart in the list |
| [Dec&nbsp;23,&nbsp;13:24](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/bc6dbaf?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Current projects: only the files you edited, from all mods | Those are the ones you come back to |
| [Dec&nbsp;23,&nbsp;13:32](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/84b89f6?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Your copy of every edited file is always kept | A mod update can replace your file without a word |
| [Dec&nbsp;23,&nbsp;13:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/5f56fa6?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | The file names get their own panel, with edited files at the top | Long names were cut off |
| [Dec&nbsp;23,&nbsp;13:51](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/10e43aa) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Smaller sideways steps, and it stops at the end of the text | It scrolled too far |
| [Dec&nbsp;23,&nbsp;17:25](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/192825b?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Edits made in other programs are found by comparing with the download. Not my edit | Not everyone edits in this window |

<!-- /timeline -->

## What isn't certain

- "Edited outside" means the file differs from the download. It doesn't prove that *you* changed it: a tool or the game could have.
- It needs the original download. Without it, outside edits can't be found.
- Links to mods are made by name, so an unusual file name can have no link.

**What it's meant to do:** Gather your settings and your edits in one place, and make sure an update can't lose them.

**What to expect:** Edits made in the plugin are always listed. Most outside edits are found by the next scan. For a wrong one, use **Not my edit**.

---

Code: [`engine.py`](../../fomod_config_manager/engine.py) · [`detect.py`](../../fomod_config_manager/detect.py) · [`editor.py`](../../fomod_config_manager/editor.py)

[← All features](README.md) · [Main page](../../README.md)
