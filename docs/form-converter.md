# How the form converter works

<!-- navigator -->

| ← [Storage: nothing hidden](how-it-was-made/storage.md) | [All features](how-it-was-made/README.md) · [Main timeline](how-it-was-made/TIMELINE.md) | [Badges, filter and the F button](how-it-was-made/badges.md) → |
|:---|:---:|---:|

**On this page:** [What a form number is](#what-a-form-number-is) · [What's really different](#whats-really-different) · [What it changes](#what-it-changes) · [What it leaves alone, and why](#what-it-leaves-alone-and-why) · [When it says "Won't convert"](#when-it-says-wont-convert) · [What happens when you press Convert](#what-happens-when-you-press-convert) · [How it was tested](#how-it-was-tested) · [What it can't do](#what-it-cant-do) · [In the code](#in-the-code) · [Timeline](#timeline) · [Check it yourself](#check-it-yourself) · [Sources](#sources)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](how-it-was-made/installer.md) · [Missing a mod? It tells you which one](how-it-was-made/missing-mod.md) · [FOMODs tab and All patch options](how-it-was-made/fomods-tab.md) · [Patch-only changes, with undo](how-it-was-made/patch-only-changes.md) · [Make a FOMOD (experimental)](how-it-was-made/make-a-fomod.md)
- **Settings and files:** [Preferences](how-it-was-made/preferences.md) · [Config files and Current projects](how-it-was-made/config-files.md) · [Built-in config editor](how-it-was-made/config-editor.md) · [Paths: every folder in one place](how-it-was-made/paths.md)
- **Checking and fixing:** [Mod checks](how-it-was-made/mod-checks.md) · [Load order](how-it-was-made/load-order.md) · [Wrong tags and reports](how-it-was-made/wrong-tags.md) · [Storage: nothing hidden](how-it-was-made/storage.md) · **Form converter (experimental)** (you are here)
- **The window and MO2:** [Badges, filter and the F button](how-it-was-made/badges.md) · [The window: columns, tooltips and settings](how-it-was-made/window.md) · [Doesn't slow MO2 down](how-it-was-made/speed.md)

</details>

<!-- /navigator -->

> **Coming with the next update:** the 0.1 weight for ammo, and the **Report it…** button. The code on GitHub now gives ammo a weight of 0, and has no button yet.

This page explains what the **Forms** tab does to a plugin, why, and how it was tested. The converter is **experimental**. The code is in [`forms.py`](../fomod_config_manager/forms.py), and the tables it checks against are in [`forms_layout.py`](../fomod_config_manager/forms_layout.py).

**In short:** a plugin is a long row of numbers, and each one has a fixed place. A few places moved between the 2011 Skyrim and Special Edition. The converter moves only those, and proves that nothing else changed.

- [What a form number is](#what-a-form-number-is)
- [What's really different](#whats-really-different)
- [What it changes](#what-it-changes)
- [What it leaves alone, and why](#what-it-leaves-alone-and-why)
- [When it says "Won't convert"](#when-it-says-wont-convert)
- [What happens when you press Convert](#what-happens-when-you-press-convert)
- [How it was tested](#how-it-was-tested)
- [What it can't do](#what-it-cant-do)
- [Check it yourself](#check-it-yourself)
- [Sources](#sources)

## What a form number is

Every plugin, and every entry in it (a weapon, a quest, a placed object), carries a number that says which layout it was written in. **43** is the last one of the 2011 game, **44** is Special Edition.

Mod Organizer warns about plugins with 43 or lower in their header. Most of them work, because the game can still read old entries. The trouble is in the few kinds it can't read properly.

## What's really different

Two things were measured in Special Edition's own files (game version 1.6.1170).

**1. Which old entries does Bethesda still ship?** All entries in Skyrim, Update, Dawnguard, HearthFires and Dragonborn were counted:

| | Entries |
|---|---|
| In a format older than 44 | 1,097,857 |
| In format 44 | 80,790 |
| **Old weapons** | **0** |
| **Old ammo** | **0** |

So the game reads old entries all the time: placed objects, characters, quests, weather and about 90 other kinds. Weapons and ammo are among the kinds Bethesda converted completely.

**2. How big is each field?** The fields of up-to-date weapons and ammo were measured, in the game's files and in about 200 plugins from mods:

| Field | 2011 game | Special Edition | Measured in |
|---|---|---|---|
| Weapon: critical hit data (`CRDT`) | 16 bytes | 24 bytes | 7,128 weapons, all 24 |
| Ammo: `DATA` | 16 bytes, no weight | 20 bytes, with weight | 142 ammo entries, all 20 |

The sizes in the 2011 game come from UESP's documentation of the file format (see [Sources](#sources)).

## What it changes

### 1. The form number in the header

One number, nothing else in the header. This is the start of a real plugin, before and after:

```
Before  54 45 53 34 c3 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 2b 00 00 00
After   54 45 53 34 c3 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 2c 00 00 00
                                                                    ^^ 43 -> 44
```

`2b` is how a file writes 43, and `2c` is 44. For a plugin without weapons or ammo, this is the only byte that changes.

### 2. The critical hit data of weapons

In the old layout, the critical effect sits at byte 12. Special Edition looks for it at byte 16, so it doesn't find it and the effect is lost. The converter puts it where the game looks:

![An old weapon's critical hit data before and after](images/form-converter-weapon.svg)

Damage, multiplier and flag stay where they were. The weapon is marked as form 44, since it now has that layout.

This is also why changing 43 to 44 by hand isn't enough: the number would be right, and the effect would still be in the wrong place.

### 3. The weight of ammo

Special Edition added a weight to ammo, and the 2011 game had none. Old ammo gets **0.1**, because that's what 85 of the 87 kinds of ammo in Bethesda's files have. (The exceptions are bound arrows, with 0, and one Creation Club arrow, with 0.2. The converter can't reliably tell a mod's bound arrows apart, so those get 0.1 too.)

In normal play, ammo weighs nothing whatever this number is. With Survival Mode it depends on your game version: Bethesda has changed how it handles arrow weight.

### The sizes around them

A repaired weapon is 8 bytes longer. The file stores the size of every entry, and of every group an entry sits in, so those are updated too. Otherwise everything after it would be read from the wrong place.

## What it leaves alone, and why

Every other entry stays byte for byte the same, **its own older form number included**. Relabelling it would claim a layout that nobody checked. An entry is only left like that if one of these is true:

- **Bethesda's files have old ones of the same kind.** The game reads those, so it can read these.
- **Every field in it is known, and has the size Special Edition uses.** This is for kinds Bethesda left no old ones of, like books and spells. It's a check of the layout, not a guarantee.

The tab lists which of your entries fall under which.

## When it says "Won't convert"

The converter doesn't guess. It leaves the whole file alone, and says why, if:

- an entry has a field it doesn't know, or one with another size than in form 44
- critical hit data or ammo data has a size that neither game uses
- the file is damaged, or its groups and entries don't fit together
- a weapon needs repair in a plugin that also has a world with a position table (`OFST`), because the repair would move what the table points at
- the file is bigger than 300 MB

**You can teach it.** **Report it…** in the Forms tab opens a GitHub issue, filled in with the entries that didn't fit: their fields, sizes, and the first 32 bytes of the odd ones. A layout gets added once it's checked against Bethesda's own files. You see the whole report before you submit it.

Until then, look for a Special Edition version of the mod, or save the plugin in the Creation Kit with [Creation Kit Platform Extended](https://www.nexusmods.com/skyrimspecialedition/mods/71371). Without a fix like that, the Creation Kit can erase the critical effects of old weapons.

## What happens when you press Convert

1. **You read the plan:** every change, what stays the same, and the risks. Convert only works after you tick that you've read it.
2. **The file is read again.** If it changed since you looked, it stops.
3. **The new version is made in memory** and compared with the original:
   - the rest of the header is identical
   - every entry is there, in the same order, with the same ID
   - every entry that wasn't repaired is byte for byte the same
   - every repaired entry has the same values as before, plus the weight for ammo
4. **If one check fails, it stops here.** Nothing has been written.
5. **The original is copied** to the plugin's data folder, and the copy is checked.
6. **The new file is written,** read back, and compared once more. If that goes wrong, the original is put back.
7. **A report is saved** next to the original, with everything that was done and the checksums from before and after.

The plugin stays in the Forms tab afterwards. **Put original back…** restores the exact file, after checking that the kept copy is still the one from before.

## How it was tested

| Test | Result |
|---|---|
| **There and back with real mods.** The weapons and ammo of 24 real plugins were put in the old layout, converted, and compared with the real files. | 23 plugins, 2,742 weapons and 40 ammo entries: every value matched. The unofficial patch was refused, because of its position table. |
| **Damaged files.** A test plugin was damaged at random 4,000 times. | No crash and no wrong conversion. It refused the ones it couldn't read. |
| **A real form 43 plugin** (a copy of the one in A Quality World Map). | One byte changed: 43 to 44. |
| **Made-up plugins** for each reason to refuse, compressed entries, very large fields, and nested groups. | Converted or refused as intended, and refused files stayed untouched. |
| **Put original back,** and mods that were updated, changed or removed after converting. | The original came back exactly, and the list showed the right status. |

**Not tested:** how converted mods behave in the game, across many different mods. That's why it's marked experimental. Try a converted mod before you save over a save you care about.

## What it can't do

- It converts **the plugin file only**. Meshes, textures, animations and scripts made for the 2011 game aren't checked or changed, and they cause more crashes than the form number does.
- It can't tell whether a mod was ported well in other ways.
- **A Special Edition version of a mod is always better** than converting an old one.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. From the next update on, the same notes are in the code too, above each part.

| Section | Code | What happens there |
|---|---|---|
| [What it changes](#what-it-changes) | [`fix_weapon`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/forms.py#L145-L159)<br><sub>forms.py</sub> | Moves a weapon's critical hit data to the new layout. The values stay the same. |
|  | [`fix_ammo`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/forms.py#L162-L170)<br><sub>forms.py</sub> | Adds the weight that Special Edition's ammo has. |
| [What it leaves alone, and why](#what-it-leaves-alone-and-why) | [`plan`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/forms.py#L176-L234)<br><sub>forms.py</sub> | Works out everything converting would do, without writing anything. This is what you read first. |
| [When it says "Won't convert"](#when-it-says-wont-convert) | [`_odd_fields`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/forms.py#L241-L254)<br><sub>forms.py</sub> | If a field has a size it doesn't know, it says so and leaves the file alone. No guessing. |
| [What happens when you press Convert](#what-happens-when-you-press-convert) | [`walk`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/forms.py#L84-L103)<br><sub>forms.py</sub> | Goes through every entry in the plugin, and checks that everything fits exactly. |
|  | [`build`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/forms.py#L258-L293)<br><sub>forms.py</sub> | Makes the new file in memory. Nothing is written yet. |
|  | [`verify`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/forms.py#L296-L318)<br><sub>forms.py</sub> | Reads the result back and compares it with the original, entry by entry. |
|  | [`Log.convert`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/forms.py#L415-L475)<br><sub>forms.py</sub> | The real conversion: check, keep the original, write, and check again. |
|  | [`Log.put_back`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/forms.py#L483-L498)<br><sub>forms.py</sub> | Puts the exact original back, after checking that it's still the same file. |

<!-- /code -->

<!-- timeline -->

## Timeline

3 changes, oldest first. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;23,&nbsp;19:10](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/57ba6b0?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [next](how-it-was-made/TIMELINE.md#next-version) | The Forms tab: finds plugins from the 2011 game and converts the ones it safely can | Mod Organizer warns about them, but doesn't say what to do |
| Dec&nbsp;23,&nbsp;19:24 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](how-it-was-made/TIMELINE.md#next-version) | Converted ammo weighs 0.1 instead of nothing | That's what nearly all of Bethesda's ammo weighs in Special Edition |
| Dec&nbsp;23,&nbsp;19:33 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](how-it-was-made/TIMELINE.md#next-version) | "Report it…" for plugins it won't convert, with the fields it didn't recognize | So it can be taught new layouts, after each one is checked |

<!-- /timeline -->

## Check it yourself

- Open the **original** (in the plugin's data folder, under `Converted plugins`) and the converted plugin next to each other in xEdit, or in any program that compares files byte by byte.
- The `report.txt` next to the original lists every repaired weapon by name and ID, so you know where to look.

Found something wrong? Please [open an issue](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/issues) and attach the report.

## Sources

- David J. Cobb, [Form versions 43 and 44](https://davidjcobb.github.io/skyrim-writings/articles/form-versions-43-and-44.html): why the critical effect is lost, and what the Creation Kit does with it.
- UESP, file format of [weapons](https://en.uesp.net/wiki/Skyrim_Mod:Mod_File_Format/WEAP) and [ammo](https://en.uesp.net/wiki/Skyrim_Mod:Mod_File_Format/AMMO): both layouts, old and new.
- The comments on [Check old form version](https://www.nexusmods.com/skyrimspecialedition/mods/6847?tab=posts) on Nexus, with a list of the entries that differ between the games.
- Special Edition's own files, for the counts and sizes on this page. The converter has no code from other tools.

[← Back to the main page](../README.md)
