# How it was made

One page per feature: where the idea came from, how it works, what went wrong first, and what it can't do. They're written for people who use the plugin, so you don't need to know any code.

**Curious about the code?** Each page has an **In the code** table: which part does what, in a sentence, with a link to the exact lines.

The pictures are of two kinds. **Screenshots** show the plugin in Mod Organizer. **Mock-ups** are drawn to show a step you can't see, or how something looked before it was fixed. They're marked "Mock-up", and the text under each one says what in it is made up.

![A mock-up of the installer, before and after the tags were improved](../images/making/installer-tags.png)

<!-- navigator -->

## Navigator

**[Main timeline](TIMELINE.md)**: every version and build of the plugin in order, and what each one was for.

### Installing mods

| Feature | What it's about | Built | Timeline |
|---|---|---|---|
| [The installer](installer.md) | reading FOMODs, remembering choices, and giving every option a tag | Dec 22, 14:45 → Dec 25, 17:03 | [28 changes](installer.md#timeline) |
| [Missing a mod? It tells you which one](missing-mod.md) | from a file name to a mod and its page | Dec 23, 12:15 → Dec 23, 23:01 | [2 changes](missing-mod.md#timeline) |
| [FOMODs](fomods-tab.md) | asking every installer again, and what counts as a patch | Before → Dec 25, 16:05 | [21 changes](fomods-tab.md#timeline) |
| [Unavailable](unavailable.md) | the options you can't use yet, and what they need. Planned for the next version | Dec 25, 07:31 → Dec 25, 08:02 | [2 changes](unavailable.md#timeline) |
| [Patch-only changes, with undo](patch-only-changes.md) | installing twice on paper, and applying the difference | Dec 22, 19:08 → Dec 25, 00:23 | [7 changes](patch-only-changes.md#timeline) |
| [Make a FOMOD (experimental)](make-a-fomod.md) | the installer turned into an editor | Dec 22, 21:06 → Dec 25, 14:25 | [2 changes](make-a-fomod.md#timeline) |

### Settings and files

| Feature | What it's about | Built | Timeline |
|---|---|---|---|
| [Preferences](preferences.md) | what you picked, and what the game really loads | Dec 22, 14:25 → Dec 25, 22:34 | [11 changes](preferences.md#timeline) |
| [Config files](config-files.md) | finding settings, what they affect, and what you edited | Dec 22, 15:20 → Dec 25, 22:17 | [12 changes](config-files.md#timeline) |
| [Built-in config editor](config-editor.md) | an editor built around its history | Dec 22, 15:20 → Dec 23, 17:28 | [4 changes](config-editor.md#timeline) |
| [Paths: every folder in one place](paths.md) | asking instead of guessing | Dec 22, 17:46 → Dec 22, 17:55 | [3 changes](paths.md#timeline) |

### Checking and fixing

| Feature | What it's about | Built | Timeline |
|---|---|---|---|
| [Mod checks](mod-checks.md) | four things the files can prove | Dec 22, 14:25 → Dec 23, 10:35 | [2 changes](mod-checks.md#timeline) |
| [Load order](load-order.md) | watching it, and letting LOOT sort with a way back. Planned for the next version | Dec 23, 23:01 → Dec 25, 18:49 | [10 changes](load-order.md#timeline) |
| [Updates](updates.md) | is the file you have still the current one? Planned for the next version | Dec 24, 17:56 → Dec 25, 15:22 | [18 changes](updates.md#timeline) |
| [Only what changed](updating.md) | updating a mod without installing all of it again. Planned for the next version | Dec 24, 19:55 → Dec 25, 00:36 | [6 changes](updating.md#timeline) |
| [Wrong tags and reports](wrong-tags.md) | your tag wins, and reports with nothing hidden | Dec 22, 22:21 → Dec 25, 17:33 | [6 changes](wrong-tags.md#timeline) |
| [Storage: nothing hidden](storage.md) | every read and write on a list | Dec 22, 15:20 → Dec 25, 01:50 | [12 changes](storage.md#timeline) |
| [Form converter (experimental)](../form-converter.md) | what it changes in a plugin, byte by byte. Planned for the next version | Dec 23, 19:10 → Dec 23, 19:33 | [3 changes](../form-converter.md#timeline) |

### The window and MO2

| Feature | What it's about | Built | Timeline |
|---|---|---|---|
| [Mods: your whole list](mods-page.md) | every mod with its tags and MO2 categories. Planned for the next version | Dec 25, 04:37 → Dec 25, 18:48 | [8 changes](mods-page.md#timeline) |
| [Managing mods](managing-mods.md) | move mods and separators, and see the conflicts while you drag. Planned for the next version | Dec 25, 18:31 → Dec 25, 21:58 | [8 changes](managing-mods.md#timeline) |
| [Tags](tags.md) | one list for every page, and each one explains itself. Planned for the next version | Dec 25, 07:31 → Dec 25, 17:33 | [7 changes](tags.md#timeline) |
| [Categories](categories.md) | the category of every mod, and what you changed yourself. Planned for the next version | Dec 25, 17:55 → Dec 25, 18:00 | [2 changes](categories.md#timeline) |
| [Badges, filter and the F button](badges.md) | finding an icon by its colour | Dec 23, 10:16 → Dec 24, 22:01 | [10 changes](badges.md#timeline) |
| [The window: columns, tooltips and settings](window.md) | making hundreds of rows readable | Dec 22, 16:54 → Dec 25, 20:26 | [27 changes](window.md#timeline) |
| [Doesn't slow MO2 down](speed.md) | reading everything once | Dec 22, 13:40 → Dec 25, 21:33 | [14 changes](speed.md#timeline) |

<!-- /navigator -->

## How the work was done

The ideas come from Reiji_Kishigami's own modding, and from people who use the plugin. The code was built with Claude, an AI, in small steps: an idea or a problem, a plan, a first version, and then trying it on a real mod list and fixing what was wrong.

A few rules shaped every feature:

- **Say "can't tell" instead of guessing.**
- **Keep the old version** before anything is changed.
- **Warn, don't block.** It's your mod list.
- **Your own choice goes before the plugin's.**
- **Nothing is sent anywhere** unless you send it.

Thanks to everyone who suggested something or reported a bug. They're named on the pages of what they helped with, and in the credits on [Nexus](https://www.nexusmods.com/skyrimspecialedition/mods/204623).

## How sure is all this?

Each page ends with **What isn't certain**, followed by what the feature is meant to do and what you can expect from it. In general:

- **It was built and tested on one PC,** with Mod Organizer 2.5.2, Skyrim 1.6.1170 and one large mod list. Reports from people on Nexus fixed problems on other setups, but not every setup has been tried.
- **Much of it is worked out, not read.** FOMODs and mods leave many things unsaid, so the plugin uses rules, and rules have exceptions.
- **These pages describe version 2.2.** Details can change in later versions.
- **The pages were written afterwards,** from the code and its history. If a page and the plugin disagree, the plugin is right and the page needs fixing.

**Your reports make it better.** The more people report, the better the rules get. Every installer is written differently, and one PC only has so many of them. A report shows a case the rules haven't met yet. They don't learn by themselves: each report is looked at, and the fix comes in a later version for everyone. [Report something](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/issues).

**The intent:** you miss fewer patches, lose no edits, and can always go back.

**What to expect:** a helper that is right most of the time, says so when it can't tell, and leaves the decision to you.

Something unclear, or wrong? [Open an issue](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/issues).

[← Main page](../../README.md)
