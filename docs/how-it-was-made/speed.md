# How it was made: Doesn't slow MO2 down

<!-- navigator -->

| ← [The window: columns, tooltips and settings](window.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [The installer](installer.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [In the background](#in-the-background) · [While you play](#while-you-play) · [Only when something changed](#only-when-something-changed) · [Targeted checks](#targeted-checks) · [Right away](#right-away) · [The timings](#the-timings) · [Saving](#saving) · [Reading each thing once](#reading-each-thing-once) · [Not reading more than needed](#not-reading-more-than-needed) · [The first pass](#the-first-pass) · [The index stays packed](#the-index-stays-packed) · [Very large lists](#very-large-lists) · [Benchmarks](#benchmarks) · [What went wrong first](#what-went-wrong-first) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · **Doesn't slow MO2 down** (you are here)

</details>

<!-- /navigator -->

**In short:** read things once, in the background, and remember them.

## The idea

The plugin wants to know what's in every mod and every installer. With hundreds of mods that's a lot of files, and Mod Organizer should never freeze because of it.

## In the background

A scan starts by asking Mod Organizer for your mod and plugin list. That has to happen in the main program, and it's quick. The slow part, reading files, runs next to it. When it's done, the window is updated. Until then you see the last results, which are saved between starts.

![Mod Organizer only does the two short parts, the rest runs next to it](../images/making/speed-lanes.png)

*Mock-up. The lengths are not measured. They only show what waits for what.*

Next to it isn't the same as free. Python does one thing at a time, so the window has to wait for its turn while mods are read. Python hands out turns every 5 thousandths of a second, and drawing a list full of tags needs dozens of them. With a glowing tag in view, the window could freeze for 0.2 seconds, again and again. You noticed it most when you moved the window. Now the turns are much shorter while something is being read, and the glow holds still while you move the window.

## While you play

The game gets the whole PC. If mods are still being read when you press Run, that stops where it is, and goes on after you've closed the game. Unlocking Mod Organizer doesn't start it again: the plugin looks if the game is really gone. If you want it anyway, press Full rescan.

This only counts for work that starts by itself. What you ask for yourself is done right away. And there was never a check that runs all the time: mods are only read after something changed.

## Only when something changed

A log of one busy day showed 43 starts of Mod Organizer. Each time, all mods were read again, and nearly every time nothing had changed.

So now it first looks at the dates of the mods, their order, and which plugins are on. If all of that is the same as last time, the saved results are still right, and nothing is read. After a day it reads everything once anyway, for a change that this quick look can't see, such as a file deep inside a mod that you edited by hand. Full rescan does it right away.

- **Your config files** are gone through when you open the window, if that wasn't done at the start. After that at most every ten minutes, and only when the window opens.
- **Turning plugins on or off:** config files are left out, because a plugin changes nothing about them.
- **Installing or updating a mod** is still looked at right away.

## Targeted checks

Move a mod, and only what that move is about is checked. The idea came from the user, and the first plan was a list: for this action, check those things. But a list like that forgets something sooner or later.

So the plugin does it the other way around. While it checks a mod, it writes down every question it asks about the rest of your setup, with the answer. Is this plugin on? Which mod is it from? Is there a mod with this name? At the next check, it only asks those questions again. All the same answers means the same result, and that mod is skipped. The same goes for the mod's own files, its download, and the tags you gave it.

| You… | What is checked again |
|---|---|
| move a mod | mods that asked about a plugin that now comes from another mod. Usually none. And which config file wins |
| turn a plugin on or off | mods with an option that asked about it |
| install or update a mod | that mod, and the ones that asked about its plugins or its name |
| turn a mod on or off, or remove it | the same |
| move a plugin | the load order only |

It works from Mod Organizer's own list too. The check starts at once. The line at the bottom says how many mods were checked again.

To be sure that nothing is missed, 24 made-up setups went through 250 random actions each: moving, installing, turning things on and off, changing tags. After every single one, the result was compared with a full check from scratch. All 6,000 were exactly the same.

## Right away

"Any interaction with the UI must update immediately." That's the rule from the user, and it wasn't true. The work itself was quick, but the window looked only every quarter of a second if something was done. A page that needed two things waited twice. After moving a mod, it waited 1.5 seconds first, to see if you'd move another one.

- The work in the background now rings a bell when it's done, and the page is there at that moment.
- After an action, the check starts at once. That's possible because targeted checks are so small. Fifty plugins turned on at once are still one check.
- What the Config files page shows is saved with the other results, so it's there from the first second.
- The Updates page only reads files that changed since last time, and gets ready while you look at the first page.
- The other pages are filled and drawn while you look at this one: one at a time, and not while you drag something. So a click only shows a page that's already finished. In the test setup that takes 0.015 to 0.03 seconds, one or two frames of your screen, also the very first time.
- The Mods page used to fill itself again at every visit. Now it first compares what it shows with how it is, which takes 0.001 seconds.
- Searching, previews and the marks in the editor react while you type or point.

In the test setup, moving a mod went from about 2 seconds to 0.07. The one thing that still waits is Mod Organizer's own reading of all folders, 1.5 seconds after your last move, because that can make its window stop for a moment.

## The timings

All in one place, because they may still change:

| What | When | In the code |
|---|---|---|
| Read all mods again, also if nothing seems to have changed | once a day | `AGAIN` in `__init__.py` |
| Go through your config files again | when the window opens, at most every 10 minutes | `LOOK_AGAIN` in `__init__.py` |
| Look at what your action changed | at once (0.06 seconds, so that many at once are one check) | `ACT` in `__init__.py` |
| Look at the load order after plugins moved | the same | `_on_order` in `__init__.py` |
| Ask Mod Organizer to read its folders again after you moved mods on the Mods page | 1.5 seconds after the last one | `_mm_after` in `modmanage.py` |
| Make the other pages ready | 0.1 seconds after the last change, only while the window is open | `WARM` in `__init__.py` |
| Save what was looked up | at most every 2 minutes, when Mod Organizer closes, and before the game starts | `EVERY` in `saving.py` |
| See if the game has closed | every 5 seconds, only if something is waiting for it | `LOOK` in `aside.py` |
| Redraw a glowing tag | 11 times a second. Not while the window moves, while mods are read, or when another program is in front | `step` in `tags.py` |

Installing a mod, and everything you save yourself, doesn't wait for any of these.

## Saving

What you do yourself is saved right away: a config file, a tag, a moved mod, a locked plugin. But most of what was written wasn't that. It was what the plugin had looked up, and a log of it. Selecting a mod on the Updates page wrote a file of 1 MB, every time.

Those notes can always be looked up again. So they wait, and are written together, at most once every two minutes. They're also written when Mod Organizer closes and just before the game starts. If the PC crashes, you lose two minutes of notes and nothing of your own. The one thing that's still written at every click is the tiny crash record, because it's only useful if a crash can't lose it.

## Reading each thing once

| What | Read again when |
|---|---|
| Installer script and file list of a download | its name or size changes |
| File list of a mod | the mod was changed or installed, you press Rescan, or Mod Organizer restarts |
| Whether a config file was edited | the file or its download changes |
| The same installer after an update of this plugin | never: the script itself is remembered, so new rules run on the saved copy |

The last row made a big difference while building this. Every better rule for "is this a patch?" could be used on all installers at once, without opening the downloads again.

![Saved scripts can be checked again without opening a download](../images/making/speed-reread.png)

*Mock-up. The left side never existed. It shows what would have been needed otherwise.*

## Not reading more than needed

- Only the script and file list are read from a download, plus a few files when they're needed (like plugins, to see what they depend on). They're unpacked to a temporary folder and deleted right after.
- Zip files store a checksum of each file, so many comparisons need no unpacking.
- Archives over about 1.2 GB that aren't zips are skipped, because reading them can take very long. Their choices are saved the next time you install them.

## The first pass

Before redesigning the windows, everything that runs behind them was measured, on a copy of a real setup: 277 mods with 135,508 files.

The slow part wasn't the disk. To get a file's place inside its mod, the plugin asked for the full path of every file, twice: over 285,000 times. Building the path while going through the folders needs none of that.

| | Before | After |
|---|---|---|
| Scan, with everything read again | 445 ms | 230 ms |
| Finding config files | 880 ms | 320 ms |
| Updates tab | 290 ms | 50 ms |
| Which mod overrides which | 330 ms | 150 ms |
| Mod checks | 250 ms | 110 ms |
| Longest freeze while scanning | 69 ms | 26 ms |

That's on a fast Linux machine. On the real PC, with Windows, the new version took 0.6 to 0.7 seconds for the scan, 0.7 for the config files (146,892 paths) and 0.2 for the Updates tab. The old version didn't write down its times. Going by its activity log, the scan took about 2 to 3 seconds, and the config files 3 to 5.

What else changed:

- **DLLs** were read completely to look at one small block: 237 MB in that setup. Now only that block is read.
- **A newer download** was unpacked at every start to see if it fits the game. The answer is remembered now.
- **Saving the results** paused the window for a moment. It's written in one go now.

To be sure that faster didn't mean different, the results of every part were saved before and compared after: 2,120 patch options, 915 config files and 234 mods were the same.

## The index stays packed

The installer index remembers what's inside every download. It was one big file, read and unpacked at every start. To see where that ends, a test copy was filled with 3,349 downloads and backups for 500 mods, 983 MB in all.

| | 280 downloads | 3,349 downloads |
|---|---|---|
| Start, before | 0.25 s | 2.1 s |
| Start, now | 0.04 s | 0.14 s |
| Memory, before | 41 MB | 415 MB |
| Memory, now | 11 MB | 50 MB |

Now each download is a small packed piece, and only the ones that are needed are unpacked. The same test found that ticking a big group in Memory and Backups counted everything again for each line: 11 seconds for 500 mods. Now it counts once.

These are times from a test machine with made-up data. On Windows, many small files take longer.

## Very large lists

Fast with 300 plugins doesn't mean fast with 3,000. So the Load order page was filled with 3,001 plugins, right after it was built.

| | 296 plugins | 3,001, before | 3,001, now |
|---|---|---|---|
| One step while dragging | 1 to 23 ms | 60 to 246 ms | 16 to 31 ms |
| What a move would cause | 13 ms | 203 ms | 6 ms |
| Checking the whole order | 13 ms | 190 ms | 5 ms |
| Filling the list | 13 ms | 161 ms | 56 ms |

Dragging stuttered, and there were two reasons. LOOT's list has hundreds of name patterns, and all of them were tried on all plugins at every step. The answers are remembered now. And each step asked every row for its name, which is slow in this kind of list. Now the plugin remembers which row is which.

What locked plugins are tied to is saved too. A new mod means reading one plugin more, not all of them.

These are times from a test machine, with copies of real plugins under other names. Other pages were tested with 500 mods, not with thousands.

## Benchmarks

Every number here has one of these next to it:

- **Measured (PC):** it ran on the PC this was made on: i9-9900K, 32 GB of RAM, NVMe drive, Windows 11, with 247 mods, 295 plugins and 146,915 files.
- **Measured (test):** it ran on a test machine, with copies of real data.
- **Projected:** it never ran like that. It was worked out from the measured times, or from what a drive or processor like that usually does. Take it as a rough idea.

![Load order times before and after, and projected times for three kinds of drives](../images/making/speed-benchmarks.png)

**How long things take**

| What | Usually | Slowest | |
|---|---|---|---|
| Scan of all mods and installers | 0.6 s | 2.0 s | Measured (PC), 33 runs |
| Going through all files for config files | 0.8 s | 2.0 s | Measured (PC), 34 runs |
| Updates page | 0.2 s | 0.8 s | Measured (PC), 28 runs |
| First check of 24 locked plugins | 5.6 s | | Measured (PC), outside Mod Organizer |
| One step while dragging, 3,001 plugins | about 25 ms | 31 ms | Measured (test) |

**What it uses**

| What | How much | Of the maximum | |
|---|---|---|---|
| Processor, during a scan | 1 of 16 threads | about 6% | **Projected** |
| Processor, the rest of the time | next to nothing | about 0% | **Projected** |
| Memory, what it remembers | 9 MB | 0.03% of 32 GB | Measured (PC), without its window |
| Memory, while checking 24 locked plugins | 12 MB more | 0.04% | Measured (PC), outside Mod Organizer |
| The same with the three biggest plugins locked | 100 MB more | 0.3% | Measured (PC), outside Mod Organizer |
| Drive, with backups | 51 MB | 0.005% of 954 GB | Measured (PC) |
| Frames per second in the game | none | 0% | The game never loads it |

**Other drives and longer lists**

| What | Time | |
|---|---|---|
| Reading 290 MB of plugins, hard drive (150 MB/s) | about 1.9 s | **Projected** |
| Reading 290 MB of plugins, SATA SSD (500 MB/s) | about 0.6 s | **Projected** |
| Reading 290 MB of plugins, NVMe SSD (3,000 MB/s) | about 0.1 s | **Projected** |
| All three scans together, 247 mods | 1.6 s | Measured (PC) |
| All three scans together, twice as many mods | about 3 s | **Projected** |

The drive times are only the reading. The plugin's own work comes on top. A scan on a hard drive can take a lot longer than on an SSD, because it opens many small files. That wasn't measured, and there's no good way to work it out.

## What went wrong first

- **A shortcut too many.** Mod checks used the file list from the last scan. After fixing a KID file, that list was old, so the check went wrong. The tests caught it, and checks look at the real folder again.
The installer used to stall when you changed pages. The cause wasn't the reading: each coloured tag had a style of its own, and the window had to work them all out again. With one shared style, the stall was gone.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [In the background](#in-the-background) | [`PatchWatch._context`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L402-L410)<br><sub>\_\_init\_\_.py</sub> | Asks MO2 for your mods and plugins. It has to happen in the main program, and it's quick. |
|  | [`PatchWatch.run_bg`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L418-L435)<br><sub>\_\_init\_\_.py</sub> | Runs a slow job beside MO2, then hands the result back to the window. |
|  | [`PatchWatch._load_results`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L480-L500)<br><sub>\_\_init\_\_.py</sub> | Shows the results from last time, until the new scan is done. |
|  | [`PatchWatch._start_scan`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L844-L875)<br><sub>\_\_init\_\_.py</sub> | The slow part of a scan runs beside MO2, so MO2 doesn't freeze. |
|  | [`start`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/aside.py#L123-L154)<br><sub>aside.py</sub> | Python does one thing at a time: a window has to wait until the work in the background lets it have a turn. Python does that only every 5 thousandths of a second, and drawing a list full of tags needs dozens of turns. So it could freeze for 0.2 seconds. While there's work, the turns are much shorter. Afterwards it's put back, because all plugins share this setting. |
| [While you play](#while-you-play) | [`started`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/aside.py#L25-L30)<br><sub>aside.py</sub> | The game gets the whole PC. If mods are still being read when you start it, that stops where it is, and goes on when the game has closed. MO2 says when the game starts. That it closed is looked up in Windows, because you can unlock MO2 while the game runs. |
| [Only when something changed](#only-when-something-changed) | [`fingerprint`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L1510-L1524)<br><sub>engine.py</sub> | Reading all mods at every start is a waste if nothing changed since last time. This says in one short text how everything is now: the mods, their order, the plugins, and the date of every mod and its meta.ini. Is it the same as last time? Then the results from last time are still right. |
| [Targeted checks](#targeted-checks) | [`PatchWatch._acted`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L1283-L1291)<br><sub>\_\_init\_\_.py</sub> | You moved a mod, removed one, or turned a mod or plugin on or off, here or in MO2's own list. It looks once, a moment after the last one, so moving ten mods is one check. Which mods that's about is worked out while checking. |
|  | [`Asked`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L1532-L1575)<br><sub>engine.py</sub> | While a mod is checked, this writes down every question about your other mods and plugins, with the answer: is this plugin on, which mod is it from, is there a mod with this name? At the next check only those questions are asked again. All the same answers means the same result, so that mod is skipped. So turning on one plugin only checks the mods that ever asked about it. |
| [Right away](#right-away) | [`PatchWatchDialog._warm_up`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L4441-L4446)<br><sub>\_\_init\_\_.py</sub> | A page that still has to be filled when you click it is always a moment late. So the other pages are filled and drawn once while you look at this one: one page at a time, and not while you drag something. A click then only shows what's there. |
|  | [`_ring`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/aside.py#L102-L116)<br><sub>aside.py</sub> | The windows used to look every quarter of a second if the work in the background was done, so every page came up to that much too late, and some waited twice. Now the work rings a bell. Qt passes that on to the thread of the windows, right away. |
| [Saving](#saving) | [`later`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/saving.py#L14-L19)<br><sub>saving.py</sub> | What you do yourself is saved right away. What the plugin only looked up (scan results, what Nexus said, the list of what it read) can always be looked up again. So that waits, and is written together, at most once every two minutes. It's also written when MO2 closes and just before the game starts. |
| [Reading each thing once](#reading-each-thing-once) | [`Scanner.index_archive`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L1640-L1698)<br><sub>engine.py</sub> | Reads a download once and remembers it, until its name or size changes. |
| [Not reading more than needed](#not-reading-more-than-needed) | [`list_archive`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/detect.py#L61-L89)<br><sub>detect.py</sub> | Reads the checksums a download already has, so most files are compared without unpacking. |
|  | [`extract_members`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L726-L770)<br><sub>engine.py</sub> | Unpacks only the files that are asked for, to a temporary folder that's deleted afterwards. |
| [The first pass](#the-first-pass) | [`walk`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L219-L237)<br><sub>engine.py</sub> | Goes through a mod's folder and builds the paths itself. Asking Windows for each file's path took longer than everything else in a scan together. |
| [The index stays packed](#the-index-stays-packed) | [`Index`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/packed.py#L37-L115)<br><sub>packed.py</sub> | What's inside every download you have. Unpacked, a few thousand downloads took over 400 MB of Mod Organizer's memory. So each download is a small packed piece, and only the ones that are asked for are unpacked. |
| [Very large lists](#very-large-lists) | [`Rules.of`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/loadorder.py#L82-L87)<br><sub>loadorder.py</sub> | The answers are remembered: LOOT's list has hundreds of name patterns, and trying them all on 3,000 plugins again and again made dragging stutter. |

<!-- /code -->

<!-- timeline -->

## Timeline

14 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;22,&nbsp;13:40 | 🟢&nbsp;New | [1.0](TIMELINE.md#10-patch-watch) | What's inside each download is remembered | Reading 241 downloads at every start would take far too long |
| Dec&nbsp;22,&nbsp;15:20 | 🔵&nbsp;Better | [2.0](TIMELINE.md#20-its-own-installer) | Results are saved, scans run in the background, and tabs load when you open them | The window should open right away |
| [Dec&nbsp;22,&nbsp;21:58](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/695601c?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | A progress bar for scans in the background | So you know that something is still running |
| [Dec&nbsp;22,&nbsp;22:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/122a0a4) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | New rules run on the saved installers, without opening the downloads | The rules changed several times that evening |
| [Dec&nbsp;24,&nbsp;20:34](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/a633175) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | First speed pass: the work in the background is 2 to 6 times faster | Before the windows are redesigned |
| [Dec&nbsp;25,&nbsp;01:20](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/a7f43d8?short_path=d25f7a2#diff-d25f7a2e73c85a965b406f76936c4471f7b7bd374e22bfa77722e8817007ba71) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The installer index stays packed. Ticking a big group is quick | Found by filling a test copy with 1 GB |
| [Dec&nbsp;25,&nbsp;03:23](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/9a6f71f?short_path=d25f7a2#diff-d25f7a2e73c85a965b406f76936c4471f7b7bd374e22bfa77722e8817007ba71) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The Load order page stays smooth with thousands of plugins | Dragging stuttered in a test with 3,000 |
| [Dec&nbsp;25,&nbsp;20:26](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/e426e32) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | It waits while you play, and goes on after the game has closed | The game should get the whole PC |
| [Dec&nbsp;25,&nbsp;20:26](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/e426e32) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | When Mod Organizer starts and nothing changed, nothing is read | All mods were read again at every start |
| [Dec&nbsp;25,&nbsp;20:26](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/e426e32) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | What the plugin looked up is saved at most every two minutes. What you do yourself is saved right away | Selecting a mod on the Updates page wrote 1 MB every time |
| [Dec&nbsp;25,&nbsp;20:45](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/8989ef2) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | After an action, only the mods it is about are checked again | All mods were checked after everything you did |
| [Dec&nbsp;25,&nbsp;20:45](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/8989ef2) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Moving a mod in Mod Organizer's own list, or turning it on or off, is noticed right away | Before, that only counted at the next check |
| [Dec&nbsp;25,&nbsp;21:13](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/cb336db) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Pages and actions update right away | The window waited 0.25 seconds for every answer, and 1.5 seconds after an action |
| [Dec&nbsp;25,&nbsp;21:33](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/cb96cb8) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Pages are made ready before you click them | A page was only filled at the click, so the first visit was always a moment late |

<!-- /timeline -->

## What isn't certain

- The measured times are from one PC and one test machine. How fast it is for you depends on your drive, your mods and your downloads.
- Everything marked **Projected** was worked out, not tested.
- The first scan reads everything, so it's slower than the ones after it.

**What it's meant to do:** Never make Mod Organizer wait for this plugin.

**What to expect:** The window opens with the last results, and new ones follow. You may notice the drive being busy during the first scan or a full rescan.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>__init__.py</code> (6 parts)</summary>

**`PatchWatch._context`**: Asks MO2 for your mods and plugins. It has to happen in the main program, and it's quick. [Lines 402 to 410](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L402-L410)

```python
def _context(self):
    ml, pl = self._org.modList(), self._org.pluginList()
    mods = list(ml.allModsByProfilePriority())
    enabled = [m for m in mods if ml.state(m) & mobase.ModState.ACTIVE]
    plugins = list(pl.pluginNames())
    active = [p for p in plugins if pl.state(p) == mobase.PluginState.ACTIVE]
    origin = {p: pl.origin(p) for p in plugins}
    return engine.Context(self._org.basePath(), self._org.modsPath(), self._org.downloadsPath(),
                          mods, enabled, plugins, active, origin, self._game_version())
```

**`PatchWatch.run_bg`**: Runs a slow job beside MO2, then hands the result back to the window. [Lines 418 to 435](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L418-L435)

```python
def run_bg(self, fn, then):
    """Run fn() in a background thread; then(result) on the UI thread."""
    box = {}

    def work():
        try:
            box['res'] = fn()
        except Exception:
            box['err'] = traceback.format_exc()
            crashlog.log('Error in the background', box['err'])

    def ready():
        if 'err' in box:
            self._history.add(tr('Fomod & Config Manager error'), [box['err'][-800:]])
            then(None)
        else:
            then(box['res'])
    aside.start(work, then=ready)
```

**`PatchWatch._load_results`**: Shows the results from last time, until the new scan is done. [Lines 480 to 500](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L480-L500)

```python
def _load_results(self):
    try:
        d = packed.read(self._results_path)
    except Exception:
        return
    self._rows = d.get('rows', [])
    self._problems = [tuple(x) for x in d.get('problems', [])]
    self._scanner.fomods = d.get('fomods', {})
    self._scanner.prefs = d.get('prefs', {})
    self._check_rows = d.get('check_rows', [])
    self._check_label = d.get('check_label', tr('Not run yet'))
    self._print = tuple(d.get('print') or ('', 0))
    for r in d.get('config_rows') or []:
        r['affects'] = [tuple(x) for x in r['affects']]
        for k in ('over', 'to'):
            if r['conflict'] and k in r['conflict']:
                r['conflict'][k] = [tuple(x) for x in r['conflict'][k]] if k == 'over' else tuple(r['conflict'][k])
        self._config_rows.append(r)
    self._config_hidden = d.get('config_hidden') or []
    self._results_time = tr('{saved} (last session)', saved=d.get("saved", "?"))
    engine.act('read', self._results_path, 'Loaded last results (shown until the background scan finishes)')
```

**`PatchWatch._start_scan`**: The slow part of a scan runs beside MO2, so MO2 doesn't freeze. [Lines 844 to 875](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L844-L875)

```python
def _start_scan(self):
    ctx = self._context()           # MO2 API: read on the UI thread
    self._look_due = self._look_due or self._full_next or bool(self._dirty_mods)
    if self._full_next:
        self._scanner.forget()
        self._facts.clear()
    else:
        for m in self._dirty_mods:
            self._scanner.forget(m)
            self._facts.pop(m, None)
    self._full_next = False
    self._dirty_mods = set()
    box = {}
    self._quiet = False
    want_records = self._need_records

    def work():
        try:
            box['print'] = self._fingerprint(ctx)               # before reading: what changes meanwhile counts as new
            box['res'] = self._scanner.scan(ctx)
            n = len(self._scanner.looked), sum(m in ctx.enabled_mods and not m.endswith('_separator') for m in ctx.mods)
            box['part'] = n if n[0] < n[1] else None        # (how many mods were checked again, of how many)
            if want_records:
                box['recs'] = self._compute_records(ctx)
                self._scanner.save_if_dirty()
        except Exception:
            box['err'] = traceback.format_exc()
            crashlog.log('Error in the background', box['err'])

    if self._dialog is not None:
        self._dialog.show_scanning(True)
    self._scan_thread = aside.start(work, 'PatchWatchScan', lambda: self._scan_done(box))
```

**`PatchWatch._acted`**: You moved a mod, removed one, or turned a mod or plugin on or off, here or in MO2's own list. It looks once, a moment after the last one, so moving ten mods is one check. Which mods that's about is worked out while checking. [Lines 1283 to 1291](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L1283-L1291)

```python
def _acted(self):
    if self._busy or not self._ready:
        return
    if self._act_timer is None:
        self._act_timer = QTimer()
        self._act_timer.setSingleShot(True)
        self._act_timer.setInterval(ACT)
        self._act_timer.timeout.connect(self._look_at_it)
    self._act_timer.start()
```

**`PatchWatchDialog._warm_up`**: A page that still has to be filled when you click it is always a moment late. So the other pages are filled and drawn once while you look at this one: one page at a time, and not while you drag something. A click then only shows what's there. [Lines 4441 to 4446](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py#L4441-L4446)

```python
def _warm_up(self, wait=WARM):
    if self._warm is None:
        self._warm = QTimer(self)
        self._warm.setSingleShot(True)
        self._warm.timeout.connect(self._warm_one)
    self._warm.start(wait)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/__init__.py)

</details>

<details><summary><code>aside.py</code> (3 parts)</summary>

**`started`**: The game gets the whole PC. If mods are still being read when you start it, that stops where it is, and goes on when the game has closed. MO2 says when the game starts. That it closed is looked up in Windows, because you can unlock MO2 while the game runs. [Lines 25 to 30](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/aside.py#L25-L30)

```python
def started(path, game):
    """MO2 starts a program. game: the name of the game's own .exe"""
    name = os.path.basename(str(path).replace('\\', '/')).lower()
    if game and (name == game.lower() or name.endswith('_loader.exe')):
        _game.update(exe=game, since=time.monotonic())
        _free.clear()
```

**`_ring`**: The windows used to look every quarter of a second if the work in the background was done, so every page came up to that much too late, and some waited twice. Now the work rings a bell. Qt passes that on to the thread of the windows, right away. [Lines 102 to 116](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/aside.py#L102-L116)

```python
def _ring():
    if _bell[0] is None:
        from PyQt6.QtCore import QObject, pyqtSignal

        class Bell(QObject):
            ring = pyqtSignal(object)

            def __init__(self):
                super().__init__()
                self.ring.connect(self.heard)

            def heard(self, then):
                then()
        _bell[0] = Bell()
    return _bell[0].ring
```

**`start`**: Python does one thing at a time: a window has to wait until the work in the background lets it have a turn. Python does that only every 5 thousandths of a second, and drawing a list full of tags needs dozens of turns. So it could freeze for 0.2 seconds. While there's work, the turns are much shorter. Afterwards it's put back, because all plugins share this setting. [Lines 123 to 154](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/aside.py#L123-L154)

```python
def start(work, name=None, then=None):
    """A thread that runs work(). then() is called in the window's own thread, the moment it's done."""
    ring = _ring() if then is not None else None

    def run():
        try:
            work()
        finally:
            if ring is not None:
                try:
                    ring.emit(then)
                except RuntimeError:                    # MO2 is closing
                    pass
            with _lock:
                _jobs[0] -= 1
                if not _jobs[0]:
                    sys.setswitchinterval(_was[0])
    with _lock:
        if not _jobs[0]:
            _was[0] = sys.getswitchinterval()
            sys.setswitchinterval(min(FAST, _was[0]))
        _jobs[0] += 1
    t = threading.Thread(target=run, name=name, daemon=True)
    try:
        t.start()
    except Exception:
        with _lock:
            _jobs[0] -= 1
            if not _jobs[0]:
                sys.setswitchinterval(_was[0])
        raise
    return t
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/aside.py)

</details>

<details><summary><code>detect.py</code> (1 part)</summary>

**`list_archive`**: Reads the checksums a download already has, so most files are compared without unpacking. [Lines 61 to 89](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/detect.py#L61-L89)

```python
def list_archive(path, extractors):
    """{file in the archive: (size, checksum or None)}, or None if it can't be read."""
    if path.lower().endswith('.zip'):
        try:
            with zipfile.ZipFile(path) as z:
                return {i.filename: (i.file_size, i.CRC) for i in z.infolist() if not i.is_dir()}
        except Exception:
            pass
    for kind, exe in extractors:
        try:
            if kind == 'tar':
                r = engine._run([exe, '-tvf', path])
                got = {n: (s, None) for n, s in engine._parse_tar_v(r.stdout.decode('utf-8', 'replace')).items()
                       if not n.endswith('/')}
            else:
                r = engine._run([exe, 'l', '-slt', '-ba', '-sccUTF-8', path])
                got, cur, size = {}, None, 0
                for line in r.stdout.decode('utf-8', 'replace').splitlines():
                    if line.startswith('Path = '):
                        cur, size = line[7:], 0
                    elif line.startswith('Size = '):
                        size = int(line[7:] or 0)
                    elif line.startswith('CRC = ') and cur is not None:
                        got[cur] = (size, int(line[6:], 16) if line[6:].strip() else None)
            if r.returncode == 0 and got:
                return got
        except Exception:
            continue
    return None
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/detect.py)

</details>

<details><summary><code>engine.py</code> (5 parts)</summary>

**`walk`**: Goes through a mod's folder and builds the paths itself. Asking Windows for each file's path took longer than everything else in a scan together. [Lines 219 to 237](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L219-L237)

```python
def walk(base):
    """Like os.walk, but gives (folder inside base with '/' at the end or '', [folder names], [file names])."""
    todo = [('', base)]
    while todo:
        rel, full = todo.pop()
        ds, fs, go = [], [], []
        try:
            with os.scandir(full) as it:
                for e in it:
                    if e.is_dir():
                        ds.append(e.name)
                        if not e.is_symlink():
                            go.append((f'{rel}{e.name}/', e.path))
                    else:
                        fs.append(e.name)
        except OSError:
            continue
        yield rel, ds, fs
        todo += reversed(go)
```

**`extract_members`**: Unpacks only the files that are asked for, to a temporary folder that's deleted afterwards. [Lines 726 to 770](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L726-L770)

```python
def extract_members(path, members, extractors, why='for a patch-only change'):
    """Unpack the given files from an archive into a new temporary folder.
    -> (temp folder, {member: local path}). The caller deletes the folder."""
    members = list(dict.fromkeys(members))
    tmp = tempfile.mkdtemp(prefix='pw_patch_')
    out = {}
    act('write', tmp, f'Temporary: unpacking {len(members)} files from {os.path.basename(path)} {why}')
    if path.lower().endswith('.zip'):
        with zipfile.ZipFile(path) as z:
            real = {n.replace('\\', '/').lower(): n for n in z.namelist()}
            for m in members:
                n = real.get(m.replace('\\', '/').lower())
                if n is None:
                    continue
                dst = os.path.join(tmp, *m.replace('\\', '/').split('/'))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                with z.open(n) as fi, open(dst, 'wb') as fo:
                    shutil.copyfileobj(fi, fo)
                out[m] = dst
        return tmp, out
    for kind, exe in extractors:
        lst = os.path.join(tmp, '_list.txt')
        with open(lst, 'w', encoding='utf-8') as f:
            f.write('\n'.join(members))
        dest = os.path.join(tmp, 'x')
        os.makedirs(dest, exist_ok=True)
        try:
            if kind == '7z':
                _run([exe, 'x', path, f'-o{dest}', '-y', '-scsUTF-8', f'@{lst}'])
            else:
                _run([exe, '-xf', path, '-C', dest, '-T', lst])
        except Exception:
            continue
        idx = {}
        for r, ds, fs in os.walk(dest):
            for x in fs:
                full = os.path.join(r, x)
                idx[os.path.relpath(full, dest).replace('\\', '/').lower()] = full
        for m in members:
            fp = idx.get(m.replace('\\', '/').lower())
            if fp:
                out[m] = fp
        if len(out) == len(members):
            break
    return tmp, out
```

**`fingerprint`**: Reading all mods at every start is a waste if nothing changed since last time. This says in one short text how everything is now: the mods, their order, the plugins, and the date of every mod and its meta.ini. Is it the same as last time? Then the results from last time are still right. [Lines 1510 to 1524](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L1510-L1524)

```python
def fingerprint(ctx, *files):
    """files: others that matter for the results, such as your own tags"""
    h = hashlib.blake2b(digest_size=16)
    say = lambda *x: h.update(repr(x).encode('utf-8', 'surrogatepass'))
    say(ctx.mods, sorted(ctx.enabled_mods), sorted(ctx.plugins), sorted(ctx.active), sorted(ctx.origin.items()), ctx.game_version, lang.CODE[0])
    here = os.path.dirname(os.path.abspath(__file__))
    paths = [os.path.join(ctx.mods_path, m) for m in ctx.mods if m in ctx.enabled_mods and not m.endswith('_separator')]
    paths = [q for p in paths for q in (p, os.path.join(p, 'meta.ini'))]
    for p in paths + [ctx.downloads_path, *files] + [os.path.join(here, n) for n in sorted(os.listdir(here)) if n.endswith(('.py', '.json'))]:
        try:
            st = os.stat(p)
            say(p, st.st_mtime_ns, 0 if os.path.isdir(p) else st.st_size)
        except OSError:
            say(p, None)
    return h.hexdigest()
```

**`Asked`**: While a mod is checked, this writes down every question about your other mods and plugins, with the answer: is this plugin on, which mod is it from, is there a mod with this name? At the next check only those questions are asked again. All the same answers means the same result, so that mod is skipped. So turning on one plugin only checks the mods that ever asked about it. [Lines 1532 to 1575](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L1532-L1575)

```python
class Asked:
    def __init__(self, ctx, names, mod):
        self.ctx, self.names, self.mod, self.told = ctx, names, mod, {}

    def _ask(self, kind, x):
        c = self.ctx
        if kind == 'on':
            return c.is_active(x)
        if kind == 'from':
            return c.origin.get(x)
        if kind == 'there':
            return x in c.plugins
        if kind == 'game':
            return x in c.game_data
        if kind == 'name':
            return self.names.get(x)
        return frozenset(c.by_mod.get(self.mod, ()))                # own

    def _tell(self, kind, x=None):
        k = kind, x
        if k not in self.told:
            self.told[k] = self._ask(kind, x)
        return self.told[k]

    def same(self, told):
        return all(self._ask(kind, x) == was for (kind, x), was in told.items())

    def is_active(self, p):
        return self._tell('on', p)

    def origin(self, p):
        return self._tell('from', p)

    def there(self, p):
        return self._tell('there', p)

    def game(self, p):
        return self._tell('game', p)

    def get(self, name):                                # named_mod() uses this as the list of names
        return self._tell('name', name)

    def own(self):
        return set(self._tell('own'))
```

**`Scanner.index_archive`**: Reads a download once and remembers it, until its name or size changes. [Lines 1640 to 1698](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py#L1640-L1698)

```python
def index_archive(self, path):
    """Cached installer options for one archive (key = file name + size)."""
    st = os.stat(path)
    key = f'{os.path.basename(path)}|{st.st_size}'
    old = self.store.cache.get(key)
    big = st.st_size > 1_200_000_000 and not path.lower().endswith('.zip')
    if old is not None and old.get('v', 1) < CACHE_VERSION and big:
        old['v'] = CACHE_VERSION          # too slow to re-read a huge solid archive: keep patch data
        self.store.cache[key] = old
        self._dirty = True
    if old is not None and old.get('v', 1) < CACHE_VERSION and old.get('xml') and old.get('names') \
            and ('masters' in old or old.get('v', 1) >= 5):      # v5+ stores masters whenever it read any
        res = parse_moduleconfig(old['xml'].encode('utf-8'), old['names'], old.get('masters') or {}, None)   # no archive read needed
        res.pop('want_masters', None)
        for k_ in ('fomod', 'xml', 'names', 'masters', 'masters_read', 'sizes_note'):
            if k_ in old:
                res[k_] = old[k_]
        sz = {(g.get('step'), g.get('group'), c.get('option')): c.get('sizes')
              for g in old.get('groups') or [] for c in g.get('choices') or [] if c.get('sizes')}
        for g in res.get('groups') or []:
            for c in g.get('choices') or []:
                c['sizes'] = sz.get((g.get('step'), g.get('group'), c.get('option'))) or c.get('sizes') or {}
        res['v'] = CACHE_VERSION
        self.store.cache[key] = res
        self._dirty = True
        return res
    if old is None or (old.get('v', 1) < CACHE_VERSION and not old.get('error')
                       and old.get('fomod', bool(old.get('module') or old.get('options')))):
        if old is not None and big:
            old['v'] = CACHE_VERSION
            self.store.cache[key] = old
            return old
        raw, err, names, sizes = read_moduleconfig_sized(path, self.extractors)
        act('read', path, 'Read installer script (ModuleConfig.xml) and file list'
            + (f' — failed: {err}' if err else ''))
        if err:
            res = dict(old, v=CACHE_VERSION) if old else {'error': err}   # keep what we had
        elif raw is None:
            res = {'module': '', 'options': [], 'v': CACHE_VERSION}
        else:
            res = parse_moduleconfig(raw, names, None, sizes)
            want = res.pop('want_masters', [])
            if want and not big:
                real = {norm(n): n for n in names}
                got = read_archive_masters(path, [real[w] for w in want if w in real], self.extractors,
                                           getattr(self, '_sizes', {}).get(path))
                mm = {norm(k): v for k, v in got.items()}
                if any(mm.values()):
                    res = parse_moduleconfig(raw, names, mm, sizes)
                    res.pop('want_masters', None)
                    res['masters_read'] = len(mm)
                    res['masters'] = {k: v for k, v in mm.items() if v}   # later rule changes re-parse cheaply
            res['fomod'] = True
            res['v'] = CACHE_VERSION
            res['xml'] = _decode(raw) or ''
            res['names'] = [n for n in names if not n.endswith(('/', '\\'))][:20000]
        self.store.cache[key] = res
        self._dirty = True
    return self.store.cache[key]
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/engine.py)

</details>

<details><summary><code>loadorder.py</code> (1 part)</summary>

**`Rules.of`**: The answers are remembered: LOOT's list has hundreds of name patterns, and trying them all on 3,000 plugins again and again made dragging stutter. [Lines 82 to 87](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/loadorder.py#L82-L87)

```python
def of(self, plugin):
    got = self._of.get(plugin)
    if got is None:
        got = self._of[plugin] = self.after.get(plugin.lower(), []) + [
            a for r, key in self.rx if key in self.after and r.match(plugin) for a in self.after[key]]
    return got
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/loadorder.py)

</details>

<details><summary><code>packed.py</code> (1 part)</summary>

**`Index`**: What's inside every download you have. Unpacked, a few thousand downloads took over 400 MB of Mod Organizer's memory. So each download is a small packed piece, and only the ones that are asked for are unpacked. [Lines 37 to 115](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/packed.py#L37-L115)

<details><summary>Show all 79 lines</summary>

```python
class Index(MutableMapping):
    """Like a dict. Entries come out as copies: to change one, put it back in. Keys with __ in front are the plugin's own small
    lists: those are kept as they are."""

    def __init__(self, path=None):
        self._packed, self._own, self._recent, self._lock = {}, {}, OrderedDict(), threading.RLock()
        self.plain = False                              # read from an older, plain file
        if path is None:
            return
        with open(path, 'rb') as f:
            data = f.read()
        if not data.startswith(MARK):
            self.plain = True
            for k, v in json.loads(data.decode('utf-8')).items():
                self[k] = v
            self._recent.clear()
            return
        at = data.index(b'\n', len(MARK))
        head = json.loads(data[len(MARK):at])
        self._own, at = head['own'], at + 1
        for k, n in head['parts']:
            self._packed[k] = data[at:at + n]
            at += n
        if at != len(data):
            raise ValueError('cut off')

    def save(self, path):
        with self._lock:
            parts = list(self._packed.items())
            head = json.dumps({'own': self._own, 'parts': [(k, len(v)) for k, v in parts]}).encode()
        write(path, b''.join([head, b'\n'] + [v for _k, v in parts]))

    def __getitem__(self, k):
        if k.startswith('__'):
            return self._own[k]
        with self._lock:
            if k in self._recent:
                self._recent.move_to_end(k)
                return self._recent[k]
            v = self._recent[k] = loads(self._packed[k])
            while len(self._recent) > RECENT:
                self._recent.popitem(last=False)
            return v

    def __setitem__(self, k, v):
        if k.startswith('__'):
            self._own[k] = v
            return
        data = dumps(v)
        with self._lock:
            self._packed[k] = data
            self._recent.pop(k, None)

    def __delitem__(self, k):
        if k.startswith('__'):
            del self._own[k]
            return
        with self._lock:
            del self._packed[k]
            self._recent.pop(k, None)

    def __contains__(self, k):
        return k in self._own or k in self._packed

    def __iter__(self):
        return iter(list(self._own) + list(self._packed))

    def __len__(self):
        return len(self._own) + len(self._packed)

    def items(self):
        """One at a time, without keeping them unpacked."""
        for k in self:
            v = self._own.get(k) if k.startswith('__') else self._packed.get(k)
            if v is not None:
                yield k, v if k.startswith('__') else loads(v)

    def size(self, k):
        return len(self._packed.get(k, b''))
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/packed.py)

</details>

<details><summary><code>saving.py</code> (1 part)</summary>

**`later`**: What you do yourself is saved right away. What the plugin only looked up (scan results, what Nexus said, the list of what it read) can always be looked up again. So that waits, and is written together, at most once every two minutes. It's also written when MO2 closes and just before the game starts. [Lines 14 to 19](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/saving.py#L14-L19)

```python
def later(name, write):
    """name: the same one again replaces the one that waits. write() can be called in the background."""
    with _lock:
        _due[name] = write
        if _timer[0] is None:
            _wake(EVERY)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/saving.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
