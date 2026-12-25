# How it was made: Mods: your whole list

<!-- navigator -->

| ← [Form converter (experimental)](../form-converter.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Tags](tags.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [The list](#the-list) · [Categories](#categories) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** **Mods: your whole list** (you are here) · [Tags](tags.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

> **Coming with the next update.**

**In short:** your whole mod list on one page, with the plugin's tags and Mod Organizer's categories next to each mod.

## The idea

Every other page shows a part of your mods: the ones with a FOMOD, the ones with config files, the ones with an update. No page showed all of them.

So this page has the whole list, under your own separators, with labels next to each mod. It does nothing else on purpose. The first drawing also had a panel with everything about a mod, a place for notes, and tags you make yourself. That was too much for a page that's only about labels.

## The list

The order and the separators are the ones from Mod Organizer. Nothing can be moved here, that's what Mod Organizer's own list is for. You can turn a mod [on and off](tags.md#on-and-off).

**[+]** opens a mod and shows its plugins and config files. They're only looked up at that moment, so a long list stays quick. A double-click goes on to the plugin on the Load order page, or opens the config file in the editor.

Two mods can bring the same plugin. Mod Organizer then lists it once, under the mod whose copy is used. Here, the other mod shows it too, with a line that says whose copy the game uses. Otherwise that mod would seem to have no plugin at all.

## Categories

Mod Organizer already has categories, but they sit in a column most people never open. So there was no need for new tags: the page shows those. A right-click on a mod gives it one, or many mods at once. A right-click on the category itself takes it away, or changes it. Mod Organizer does the change itself, so both always show the same.

They're round, and the plugin's own [tags](tags.md) are square. Those come and go by themselves.

A click on one of the plugin's tags goes to the page where you can fix it. A click on a category shows only the mods that have it.

In the list this was made with, 245 of 254 mods had no category. Mod Organizer can fill them in from Nexus, but only after its own categories are linked to the ones from Nexus. The page tells you how when most of your mods have none.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [The list](#the-list) | `plugins_in` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>modspage.py</sub> | MO2 lists a plugin once, under the mod whose copy is used. This finds the other copies, so that a mod doesn't seem empty. |
|  | `ModsPage._mod_opened` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>modspage.py</sub> | A mod's plugins and config files are only looked up when you open it, so a long list stays quick. |
| [Categories](#categories) | `Categories` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>modspage.py</sub> | MO2 has categories, but hides them in a column. Here they work like tags. They stay MO2's: this reads its list, and asks MO2 to give them to a mod or take them away, so both always show the same. |

<!-- /code -->

<!-- timeline -->

## Timeline

2 changes, oldest first. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;25,&nbsp;04:37 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The Mods page: the whole mod list with the standard tags and MO2 categories. [+] shows plugins and config files | Every page showed a part of the mods, none showed all of them |
| Dec&nbsp;25,&nbsp;07:31 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | ON and OFF: one button in front of the tags. It warns if other mods need the one you turn off | You had to go back to the mod list for it |

<!-- /timeline -->

## What isn't certain

- Mod Organizer's first category list has the same number for two categories, "Voice" and "Tattoos". It only uses the last one, so the page does too.
- The plugin's tags are as good as the pages they come from. An update only shows after Nexus was asked on the Updates page.

---

<!-- code parts -->

**Code:** the parts in `modspage.py` aren't out yet. They show up here with the next update.

<!-- /code parts -->
