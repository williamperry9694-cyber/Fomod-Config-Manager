# How it was made: Only what changed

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

## What isn't certain

- If an author renames the file a lot, it isn't seen as an update, and Mod Organizer asks its own question.
- With **Replace everything**, files that a tool made in the mod's folder are taken out too. The window says how many.

---

[← All features](README.md) · [Main page](../../README.md)
