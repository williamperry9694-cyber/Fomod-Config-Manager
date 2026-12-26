# How it was made: Categories

<!-- navigator -->

| ← [Tags](tags.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Badges, filter and the F button](badges.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [The page](#the-page) · [Up to three](#up-to-three) · [What you changed](#what-you-changed) · [The report](#the-report) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · **Categories** (you are here) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

> **Coming with the next update.**

**In short:** the Mod Organizer category of every mod on one page, with what you changed yourself on top, and a report that only has those changes in it.

## The idea

The [Mods page](mods-page.md#categories) already shows the categories, and there you can change them too. But it's a list of everything. If you want to go through the mods without a category, or see what you changed yourself, it's the wrong place. So this is a page of its own, right below [Tags you set](tags.md#tags-you-set), and it works the same way.

The first sketch had three columns, with the categories on the left and the mods to drag onto them. The user wanted it like Tags you set instead. That's one less way of working to learn.

## The page

| Group | What's in it |
|---|---|
| **Categories you changed** | The mods you gave another category, here or on the Mods page |
| **No category** | The mods that don't have one |
| **All the others** | The rest |

**On Nexus** is the category the mod has there, as far as Mod Organizer saved it. If a mod has none in Mod Organizer, one button takes over the one from Nexus. **Change the category** also works for several mods at once.

They stay Mod Organizer's own categories. The plugin only asks it to change them, so both always show the same.

## Up to three

A mod can be more than one thing, like armor and textures. So it can have up to **three** categories. With more than that, they don't say much about the mod any more, and they don't fit next to its name.

Once it has three, the others are grey in the menu, and a line on top says why. If you give a category to several mods at once, the ones that are full stay as they are, and it says which. A mod that already had more in Mod Organizer keeps them.

## What you changed

Mod Organizer doesn't keep track of who gave a mod its category. So the plugin writes down what a mod had before you changed it. That's what **Put it back** uses. If you change it back by hand, it's off the list again.

Categories that are [filled in](mods-page.md#filling-in-categories) from Nexus don't count as yours. And a change you make in Mod Organizer's own window isn't on the list either, because the plugin can't see who made it.

## The report

The button at the bottom reports your changes, and **only the categories**. For each mod it has the name, its number on Nexus, the category there, what the plugin would fill in, and what you made of it. Tags have their own report on the page Tags you set, so neither of them gets mixed up with the other.

With that, the list that turns a Nexus category into one of Mod Organizer's can get better. It opens a page on GitHub that's filled in, and nothing is sent until you submit it. See [how reports are sent](wrong-tags.md#how-reports-are-sent). A mod you already reported isn't sent twice, unless you change it again.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Up to three](#up-to-three) | `ModsPage._cat_set` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>modspage.py</sub> | A mod can have up to three categories. With more, they don't say anything about it any more, and they don't fit next to its name. A mod that already had more in MO2 keeps them. |
| [What you changed](#what-you-changed) | `Changes` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>catpage.py</sub> | MO2 doesn't say who gave a mod its category. So the plugin writes down what a mod had before you changed it here. That's what "Put it back" and the report need. What you change in MO2's own window isn't in here. |
| [The report](#the-report) | `CategoryPage._c_reports` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>catpage.py</sub> | The report has only categories in it: the mod, what Nexus says, what the plugin would fill in, and what you made of it. Tags have a report of their own on "Tags you set". Nothing is sent until you submit it on GitHub. |

<!-- /code -->

<!-- timeline -->

## Timeline

2 changes, oldest first. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;25,&nbsp;17:55 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A page for categories, like Tags you set, with a report for only those | The Mods page has everything in it, so going through just the categories was slow |
| Dec&nbsp;25,&nbsp;18:00 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A mod can have up to three categories | With more, they say little about the mod and do not fit next to its name |

<!-- /timeline -->

## What isn't certain

The number of a mod's Nexus category is only there if Mod Organizer asked Nexus about that mod. For the others the page says "not known".

---

<!-- code parts -->

**Code:** the parts in `catpage.py` and `modspage.py` aren't out yet. They show up here with the next update.

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
