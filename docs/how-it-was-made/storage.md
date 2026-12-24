# How it was made: Storage: nothing hidden

<!-- navigator -->

| ← [Wrong tags and reports](wrong-tags.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Form converter (experimental)](../form-converter.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Files it uses](#files-it-uses) · [History](#history) · [What it remembers](#what-it-remembers) · [Crash log](#crash-log) · [When it crashes Mod Organizer](#when-it-crashes-mod-organizer) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Wrong tags and reports](wrong-tags.md) · **Storage: nothing hidden** (you are here) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** every part of the plugin has to report what it reads and writes, and you can see the list and clear it.

## The idea

A plugin that reads all your mods and saves things in several places should be able to show exactly what it does. "Trust me" isn't an answer.

## Files it uses

Each time the plugin reads, writes, moves or deletes something, the code that does it adds a line: when, what, which file, and why. The tab shows that list, and it's kept in a plain text file next to the history.

![Saving a file leaves three lines in the log](../images/making/storage-lines.png)

*Mock-up. A made-up file, with the lines shortened.*

![The Files it uses list](../images/storage.png)

Some things happen thousands of times in a scan, like reading file lists. Those get one line that sums them up, or the log would be too long to be useful.

## History

The same idea, in words for people: installs, choices you changed, patches that were found. It's a text file with the newest entry first, so you can read it without the plugin too.

![The History tab, one day per page](../images/history.png)

## What it remembers

This lists everything that's saved: your copies of config files, installer choices, tags, ignored options, backups and logs. Three rules made it useful:

1. **Say what you'd lose,** in plain words, before you clear anything.
2. **Files go to the Windows recycle bin.** If that fails, nothing is deleted.
3. **Your mods and downloads are never touched.** The only thing in a mod's folder it can clear is the plugin's own line in `meta.ini`.

![What it remembers, with what you would lose for each kind](../images/storage-remembers.png)

If several Mod Organizer instances share the plugin's folder, clearing something in one leaves the others alone.

## Crash log

If the plugin runs into an error, it's saved with the last few things it did before that. Only errors from this plugin's own code are logged, and your Windows user name is left out of the paths, so you can share the file as it is.

## When it crashes Mod Organizer

> **Coming with the next update.**

A crash is different from an error: Mod Organizer closes at once, so there's no time to write anything in a log. That became clear when a new version of the top bar button [closed Mod Organizer](badges.md#being-a-good-guest) and the crash log stayed empty. So this is done in two halves:

1. **While Mod Organizer runs,** the plugin keeps one small file with your clicks in it. Python can write to that file at the very moment of a crash, and adds which code was running.
2. **At the next start,** the plugin reads that file. If it points at this plugin, you get a message:

![Mod Organizer crashed last time: probably from this plugin, your last click, and a Report it button](../images/crash-message.png)

*The message, from a test with the record of a made-up crash.*

**When does it point at this plugin?** If the code that was running is the plugin's own, or if Mod Organizer crashed within 5 seconds of a click in it. If another plugin's code was running, or Mod Organizer closed normally, nothing is said.

**What gets sent:** nothing, unless you press **Report it…** and submit the issue on GitHub. Mod Organizer's own crash file is never opened or sent, because it can hold private things.

It was tested by really crashing a program in seven ways, and closing it normally once. One of the crashes was the top bar button again: this time it pointed straight at it.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. From the next update on, the same notes are in the code too, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Files it uses](#files-it-uses) | [`Activity`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L1999-L2069)<br><sub>engine.py</sub> | The list of every file the plugin touches. Things that happen thousands of times become one line. |
|  | [`act`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L2075-L2079)<br><sub>engine.py</sub> | Everything that reads or writes a file calls this, so the list in the Storage tab is complete. |
| [History](#history) | [`History`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L1938-L1966)<br><sub>engine.py</sub> | The history is a plain text file, newest entry first, so you can read it without the plugin. |
| [What it remembers](#what-it-remembers) | [`trash`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/memory.py#L87-L94)<br><sub>memory.py</sub> | Clearing means the recycle bin. If that fails, nothing is deleted. |
|  | [`items`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/memory.py#L119-L260)<br><sub>memory.py</sub> | Lists everything the plugin has saved, with what you'd lose if you clear it. |
| [Crash log](#crash-log) | [`clean_paths`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/crashlog.py#L24-L25)<br><sub>crashlog.py</sub> | Takes your Windows user name out, so you can share the text. |
|  | [`log`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/crashlog.py#L44-L68)<br><sub>crashlog.py</sub> | Writes an error down, with the last things the plugin did before it. |
|  | [`_ours`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/crashlog.py#L78-L83)<br><sub>crashlog.py</sub> | Only errors from this plugin's own code are logged. |
| [When it crashes Mod Organizer](#when-it-crashes-mod-organizer) | `step` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>crashcatch.py</sub> | Writes each click down at once. After a crash it would be too late. |
|  | `start` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>crashcatch.py</sub> | Lets Python itself write down what was running, at the very moment of a crash. |
|  | `judge` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>crashcatch.py</sub> | Was it this plugin? Only if its code was running, or MO2 crashed right after a click in it. |
|  | `last_crash` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>crashcatch.py</sub> | At the next start: reads what was written down, and says something only if it points here. |

<!-- /code -->

<!-- timeline -->

## Timeline

7 changes, oldest first. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;22,&nbsp;15:20 | 🟢&nbsp;New | [2.0](TIMELINE.md#20-its-own-installer) | The Storage tab and the activity log | A plugin that touches your mods should show what it does |
| [Dec&nbsp;23,&nbsp;12:15](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c5bfae1?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | History and activity log get a page for each day, and a search | The list got long within a day |
| [Dec&nbsp;23,&nbsp;13:24](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/bc6dbaf?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Its own crash log | "It gave an error" isn't enough to find one |
| [Dec&nbsp;23,&nbsp;13:32](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/84b89f6?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | What it remembers, with clean-up | If it saves something, you should be able to clear it |
| [Dec&nbsp;23,&nbsp;13:35](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/68d0737?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Plain steps, and a box that says what you'd lose | Clearing something shouldn't be a gamble |
| [Dec&nbsp;23,&nbsp;13:40](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/18145b9) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Tags fold up by mod and group | Long lists were hard to read |
| Dec&nbsp;23,&nbsp;22:17 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | If the plugin crashes Mod Organizer, it says so at the next start and helps you report it | A crash leaves nothing in a normal log |

<!-- /timeline -->

## What isn't certain

- The list shows what this plugin does. It can't see what Mod Organizer or your tools do to the same files.
- Reading many files at once is one line, not one line for each file.
- The crash message says "probably" because it can be wrong. Mod Organizer can crash by itself right after you click something in this plugin. A crash long after a click, in code that isn't the plugin's, can be missed.

**What it's meant to do:** Let you see and clear everything the plugin does and keeps.

**What to expect:** You can look up what was written and when, and clear it without touching a mod. Cleared files go to the recycle bin. Single entries, like a tag or an installer choice, are removed for good, and the window says so.

---

Code: [`memory.py`](../../fomod_config_manager/memory.py) · [`engine.py`](../../fomod_config_manager/engine.py) · [`crashlog.py`](../../fomod_config_manager/crashlog.py)

[← All features](README.md) · [Main page](../../README.md)
