# How it was made: Load order

<!-- navigator -->

| ← [Mod checks](mod-checks.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Wrong tags and reports](wrong-tags.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Watching](#watching) · [What counts as a problem](#what-counts-as-a-problem) · [Letting LOOT sort](#letting-loot-sort) · [What really moved](#what-really-moved) · [Going back](#going-back) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · **Load order** (you are here) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

> **Coming with the next update.**

**In short:** it watches your load order and tells you what's wrong, lets LOOT do the sorting, and can always go back.

## The idea

Plugins load from top to bottom, and the order matters. A patch above the mod it's for can crash the game before the main menu. LOOT sorts that very well, but you have to remember to start it, and it doesn't keep your old order in view. So the question was: could the plugin keep an eye on it, and make sorting something you can undo?

## Watching

The order is checked again after every scan, and whenever you turn on or move a plugin. The number in the tab's name is how many problems there are. It only looks. Nothing moves by itself.

![The Load order tab, with one plugin that loads too early](../images/load-order.png)

*From a test: a real list, with one patch put in the wrong place on purpose.*

## What counts as a problem

| Status | What it means |
|---|---|
| **Missing a master** | it needs a plugin that isn't there or is turned off. The game can crash when it starts |
| **Loads too early** | it needs a plugin that loads after it. The game can crash when it starts |
| **Better lower** | LOOT's list says it belongs after a plugin that's below it. The game starts, but something may not work as meant |

The first two come from the plugins themselves, so they're certain. The third comes from LOOT's masterlist, which is already on your PC if you use LOOT.

**Some of LOOT's rules are left out on purpose.** A few only count in certain setups, and LOOT also sorts by groups ("weather mods after city mods"). When the groups were tried here, 24 plugins on a list without any problems were marked as wrong. A warning that's often wrong is worse than none.

## Letting LOOT sort

The plugin doesn't sort anything itself. It starts LOOT through Mod Organizer, with LOOT's own option to sort, save and close:

```mermaid
flowchart LR
    A[Save your order] --> B[LOOT sorts<br>and closes]
    B --> C[Compare<br>both orders]
    C --> D[Show what moved]
    D -->|Keep| E[LOOT's order stays]
    D -->|Put my order back| F[As it was]
```

If LOOT is set up in Mod Organizer, it's started with the settings you gave it there.

## What really moved

If one plugin jumps from place 200 to 150, fifty others shift by one. A list of 51 changes would be true, but useless. So the plugin looks for the smallest set of plugins that explains the new order, and shows only those.

![Two plugins moved, with the reason for one of them](../images/load-order-moves.png)

*From the same test. LOOT was played by a stand-in here, and the second move is made up.*

**Why did it move?** Sometimes that's clear: a plugin it needs loads first now, or LOOT's list has a rule for it. LOOT doesn't give a reason for the rest, so it says that.

## Going back

Your order is saved before every sort, before you go back to another one, and once a day if it changed. The last 40 are kept for each profile. Going back skips plugins that are gone, and puts new ones at the end.

**One thing that would have gone wrong:** Mod Organizer has a command for plugins to set the load order, but it only changes the order in memory. The list on screen stays the same, and nothing is saved. That's not in its manual, but it is in its source code, and so is the way around it.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. From the next update on, the same notes are in the code too, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Watching](#watching) | `PatchWatchDialog.load_scan` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | Asks MO2 for the order, checks it beside MO2, and shows the result. Nothing is changed here. |
| [What counts as a problem](#what-counts-as-a-problem) | `read_rules` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>loadorder.py</sub> | Reads which plugins should load after which from LOOT's list. Rules that only count in some setups are left out, because guessing them wrong would show problems that aren't there. |
|  | `check` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>loadorder.py</sub> | Goes through your order once. A plugin is a problem if something it needs is missing or loads later, or if LOOT's list says it should come after a plugin that's below it. |
| [Letting LOOT sort](#letting-loot-sort) | `PatchWatchDialog._load_sort` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | The whole sort: save your order, let LOOT sort, compare, and show what moved. You decide what happens then. |
|  | `find_loot` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>loadorder.py</sub> | Finds LOOT: the one set up in MO2 first (with its own settings), then the one you picked, then the usual folders. |
|  | `run_loot` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>loadorder.py</sub> | Starts LOOT through MO2, so it sees your mods. LOOT sorts, saves and closes by itself; MO2 waits for that. |
| [What really moved](#what-really-moved) | `moves` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>loadorder.py</sub> | If one plugin jumps up, all others shift by one, but only that one really moved. This finds the smallest set of plugins that explains the new order. |
| [Going back](#going-back) | `Orders.add` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>loadorder.py</sub> | Saves the order as it is now. If the newest saved one is the same, that one is used, so the list stays short. |
|  | `put` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>loadorder.py</sub> | MO2's setLoadOrder only changes the order in memory. Moving the last plugin to the place it's already in makes MO2 redraw the list and save it. |

<!-- /code -->

<!-- timeline -->

## Timeline

One change so far. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;23,&nbsp;23:01 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The Load order tab: finds plugins in the wrong place, sorts with LOOT, shows what moved, and can put your order back | LOOT sorts well, but you have to remember it, and going back was up to you |

<!-- /timeline -->

## What isn't certain

- Starting LOOT was tested with a stand-in, not with every version of LOOT. If LOOT shows a question or a message, its window stays open until you answer it.
- LOOT's list knows only part of all mods. On the list it was tested with, that was half. The others are still sorted, but with less to go on.
- "No problems" means none of these three were found. Two mods can still change the same thing.

**What it's meant to do:** Tell you about a wrong order before the game crashes, and make sorting safe to try.

**What to expect:** A red status is worth fixing before you play. After sorting, a list of what moved, and a way back.

---

<!-- code parts -->

**Code:** the parts in `__init__.py` and `loadorder.py` aren't out yet. They show up here with the next update.

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
