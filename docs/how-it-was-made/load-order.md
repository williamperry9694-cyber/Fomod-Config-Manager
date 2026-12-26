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
| [Watching](#watching) | [`PatchWatchDialog.load_scan`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L4940-L4967)<br><sub>\_\_init\_\_.py</sub> | Asks MO2 for the order, checks it beside MO2, and shows the result. Nothing is changed here. |
| [What counts as a problem](#what-counts-as-a-problem) | [`read_rules`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/loadorder.py#L22-L52)<br><sub>loadorder.py</sub> | Reads which plugins should load after which from LOOT's list. Rules that only count in some setups are left out, because guessing them wrong would show problems that aren't there. |
|  | [`check`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/loadorder.py#L88-L123)<br><sub>loadorder.py</sub> | Goes through your order once. A plugin is a problem if something it needs is missing or loads later, or if LOOT's list says it should come after a plugin that's below it. |
| [Letting LOOT sort](#letting-loot-sort) | [`PatchWatchDialog._load_sort`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L5044-L5074)<br><sub>\_\_init\_\_.py</sub> | The whole sort: save your order, let LOOT sort, compare, and show what moved. You decide what happens then. |
|  | [`find_loot`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/loadorder.py#L263-L283)<br><sub>loadorder.py</sub> | Finds LOOT: the one set up in MO2 first (with its own settings), then the one you picked, then the usual folders. |
|  | [`run_loot`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/loadorder.py#L308-L318)<br><sub>loadorder.py</sub> | Starts LOOT through MO2, so it sees your mods. LOOT sorts, saves and closes by itself; MO2 waits for that. |
| [What really moved](#what-really-moved) | [`moves`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/loadorder.py#L134-L153)<br><sub>loadorder.py</sub> | If one plugin jumps up, all others shift by one, but only that one really moved. This finds the smallest set of plugins that explains the new order. |
| [Turned off](#turned-off) | `PatchWatchDialog._load_follow` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | A plugin you turn on leaves the group on top, for its place further down. The list goes there with it, and selects it. That waits until MO2 says it's on, because the list can be filled a few times before that. |
|  | `PatchWatchDialog._load_turn_on` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | Turns plugins on where they are. If one needs something that's off or missing, you're asked first. |
|  | `needs` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>loadorder.py</sub> | A plugin that's turned on needs its masters too. This finds the ones that are off, also the masters of those. |
| [Dragging](#dragging) | `PatchWatchDialog._load_change` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | Everything you change on this page by hand goes through here: MO2 gets it, it's in History, and it can be undone. |
|  | `PatchWatchDialog.drag_over` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | The mouse is over another row: the dragged plugins take its place, and it moves up or down. If they aren't allowed there, they stop at the last place that is. |
|  | `Lift` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>dragging.py</sub> | Moves the rows while you drag, so you see the new order before you let go. It follows the mouse itself instead of using Qt's own drag and drop, because that one only shows a line, and takes the rows out of the list by itself. |
|  | `DragList` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>loaddrag.py</sub> | The load order list. How dragging looks and follows the mouse is in dragging.py. |
|  | `DragList.put_rows` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>loaddrag.py</sub> | Puts these rows at these places. Only rows that really have to move are touched, which keeps it smooth. |
|  | `place` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>loadorder.py</sub> | Where plugins really go when you drag them somewhere. They stop at what would crash the game: a plugin has to stay below everything it needs, and above everything that needs it. An .esm or .esl always stays above the .esp files. |
|  | `causes` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>loadorder.py</sub> | Checks the order you'd get before anything is changed, and keeps only what's new compared to now. |
| [What you see while dragging](#what-you-see-while-dragging) | `Lift._high` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>dragging.py</sub> | The rows really are in their new order already. This only draws them a bit off for a moment, and lets them slide to where they are. The dragged ones hang on the mouse, and an outline shows where they'd land. With animations turned off in Windows, nothing slides or lights up. |
|  | `Lift._leave` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>dragging.py</sub> | The dragged rows leave a teal copy where they came from. That copy isn't a row of the list: the rows below it are only drawn lower, and the mouse is told the same. So whatever counts rows never sees it. |
|  | `Lift._aim` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>dragging.py</sub> | The gap opens where the mouse is: the row there makes room. This is worked out as if the dragged rows weren't in the list, only their teal copy. So a row that makes room can't change the answer, or the list would jump back and forth. |
| [Locked](#locked) | `PatchWatchDialog._load_ties` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | Looks up what the locked plugins are tied to, after the list is already shown. The first time it reads all plugins, which takes a few seconds. After that only changed files are read. |
|  | `PatchWatchDialog._load_click` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | A click on a padlock locks or unlocks. A click on a line under Locked goes to the plugin's real place in the list. |
|  | `children` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>loadorder.py</sub> | What a locked plugin is tied to: the plugins above it that it needs or that change the same things, and the ones below it that need it or change the same things. The last one above is its anchor. |
|  | `hold` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>loadorder.py</sub> | LOOT doesn't know about locks, so it sorts everything. After that, each locked plugin goes back behind its anchor, as far from it as before. So it stays if the anchor stayed, and goes along if LOOT moved the anchor. What was above it and matters stays above, and what was below it and matters stays below. |
|  | `content` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>ties.py</sub> | What an entry says, in a form that can be compared. Packed entries are unpacked first, because the same content can be packed in different ways. What the Creation Kit adds by itself is left out. |
|  | `opened` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>ties.py</sub> | Opens a plugin without loading it into memory. Some are over 60 MB, and only a small part of each is needed. |
|  | `Ties.find` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>ties.py</sub> | Reads the locked plugins fully, and then looks for the same entries in the others. An entry only counts if the two say something different about it: if both say the same, it doesn't matter which one wins. Only pairs that are new or changed are read, so one new mod means reading one file more, not all of them. |
| [Going back](#going-back) | [`Orders.add`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/loadorder.py#L194-L207)<br><sub>loadorder.py</sub> | Saves the order as it is now. If the newest saved one is the same, that one is used, so the list stays short. |
|  | `save_list` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>loadorder.py</sub> | What a plugin changes in MO2's plugin list, the order or what's on, is only changed in memory. Moving the last plugin to the place it's already in makes MO2 redraw the list and save it. The order stays the same. |

<!-- /code -->

<!-- timeline -->

## Timeline

10 changes, oldest first. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;23,&nbsp;23:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/e888112?short_path=f925336#diff-f925336ce1f7ef9820b525d4d2284f83503a8f92dd01a28e0cf02a321c8fe6c9) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The Load order tab: finds plugins in the wrong place, sorts with LOOT, shows what moved, and can put your order back | LOOT sorts well, but you have to remember it, and going back was up to you |
| Dec&nbsp;25,&nbsp;02:08 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Problems and turned off plugins on top, and you can turn them on from here | They were at the very bottom of 295 lines |
| Dec&nbsp;25,&nbsp;02:24 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Drag plugins to move them, or to turn them on or off. The list moves while you drag | It tells you what a move would cause before you let go |
| Dec&nbsp;25,&nbsp;02:35 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A padlock for each plugin: LOOT can't move the locked ones | Sometimes you know better than LOOT |
| Dec&nbsp;25,&nbsp;03:11 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | A locked plugin stays behind the plugin that matters to it, not at a number | A number says nothing when everything around it moves |
| Dec&nbsp;25,&nbsp;07:31 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Turn a plugin on or off with a click on its tag | The tag already said whether it was on |
| Dec&nbsp;25,&nbsp;14:42 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The game's own plugins have a grey padlock | The empty column looked like something was missing |
| Dec&nbsp;25,&nbsp;14:46 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The Creation Club plugins are together in one line that folds open | There are more than 70, and nothing about them can be changed |
| Dec&nbsp;25,&nbsp;18:03 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Dragging is animated: the plugin lifts off, a gap shows where it lands, and the others slide out of the way | The rows jumped to their place, and you could hardly tell that anything had moved |
| Dec&nbsp;25,&nbsp;18:49 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The padlock says that a plugin is locked relative to the relevant mod above it | It sounded like the plugin stays at one fixed spot |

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

<details><summary><code>__init__.py</code> (2 parts)</summary>

**`PatchWatchDialog.load_scan`**: Asks MO2 for the order, checks it beside MO2, and shows the result. Nothing is changed here. [Lines 4940 to 4967](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L4940-L4967)

```python
def load_scan(self):
    self._stale.discard(self.TAB_LOAD)
    if getattr(self, '_load_running', False):
        self._load_again = True
        return
    try:
        plugins = loadorder.read(self.p._org)
    except Exception as e:
        self._load_rows = []
        self._fill_load()
        self.l_note.setText(tr("This MO2 doesn't tell plugins the load order: {e}", e=e))
        return
    self._load_running = True
    rules = self.p.load_rules

    def work():
        rules.load()
        return loadorder.check(plugins, rules)

    def done(rows):
        self._load_running = False
        if rows is not None:
            self._load_rows = rows
        self._fill_load()
        if getattr(self, '_load_again', False):
            self._load_again = False
            self.load_scan()
    self.p.run_bg(work, done)
```

**`PatchWatchDialog._load_sort`**: The whole sort: save your order, let LOOT sort, compare, and show what moved. You decide what happens then. [Lines 5044 to 5074](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L5044-L5074)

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

Not out yet: `PatchWatchDialog._load_ties`, `PatchWatchDialog._load_follow`, `PatchWatchDialog._load_click`, `PatchWatchDialog._load_turn_on`, `PatchWatchDialog._load_change`, `PatchWatchDialog.drag_over`. The code shows up here with the next update.

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py)

</details>

<details><summary><code>loadorder.py</code> (6 parts)</summary>

**`read_rules`**: Reads which plugins should load after which from LOOT's list. Rules that only count in some setups are left out, because guessing them wrong would show problems that aren't there. [Lines 22 to 52](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/loadorder.py#L22-L52)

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

**`check`**: Goes through your order once. A plugin is a problem if something it needs is missing or loads later, or if LOOT's list says it should come after a plugin that's below it. [Lines 88 to 123](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/loadorder.py#L88-L123)

```python
def check(plugins, rules):
    """plugins: [{'name', 'mod', 'active', 'first' (.esm or .esl: always loads before .esp), 'masters'}] in load order.
    Returns them with 'at', 'state' ('missing' | 'early' | 'loot' | 'ok' | 'off'), 'other' (the plugins it's about), 'known'."""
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
                r['state'], r['other'] = 'loot', list(dict.fromkeys(below))
    return out
```

**`moves`**: If one plugin jumps up, all others shift by one, but only that one really moved. This finds the smallest set of plugins that explains the new order. [Lines 134 to 153](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/loadorder.py#L134-L153)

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

**`Orders.add`**: Saves the order as it is now. If the newest saved one is the same, that one is used, so the list stays short. [Lines 194 to 207](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/loadorder.py#L194-L207)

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

**`find_loot`**: Finds LOOT: the one set up in MO2 first (with its own settings), then the one you picked, then the usual folders. [Lines 263 to 283](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/loadorder.py#L263-L283)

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

**`run_loot`**: Starts LOOT through MO2, so it sees your mods. LOOT sorts, saves and closes by itself; MO2 waits for that. [Lines 308 to 318](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/loadorder.py#L308-L318)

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

Not out yet: `needs`, `place`, `causes`, `children`, `hold`, `save_list`. The code shows up here with the next update.

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/loadorder.py)

</details>

The parts in `dragging.py` and `loaddrag.py` and `ties.py` aren't out yet. They show up here with the next update.

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
