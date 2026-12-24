# How it was made: Preferences

<!-- navigator -->

| ← [Make a FOMOD (experimental)](make-a-fomod.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Config files and Current projects](config-files.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Which option did you pick?](#which-option-did-you-pick) · [Which copy does the game load?](#which-copy-does-the-game-load) · [Used by](#used-by) · [Changing the winner](#changing-the-winner) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** **Preferences** (you are here) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** it works out which style, size or body you picked, and whether that's really what the game loads.

## The idea

Picking "2K textures" doesn't mean you see them. Another mod lower in your list can replace the same files. Mod Organizer shows conflicts per mod, but not "the choice you made in that installer has no effect".

![The Preferences tab, with an overridden choice and its files](../images/preferences.png)

*The finished tab. At the bottom: your copy of each file, and the one the game loads.*

## Which option did you pick?

For mods installed with this plugin, that's saved. For the rest, it's worked out from the files, one step at a time:

1. **Names.** Are the option's files in the mod?
2. **Sizes.** Two options have the same file names? Compare the file sizes. That's quick, because the download's file list has them.
3. **Contents.** Still the same? A few of the files that differ are unpacked, and compared with yours by checksum.
4. **Really the same.** If the files are identical, it doesn't matter which one you picked. It says **Either (identical)**.
5. **Can't tell.** You choose, with **Set my choice**.

![Names, sizes, contents, identical](../images/making/pref-ladder.png)

*Mock-up. The texture, its sizes and the checksums are made up. The real case behind step 3 was XPMSSE, where several animation choices install files with the same names.*

## Which copy does the game load?

Every enabled mod's file list is put together in priority order, so each file has a list of owners. The last one wins. If that isn't the mod you made the choice in, the choice is marked as overridden, with both files next to each other.

![Three mods with the same file: the last one wins](../images/making/pref-stack.png)

*Mock-up. The mods and their numbers are made up.*

**Not every override is a problem.** BodySlide, Pandora, DynDOLOD and similar tools are supposed to replace files, so their output counts as expected. You can mark others as expected too.

## Used by

Physics settings do nothing without a mod that reads them. The type of file says what kind of tool it's for (`cbpc` settings, skeletons, animations...). The tool itself is found by a file that only it has, like `cbp.dll` for CBPC. If nothing on your list has it, the entry turns red.

## Changing the winner

**Make mine win** and **Hide** use what Mod Organizer already has: the order of your mods, and hidden files (`.mohidden`). So everything can also be seen and undone in Mod Organizer itself.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. From the next update on, the same notes are in the code too, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Which option did you pick?](#which-option-did-you-pick) | [`infer_record`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L1041-L1104)<br><sub>engine.py</sub> | No saved choices? Then work them out: an option whose files are all in the mod was probably picked. |
|  | [`resolve_unsure`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L1131-L1213)<br><sub>engine.py</sub> | Two options with the same file names: unpack a few files that differ, and compare them with yours. |
|  | [`Scanner._by_size`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L1678-L1699)<br><sub>engine.py</sub> | Compares file sizes first. That's quick, because the download's file list already has them. |
| [Which copy does the game load?](#which-copy-does-the-game-load) | [`ConflictsDialog.toggle_expected`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L5922-L5930)<br><sub>__init__.py</sub> | For replacements you're fine with: they stop showing up as a problem. |
|  | [`GENERATED`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L98-L99)<br><sub>engine.py</sub> | Mods with names like these are output of tools. They're supposed to replace files, so it isn't a problem. |
|  | [`Scanner.check_overrides`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L1701-L1763)<br><sub>engine.py</sub> | Your pick only counts if the game loads it. This looks for mods later in your list with the same files. |
|  | [`Scanner.copies`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L1765-L1778)<br><sub>engine.py</sub> | Every mod's copy of one file, in your mod order. The last one is what the game loads. |
| [Used by](#used-by) | [`used_by`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L102-L115)<br><sub>engine.py</sub> | The kind of file says what reads it. Physics settings, for example, do nothing without a physics mod. |
|  | [`FRAMEWORKS`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L119-L125)<br><sub>engine.py</sub> | How a tool is recognized: by a file that only that tool has. |
| [Changing the winner](#changing-the-winner) | [`ConflictsDialog.make_mine_win`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L5842-L5877)<br><sub>__init__.py</sub> | Moves your mod below the other one in MO2's list, so you can see and undo it there. |
|  | [`ConflictsDialog.toggle_hide`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L5888-L5920)<br><sub>__init__.py</sub> | Hides a copy the way MO2 does it, by adding .mohidden to the name. Click again to undo. |

<!-- /code -->

<!-- timeline -->

## Timeline

4 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;22,&nbsp;14:25 | 🟢&nbsp;New | [1.1](TIMELINE.md#11-more-than-patches) | First version: choices that aren't patches, and whether another mod overrides them | The scan already knew every option, so it could answer this too |
| [Dec&nbsp;22,&nbsp;20:18](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/77dd28e?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | "Can't tell" is settled by comparing file contents. You can also set it yourself | Some options install files with the same names |
| [Dec&nbsp;22,&nbsp;20:18](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/77dd28e?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | The conflicts window, and Used by | Seeing a problem isn't much use if you can't fix it there |
| [Dec&nbsp;23,&nbsp;18:13](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/cd5d5cd?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟠&nbsp;Fix | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Opening Preferences before the first scan no longer logs an error | It asked for a mod list that wasn't there yet |

<!-- /timeline -->

## What isn't certain

- For mods installed before this plugin, your pick is worked out from the files. If you changed those files yourself, it can be wrong.
- "Used by" goes by the type of file and known tools. A tool it doesn't know shows as missing.
- Which file wins is certain. Whether that's what you *wanted* is up to you.

**What it's meant to do:** Show whether a choice you made really reaches the game.

**What to expect:** Most picks are filled in or marked as identical. Some stay on "Can't tell" until you set them.

---

Code: [`engine.py`](../../fomod_config_manager/engine.py)

[← All features](README.md) · [Main page](../../README.md)
