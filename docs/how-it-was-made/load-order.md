# How it was made: Load order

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

## What isn't certain

- Starting LOOT was tested with a stand-in, not with every version of LOOT. If LOOT shows a question or a message, its window stays open until you answer it.
- LOOT's list knows only part of all mods. On the list it was tested with, that was half. The others are still sorted, but with less to go on.
- "No problems" means none of these three were found. Two mods can still change the same thing.

**What it's meant to do:** Tell you about a wrong order before the game crashes, and make sorting safe to try.

**What to expect:** A red status is worth fixing before you play. After sorting, a list of what moved, and a way back.

---

[← All features](README.md) · [Main page](../../README.md)
