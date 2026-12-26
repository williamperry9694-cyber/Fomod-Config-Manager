# How it was made: Load order

<!-- navigator -->

| ← [Mod checks](mod-checks.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Updates](updates.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Watching](#watching) · [What counts as a problem](#what-counts-as-a-problem) · [Letting LOOT sort](#letting-loot-sort) · [What really moved](#what-really-moved) · [Turned off](#turned-off) · [Dragging](#dragging) · [What you see while dragging](#what-you-see-while-dragging) · [Locked](#locked) · [Going back](#going-back) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · **Load order** (you are here) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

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

## Turned off

The list has the plugins that are turned off on top, then the problems, then the rest in load order. That's only how they're shown: the number in front is still the real place, and nothing moves.

A plugin that's off can be turned on from here, or several at once. It stays where it is. If it needs something that's off too, you can turn on all of it together. If it needs something you don't have, there's a warning first, and you can still go on.

What a plugin turns on is only turned on in Mod Organizer's memory. It took reading Mod Organizer's own code to see that. The same small nudge as for the order makes it save. Patches that are switched on after installing had the same gap.

When you turn one on, it leaves this group for its place further down. The list goes there with it and selects it, so you see where it ended up.

## Dragging

You can drag plugins up and down, into **Turned off**, and out of it again. The list moves while you drag, so you see the new order and the new numbers before you let go. MO2 only gets it when you let go, and Esc puts it back.

**Where it stops.** A plugin has to load below everything it needs, and above everything that needs it. The game's own files come first, and `.esm` and `.esl` files come before the `.esp` files. If you drag past one of those limits, the plugin stays at the last place that works, and the panel on the right says why. MO2 has the same limits, but it doesn't tell you about them.

**What it causes.** Going against LOOT's list is allowed, because the game still starts. So is turning off something that others need. The panel tells you what would go wrong and how to fix it, before you let go. After that it stays there until you select another plugin.

**Undo.** Every change here has an Undo at the bottom, also turning plugins on and off. The order from before your first move of the day is under Saved orders too.

The first plan was the drag and drop that comes with Qt, but that one only draws a line where the plugin will land. Following the mouse ourselves lets the rows move for real.

## What you see while dragging

The plugin lifts off and hangs on your mouse, a bit to the side. An open gap with an outline shows where it lands if you let go now, and the other rows slide out of the way. Let go, and it glides into the gap and lights up for a moment. If it can't go any further, the gap stays behind while the plugin follows your mouse, so you see right away where the limit is.

Before this, the rows jumped to their new place at once. That was correct, but with 200 rows that look alike you could hardly tell that anything had moved.

A teal copy stays where the plugin came from, for as long as you hold it. So **teal is where it was, and orange is where it lands**. The teal copy isn't really in the list: the rows below it are only drawn lower, and the mouse is told the same. Drop it on the teal row, or press Esc, and nothing has changed. The Mods page does the same, also for separators and for several mods from different places.

If you drag several, up to five of them hang on the mouse, with the number next to them. If animations are turned off in Windows, nothing slides or lights up, but you still see the gap.

## Locked

Click a padlock and LOOT can't change what that plugin wins or loses against any more. Locked plugins are also listed at the top of the page, to find them by. A click there jumps to the plugin's real place. Locks are kept for each profile.

The game's own files have a grey padlock that's always closed. The game loads them in a fixed order, and nobody can change that. They had no padlock at first, but an empty column looked like something was missing.

The Creation Club files are together in one line that you can fold open. There are more than 70 of them, and there's nothing you can change about them, so they only pushed your own plugins down. If one of them does have a problem, it's still at the top, under Problems.

**What it's tied to.** The first version kept the plugin's number. But a number says nothing once everything around it moves. What matters is which plugins change the same things, like the same sword or the same room, because then the lower one wins. So a locked plugin is tied to the last one above it that it needs, or that changes the same things. That's its anchor.

**When LOOT sorts.** LOOT knows nothing about locks, so it sorts everything as usual. After that, each locked plugin goes back behind its anchor, as far from it as before. If the anchor stayed, it stays. If LOOT moved the anchor, it goes along. Everything it wins against stays above it, and everything that wins against it stays below. Other plugins make room if they have to. If nothing else changes the same things, the plugin keeps its number.

**The same thing, but really different.** Two plugins only count if they say something different about the same entry. At first, almost every plugin seemed tied to almost every other one. The cause was leftovers from the Creation Kit: `Data\Textures` in one and `data\textures` in the other, or random bytes the game never reads. Those are ignored now.

**Speed and memory.** This reads every plugin once, 1.1 million entries in the setup it was built with. That takes a few seconds in the background, and only if something is locked. After that, only changed files are read. The first version loaded whole files and used about 270 MB for a moment. Now it only looks at the parts it needs: 12 MB for 24 locked plugins, and 100 MB with the three biggest ones locked.

**What it can't do.** It only works when you sort from this page. If you start LOOT yourself, nothing puts them back. It looks at plugins only, not at textures or meshes: those go by the order in Mod Organizer's left list.

If a lock would make a plugin load before something it needs, that lock gives way, and you're told which one. If LOOT's list says a locked plugin should be somewhere else, it isn't counted as a problem, because you chose that place.

This was checked with 300 made-up sorts of a real list of 289 plugins, with up to 40 locks. All 46,748 pairs that matter stayed the right way around.

## Going back

Your order is saved before every sort, before you go back to another one, and once a day if it changed. The last 40 are kept for each profile. Going back skips plugins that are gone, and puts new ones at the end.

**One thing that would have gone wrong:** Mod Organizer has a command for plugins to set the load order, but it only changes the order in memory. The list on screen stays the same, and nothing is saved. That's not in its manual, but it is in its source code, and so is the way around it.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Watching](#watching) | [`PatchWatchDialog.load_scan`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L5123-L5153)<br><sub>\_\_init\_\_.py</sub> | Asks MO2 for the order, checks it beside MO2, and shows the result. Nothing is changed here. |
| [What counts as a problem](#what-counts-as-a-problem) | [`read_rules`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L23-L53)<br><sub>loadorder.py</sub> | Reads which plugins should load after which from LOOT's list. Rules that only count in some setups are left out, because guessing them wrong would show problems that aren't there. |
|  | [`check`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L100-L137)<br><sub>loadorder.py</sub> | Goes through your order once. A plugin is a problem if something it needs is missing or loads later, or if LOOT's list says it should come after a plugin that's below it. |
| [Letting LOOT sort](#letting-loot-sort) | [`PatchWatchDialog._load_sort`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L5774-L5804)<br><sub>\_\_init\_\_.py</sub> | The whole sort: save your order, let LOOT sort, compare, and show what moved. You decide what happens then. |
|  | [`find_loot`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L503-L523)<br><sub>loadorder.py</sub> | Finds LOOT: the one set up in MO2 first (with its own settings), then the one you picked, then the usual folders. |
|  | [`run_loot`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L548-L558)<br><sub>loadorder.py</sub> | Starts LOOT through MO2, so it sees your mods. LOOT sorts, saves and closes by itself; MO2 waits for that. |
| [What really moved](#what-really-moved) | [`moves`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L255-L274)<br><sub>loadorder.py</sub> | If one plugin jumps up, all others shift by one, but only that one really moved. This finds the smallest set of plugins that explains the new order. |
| [Turned off](#turned-off) | [`PatchWatchDialog._load_follow`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L5292-L5309)<br><sub>\_\_init\_\_.py</sub> | A plugin you turn on leaves the group on top, for its place further down. The list goes there with it, and selects it. That waits until MO2 says it's on, because the list can be filled a few times before that. |
|  | [`PatchWatchDialog._load_turn_on`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L5462-L5465)<br><sub>\_\_init\_\_.py</sub> | Turns plugins on where they are. If one needs something that's off or missing, you're asked first. |
|  | [`needs`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L142-L158)<br><sub>loadorder.py</sub> | A plugin that's turned on needs its masters too. This finds the ones that are off, also the masters of those. |
| [Dragging](#dragging) | [`PatchWatchDialog._load_change`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L5510-L5546)<br><sub>\_\_init\_\_.py</sub> | Everything you change on this page by hand goes through here: MO2 gets it, it's in History, and it can be undone. |
|  | [`PatchWatchDialog.drag_over`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L5586-L5636)<br><sub>\_\_init\_\_.py</sub> | The mouse is over another row: the dragged plugins take its place, and it moves up or down. If they aren't allowed there, they stop at the last place that is. |
|  | [`Lift`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/dragging.py#L21-L467)<br><sub>dragging.py</sub> | Moves the rows while you drag, so you see the new order before you let go. It follows the mouse itself instead of using Qt's own drag and drop, because that one only shows a line, and takes the rows out of the list by itself. |
|  | [`DragList`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loaddrag.py#L12-L65)<br><sub>loaddrag.py</sub> | The load order list. How dragging looks and follows the mouse is in dragging.py. |
|  | [`DragList.put_rows`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loaddrag.py#L41-L65)<br><sub>loaddrag.py</sub> | Puts these rows at these places. Only rows that really have to move are touched, which keeps it smooth. |
|  | [`place`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L202-L232)<br><sub>loadorder.py</sub> | Where plugins really go when you drag them somewhere. They stop at what would crash the game: a plugin has to stay below everything it needs, and above everything that needs it. An .esm or .esl always stays above the .esp files. |
|  | [`causes`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L237-L244)<br><sub>loadorder.py</sub> | Checks the order you'd get before anything is changed, and keeps only what's new compared to now. |
| [What you see while dragging](#what-you-see-while-dragging) | [`Lift._high`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/dragging.py#L161-L163)<br><sub>dragging.py</sub> | The rows really are in their new order already. This only draws them a bit off for a moment, and lets them slide to where they are. The dragged ones hang on the mouse, and an outline shows where they'd land. With animations turned off in Windows, nothing slides or lights up. |
|  | [`Lift._leave`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/dragging.py#L177-L202)<br><sub>dragging.py</sub> | The dragged rows leave a teal copy where they came from. That copy isn't a row of the list: the rows below it are only drawn lower, and the mouse is told the same. So whatever counts rows never sees it. |
|  | [`Lift._aim`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/dragging.py#L290-L312)<br><sub>dragging.py</sub> | The gap opens where the mouse is: the row there makes room. This is worked out as if the dragged rows weren't in the list, only their teal copy. So a row that makes room can't change the answer, or the list would jump back and forth. |
| [Locked](#locked) | [`PatchWatchDialog._load_ties`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L5168-L5188)<br><sub>\_\_init\_\_.py</sub> | Looks up what the locked plugins are tied to, after the list is already shown. The first time it reads all plugins, which takes a few seconds. After that only changed files are read. |
|  | [`PatchWatchDialog._load_click`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L5372-L5389)<br><sub>\_\_init\_\_.py</sub> | A click on a padlock locks or unlocks. A click on a line under Locked goes to the plugin's real place in the list. |
|  | [`children`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L320-L326)<br><sub>loadorder.py</sub> | What a locked plugin is tied to: the plugins above it that it needs or that change the same things, and the ones below it that need it or change the same things. The last one above is its anchor. |
|  | [`hold`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L345-L403)<br><sub>loadorder.py</sub> | LOOT doesn't know about locks, so it sorts everything. After that, each locked plugin goes back behind its anchor, as far from it as before. So it stays if the anchor stayed, and goes along if LOOT moved the anchor. What was above it and matters stays above, and what was below it and matters stays below. |
|  | [`content`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/ties.py#L44-L65)<br><sub>ties.py</sub> | What an entry says, in a form that can be compared. Packed entries are unpacked first, because the same content can be packed in different ways. What the Creation Kit adds by itself is left out. |
|  | [`opened`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/ties.py#L88-L91)<br><sub>ties.py</sub> | Opens a plugin without loading it into memory. Some are over 60 MB, and only a small part of each is needed. |
|  | [`Ties.find`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/ties.py#L115-L136)<br><sub>ties.py</sub> | Reads the locked plugins fully, and then looks for the same entries in the others. An entry only counts if the two say something different about it: if both say the same, it doesn't matter which one wins. Only pairs that are new or changed are read, so one new mod means reading one file more, not all of them. |
| [Going back](#going-back) | [`Orders.add`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L430-L443)<br><sub>loadorder.py</sub> | Saves the order as it is now. If the newest saved one is the same, that one is used, so the list stays short. |
|  | [`save_list`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L484-L487)<br><sub>loadorder.py</sub> | What a plugin changes in MO2's plugin list, the order or what's on, is only changed in memory. Moving the last plugin to the place it's already in makes MO2 redraw the list and save it. The order stays the same. |

<!-- /code -->

<!-- timeline -->

## Timeline

10 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;23,&nbsp;23:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/e888112?short_path=f925336#diff-f925336ce1f7ef9820b525d4d2284f83503a8f92dd01a28e0cf02a321c8fe6c9) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The Load order tab: finds plugins in the wrong place, sorts with LOOT, shows what moved, and can put your order back | LOOT sorts well, but you have to remember it, and going back was up to you |
| [Dec&nbsp;25,&nbsp;02:08](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b532718?short_path=f925336#diff-f925336ce1f7ef9820b525d4d2284f83503a8f92dd01a28e0cf02a321c8fe6c9) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Problems and turned off plugins on top, and you can turn them on from here | They were at the very bottom of 295 lines |
| [Dec&nbsp;25,&nbsp;02:24](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7c27204?short_path=f925336#diff-f925336ce1f7ef9820b525d4d2284f83503a8f92dd01a28e0cf02a321c8fe6c9) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Drag plugins to move them, or to turn them on or off. The list moves while you drag | It tells you what a move would cause before you let go |
| [Dec&nbsp;25,&nbsp;02:35](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b3eff13?short_path=f925336#diff-f925336ce1f7ef9820b525d4d2284f83503a8f92dd01a28e0cf02a321c8fe6c9) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A padlock for each plugin: LOOT can't move the locked ones | Sometimes you know better than LOOT |
| [Dec&nbsp;25,&nbsp;03:11](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/35ac568?short_path=f925336#diff-f925336ce1f7ef9820b525d4d2284f83503a8f92dd01a28e0cf02a321c8fe6c9) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | A locked plugin stays behind the plugin that matters to it, not at a number | A number says nothing when everything around it moves |
| [Dec&nbsp;25,&nbsp;07:31](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/dbaa337) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Turn a plugin on or off with a click on its tag | The tag already said whether it was on |
| [Dec&nbsp;25,&nbsp;14:42](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/1ce4cbb) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The game's own plugins have a grey padlock | The empty column looked like something was missing |
| [Dec&nbsp;25,&nbsp;14:46](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/254cd63) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The Creation Club plugins are together in one line that folds open | There are more than 70, and nothing about them can be changed |
| [Dec&nbsp;25,&nbsp;18:03](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/4561c4b) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Dragging is animated: the plugin lifts off, a gap shows where it lands, and the others slide out of the way | The rows jumped to their place, and you could hardly tell that anything had moved |
| [Dec&nbsp;25,&nbsp;18:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/1d8ff06) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The padlock says that a plugin is locked relative to the relevant mod above it | It sounded like the plugin stays at one fixed spot |

<!-- /timeline -->

## What isn't certain

- Starting LOOT was tested with a stand-in, not with every version of LOOT. If LOOT shows a question or a message, its window stays open until you answer it.
- LOOT's list knows only part of all mods. On the list it was tested with, that was half. The others are still sorted, but with less to go on.
- "No problems" means none of these three were found. Two mods can still change the same thing.

**What it's meant to do:** Tell you about a wrong order before the game crashes, and make sorting safe to try.

**What to expect:** A red status is worth fixing before you play. After sorting, a list of what moved, and a way back.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>__init__.py</code> (8 parts)</summary>

**`PatchWatchDialog.load_scan`**: Asks MO2 for the order, checks it beside MO2, and shows the result. Nothing is changed here. [Lines 5123 to 5153](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L5123-L5153)

```python
def load_scan(self):
    self._stale.discard(self.TAB_LOAD)
    if getattr(self, '_load_running', False):
        self._load_again = True
        return
    try:
        plugins = loadorder.read(self.p._org)
    except Exception as e:
        self._load_rows, self._load_tied = [], {}
        self._fill_load()
        self.l_note.setText(tr("This MO2 doesn't tell plugins the load order: {e}", e=e))
        return
    self._load_running = True
    rules, locked = self.p.load_rules, list(self.p.locks.of(self.p.profile_name()))

    def work():
        rules.load()
        return loadorder.check(plugins, rules, locked)

    def done(rows):
        self._load_running = False
        if rows is not None:
            self._load_rows, self._load_tied = rows, {}
        self._fill_load()
        self._mods_changed()
        if getattr(self, '_load_again', False):
            self._load_again = False
            self.load_scan()
        elif rows and locked:
            self._load_ties(locked)
    self.p.run_bg(work, done)
```

**`PatchWatchDialog._load_ties`**: Looks up what the locked plugins are tied to, after the list is already shown. The first time it reads all plugins, which takes a few seconds. After that only changed files are read. [Lines 5168 to 5188](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L5168-L5188)

```python
def _load_ties(self, locked):
    if getattr(self, '_ties_running', False):
        self._ties_again = True
        return
    self._ties_running = True
    files = self._load_files()

    def done(got):
        self._ties_running = False
        if got is not None and got != self._load_same:
            self._load_same, self._load_tied = got, {}
            self._fill_load()
        if getattr(self, '_ties_again', False):
            self._ties_again = False
            self._load_ties(list(self.p.locks.of(self.p.profile_name())))
    mine = {n.lower() for v in self.p.locks.items.values() for n in v}

    def work():
        self.p.ties.forget([p for n, p in files.items() if n.lower() in mine])
        return self.p.ties.find(locked, files)
    self.p.run_bg(work, done)
```

**`PatchWatchDialog._load_follow`**: A plugin you turn on leaves the group on top, for its place further down. The list goes there with it, and selects it. That waits until MO2 says it's on, because the list can be filled a few times before that. [Lines 5292 to 5309](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L5292-L5309)

```python
def _load_follow(self):
    names, until = getattr(self, '_load_goto', None) or ((), 0)
    its = [self._load_items[n] for n in names if n in self._load_items]
    its = [x for x in its if x.data(0, MOD_ROLE)['state'] != 'off']
    if not names or time.time() > until:
        self._load_goto = None
    elif its:
        self._load_goto, t = None, self.load
        t.setCurrentItem(its[0])
        for x in its[1:]:
            x.setSelected(True)
        name = its[0].text(2)

        def go():                                               # after the list put its old place back
            x = self._load_items.get(name)
            if x is not None and not t.viewport().rect().contains(t.visualItemRect(x).center()):
                t.scrollToItem(x, QAbstractItemView.ScrollHint.PositionAtCenter)
        QTimer.singleShot(0, go)
```

**`PatchWatchDialog._load_click`**: A click on a padlock locks or unlocks. A click on a line under Locked goes to the plugin's real place in the list. [Lines 5372 to 5389](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L5372-L5389)

```python
def _load_click(self, it, col):
    if it is self.l_club and self._drag is None:
        return self._club_show(flip=True)
    r, ref = it.data(0, MOD_ROLE), it.data(0, LOCK_ROLE)
    name = ref or (r and r['name'])
    if not name or self._drag is not None:
        return
    if col == 1 and loadorder.fixed(name):
        self.status.setText(FIXED_TIP)
    elif col == 1:
        self._load_lock([name], name.lower() not in {n.lower() for n in self.p.locks.of(self.p.profile_name())})
    elif ref:
        for k in range(self.load.topLevelItemCount()):
            x = self.load.topLevelItem(k)
            if (x.data(0, MOD_ROLE) or {}).get('name') == name:
                self.load.setCurrentItem(x)
                self.load.scrollToItem(x, QAbstractItemView.ScrollHint.PositionAtCenter)
                break
```

**`PatchWatchDialog._load_turn_on`**: Turns plugins on where they are. If one needs something that's off or missing, you're asked first. [Lines 5462 to 5465](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L5462-L5465)

```python
def _load_turn_on(self):
    want = self._load_ask_on(self._load_off())
    if want:
        self._load_change(None, on=want)
```

**`PatchWatchDialog._load_change`**: Everything you change on this page by hand goes through here: MO2 gets it, it's in History, and it can be undone. [Lines 5510 to 5546](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L5510-L5546)

```python
def _load_change(self, order, on=(), off=(), moved=()):
    p, org = self.p, self.p._org
    now, on, off = loadorder.names(org), list(on), list(off)
    if order is not None and ([x.lower() for x in order] == [x.lower() for x in now]):
        order, moved = None, ()
    if order is None and not on and not off:
        return
    mine = p.orders.of(p.profile_name())
    if order is not None and not (mine and mine[0]['label'] == 'Before moving plugins' and mine[0]['time'][:10] == f'{datetime.date.today()}'):
        p.orders.add(now, p.profile_name(), 'Before moving plugins')        # one a day: Undo is for the single moves
    try:
        left = loadorder.change(org, order, on, off)
    except Exception as e:
        crashlog.log('Error changing the load order', traceback.format_exc())
        QMessageBox.warning(self, tr('Load order'), tr('MO2 didn\'t change it: {e}', e=e))
        self.load_scan()
        return
    on, off = [n for n in on if n not in left], [n for n in off if n not in left]
    said = []
    for names, one, many, log in ((on, 'Turned on {name}', 'Turned on {n} plugins', 'Turned on {n} plugin{s}'), (off, 'Turned off {name}', 'Turned off {n} plugins', 'Turned off {n} plugin{s}'),
                                  ([n for n in moved if n not in on], 'Moved {name}', 'Moved {n} plugins', 'Moved {n} plugin{s} in the load order')):
        if names:
            said.append(tr(one, name=names[0]) if len(names) == 1 else tr(many, n=len(names)))
            then = {n.lower(): i for i, n in enumerate(loadorder.names(org))}
            was = {n.lower(): i for i, n in enumerate(now)}
            p._history.add(tr(log, n=len(names), s='s' * (len(names) != 1)),
                           [f'{n}: {was[n.lower()]} → {then[n.lower()]}' if order is not None and was[n.lower()] != then[n.lower()] else n for n in names])
    if said:
        self._load_done = self._load_done[-29:] + [{'was': now, 'now': loadorder.names(org), 'moved': order is not None, 'on': on, 'off': off, 'what': said[0]}]
    if on or off:
        p._rescan_async(lambda todo: setattr(p, '_known_todo', todo))       # patches depend on what's on
    if left:
        QMessageBox.information(self, tr('Load order'), tr('MO2 kept these as they were:\n{list}\n\nThat happens with files the game always loads, and with light plugins (.esl) if the game can\'t load them.',
                                list='\n'.join(f'  • {n}' for n in left[:12])))
    self._load_said = ('✓ ' + ', '.join(html.escape(x) for x in said) if said else '', time.time() + 6)
    self._load_goto = (on, time.time() + 20) if on else None
    self.load_scan()
```

**`PatchWatchDialog.drag_over`**: The mouse is over another row: the dragged plugins take its place, and it moves up or down. If they aren't allowed there, they stop at the last place that is. [Lines 5586 to 5636](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L5586-L5636)

```python
def drag_over(self, it):
    d, t = self._drag, self.load
    if it is not None and it.parent() is not None:              # one of the Creation Club: they go as one line
        it = it.parent()
    if it is not None and it in d['items']:
        return True
    if it is not None and it.data(0, LOCK_ROLE):
        return False                                            # the lines under Locked are only there to find them
    # NOTE: this runs on every step of the mouse, so nothing here may ask the rows themselves: with 3,000 of them that stutters
    lines, name = d['lines'], self._load_names
    at = {id(x): k for k, x in enumerate(lines)}
    k = at[id(it)] if it is not None else len(lines) - 1
    ok = at[id(self.l_heads['ok'])]
    bad = at[id(self.l_heads['bad'])] if 'bad' in self.l_heads else ok
    if k >= ok:
        mine = {id(x) for x in d['items']}
        down = d['zone'] == 'ok' and k > min(at[i] for i in mine) or it is None
        if d['zone'] != 'ok' and not down:                      # coming in: below the row you're on
            down = True
        up = k if down else k - 1
        while up > ok and id(lines[up]) in mine:
            up -= 1
        after = name[id(lines[up])] if up > ok else ''
        if (d['zone'], d['after']) == ('ok', after):
            return not d['stop']
        order, stop = loadorder.place(self._load_rows, d['names'], after)
        same = d['zone'] == 'ok' and order == d['order']
        d.update(zone='ok', after=after, order=order, stop=stop)
        if not same:
            num = {n: i for i, n in enumerate(order)}
            want = sorted([x for x in lines[ok + 1:] if id(x) not in mine] + d['items'], key=lambda x: num[name[id(x)]])
            d['lines'] = [x for x in lines[:ok + 1] if id(x) not in mine] + want
            t.put_rows(d['items'], lambda: t.indexOfTopLevelItem(self.l_heads['ok']) + 1, want)
            self._drag_numbers(num)
        if not self._drag_look.isActive():                      # not start() again: while the list scrolls it would never get there
            self._drag_look.start()
        return not stop
    top = at[id(self.l_heads['off'])]
    if top <= k < bad:
        if d['zone'] != 'off':
            d.update(zone='off', after=None, order=None, stop={})
            mine = {id(x) for x in d['items']}
            num = {r['name']: r['at'] for r in self._load_rows}
            want = sorted([x for x in lines[top + 1:bad] if id(x) not in mine] + d['items'], key=lambda x: num[name[id(x)]])
            d['lines'] = lines[:top + 1] + want + [x for x in lines[bad:] if id(x) not in mine]
            t.put_rows(d['items'], lambda: t.indexOfTopLevelItem(self.l_heads['off']) + 1, want)
            self._drag_numbers(num)
            if not self._drag_look.isActive():
                self._drag_look.start()
        return True
    return False                                                # Problems isn't a place to put something
```

**`PatchWatchDialog._load_sort`**: The whole sort: save your order, let LOOT sort, compare, and show what moved. You decide what happens then. [Lines 5774 to 5804](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L5774-L5804)

```python
def _load_sort(self):
    p, org = self.p, self.p._org
    exe, args = loadorder.find_loot(org, str(p._setting('loot_exe') or '').strip())
    if not exe:
        if QMessageBox.question(self, tr('Sort with LOOT'), tr('LOOT wasn\'t found. It\'s a free program that sorts your load order '
                                   '(loot.github.io).\n\nIf you have it, show where LOOT.exe is?')) != QMessageBox.StandardButton.Yes:
            return
        exe = QFileDialog.getOpenFileName(self, tr('Where is LOOT.exe?'), '', tr('LOOT (LOOT.exe)'))[0]
        if not exe:
            return
        org.setPluginSetting(p.name(), 'loot_exe', exe)
    if QMessageBox.question(
            self, tr('Sort with LOOT'), tr('LOOT will open, sort your plugins and close by itself. MO2 waits until it\'s done.\n\nYour order is saved first. '
               'Afterwards you see what moved, and can put it back.\n\nSort now?')) != QMessageBox.StandardButton.Yes:
        return
    try:
        plugins = loadorder.read(org)
        game = org.managedGame()
        args = loadorder.arguments(args, game.gameName(), game.gameDirectory().absolutePath())
    except Exception as e:
        QMessageBox.warning(self, tr('Sort with LOOT'), tr('Nothing was changed.\n\n{e}', e=e))
        return
    old = [x['name'] for x in plugins]
    saved = p.orders.add(old, p.profile_name(), 'Before sorting')
    since = time.time()
    self.l_sort.setEnabled(False)
    try:
        wrong = loadorder.run_loot(org, exe, args)
    finally:
        self.l_sort.setEnabled(True)
    QTimer.singleShot(400, lambda: self._load_sorted(plugins, saved, wrong, loadorder.loot_errors(args, since)))
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py)

</details>

<details><summary><code>dragging.py</code> (4 parts)</summary>

**`Lift`**: Moves the rows while you drag, so you see the new order before you let go. It follows the mouse itself instead of using Qt's own drag and drop, because that one only shows a line, and takes the rows out of the list by itself. [Lines 21 to 467](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/dragging.py#L21-L467)

<details><summary>Show all 447 lines</summary>

```python
class Lift:
    """For a QTreeWidget. It has: take(items, held) -> the rows that go along, or nothing; over(row or None) -> is that allowed; finish(ok);
    key(row) -> what tells it apart from the others, the same all the time while dragging; label(row) -> the same, also after the list is filled again."""

    def __init__(self):
        super().__init__()
        self.live, self._at, self._no, self._held, self._mine = False, None, False, None, set()
        self.setDragEnabled(True)               # so that pressing on one of several selected rows keeps them selected
        self._roll = QTimer(self)
        self._roll.setInterval(30)
        self._roll.timeout.connect(self._scroll)
        self._items, self._grab, self._press = [], 0, None      # what's dragged, how far into the block of rows the mouse has it, where it began
        self._slide, self._land, self._lit = {}, {}, {}         # {row or name: (pixels, since when)} and {name: since when}
        self._left, self._moved, self._low, self._ok = [], False, False, True   # where they came from: see _leave()
        self._dy, self._home, self._teal = {}, True, []         # how it's drawn right now: see _lay_out()
        self._pix, self._look, self._plain = {}, {}, False      # pictures of the dragged rows, as they were and as you pick them up
        self._tick = QTimer(self)
        self._tick.setInterval(16)
        self._tick.timeout.connect(self._step)

    def key(self, it):
        return id(it)

    def label(self, it):
        return it.text(0)

    def startDrag(self, _actions):
        self.begin(self.selectedItems())

    def begin(self, items):
        self._at = self._press or self.viewport().mapFromGlobal(self.cursor().pos())
        held = self.itemAt(self._at)
        got = self.take(items, held)
        if not got:
            self._no = True                     # nothing happens until you let go, or it would select rows instead
            return
        self.live = True
        self._items, self._mine = list(got), {self.key(x) for x in got}
        k = held is not None and self.key(held)
        held = next((x for x in got if self.key(x) == k), got[0])
        show = self._hanging(held)
        k = next(i for i, x in enumerate(show) if x is held)
        self._grab = k * self._high() + max(0, min(self._at.y() - self.visualItemRect(held).y(), self._high() - 1))
        self._held = held
        self._leave()
        self.setAutoScroll(False)
        self.setFocus()
        self.viewport().setCursor(Qt.CursorShape.ClosedHandCursor)
        self._roll.start()

    def _over(self):
        h = self.viewport().height()
        p = self._at
        p.setY(max(0, min(p.y(), h - 1)))
        p.setX(max(0, min(p.x(), self.viewport().width() - 1)))
        it = self._aim(p.y())
        if it is not None:
            self._ok = self.over(it)
        self.viewport().setCursor(Qt.CursorShape.ClosedHandCursor if self._ok else Qt.CursorShape.ForbiddenCursor)
        self.viewport().update()

    def _scroll(self):
        if self._at is None:
            return
        y, h, bar = self._at.y(), self.viewport().height(), self.verticalScrollBar()
        step = -1 if y < EDGE else 1 if y > h - EDGE else 0
        near = EDGE - (y if step < 0 else h - y)
        if step and bar.minimum() < bar.value() + step <= bar.maximum() or step < 0 and bar.value() > bar.minimum():
            bar.setValue(bar.value() + step * (1 + near // 12))
            self._low = False
            self._over()
        elif step and self._low != (step > 0):              # at the very end: up a bit, or the teal row keeps the last ones out of sight
            self._low = step > 0
            self._over()

    def _stop(self, ok):
        top, show, was = self._top(), self._hanging(self._held), self._named()
        names = [self.label(x) for x in self._items]
        hung = {self.label(x): top + i * self._high() for i, x in enumerate(show)}
        self.live, self._at, self._items, self._held, self._mine = False, None, [], None, set()
        self._left, self._pix, self._look, self._dy, self._teal, self._moved, self._low, self._ok = [], {}, {}, {}, [], False, False, True
        self._slide.clear()
        self._roll.stop()
        self.setAutoScroll(True)
        self.viewport().unsetCursor()
        self.setState(QAbstractItemView.State.NoState)
        self.finish(ok)
        self._landed(names, hung, ok, was)

    def mouseMoveEvent(self, e):
        if self._no and e.buttons():
            return
        if not self.live:
            return super().mouseMoveEvent(e)
        if not e.buttons() & Qt.MouseButton.LeftButton:     # let go somewhere this window didn't notice
            return self._stop(False)
        self._at = e.position().toPoint()
        self._over()

    def mouseReleaseEvent(self, e):
        self._no = False
        if self.live and e.button() == Qt.MouseButton.LeftButton:
            return self._stop(True)
        super().mouseReleaseEvent(e)

    def mousePressEvent(self, e):
        self._no = False
        if self.live:                                       # the right button while dragging: never mind
            return self._stop(False)
        self._press = e.position().toPoint()
        super().mousePressEvent(e)

    def viewportEvent(self, e):                             # orange only means "it lands here" while dragging
        if self.live and e.type() in (QEvent.Type.HoverEnter, QEvent.Type.HoverMove):
            return True
        return super().viewportEvent(e)

    def event(self, e):                                     # Esc would close the window otherwise
        if self.live and e.type() == QEvent.Type.ShortcutOverride and e.key() == Qt.Key.Key_Escape:
            e.accept()
            return True
        return super().event(e)

    def keyPressEvent(self, e):
        if self.live:
            if e.key() == Qt.Key.Key_Escape:
                self._stop(False)
            return
        super().keyPressEvent(e)

    def focusOutEvent(self, e):
        if self.live:
            self._stop(False)
        super().focusOutEvent(e)

    # ---------------------------------------------------------------- what you see while dragging
    # NOTE: The rows really are in their new order already. This only draws them a bit off for a moment, and lets them slide to where
    # they are. The dragged ones hang on the mouse, and an outline shows where they'd land. With animations turned off in Windows,
    # nothing slides or lights up.
    # More: docs/how-it-was-made/load-order.md#what-you-see-while-dragging
    def _high(self):
        it = self.topLevelItem(0)
        return max(1, self.visualItemRect(it).height()) if it is not None else 1

    def _hanging(self, held):
        """The dragged rows that are drawn at the mouse: the one you have, and the ones around it"""
        k = next((i for i, x in enumerate(self._items) if x is held), 0)
        k = max(0, min(k - 2, len(self._items) - SHOWN))
        return self._items[k:k + SHOWN]

    def _top(self):
        return self._at.y() - self._grab if self._at is not None else 0

    # NOTE: The dragged rows leave a teal copy where they came from. That copy isn't a row of the list: the rows below it are only
    # drawn lower, and the mouse is told the same. So whatever counts rows never sees it.
    # More: docs/how-it-was-made/load-order.md#what-you-see-while-dragging
    def _leave(self):
        """Remembers where the dragged rows are now, and what they look like: [(the row above, [the rows])]"""
        self._left, self._moved, self._pix = [], False, {}
        for it in self._items:
            up = self.itemAbove(it)
            while up is not None and (self.key(up) is None or self.key(up) in self._mine):
                up = self.itemAbove(up)
            k = self.key(up) if up is not None else None
            if self._left and self._left[-1][0] == k:
                self._left[-1][1].append(it)
            else:
                self._left.append((k, [it]))
        QApplication.sendEvent(self.viewport(), QHoverEvent(QEvent.Type.HoverLeave, QPointF(-1, -1), QPointF(-1, -1), QPointF(self._at)))     # no mouse-over color in the pictures
        self._look = {self.key(it): self._picture(it) for it in self._hanging(self._held)}
        sel, keep = self.selectionModel(), [it for it in self._items if it.isSelected()]
        sel.blockSignals(True)                          # drawn as they are when they're not selected
        try:
            for it in keep:
                it.setSelected(False)
            for _k, rows in self._left:
                for it in rows[:max(0, 80 - len(self._pix))]:         # more don't fit on a screen
                    self._pix[self.key(it)] = self._picture(it)
        finally:
            for it in keep:
                it.setSelected(True)
            sel.blockSignals(False)

    def _picture(self, it):
        """What a row looks like. Qt takes how far it's indented from the row it painted last, so Qt has to go to that row itself.
        It can't for one that's scrolled out of sight: that gets the indent of the row you have."""
        h, w, ratio = self._high(), self.viewport().width(), self.devicePixelRatioF()
        px = QPixmap(max(1, round(w * ratio)), max(1, round(h * ratio)))
        px.setDevicePixelRatio(ratio)
        px.fill(self.palette().base().color())
        y = self.visualItemRect(it).y()
        seen = 0 <= y < self.viewport().height()
        p = QPainter(px)
        p.setFont(self.font())
        self._plain = True
        try:
            p.save()
            at = y if seen else self.visualItemRect(self._held).y()
            p.translate(0, -at)
            self.drawTree(p, QRegion(0, at, w, h))
            p.restore()
            if not seen:
                opt = QStyleOptionViewItem()
                self.initViewItemOption(opt)
                opt.rect = QRect(0, y, w, h)
                p.fillRect(0, 0, w, h, self.palette().base())
                p.translate(0, -y)
                super().drawRow(p, opt, self.indexFromItem(it))
        finally:
            self._plain = False
            p.end()
        return px

    def _lay_out(self):
        """Where everything is drawn: self._dy {y of a row: how much lower}, self._teal [(y, rows)]. The same without the dragged rows is
        returned, for the mouse: (where it starts, [a row, or None for a teal one])."""
        h, rows = self._high(), list(self._seen())
        self._dy, self._teal, out, off = {}, [], [], 0
        if not rows:
            return 0, out
        # still where they were, or back there
        first = next((it for it in rows if self.key(it) in self._mine), None)
        self._home = not self._moved
        if self._moved and len(self._left) == 1 and first is not None:
            up = self.itemAbove(first)
            while up is not None and self.key(up) is None:
                up = self.itemAbove(up)
            self._home = (self.key(up) if up is not None else None) == self._left[0][0]
        left = dict(self._left)
        wait = left.get(None) if self.itemAbove(rows[0]) is None else None

        def teal(y):
            nonlocal off
            n = len(wait)
            if not self._home:
                self._teal.append((y, wait))
                off += n * h
            out.extend([None] * n)
        for it in rows:
            y, k = self.visualItemRect(it).y(), self.key(it)
            if wait and k is not None:
                teal(y + off)
                wait = None
            self._dy[y] = off
            if k is None or k not in self._mine:
                out.append(it)
                wait = left.get(k) if k is not None and k in left else wait
        end = y + off + h
        if wait:
            teal(end)
            end = y + off + h
        if self._low and self.itemBelow(rows[-1]) is None and end > self.viewport().height():
            up = end - self.viewport().height()
            self._dy = {y: d - up for y, d in self._dy.items()}
            self._teal = [(y - up, x) for y, x in self._teal]
        return self.visualItemRect(rows[0]).y() + self._dy[self.visualItemRect(rows[0]).y()] - (len(out) and out[0] is None and not self._home) * h * len(left.get(None) or ()), out

    def _spot(self, it):
        """Its place in the whole list, to compare two rows"""
        out = []
        while it is not None:
            up = it.parent()
            out.insert(0, up.indexOfChild(it) if up is not None else self.indexOfTopLevelItem(it))
            it = up
        return tuple(out)

    # NOTE: The gap opens where the mouse is: the row there makes room. This is worked out as if the dragged rows weren't in the list,
    # only their teal copy. So a row that makes room can't change the answer, or the list would jump back and forth.
    # More: docs/how-it-was-made/load-order.md#what-you-see-while-dragging
    def _aim(self, y):
        """The row that over() is asked about, or None if they're there already"""
        start, rows = self._lay_out()
        if not any(x is not None for x in rows):
            return None
        at = (y - start) / self._high()
        k = max(0, min(int(at), len(rows) - 1))
        here = rows[k]
        # half of a row is enough where there's no gap to point at yet: right below the teal one, and at the very end
        b = k + (here is not None and at - k >= .5 and (k == len(rows) - 1 or k > 0 and rows[k - 1] is None))
        above = next((x for x in reversed(rows[:b]) if x is not None), None)
        below = next((x for x in rows[b:] if x is not None), None)
        own = self.pick(here, above, next((x for x in rows[k + 1:] if x is not None), None))
        if own is False:
            self._ok = True
            return None
        if own is not None:
            return own
        mine = [self._spot(x) for x in (self._items[0], self._items[-1])]
        if (self._moved or len(self._left) == 1) and (above is None or self._spot(above) < mine[0]) and (below is None or mine[1] < self._spot(below)):
            self._ok = True
            return None
        return below if below is not None and (above is None or self._spot(below) < mine[0]) else above

    def pick(self, here, above, after):
        """For rows that mean more than a place: the row over() is asked about, or False if they're there already. here: under the mouse,
        None for the teal one. after: the row below that."""

    def _named(self):
        """{label: where it's drawn right now}"""
        self._lay_out()
        return {self.label(it): y + self._dy.get(y, 0) for it, y in ((it, self.visualItemRect(it).y()) for it in self._seen())
                if self.label(it) is not None and self.key(it) not in self._mine}

    def _places(self):
        """{row: where it's drawn right now}, of the ones you can see"""
        if self.live:
            self._lay_out()
        out, now = {}, time.monotonic()
        for it in self._seen():
            y, k = self.visualItemRect(it).y(), self.key(it)
            if k is not None:
                out[k] = y + (self._dy.get(y, 0) if self.live else 0) + self._part(self._slide.get(k), now)
        return out

    @staticmethod
    def _part(x, now):
        """What's left of a move: all of it at first, and it slows down at the end"""
        if x is None:
            return 0
        left = 1 - (now - x[1]) / SLIDE
        return x[0] * left ** 3 if left > 0 else 0

    def _make_room(self, was):
        if self.live:
            self._moved = True
            self._lay_out()
        if not self.live or not tags.animated():
            return
        now = time.monotonic()
        new = {k: was[k] - y - self._dy.get(y, 0) for k, y in ((self.key(it), self.visualItemRect(it).y()) for it in self._seen()) if k in was and k not in self._mine}
        self._slide = {k: (d, now) for k, d in new.items() if abs(d) >= 1}
        if self._slide:
            self._tick.start()
        self.viewport().update()

    def _seen(self):
        it, h = self.itemAt(1, 1), self.viewport().height()
        while it is not None and self.visualItemRect(it).y() <= h:
            yield it
            it = self.itemBelow(it)

    def _landed(self, names, hung, ok, was):
        """You let go. The list may be filled again by now, so this goes by name."""
        if not tags.animated():
            return
        now, h = time.monotonic(), self.viewport().height()
        for it in self._seen():
            n = self.label(it)
            if n is not None and n in hung:
                self._land[n] = (max(-h, min(hung[n] - self.visualItemRect(it).y(), h)), now)
            elif n is not None and 1 <= abs(was.get(n, self.visualItemRect(it).y()) - self.visualItemRect(it).y()) <= h:
                self._land[n] = was[n] - self.visualItemRect(it).y(), now           # the teal row is gone: the others close up
        if ok:
            self._lit = {n: now for n in names}
        self._tick.start()

    def _step(self):
        now = time.monotonic()
        self._slide = {k: x for k, x in self._slide.items() if now - x[1] < SLIDE}
        self._land = {k: x for k, x in self._land.items() if now - x[1] < SLIDE}
        self._lit = {k: t for k, t in self._lit.items() if now - t < GLOW}
        if not (self._slide or self._land or self._lit):
            self._tick.stop()
        self.viewport().update()

    def drawRow(self, p, opt, index):
        if self._plain or not (self.live or self._slide or self._land or self._lit):
            return super().drawRow(p, opt, index)
        it = self.itemFromIndex(index)
        low = self._dy.get(opt.rect.y(), 0) if self.live else 0
        if self.live and self.key(it) in self._mine:
            if self._home:                                          # it's still there, or back there: teal
                return self._draw_teal(p, opt.rect.y() + low, self._pix.get(self.key(it)))
            r = QRectF(opt.rect).adjusted(4, 2.5, -4, -2.5).translated(0, low)       # where it would land
            c = QColor(look.accent())
            p.save()
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setPen(QPen(c, 1.4, Qt.PenStyle.DashLine))
            c.setAlpha(38)
            p.setBrush(c)
            p.drawRoundedRect(r, 4, 4)
            p.restore()
            return
        now, own, off = time.monotonic(), it, 0
        name = self.label(it)
        while own is not None and not off:                          # what's under a line goes with it
            off = self._part(self._slide.get(self.key(own)), now) + (self._part(self._land.get(self.label(own)), now) if self._land else 0)
            own = own.parent()
        off = round(off) + low
        p.save()
        if off:
            p.translate(0, off)
            p.fillRect(opt.rect, self.palette().base())
        super().drawRow(p, opt, index)
        if name is not None and name in self._lit:
            left = max(0, 1 - (now - self._lit[name]) / GLOW)
            p.fillRect(opt.rect, QColor(255, 255, 255, round(120 * left * left)))
        p.restore()

    def _draw_teal(self, p, y, px):
        r = QRect(0, y, self.viewport().width(), self._high())
        p.save()
        p.fillRect(r, self.palette().base())
        if px is not None:
            p.setOpacity(.55)
            p.drawPixmap(0, y, px)
            p.setOpacity(1)
        c = QColor(TEAL)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(c, 1.4))
        c.setAlpha(70)
        p.setBrush(c)
        p.drawRoundedRect(QRectF(r).adjusted(4, 1.5, -4, -1.5), 4, 4)
        p.restore()

    def paintEvent(self, e):
        if self.live:
            self._lay_out()
        super().paintEvent(e)
        if not self.live or self._at is None:
            return
        show, h, w = self._hanging(self._held), self._high(), self.viewport().width()
        top = max(-h // 2, min(self._top(), self.viewport().height() - h // 2))
        box = QRect(ASIDE, top, w, h * len(show))
        p = QPainter(self.viewport())
        for y, rows in self._teal:
            for i, it in enumerate(rows):
                if -h < y + i * h < self.viewport().height():
                    self._draw_teal(p, y + i * h, self._pix.get(self.key(it)))
        for i in range(7, 0, -1):                                   # a soft shadow, a bit lower than the rows
            p.fillRect(box.adjusted(0, 3 - i, 0, 3 + i), QColor(0, 0, 0, 20))
        p.fillRect(box, self.palette().base())
        for i, it in enumerate(show):
            if self.key(it) in self._look:
                p.drawPixmap(ASIDE, top + i * h, self._look[self.key(it)])
        p.setPen(QPen(QColor(look.text_color()), 1))
        p.drawRect(box.adjusted(0, 0, 0, -1))
        if len(self._items) > len(show):
            f = self.font()
            f.setBold(True)
            p.setFont(f)
            text = f'  × {len(self._items)}  '
            r = QRect(w - p.fontMetrics().horizontalAdvance(text) - 8, box.bottom() - h // 2, p.fontMetrics().horizontalAdvance(text), h)
            p.fillRect(r, QColor(look.text_color()))
            p.setPen(self.palette().base().color())
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, text)
        p.end()
```

</details>

**`Lift._high`**: The rows really are in their new order already. This only draws them a bit off for a moment, and lets them slide to where they are. The dragged ones hang on the mouse, and an outline shows where they'd land. With animations turned off in Windows, nothing slides or lights up. [Lines 161 to 163](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/dragging.py#L161-L163)

```python
def _high(self):
    it = self.topLevelItem(0)
    return max(1, self.visualItemRect(it).height()) if it is not None else 1
```

**`Lift._leave`**: The dragged rows leave a teal copy where they came from. That copy isn't a row of the list: the rows below it are only drawn lower, and the mouse is told the same. So whatever counts rows never sees it. [Lines 177 to 202](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/dragging.py#L177-L202)

```python
def _leave(self):
    """Remembers where the dragged rows are now, and what they look like: [(the row above, [the rows])]"""
    self._left, self._moved, self._pix = [], False, {}
    for it in self._items:
        up = self.itemAbove(it)
        while up is not None and (self.key(up) is None or self.key(up) in self._mine):
            up = self.itemAbove(up)
        k = self.key(up) if up is not None else None
        if self._left and self._left[-1][0] == k:
            self._left[-1][1].append(it)
        else:
            self._left.append((k, [it]))
    QApplication.sendEvent(self.viewport(), QHoverEvent(QEvent.Type.HoverLeave, QPointF(-1, -1), QPointF(-1, -1), QPointF(self._at)))     # no mouse-over color in the pictures
    self._look = {self.key(it): self._picture(it) for it in self._hanging(self._held)}
    sel, keep = self.selectionModel(), [it for it in self._items if it.isSelected()]
    sel.blockSignals(True)                          # drawn as they are when they're not selected
    try:
        for it in keep:
            it.setSelected(False)
        for _k, rows in self._left:
            for it in rows[:max(0, 80 - len(self._pix))]:         # more don't fit on a screen
                self._pix[self.key(it)] = self._picture(it)
    finally:
        for it in keep:
            it.setSelected(True)
        sel.blockSignals(False)
```

**`Lift._aim`**: The gap opens where the mouse is: the row there makes room. This is worked out as if the dragged rows weren't in the list, only their teal copy. So a row that makes room can't change the answer, or the list would jump back and forth. [Lines 290 to 312](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/dragging.py#L290-L312)

```python
def _aim(self, y):
    """The row that over() is asked about, or None if they're there already"""
    start, rows = self._lay_out()
    if not any(x is not None for x in rows):
        return None
    at = (y - start) / self._high()
    k = max(0, min(int(at), len(rows) - 1))
    here = rows[k]
    # half of a row is enough where there's no gap to point at yet: right below the teal one, and at the very end
    b = k + (here is not None and at - k >= .5 and (k == len(rows) - 1 or k > 0 and rows[k - 1] is None))
    above = next((x for x in reversed(rows[:b]) if x is not None), None)
    below = next((x for x in rows[b:] if x is not None), None)
    own = self.pick(here, above, next((x for x in rows[k + 1:] if x is not None), None))
    if own is False:
        self._ok = True
        return None
    if own is not None:
        return own
    mine = [self._spot(x) for x in (self._items[0], self._items[-1])]
    if (self._moved or len(self._left) == 1) and (above is None or self._spot(above) < mine[0]) and (below is None or mine[1] < self._spot(below)):
        self._ok = True
        return None
    return below if below is not None and (above is None or self._spot(below) < mine[0]) else above
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/dragging.py)

</details>

<details><summary><code>loaddrag.py</code> (2 parts)</summary>

**`DragList`**: The load order list. How dragging looks and follows the mouse is in dragging.py. [Lines 12 to 65](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loaddrag.py#L12-L65)

```python
class DragList(Lift, QTreeWidget):
    """page.drag_start(items) -> True to go on; page.drag_over(row item or None, below) while moving; page.drag_end(ok)."""

    def __init__(self, page=None):
        super().__init__()
        self.page = page

    def label(self, it):
        return it.text(NAME) if it.data(0, Qt.ItemDataRole.UserRole + 2) else None      # not a heading, or the copy under Locked

    def take(self, items, _held):
        return self.page._drag['items'] if self.page is not None and self.page.drag_start(items) else None

    def over(self, it):
        return self.page.drag_over(it)

    def pick(self, here, above, _after):
        """Above the plugins that are on, it's the group that counts, not the place: turned off, locked, or with a problem"""
        ok = self.indexOfTopLevelItem(self.page.l_heads['ok'])
        own = here if here is not None else above
        while own is not None and own.parent() is not None:
            own = own.parent()
        return own if own is not None and self.indexOfTopLevelItem(own) < ok else None

    def finish(self, ok):
        self.page.drag_end(ok)

    # NOTE: Puts these rows at these places. Only rows that really have to move are touched, which keeps it smooth.
    # More: docs/how-it-was-made/load-order.md#dragging
    def put_rows(self, items, first, want):
        """`want`: all rows of one group in the new order, starting at line `first`. `items`: the ones being dragged."""
        bar, at = self.verticalScrollBar(), self.verticalScrollBar().value()
        cur, was = self.currentItem(), self._places()
        self.blockSignals(True)
        self.setUpdatesEnabled(False)
        try:
            for it in items:
                k = self.indexOfTopLevelItem(it)
                if k >= 0:
                    self.takeTopLevelItem(k)
            first = first()
            mine = {id(it) for it in items}
            for k, it in enumerate(want):
                if id(it) in mine:
                    self.insertTopLevelItem(first + k, it)
            if cur is not None:
                self.setCurrentItem(cur)
            for it in items:
                it.setSelected(True)
        finally:
            self.setUpdatesEnabled(True)
            self.blockSignals(False)
        bar.setValue(at)
        self._make_room(was)
```

**`DragList.put_rows`**: Puts these rows at these places. Only rows that really have to move are touched, which keeps it smooth. [Lines 41 to 65](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loaddrag.py#L41-L65)

```python
def put_rows(self, items, first, want):
    """`want`: all rows of one group in the new order, starting at line `first`. `items`: the ones being dragged."""
    bar, at = self.verticalScrollBar(), self.verticalScrollBar().value()
    cur, was = self.currentItem(), self._places()
    self.blockSignals(True)
    self.setUpdatesEnabled(False)
    try:
        for it in items:
            k = self.indexOfTopLevelItem(it)
            if k >= 0:
                self.takeTopLevelItem(k)
        first = first()
        mine = {id(it) for it in items}
        for k, it in enumerate(want):
            if id(it) in mine:
                self.insertTopLevelItem(first + k, it)
        if cur is not None:
            self.setCurrentItem(cur)
        for it in items:
            it.setSelected(True)
    finally:
        self.setUpdatesEnabled(True)
        self.blockSignals(False)
    bar.setValue(at)
    self._make_room(was)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loaddrag.py)

</details>

<details><summary><code>loadorder.py</code> (12 parts)</summary>

**`read_rules`**: Reads which plugins should load after which from LOOT's list. Rules that only count in some setups are left out, because guessing them wrong would show problems that aren't there. [Lines 23 to 53](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L23-L53)

```python
def read_rules(path):
    """({plugin or pattern (lower): [names it loads after]}, {plugins LOOT knows}, [(regex, key)])."""
    with open(path, encoding='utf-8', errors='replace') as f:
        text = f.read()
    m = re.search(r'(?m)^plugins:', text)
    after, known, rx = {}, set(), []
    for b in re.split(r'(?m)^  - (?=name:)', text[m.end():] if m else '')[1:]:
        name, body = _name(b)
        key = name.lower()
        if is_pattern(name):
            try:
                rx.append((re.compile(name + r'\Z', re.I), key))
            except re.error:
                continue
        else:
            known.add(key)
        a = re.search(r'(?m)^    after:(.*(?:\n(?:      .*|[ \t]*(?=\n)))*)', body)
        if not a:
            continue
        got = []
        if a[1].lstrip().startswith('['):               # after: [ 'A.esp', 'B.esp' ]
            got = [_unquote(x) for x in re.findall(ITEM, a[1].strip()[1:]) if not x.startswith('*')]
        else:                                           # one per line; some are {name, condition}
            for part in re.split(r'(?m)^\s*- ', a[1])[1:]:
                if 'condition:' in part:
                    continue
                n = re.match(r'\s*(?:name:\s*)?(' + ITEM + ')', part)
                if n and not n[1].startswith('*'):
                    got.append(_unquote(n[1]))
        after.setdefault(key, []).extend(x.strip() for x in got)
    return after, known, rx
```

**`check`**: Goes through your order once. A plugin is a problem if something it needs is missing or loads later, or if LOOT's list says it should come after a plugin that's below it. [Lines 100 to 137](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L100-L137)

```python
def check(plugins, rules, locked=()):
    """plugins: [{'name', 'mod', 'active', 'first' (.esm or .esl: always loads before .esp), 'masters'}] in load order.
    Returns them with 'at', 'state' ('missing' | 'early' | 'loot' | 'ok' | 'off'), 'other' (the plugins it's about), 'known'.
    A plugin you locked stays 'ok' if it only goes against LOOT's list: that's what the lock is for."""
    locked = {n.lower() for n in locked}
    place = {p['name'].lower(): i for i, p in enumerate(plugins)}
    on = {p['name'].lower() for p in plugins if p['active'] or engine.is_always_active(p['name'])}    # MO2 always loads these
    first = {p['name'].lower() for p in plugins if p['first']}
    out = []
    for i, p in enumerate(plugins):
        r = dict(p, at=i, state='ok', other=[], known=rules.knows(p['name']))
        out.append(r)
        if p['name'].lower() not in on:
            r['state'] = 'off'
            continue
        gone = [m for m in p['masters'] if m.lower() not in on]
        late = [m for m in p['masters'] if place.get(m.lower(), -1) > i]
        if gone:
            r['state'], r['other'] = 'missing', gone
        elif late:
            r['state'], r['other'] = 'early', late
        else:
            below = []
            for a in rules.of(p['name']):
                names = [a]
                if is_pattern(a):
                    try:
                        names = [q['name'] for q in plugins[i + 1:] if re.fullmatch(a, q['name'], re.I)]
                    except re.error:
                        names = []
                for n in names:
                    k = n.lower()
                    # an .esm can't load after an .esp, whatever the list says
                    if k in on and place[k] > i and not (p['first'] and k not in first) and k != p['name'].lower():
                        below.append(plugins[place[k]]['name'])
            if below:
                r['state'], r['other'] = 'ok' if p['name'].lower() in locked else 'loot', list(dict.fromkeys(below))
    return out
```

**`needs`**: A plugin that's turned on needs its masters too. This finds the ones that are off, also the masters of those. [Lines 142 to 158](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L142-L158)

```python
def needs(rows, picked):
    """(plugins that are off and needed by `picked`, plugins that are needed and not there at all)"""
    by = {r['name'].lower(): r for r in rows}
    todo, seen, off, gone = [by[n.lower()] for n in picked], {n.lower() for n in picked}, [], []
    while todo:
        for m in todo.pop(0)['masters']:
            k = m.lower()
            if k in seen:
                continue
            seen.add(k)
            if k not in by:
                if not engine.is_always_active(m):
                    gone.append(m)
            elif by[k]['state'] == 'off':
                off.append(by[k]['name'])
                todo.append(by[k])
    return off, gone
```

**`place`**: Where plugins really go when you drag them somewhere. They stop at what would crash the game: a plugin has to stay below everything it needs, and above everything that needs it. An .esm or .esl always stays above the .esp files. [Lines 202 to 232](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L202-L232)

```python
def place(rows, picked, after):
    """`rows` in load order, `picked` names go right after the plugin `after` ('' = to the top).
    Returns (all names in the new order, {picked name: (why it stopped, plugin)} for the ones that couldn't go there)."""
    want = {n.lower() for n in picked}
    seq = [r for r in rows if r['name'].lower() not in want]
    at = next((i + 1 for i, r in enumerate(seq) if r['name'].lower() == after.lower()), 0)
    anchor, stop = seq[at - 1]['name'] if at else '', {}
    for first in (True, False):
        block = [r for r in rows if r['name'].lower() in want and bool(r['first']) == first]
        if not block:
            continue
        at = next((i + 1 for i, r in enumerate(seq) if r['name'] == anchor), 0)
        to, why = at, None
        start = max([i + 1 for i, r in enumerate(seq) if fixed(r['name'])], default=0)
        border = max([i + 1 for i, r in enumerate(seq) if r['first']], default=0)      # the last .esm or .esl
        lo, hi = (start, max(border, start)) if first else (max(border, start), len(seq))
        if to < lo:
            to, why = lo, ('game' if first or start >= border else 'first', seq[lo - 1]['name'])
        elif to > hi:
            to, why = hi, ('esp', seq[hi]['name'])
        names, needed = {r['name'].lower() for r in block}, {m.lower() for r in block for m in r['masters']}
        kid = next((i for i, r in enumerate(seq) if any(m.lower() in names for m in r['masters'])), None)
        if kid is not None and to > kid:
            to, why = kid, ('needed', seq[kid]['name'])
        need = max([i + 1 for i, r in enumerate(seq) if r['name'].lower() in needed], default=0)
        if to < need:
            to, why = need, ('needs', seq[need - 1]['name'])
        seq[to:to] = block
        if why:
            stop.update({r['name']: why for r in block})
    return [r['name'] for r in seq], stop
```

**`causes`**: Checks the order you'd get before anything is changed, and keeps only what's new compared to now. [Lines 237 to 244](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L237-L244)

```python
def causes(rows, order, on, off, rules, locked=()):
    """(problems this would cause, problems it would solve), as rows from check()."""
    by, on, off = {r['name']: r for r in rows}, set(on), set(off)
    new = check([dict(by[n], active=n in on or (by[n]['active'] and n not in off)) for n in order], rules, locked)
    was = {r['name']: r for r in rows}
    bad = ('missing', 'early', 'loot')
    return ([r for r in new if r['state'] in bad and (was[r['name']]['state'] != r['state'] or set(r['other']) - set(was[r['name']]['other']))],
            [was[r['name']] for r in new if r['state'] == 'ok' and was[r['name']]['state'] in bad])
```

**`moves`**: If one plugin jumps up, all others shift by one, but only that one really moved. This finds the smallest set of plugins that explains the new order. [Lines 255 to 274](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L255-L274)

```python
def moves(old, new):
    """[(plugin, old place, new place)] of the plugins that really moved, in the new order. Only ones in both lists."""
    was = {p.lower(): i for i, p in enumerate(old)}
    both = [p for p in new if p.lower() in was]
    seq = [was[p.lower()] for p in both]
    ends, at, back = [], [], [-1] * len(seq)            # the longest run that kept its order
    for i, v in enumerate(seq):
        k = bisect.bisect_left(ends, v)
        back[i] = at[k - 1] if k else -1
        if k == len(ends):
            ends.append(v)
            at.append(i)
        else:
            ends[k], at[k] = v, i
    stay, i = set(), at[-1] if at else -1
    while i >= 0:
        stay.add(i)
        i = back[i]
    now = {p.lower(): i for i, p in enumerate(new)}
    return [(p, was[p.lower()], now[p.lower()]) for i, p in enumerate(both) if i not in stay]
```

**`children`**: What a locked plugin is tied to: the plugins above it that it needs or that change the same things, and the ones below it that need it or change the same things. The last one above is its anchor. [Lines 320 to 326](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L320-L326)

```python
def children(rows):
    """{plugin (lower): the plugins that need it (lower)}"""
    out = {}
    for r in rows:
        for m in r['masters']:
            out.setdefault(m.lower(), set()).add(r['name'].lower())
    return out
```

**`hold`**: LOOT doesn't know about locks, so it sorts everything. After that, each locked plugin goes back behind its anchor, as far from it as before. So it stays if the anchor stayed, and goes along if LOOT moved the anchor. What was above it and matters stays above, and what was below it and matters stays below. [Lines 345 to 403](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L345-L403)

```python
def hold(plugins, new, locked, ties):
    """`plugins` as they were before (from read()), `new` LOOT's order, `ties`: {locked plugin (lower): tied()}.
    Returns (the order to use, [locked ones that couldn't stay])."""
    by = {p['name'].lower(): p for p in plugins}
    old = [p['name'].lower() for p in plugins]
    todo = [n.lower() for n in new]
    was, held = {k: i for i, k in enumerate(old)}, [k for k in old if k in {n.lower() for n in locked}]
    if not held or todo == old or sorted(todo) != sorted(old):
        return list(new), []
    rank = {k: i for i, k in enumerate(todo)}
    top, first = {k for k in todo if fixed(k)}, {k for k in todo if by[k]['first']}
    up = {}                                             # what has to be above it, by the game's own rules
    for k in todo:
        up[k] = {m.lower() for m in by[k]['masters'] if m.lower() in by and m.lower() != k}
        if k not in top:
            up[k] |= top
            if k not in first:
                up[k] |= first
        up[k] = {m for m in up[k] if rank[m] < rank[k]}        # what's wrong already isn't this one's to solve
    for k in held:                                      # and by the locks
        up[k] |= {n.lower() for n in ties[k]['above']}
        for n in ties[k]['below']:
            up[n.lower()].add(k)
    # an order that fits all of that, as close to LOOT's as possible. The locked ones come as soon as they can
    out, done, left = [], set(), sorted(todo, key=lambda k: (0, was[k]) if k in held else (1, rank[k]))
    while left:
        k = next((x for x in left if up[x] <= done), None)
        if k is None:                                   # they contradict each other: let go of one lock, and try again
            drop = next(x for x in left if x in held) if any(x in held for x in left) else held[-1]
            order, lost = hold(plugins, new, [n for n in locked if n.lower() != drop], ties)
            return order, [by[drop]['name']] + lost
        left.remove(k)
        out.append(k)
        done.add(k)
    down = {}
    for k in todo:
        for m in up[k]:
            down.setdefault(m, set()).add(k)
    under = {}
    for k in held:                                      # everything that has to stay below it, also through others
        go, seen = [k], set()
        while go:
            for x in down.get(go.pop(), ()):
                if x not in seen:
                    seen.add(x)
                    go.append(x)
        under[k] = seen
    # now give each locked one its distance to its anchor back, as far as there's room
    out = [k for k in out if k not in held]
    for k in held * 4:                                  # more than once: one that moves in above shifts the others by one
        if k in out:
            out.remove(k)
        at = {x: i for i, x in enumerate(out)}
        anchor = ties[k]['anchor'].lower()
        want = at[anchor] + was[k] - was[anchor] if anchor in at else was[k]
        lo = max((at[x] + 1 for x in up[k] if x in at), default=0)
        hi = min((at[x] for x in under[k] if x in at), default=len(out))
        out.insert(max(lo, min(want, hi)), k)
    return [by[k]['name'] for k in out], []
```

**`Orders.add`**: Saves the order as it is now. If the newest saved one is the same, that one is used, so the list stays short. [Lines 430 to 443](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L430-L443)

```python
def add(self, order, profile, label):
    """Returns the saved entry."""
    mine = self.of(profile)
    if mine and mine[0]['order'] == list(order):
        if label not in mine[0]['label'] and not label.startswith('First'):
            mine[0]['label'] = label
            self.save()
        return mine[0]
    x = {'time': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'label': label, 'profile': profile, 'order': list(order)}
    self.items.insert(0, x)
    for old in self.of(profile)[KEEP:]:
        self.items.remove(old)
    self.save()
    return x
```

**`save_list`**: What a plugin changes in MO2's plugin list, the order or what's on, is only changed in memory. Moving the last plugin to the place it's already in makes MO2 redraw the list and save it. The order stays the same. [Lines 484 to 487](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L484-L487)

```python
def save_list(org):
    now = names(org)
    if now:
        org.pluginList().setPriority(now[-1], len(now) - 1)
```

**`find_loot`**: Finds LOOT: the one set up in MO2 first (with its own settings), then the one you picked, then the usual folders. [Lines 503 to 523](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L503-L523)

```python
def find_loot(org, picked=''):
    """(LOOT.exe, arguments) or ('', '')."""
    base = org.basePath()
    try:
        with open(os.path.join(base, 'ModOrganizer.ini'), encoding='utf-8', errors='replace') as f:
            ini = f.read()
        for n, exe in re.findall(r'(?im)^(\d+)\\binary=(.*loot\.exe)\s*$', ini):
            if os.path.isfile(exe.strip()):
                a = re.search(rf'(?m)^{n}\\arguments=(.*)$', ini)
                a = a[1].strip() if a else ''
                if a[:1] == '"' and a[-1:] == '"' and len(a) > 1:
                    a = re.sub(r'\\(.)', r'\1', a[1:-1])
                return os.path.normpath(exe.strip()), a
    except OSError:
        pass
    up = os.path.dirname(os.path.dirname(base))
    spots = [picked, os.path.join(base, 'tools', 'LOOT', 'LOOT.exe'), os.path.join(up, 'tools', 'LOOT', 'LOOT.exe')]
    for v, *rest in (('LOCALAPPDATA', tr('Programs'), 'LOOT'), ('ProgramFiles', 'LOOT'), ('ProgramFiles(x86)', 'LOOT')):
        if os.environ.get(v):
            spots.append(os.path.join(os.environ[v], *rest, 'LOOT.exe'))
    return next((os.path.normpath(p), '') for p in spots if p and os.path.isfile(p)) if any(p and os.path.isfile(p) for p in spots) else ('', '')
```

**`run_loot`**: Starts LOOT through MO2, so it sees your mods. LOOT sorts, saves and closes by itself; MO2 waits for that. [Lines 548 to 558](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py#L548-L558)

```python
def run_loot(org, exe, args):
    """'' if LOOT ran to the end, else what went wrong."""
    engine.act('run', exe, f'Sort the load order ({args})')
    try:
        h = org.startApplication(exe, [args], os.path.dirname(exe))
    except Exception as e:
        return tr("MO2 couldn't start LOOT: {e}", e=e)
    if not h or h == -1 or h == 0xFFFFFFFFFFFFFFFF:
        return tr('MO2 couldn\'t start LOOT.')
    ok, _code = org.waitForApplication(h, True)
    return '' if ok else tr('You unlocked MO2 before LOOT was done, so there is nothing to compare yet. Wait until LOOT has closed.')
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/loadorder.py)

</details>

<details><summary><code>ties.py</code> (3 parts)</summary>

**`content`**: What an entry says, in a form that can be compared. Packed entries are unpacked first, because the same content can be packed in different ways. What the Creation Kit adds by itself is left out. [Lines 44 to 65](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/ties.py#L44-L65)

```python
def content(d, i):
    sig, size, flags, _id = HEAD(d, i)
    body = d[i + 24:i + 24 + size]
    if flags & PACKED:
        try:
            body = zlib.decompress(body[4:])
        except zlib.error:
            pass
    if sig in (b'WRLD', b'CELL'):
        keep, j, big = [], 0, 0
        while j + 6 <= len(body):
            t, n = body[j:j + 4], body[j + 4] | body[j + 5] << 8
            if t == b'XXXX':                            # the next field is too long for its own size
                big = int.from_bytes(body[j + 6:j + 10], 'little')
            else:
                n, big = big or n, 0
                v = _same(sig, t, body[j + 6:j + 6 + n])
                if v:
                    keep.append(t + v)
            j += 6 + n
        body = b'\0'.join(keep)
    return hash((flags & ~PACKED, body))
```

**`opened`**: Opens a plugin without loading it into memory. Some are over 60 MB, and only a small part of each is needed. [Lines 88 to 91](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/ties.py#L88-L91)

```python
@contextlib.contextmanager
def opened(path):
    with open(path, 'rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as d:
        yield d
```

**`Ties.find`**: Reads the locked plugins fully, and then looks for the same entries in the others. An entry only counts if the two say something different about it: if both say the same, it doesn't matter which one wins. Only pairs that are new or changed are read, so one new mod means reading one file more, not all of them. [Lines 115 to 136](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/ties.py#L115-L136)

```python
def find(self, picked, files):
    """picked: [plugin]; files: {plugin: path}. {picked (lower): {other plugin: how many entries they both change differently}}"""
    with self.lock:
        at = {}
        for n, p in files.items():
            try:
                at[n] = self._at(p)
            except OSError:
                continue
        key = {n: files[n].lower() for n in at}
        want, todo = [n for n in picked if n in at], {}         # other plugin -> the locked ones to compare it with
        for n in want:
            e = self.known.get(key[n])
            if e is None or e['at'] != at[n]:
                e = self.known[key[n]] = {'at': at[n], 'seen': {}, 'same': {}}
            for o in at:
                if o != n and e['seen'].get(key[o]) != at[o]:
                    todo.setdefault(o, []).append(n)
        if todo:
            self._read(files, at, key, todo)
            saving.later('ties', self.save)
        return {n.lower(): {o: c for o in at for c in [self.known[key[n]]['same'].get(key[o])] if c} for n in want}
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/ties.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
