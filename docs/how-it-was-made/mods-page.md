# How it was made: Mods: your whole list

<!-- navigator -->

| ← [Form converter (experimental)](../form-converter.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Managing mods](managing-mods.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [The list](#the-list) · [Categories](#categories) · [Filling in categories](#filling-in-categories) · [The panel](#the-panel) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** **Mods: your whole list** (you are here) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

> **Coming with the next update.**

**In short:** your whole mod list on one page, with the plugin's tags and Mod Organizer's categories next to each mod.

## The idea

Every other page shows a part of your mods: the ones with a FOMOD, the ones with config files, the ones with an update. No page showed all of them.

So this page has the whole list, under your own separators, with labels next to each mod. It does nothing else on purpose. The first drawing also had a panel with everything about a mod, a place for notes, and tags you make yourself. That was too much for a page that's only about labels.

## The list

The order and the separators are the ones from Mod Organizer. You can turn a mod [on and off](tags.md#on-and-off), and [move it](managing-mods.md).

**[+]** opens a mod and shows its plugins and config files. They're only looked up at that moment, so a long list stays quick. A double-click goes on to the plugin on the Load order page, or opens the config file in the editor.

What the mod's tags are about is on top, each with its own tag. A click on one opens it in [the panel](#the-panel). Without that, you saw the tag, opened the mod to see what it was about, and only found its plugins and texts.

Two mods can bring the same plugin. Mod Organizer then lists it once, under the mod whose copy is used. Here, the other mod shows it too, with a line that says whose copy the game uses. Otherwise that mod would seem to have no plugin at all.

## Categories

Mod Organizer already has categories, but they sit in a column most people never open. So there was no need for new tags: the page shows those. A right-click on a mod gives it one, or many mods at once. A right-click on the category itself takes it away, or changes it. Mod Organizer does the change itself, so both always show the same.

They're round, and the plugin's own [tags](tags.md) are square. Those come and go by themselves.

A click on one of the plugin's tags opens [the panel](#the-panel) where you can fix it. A click on a category shows only the mods that have it.

In the list this was made with, 245 of 254 mods had no category. So there's a **Fill them in** link under the list.

## Filling in categories

At first the page only told you how to do it in Mod Organizer: refresh from Nexus, import, auto assign. Somebody followed that step by step, and nothing happened. The list that Mod Organizer had imported was empty, and it didn't say so.

But Mod Organizer saves the number of a mod's Nexus category with every mod. So the plugin uses that number, and nothing has to be asked online. It shows what it's going to do first. Mods that have a category already stay as they are, and **Undo** takes it all away again until you close Mod Organizer.

It only knows the numbers that were checked with real mods. A mod with another one is left alone.

## The panel

A click on a tag opens what it's about in a panel next to the list. It used to take you to another page, and then you had to find your way back for the next mod. That's how Please Define already worked here. Now all of them do.

| Tag | What you get |
|---|---|
| Needs patch, Not needed | The patch, why, and the button to install or remove it |
| Missing master, Load order | What it needs, and **Turn this plugin off** or **Sort with LOOT** |
| Mod check | What's wrong and how to fix it, with **Fix**, **Find the mod** or **Edit file** if that helps |
| Update | Everything from the Updates page, with its buttons |
| Replaced, Edited | The file itself, in the same editor as on the Config files page |

**Updates and Config files aren't made a second time.** Their panel moves over here, and goes back when you open its page. So it always does the same in both places, and text you haven't saved stays in it.

If a mod has several things with the same tag, **‹** and **›** go through them. The orange link on top still takes you to the page.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [The list](#the-list) | `plugins_in` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>modspage.py</sub> | MO2 lists a plugin once, under the mod whose copy is used. This finds the other copies, so that a mod doesn't seem empty. |
|  | `ModsPage._mod_opened` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>modspage.py</sub> | A mod's plugins and config files are only looked up when you open it, so a long list stays quick. |
|  | `ModsPage._mod_tagged` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>modspage.py</sub> | What a mod's tags are about is on top when you open it: the option, the plugin or the file itself, with the tag. A click opens it in the panel next to the list. The rest of its files come after that. |
| [Categories](#categories) | `Categories` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>modspage.py</sub> | MO2 has categories, but hides them in a column. Here they work like tags. They stay MO2's: this reads its list, and asks MO2 to give them to a mod or take them away, so both always show the same. |
| [Filling in categories](#filling-in-categories) | `ModsPage._cat_says` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>modspage.py</sub> | MO2 saves the number of a mod's Nexus category with every mod, but doesn't use it by itself. Its own way to do that can end with an empty list, without saying so. This goes by the saved numbers: nothing is asked online. |
| [The panel](#the-panel) | `UI_STATE` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>askpage.py</sub> | One panel for every tag. A mod can have several things with the same tag: then you get them one after the other. The text and the answers are the same as on the page the tag comes from. |
|  | `AskPanel.borrow` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>askpage.py</sub> | Updates and Config files have a whole panel of their own, with an editor or a list of versions in it. It isn't made a second time: the panel itself comes over here, and goes back when you open its page or close this one. |

<!-- /code -->

<!-- timeline -->

## Timeline

8 changes, oldest first. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;25,&nbsp;04:37 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The Mods page: the whole mod list with the standard tags and MO2 categories. [+] shows plugins and config files | Every page showed a part of the mods, none showed all of them |
| Dec&nbsp;25,&nbsp;07:31 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | ON and OFF: one button in front of the tags. It warns if other mods need the one you turn off | You had to go back to the mod list for it |
| Dec&nbsp;25,&nbsp;15:47 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Fill them in: gives mods the category they have on Nexus | The steps for doing it in Mod Organizer were followed, and nothing happened |
| Dec&nbsp;25,&nbsp;15:59 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A mod with Please Define shows the options it is about when you open it | You saw the tag, but not what it was for |
| Dec&nbsp;25,&nbsp;17:49 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Every tag opens a panel next to the list | It took you to another page, and then you had to find your way back |
| Dec&nbsp;25,&nbsp;17:49 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Open a mod, and the files its tags are about are on top | Only Please Define did that |
| Dec&nbsp;25,&nbsp;18:31 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Filling the list again could leave two mods selected | The line you are on was selected too, next to the one you picked |
| Dec&nbsp;25,&nbsp;18:48 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | The panel opens as wide as you made it | It went back to its own width every time |

<!-- /timeline -->

## What isn't certain

- Mod Organizer's first category list has the same number for two categories, "Voice" and "Tattoos". It only uses the last one, so the page does too.
- The plugin's tags are as good as the pages they come from. An update only shows after Nexus was asked on the Updates page.

---

<!-- code parts -->

**Code:** the parts in `askpage.py` and `modspage.py` aren't out yet. They show up here with the next update.

<!-- /code parts -->
