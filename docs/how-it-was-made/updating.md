# How it was made: Only what changed

<!-- navigator -->

| ← [Updates](updates.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Wrong tags and reports](wrong-tags.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Is it an update?](#is-it-an-update) · [Comparing three things](#comparing-three-things) · [Doing it, and undoing it](#doing-it-and-undoing-it) · [What went wrong first](#what-went-wrong-first) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · **Only what changed** (you are here) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

> **Coming with the next update.**

**In short:** when you install a newer version of a mod you already have, it asks if you only want what changed, and shows how many files that is.

## The idea

A new version of a mod often has just a few different files. Mod Organizer asks whether to merge or replace, and both write everything again. A real example: Community Shaders 2.1.2 has 390 files. 298 of them were exactly the same as in 2.0.8.

Mods with a FOMOD installer already had **Swap** for this. This does the same for all other mods.

| Button | What it does |
|---|---|
| **Only what changed** | Puts in the files that are different or new, and takes out the ones the old version had and the new one doesn't. Nothing else is touched |
| **Replace everything** | Clears the mod and installs all files |
| **Keep both** | Leaves the mod alone and installs the new one as a separate mod |

There's also a button for Mod Organizer's own question, and a tick in Settings to turn this off.

## Is it an update?

The question only comes up if the download is from the same page as a mod you have, and its file has the same name with another number. A patch from the same page has another name, so it's installed as usual. If two of your mods fit, the plugin doesn't guess: Mod Organizer asks.

If it isn't clear which folder of the download goes into the mod, for example with numbered folders to choose from, Mod Organizer does the install too.

## Comparing three things

It compares the version you had, the new one, and what's in the mod now. Archives keep a checksum of every file, so nothing has to be unpacked for that.

| In the mod now | The update | Then |
|---|---|---|
| As it came | has the same file | not touched |
| As it came | has another one | replaced |
| As it came | doesn't have it | taken out |
| Changed by you | doesn't change it | stays as you have it |
| Changed by you | changes it too | you choose. Yours is kept unless you untick it |
| Deleted by you | doesn't change it | stays deleted |
| Never came with the mod | | not touched |

If the old download is gone, it can't tell what you changed yourself. It says so, takes nothing out, and still keeps the files you edited in the config editor.

## Doing it, and undoing it

Everything that's replaced or taken out is backed up first, also with **Replace everything**. **Undo update** in the Updates tab puts the files and the old version number back.

## What went wrong first

- **Still called outdated.** Mod Organizer only writes down which file a mod came from during its own install. So right after an update, the Updates tab still saw the old file. Now it goes by the download the mod says it came from.
- **Undo out of reach.** Undoing was only possible in the FOMODs tab, which doesn't list mods without an installer. That's why the Updates tab has its own button.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Is it an update?](#is-it-an-update) | `PatchWatchInstaller._is_update` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>installer.py</sub> | Is this download another version of a mod you have? Then the question "only what changed?" comes up. |
|  | `find` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>updating.py</sub> | A download is an update if you have a mod from the same page, made from a file with the same name but another number. |
| [Comparing three things](#comparing-three-things) | `compare` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>updating.py</sub> | Compares three things: the version you had, the new one, and what's in the mod now. What you changed yourself is therefore known, and a file the old version didn't bring is never touched. |
| [Doing it, and undoing it](#doing-it-and-undoing-it) | `PatchWatch.update_files` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | Puts an update into the mod: the files that are different, and the new version number. The old number is kept with the backup, so undoing brings it back too. |

<!-- /code -->

<!-- timeline -->

## Timeline

One change so far. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;24,&nbsp;22:00 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Asks if you only want what changed when you install a newer version of a mod | Asked by the user. Community Shaders 2.1.2: 298 of 390 files are the same |

<!-- /timeline -->

## What isn't certain

- If an author renames the file a lot, it isn't seen as an update, and Mod Organizer asks its own question.
- With **Replace everything**, files that a tool made in the mod's folder are taken out too. The window says how many.

---

<!-- code parts -->

**Code:** the parts in `__init__.py` and `installer.py` and `updating.py` aren't out yet. They show up here with the next update.

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
