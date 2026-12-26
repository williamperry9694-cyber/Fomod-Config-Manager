# How it was made: Only what changed

<!-- navigator -->

| ← [Updates](updates.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Wrong tags and reports](wrong-tags.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Is it an update?](#is-it-an-update) · [Comparing three things](#comparing-three-things) · [Seeing what's changing](#seeing-whats-changing) · [Putting your changes back](#putting-your-changes-back) · [Doing it, and undoing it](#doing-it-and-undoing-it) · [Mod Organizer's own notes](#mod-organizers-own-notes) · [What went wrong first](#what-went-wrong-first) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · **Only what changed** (you are here) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

> **Coming with the next update.**

**In short:** when you install a newer version of a mod you already have, it asks if you only want what changed, and shows how many files that is.

## The idea

A new version of a mod often has just a few different files. Mod Organizer asks whether to merge or replace, and both write everything again. A real example: Community Shaders 2.1.2 has 390 files. 298 of them were exactly the same as in 2.0.8.

Mods with a FOMOD installer already had **Swap** for this. This does the same for all other mods.

| Button | What it does |
|---|---|
| **Update** | Puts in the files that are different or new, and takes out the ones the old version had and the new one doesn't. Files you changed stay as they are |
| **Update + my changes** | The same, and your changes go into the new version of those files |
| **Replace everything** | Clears the mod and installs all files. Nothing of yours is kept |
| **Keep both** | Leaves the mod alone and installs the new one as a separate mod |

The first version of this window had four big numbers, three buttons, a tick and a list. A design with even more in it was turned down, because it had too many ifs and ands. Then it went one step too far: buttons that didn't apply were hidden, so the window looked different every time. Now all four are always there. One that doesn't apply is grey, and says why.

**See what's changing** shows any file as you have it now, next to the one from the update. There's also a button for Mod Organizer's own question, and a tick in Settings to turn this off.

![Updating a mod, step by step](../images/update-a-mod.png)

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
| Changed by you | changes it too | depends on the button |
| Deleted by you | doesn't change it | stays deleted |
| Never came with the mod | | not touched |

If the old download is gone, it can't tell what you changed yourself. It says so, takes nothing out, and still keeps the files you edited in the config editor.

## Seeing what's changing

First there are two lists: the files you have, and the files of the update. The same file is on the same line, and what's different is on top. Click one, and the two lists swap to what's in that file: your current copy on the left, and the update on the right. They scroll together, and **Next change** jumps to the next difference.

- **Red** is what the update changes.
- **Blue** is what you changed yourself.

The two files alone can't tell who changed a line. So there's a third one behind it: the file as the old version came with it. If your line is different from that, it's yours.

## Putting your changes back

If you keep your old settings file, you miss the settings that the update added. If you take the new one, your settings are gone. **Update + my changes** does neither:

1. It reads three files: the one the old version came with, yours, and the new one. What differs between the first two is what you changed.
2. Where the update left that part alone, your lines go in as they are.
3. Where it didn't, the setting is looked up by its name and its section, and only your value is taken.

After that, a list shows each file and how much went in. **Check in the editor** opens the file with the one from the update next to it, and your changes marked.

What it can't do, and says so:

- Textures, meshes and DLLs can't be combined. Your own file stays.
- If you and the update changed the same setting, yours is used, and it's listed.
- A setting that doesn't exist any more is left out, and it's listed.
- If the result wouldn't be a working JSON, TOML or XML file, your own file stays.
- Without the old download, it can't tell what you changed.

It was tested with 3,000 made-up settings files, shuffled at random. The first try got one of them wrong: "k1=1" was in two sections, and the change went to the wrong one. That's why the section has to be the same too.

## Doing it, and undoing it

Everything that's replaced or taken out is backed up first, also with **Replace everything**. **Undo update** in the Updates tab puts the files and the old version number back.

The question says so before you choose. And a mod you updated stays in the list for a week, as **Updated**, with the undo button next to it. At first it left the list right away, because there was nothing to do any more, and the button left with it. Mod Organizer's own question makes no backup, so that one can't be undone.

## Mod Organizer's own notes

Mod Organizer keeps a note with each mod: its version, and which download and file number it came from. The Updates page goes by that file number.

The first real update went in fine, but the page still said "Ready to install". A plugin can change the version in that note, but not the file. The function I used for it doesn't exist for plugins. My tests passed, because my stand-in for Mod Organizer did have it. Swap had the same gap, without an error.

So the file and its number are now written into the mod's `meta.ini`:

1. Mod Organizer keeps these notes in memory and writes them all at once, so it's made to save first.
2. Then the lines about the file are changed, and nothing else.
3. The refresh right after makes Mod Organizer read them again.

What the note said before is kept with the change, so undoing an update puts it back too. If a note still names the old download after an update, the Updates page sets it right. The stand-in now works the way Mod Organizer's own code does.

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
| [Seeing what's changing](#seeing-whats-changing) | `colors` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>updating.py</sub> | A line is yours if it's different from the file the old version came with. Everything else that's different is the update's. |
| [Putting your changes back](#putting-your-changes-back) | `merge` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>merging.py</sub> | Where the update left the lines around your change alone, your lines go in as they are. Where it didn't, the setting is looked up by its name and only its value is taken. |
|  | `CheckDialog` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>updating.py</sub> | Your changes are in, and this lists them, so you can check each file in the editor. Next to it is the file as the update brought it. |
| [Doing it, and undoing it](#doing-it-and-undoing-it) | `PatchWatch.update_files` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | Puts an update into the mod: the files that are different, and the new version number. The old number is kept with the backup, so undoing brings it back too. |
| [Mod Organizer's own notes](#mod-organizers-own-notes) | `PatchWatch.fix_notes` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | The mod has the new version, but MO2's note still names the old download. Then the note is set right. |
|  | `_write` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>modnotes.py</sub> | MO2 keeps these notes in memory, and writes all of them when one changes. So it saves first, then the file is changed, and the refresh right after makes MO2 read it again. |

<!-- /code -->

<!-- timeline -->

## Timeline

6 changes, oldest first. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;24,&nbsp;19:55 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Asks if you only want what changed when you install a newer version of a mod | Asked by the user. Community Shaders 2.1.2: 298 of 390 files are the same |
| Dec&nbsp;24,&nbsp;23:34 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Update + my changes: your settings go into the new version, and you can check them in the editor | Keeping the old file missed new settings, taking the new one lost yours |
| Dec&nbsp;24,&nbsp;23:34 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | A simpler question, with a button to see what is changing | It had too many ifs and ands |
| Dec&nbsp;24,&nbsp;23:47 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | See what is changing: your copy and the update side by side, in red and blue | You could only see which files, not what is different in them |
| Dec&nbsp;25,&nbsp;00:10 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | A mod you updated stays in the list for a week, with Undo update. The question says that you can undo it | The undo button left the list together with the mod |
| Dec&nbsp;25,&nbsp;00:36 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | An updated mod still said "Ready to install". Mod Organizer's note named the old download | Found with the first real update |

<!-- /timeline -->

## What isn't certain

- If an author renames the file a lot, it isn't seen as an update, and Mod Organizer asks its own question.
- With **Replace everything**, files that a tool made in the mod's folder are taken out too. The window says how many.

---

<!-- code parts -->

**Code:** the parts in `__init__.py` and `installer.py` and `merging.py` and `modnotes.py` and `updating.py` aren't out yet. They show up here with the next update.

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
