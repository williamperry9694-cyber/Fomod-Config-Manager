# Timeline

Every build of Fomod & Config Manager, from the first script to now. Times are Pacific Time, December 2026.

![The versions on one line, with the number of new features and fixes in each](../images/making/timeline.png)

**Navigator:** [Before the plugin: a script](#before-the-plugin-a-script) · [1.0: Patch Watch](#10-patch-watch) · [1.1: more than patches](#11-more-than-patches) · [2.0: its own installer](#20-its-own-installer) · [2.1: getting the tags right](#21-getting-the-tags-right) · [2.2: your edits, and Mod Organizer's own window](#22-your-edits-and-mod-organizers-own-window) · [Next version](#next-version)

**By feature:** [The installer](installer.md#timeline) · [Missing a mod? It tells you which one](missing-mod.md#timeline) · [FOMODs](fomods-tab.md#timeline) · [Unavailable](unavailable.md#timeline) · [Patch-only changes, with undo](patch-only-changes.md#timeline) · [Make a FOMOD (experimental)](make-a-fomod.md#timeline) · [Preferences](preferences.md#timeline) · [Config files](config-files.md#timeline) · [Built-in config editor](config-editor.md#timeline) · [Paths: every folder in one place](paths.md#timeline) · [Mod checks](mod-checks.md#timeline) · [Load order](load-order.md#timeline) · [Updates](updates.md#timeline) · [Only what changed](updating.md#timeline) · [Wrong tags and reports](wrong-tags.md#timeline) · [Storage: nothing hidden](storage.md#timeline) · [Form converter (experimental)](../form-converter.md#timeline) · [Mods: your whole list](mods-page.md#timeline) · [Tags](tags.md#timeline) · [Badges, filter and the F button](badges.md#timeline) · [The window: columns, tooltips and settings](window.md#timeline) · [Doesn't slow MO2 down](speed.md#timeline)

## How to read this

| | |
|---|---|
| 🟢 New | something that wasn't there before |
| 🔵 Better | something that worked, and works better now |
| 🟠 Fix | something that was wrong |
| ⚪ Undone | an idea that was taken back |

**The word "patch" means two things here.**

- **A patch for a mod** is a small file that makes two mods work together. Finding those is what this plugin is for.
- **A patch of this plugin** is a new version of it: 1.0, 1.1, 2.0 and so on. Those are the sections below. Each one is made of many small **builds**, and each row is one change in a build.

## Before the plugin: a script

A small script read every FOMOD in the downloads folder and wrote one long list: which options are patches, and for which mods. It worked, but somebody had to run it, read the list, and reinstall the mods by hand.

🟢 New: 1

| When | | Feature | What changed | Why |
|---|---|---|---|---|
| Before | 🟢&nbsp;New | [FOMODs](fomods-tab.md) | A script lists every patch option in every download | To never lose track of a patch that's waiting for another mod |

[↑ Navigator](#timeline)

## 1.0: Patch Watch

The script became a Mod Organizer plugin. It read 241 downloads once, remembered them, and showed which patches were waiting. Installing them was still left to FOMOD Plus.

🟢 New: 2

| When | | Feature | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;22,&nbsp;13:40 | 🟢&nbsp;New | [FOMODs](fomods-tab.md) | Patch Watch 1.0: the script becomes a plugin that watches your mod list | A list you have to run yourself is a list you forget |
| Dec&nbsp;22,&nbsp;13:40 | 🟢&nbsp;New | [Doesn't slow MO2 down](speed.md) | What's inside each download is remembered | Reading 241 downloads at every start would take far too long |

[↑ Navigator](#timeline)

## 1.1: more than patches

Knowing what's in every installer turned out to be useful for more than patches. This one added the coloured status labels, and the tabs for preferences and mod checks.

🟢 New: 3

| When | | Feature | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;22,&nbsp;14:25 | 🟢&nbsp;New | [FOMODs](fomods-tab.md) | FOMODs tab, and All patch options with a search and a "Why" column | You should see the reason, not just the result |
| Dec&nbsp;22,&nbsp;14:25 | 🟢&nbsp;New | [Preferences](preferences.md) | First version: choices that aren't patches, and whether another mod overrides them | The scan already knew every option, so it could answer this too |
| Dec&nbsp;22,&nbsp;14:25 | 🟢&nbsp;New | [Mod checks](mod-checks.md) | Missing masters, DLL version, KID folder, and installers that can't be read | These mistakes only show up when the game crashes, or not at all |

[↑ Navigator](#timeline)

## 2.0: its own installer

The plugin got an installer of its own, so it no longer needed another one. It also got the config files, the editor, and the Storage tab. It was renamed twice on the way, from Patch Watch to FOMOD Manager to **Fomod & Config Manager**, because it did more than its name said. This is the first version on GitHub and Nexus.

🟢 New: 5 · 🔵 Better: 2

| When | | Feature | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;22,&nbsp;14:45 | 🟢&nbsp;New | [The installer](installer.md) | The first installer of its own, written from the public FOMOD format | The plugin shouldn't depend on another installer |
| Dec&nbsp;22,&nbsp;14:45 | 🟢&nbsp;New | [The installer](installer.md) | Choices are saved in each mod. For mods you already have, they're worked out from the files | On the first start this filled in 62 mods at once |
| Dec&nbsp;22,&nbsp;15:20 | 🟢&nbsp;New | [Config files](config-files.md) | All settings files in one list, linked to the mods they affect | Settings are spread over hundreds of folders |
| Dec&nbsp;22,&nbsp;15:20 | 🟢&nbsp;New | [Built-in config editor](config-editor.md) | An editor that backs up before every save, with history and compare | Editing is easy, getting back isn't |
| Dec&nbsp;22,&nbsp;15:20 | 🟢&nbsp;New | [Storage: nothing hidden](storage.md) | The Storage tab and the activity log | A plugin that touches your mods should show what it does |
| Dec&nbsp;22,&nbsp;15:20 | 🔵&nbsp;Better | [Doesn't slow MO2 down](speed.md) | Results are saved, scans run in the background, and tabs load when you open them | The window should open right away |
| [Dec&nbsp;22,&nbsp;16:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7ba5746?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [The window: columns, tooltips and settings](window.md) | Two panes on every tab, favourites, and a tooltip on every button | So every tab works the same way |

[↑ Navigator](#timeline)

## 2.1: getting the tags right

Two themes. **Less work:** add a patch without reinstalling, with undo. **Fewer false alarms:** many of these builds fix cases where an option was called a patch and wasn't. The rules were run against 62 real installers. Make a FOMOD was added too.

🟢 New: 18 · 🔵 Better: 12 · 🟠 Fix: 13 · ⚪ Undone: 1

| When | | Feature | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;22,&nbsp;17:46](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2f996af?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Paths: every folder in one place](paths.md) | Folders come from Mod Organizer. The plugin's own files go in a folder inside each instance | Guessing a folder layout only works for the person who wrote it |
| [Dec&nbsp;22,&nbsp;17:55](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/8fd02c4?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Paths: every folder in one place](paths.md) | The Paths tab: every folder in one place, and you can change the plugin's own | So you can see what it uses, and fix it |
| [Dec&nbsp;22,&nbsp;17:55](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/8fd02c4?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | ⚪&nbsp;Undone | [Paths: every folder in one place](paths.md) | The folder inside each instance, after nine minutes. All instances share one again | Otherwise each one keeps its own copy of the same information |
| [Dec&nbsp;22,&nbsp;18:31](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/3998803?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟠&nbsp;Fix | [The installer](installer.md) | It always opens on top, and pages turn faster | It could hide behind another window, and hovering read files from the disk |
| [Dec&nbsp;22,&nbsp;18:31](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/3998803?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟠&nbsp;Fix | [FOMODs](fomods-tab.md) | A mod's own extras, and outfit choices, no longer count as patches | They need a plugin too, but not another mod's |
| [Dec&nbsp;22,&nbsp;18:37](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/86b057c) | 🟠&nbsp;Fix | [FOMODs](fomods-tab.md) | The installer and the scan agree again. Creation Club only counts if you have it | One installer had an invisible space in a file name |
| [Dec&nbsp;22,&nbsp;18:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/0c98488?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟢&nbsp;New | [The installer](installer.md) | Page dots you can click, coloured by what's on the page | So you can go straight to the page that needs you |
| [Dec&nbsp;22,&nbsp;18:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/0c98488?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟠&nbsp;Fix | [The installer](installer.md) | The short freeze when changing pages | Every tag had its own style, and all of them were worked out again |
| [Dec&nbsp;22,&nbsp;18:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/67ef892?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [The installer](installer.md) | A dot is only yellow while a patch isn't ticked | Otherwise it asks for attention after you've dealt with it |
| [Dec&nbsp;22,&nbsp;19:08](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/785d46f?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Patch-only changes, with undo](patch-only-changes.md) | Add needed patches without reinstalling, with a list of changes and Revert change | One patch is often one file |
| [Dec&nbsp;22,&nbsp;19:13](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/5ca9011?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [Patch-only changes, with undo](patch-only-changes.md) | "Open in installer" goes to the patch's page | For when you want to look first |
| [Dec&nbsp;22,&nbsp;19:40](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/3def47e?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Patch-only changes, with undo](patch-only-changes.md) | Swap, Merge and Rename instead of Mod Organizer's question | Merge leaves old files, and Replace deletes your own |
| [Dec&nbsp;22,&nbsp;20:18](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/77dd28e?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [Preferences](preferences.md) | "Can't tell" is settled by comparing file contents. You can also set it yourself | Some options install files with the same names |
| [Dec&nbsp;22,&nbsp;20:18](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/77dd28e?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Preferences](preferences.md) | The conflicts window, and Used by | Seeing a problem isn't much use if you can't fix it there |
| [Dec&nbsp;22,&nbsp;20:32](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2e7b149) | 🔵&nbsp;Better | [Config files](config-files.md) | Selecting a conflict highlights the other mod, and one click goes to the winning file | The two copies can be far apart in the list |
| [Dec&nbsp;22,&nbsp;20:40](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b058e2a) | 🔵&nbsp;Better | [The window: columns, tooltips and settings](window.md) | Dragging a column shares the space between the others | Before, only the next one gave way, and then the edge got stuck |
| [Dec&nbsp;22,&nbsp;20:46](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7be4922) | 🔵&nbsp;Better | [The window: columns, tooltips and settings](window.md) | Only the side you drag towards gives way. Every column name has a tooltip |  |
| [Dec&nbsp;22,&nbsp;20:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/ab04606) | 🟠&nbsp;Fix | [The window: columns, tooltips and settings](window.md) | The edge follows the mouse exactly | Each step started from the last one, so small differences added up |
| [Dec&nbsp;22,&nbsp;21:06](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/0fc27d5?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟢&nbsp;New | [Make a FOMOD (experimental)](make-a-fomod.md) | An editor laid out like the installer, with preview and packing | Asked for by IAmJustANeromalHuman |
| [Dec&nbsp;22,&nbsp;21:13](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/87197f5?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟢&nbsp;New | [The installer](installer.md) | The tag "Other one picked". Tags change while you click | In a pick-one group, the options you didn't pick aren't missing |
| [Dec&nbsp;22,&nbsp;21:19](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/62d8f13) | 🟠&nbsp;Fix | [FOMODs](fomods-tab.md) | A plugin that the installer brings itself never counts as another mod | Big installers often have one main plugin that every option needs |
| [Dec&nbsp;22,&nbsp;21:27](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/92bf2ec) | 🟠&nbsp;Fix | [FOMODs](fomods-tab.md) | If the author didn't write a condition, the option must be named after the other mod, or be called a patch | Depending on a plugin isn't proof. First checked against 62 real installers here |
| [Dec&nbsp;22,&nbsp;21:32](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c7d369c?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [The installer](installer.md) | Choices saved by FOMOD Plus are imported | Switching shouldn't mean starting over. Only its saved data is read |
| [Dec&nbsp;22,&nbsp;21:47](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7331bad?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [The installer](installer.md) | The tag "Covered" | A merged patch already brings the single ones |
| [Dec&nbsp;22,&nbsp;21:58](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/695601c?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Doesn't slow MO2 down](speed.md) | A progress bar for scans in the background | So you know that something is still running |
| [Dec&nbsp;22,&nbsp;22:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/27e4fc7) | 🟠&nbsp;Fix | [FOMODs](fomods-tab.md) | The word "patch" must be in the option's own name, not just in its group's | A group called "Icon Color Patch" was full of colours |
| [Dec&nbsp;22,&nbsp;22:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/122a0a4) | 🔵&nbsp;Better | [Doesn't slow MO2 down](speed.md) | New rules run on the saved installers, without opening the downloads | The rules changed several times that evening |
| [Dec&nbsp;22,&nbsp;22:08](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/daa755d?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [The installer](installer.md) | The tag "Read first" | Some authors write that a patch is old, or only for some setups |
| [Dec&nbsp;22,&nbsp;22:12](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/6289373?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [The installer](installer.md) | The tag "Add-on" | An extra for another patch isn't a patch you need |
| [Dec&nbsp;22,&nbsp;22:21](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/fcc7db2?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Wrong tags and reports](wrong-tags.md) | Right-click to say whether something is a patch, and report it on GitHub | Rules will always get some installers wrong |
| [Dec&nbsp;22,&nbsp;22:38](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2ef7960?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [The installer](installer.md) | Every option gets a tag, and the dots use the same colours | An option without a tag left you wondering whether it had been checked |
| [Dec&nbsp;22,&nbsp;22:38](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2ef7960?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [FOMODs](fomods-tab.md) | "Not needed": a patch you have, for a mod that's gone | A patch can be left over just like it can be missing |
| [Dec&nbsp;22,&nbsp;22:38](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2ef7960?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [Wrong tags and reports](wrong-tags.md) | You can pick any tag, and report all your changes at once from the summary page | One report for ten tags is better than ten reports |
| [Dec&nbsp;22,&nbsp;22:42](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/cb028ce?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [The installer](installer.md) | "Not needed" gets its own purple | It isn't a warning, just something you can untick |
| [Dec&nbsp;22,&nbsp;22:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/284130d?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Patch-only changes, with undo](patch-only-changes.md) | Remove unneeded patches, with Revert | The other half of adding them |
| [Dec&nbsp;22,&nbsp;22:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/f1045aa) | 🟠&nbsp;Fix | [FOMODs](fomods-tab.md) | What you picked counts for more than which files are there | Two options can share a file, so one looked installed when it wasn't |
| [Dec&nbsp;22,&nbsp;23:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/d90adc1) | 🔵&nbsp;Better | [The installer](installer.md) | It fits on small screens | Dots and buttons ran off the edge |
| [Dec&nbsp;22,&nbsp;23:06](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/011e885) | 🟢&nbsp;New | [The installer](installer.md) | A key of all tags, next to the options | Colours only help if you know what they mean |
| [Dec&nbsp;22,&nbsp;23:13](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/236cb21?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [The installer](installer.md) | "✚ adding" and "− removing" show what Install will change | A ticked patch looked as if it was installed already |
| [Dec&nbsp;22,&nbsp;23:19](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/9bacd4d?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟠&nbsp;Fix | [FOMODs](fomods-tab.md) | Standalone versions aren't patches | They're made for another mod's style, but don't need fixing |
| [Dec&nbsp;23,&nbsp;08:45](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/9463f1e) | 🟠&nbsp;Fix | [Patch-only changes, with undo](patch-only-changes.md) | Swap failed with "Permission denied". Downloads weren't marked as installed | Reported by darkphoenixff4 and BoinkDonk |
| [Dec&nbsp;23,&nbsp;08:45](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/9463f1e) | 🔵&nbsp;Better | [The installer](installer.md) | "Install as" suggests names, like Mod Organizer does | Reported by darkphoenixff4 |
| [Dec&nbsp;23,&nbsp;08:50](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/edaf735) | 🟠&nbsp;Fix | [FOMODs](fomods-tab.md) | "Not needed" was too quick. It now needs proof from the patch's own plugin | Installers often list extra conditions that don't matter |
| [Dec&nbsp;23,&nbsp;08:53](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/0de6c99) | 🟠&nbsp;Fix | [FOMODs](fomods-tab.md) | The same for patches that are for several mods | Having one of them is enough |

[↑ Navigator](#timeline)

## 2.2: your edits, and Mod Organizer's own window

Built around three questions: which mods are FOMODs, which mod is this missing file from, and which files did I change? Much of it came from people on Nexus and from daily use.

🟢 New: 12 · 🔵 Better: 13 · 🟠 Fix: 5

| When | | Feature | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;23,&nbsp;10:16](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7fc8be2?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Badges, filter and the F button](badges.md) | The orange F in Mod Organizer's mod list, with a filter | Suggested by Andyg65 |
| [Dec&nbsp;23,&nbsp;10:16](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7fc8be2?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [Patch-only changes, with undo](patch-only-changes.md) | Each change opens up to show its files | "3 files changed" makes you ask which ones |
| [Dec&nbsp;23,&nbsp;10:16](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7fc8be2?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [The installer](installer.md) | The tag "Setting", and version ranges like "1.5.97-1.6+" | A range that includes your version was marked as wrong |
| [Dec&nbsp;23,&nbsp;10:16](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7fc8be2?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [FOMODs](fomods-tab.md) | "Patched" instead of "Up to date" | "Up to date" sounded like the mod's version |
| [Dec&nbsp;23,&nbsp;10:35](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b7945cf?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟠&nbsp;Fix | [Mod checks](mod-checks.md) | A KID file you fixed no longer comes back as a problem. The Fix button says what it changed | The check used what it remembered from before the fix |
| [Dec&nbsp;23,&nbsp;12:15](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c5bfae1?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Missing a mod? It tells you which one](missing-mod.md) | A missing plugin gets a mod name and a link | "Needs Cloaks.esp" doesn't tell you what to install |
| [Dec&nbsp;23,&nbsp;12:15](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c5bfae1?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [The installer](installer.md) | No option is ever locked. You're told why it was marked | The author can't know every setup, so it's your decision |
| [Dec&nbsp;23,&nbsp;12:15](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c5bfae1?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [The window: columns, tooltips and settings](window.md) | The Settings tab, and a line that says why the window opened by itself | A window that just appears should explain itself |
| [Dec&nbsp;23,&nbsp;12:15](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c5bfae1?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [Storage: nothing hidden](storage.md) | History and activity log get a page for each day, and a search | The list got long within a day |
| [Dec&nbsp;23,&nbsp;13:24](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/bc6dbaf?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Config files](config-files.md) | Current projects: only the files you edited, from all mods | Those are the ones you come back to |
| [Dec&nbsp;23,&nbsp;13:24](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/bc6dbaf?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [Wrong tags and reports](wrong-tags.md) | A report button in every main window, with the kind of problem filled in | The plugin already knows what you were looking at |
| [Dec&nbsp;23,&nbsp;13:24](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/bc6dbaf?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Storage: nothing hidden](storage.md) | Its own crash log | "It gave an error" isn't enough to find one |
| [Dec&nbsp;23,&nbsp;13:32](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/84b89f6?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Config files](config-files.md) | Your copy of every edited file is always kept | A mod update can replace your file without a word |
| [Dec&nbsp;23,&nbsp;13:32](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/84b89f6?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Storage: nothing hidden](storage.md) | What it remembers, with clean-up | If it saves something, you should be able to clear it |
| [Dec&nbsp;23,&nbsp;13:35](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/68d0737?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [Storage: nothing hidden](storage.md) | Plain steps, and a box that says what you'd lose | Clearing something shouldn't be a gamble |
| [Dec&nbsp;23,&nbsp;13:40](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/18145b9) | 🔵&nbsp;Better | [Storage: nothing hidden](storage.md) | Tags fold up by mod and group | Long lists were hard to read |
| [Dec&nbsp;23,&nbsp;13:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/5f56fa6?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [Config files](config-files.md) | The file names get their own panel, with edited files at the top | Long names were cut off |
| [Dec&nbsp;23,&nbsp;13:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/5f56fa6?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [The window: columns, tooltips and settings](window.md) | Columns push each other from the far end | So the one next to your mouse shrinks last |
| [Dec&nbsp;23,&nbsp;13:51](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/10e43aa) | 🔵&nbsp;Better | [Config files](config-files.md) | Smaller sideways steps, and it stops at the end of the text | It scrolled too far |
| [Dec&nbsp;23,&nbsp;14:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/da29a76?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Badges, filter and the F button](badges.md) | An F button on the top bar. Clicking a mod's F opens the window at that mod | The Tools menu was a long way to go |
| [Dec&nbsp;23,&nbsp;14:04](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2cca89f) | 🟠&nbsp;Fix | [Badges, filter and the F button](badges.md) | Clicking the F works with orange themes | The plugin looks for orange, and the selected row was orange too |
| [Dec&nbsp;23,&nbsp;14:12](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b2e1862?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Badges, filter and the F button](badges.md) | The blue pencil for mods with edited config files | The same idea, for your own changes |
| [Dec&nbsp;23,&nbsp;14:22](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7dc98f5?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [The window: columns, tooltips and settings](window.md) | Hide columns. A dot marks where one is hidden | Not everyone needs every column, and a hidden one shouldn't be lost |
| [Dec&nbsp;23,&nbsp;17:00](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/4add82f?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [Built-in config editor](config-editor.md) | The history is an ordinary folder, "Config Changes". A trash can deletes one version | So the folder and the list can't disagree |
| [Dec&nbsp;23,&nbsp;17:14](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/f9426af?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟢&nbsp;New | [Built-in config editor](config-editor.md) | Show original, with your changes shown in it as you type | So you see what you replaced without looking it up |
| [Dec&nbsp;23,&nbsp;17:25](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/192825b?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟢&nbsp;New | [Config files](config-files.md) | Edits made in other programs are found by comparing with the download. Not my edit | Not everyone edits in this window |
| [Dec&nbsp;23,&nbsp;17:28](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/f525ff0?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [Built-in config editor](config-editor.md) | Yours moves to the middle: original, yours, history | It follows the order in which things happened |
| [Dec&nbsp;23,&nbsp;17:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/27182d8?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟠&nbsp;Fix | [FOMODs](fomods-tab.md) | "Install Everything" no longer leaves its patches marked as missing | It installs them without ticking them. Reported by darkphoenixff4 |
| [Dec&nbsp;23,&nbsp;17:58](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b458468?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟠&nbsp;Fix | [FOMODs](fomods-tab.md) | The main window calls them "Covered" too | It said "Other option picked", which was confusing |
| [Dec&nbsp;23,&nbsp;18:13](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/cd5d5cd?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟠&nbsp;Fix | [Preferences](preferences.md) | Opening Preferences before the first scan no longer logs an error | It asked for a mod list that wasn't there yet |

[↑ Navigator](#timeline)

## Next version

Being built now. It's on GitHub, but not on Nexus yet, and details can still change.

🟢 New: 47 · 🔵 Better: 37 · 🟠 Fix: 16

| When | | Feature | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;23,&nbsp;19:10](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/57ba6b0?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Form converter (experimental)](../form-converter.md) | The Forms tab: finds plugins from the 2011 game and converts the ones it safely can | Mod Organizer warns about them, but doesn't say what to do |
| [Dec&nbsp;23,&nbsp;19:24](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/f6e1598?short_path=cc3cc4d#diff-cc3cc4d5609420920de8310ccb959b891a62e3856bfbcc7b41b3eaba263af0c5) | 🔵&nbsp;Better | [Form converter (experimental)](../form-converter.md) | Converted ammo weighs 0.1 instead of nothing | That's what nearly all of Bethesda's ammo weighs in Special Edition |
| [Dec&nbsp;23,&nbsp;19:33](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/a7495fa?short_path=cc3cc4d#diff-cc3cc4d5609420920de8310ccb959b891a62e3856bfbcc7b41b3eaba263af0c5) | 🟢&nbsp;New | [Form converter (experimental)](../form-converter.md) | "Report it…" for plugins it won't convert, with the fields it didn't recognize | So it can be taught new layouts, after each one is checked |
| [Dec&nbsp;23,&nbsp;21:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/72f6edf?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [Badges, filter and the F button](badges.md) | A new icon: the F is a green rose vine in a red and black frame. A detailed one for large sizes, a simple one for small | The plain orange F could have been anybody's |
| [Dec&nbsp;23,&nbsp;21:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/72f6edf?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟠&nbsp;Fix | [Badges, filter and the F button](badges.md) | Badges can be clicked on coloured rows | Mod Organizer colours rows when mods conflict, and the icon could get lost in it |
| [Dec&nbsp;23,&nbsp;21:59](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/5f2392a?short_path=d421002#diff-d42100219c4c46b7370cd7b64f72c8df1311b71cbb7ebf8186127b1465c2674a) | 🔵&nbsp;Better | [Badges, filter and the F button](badges.md) | The top bar button shows the detailed icon, slightly larger | A square icon looked smaller than its neighbours |
| [Dec&nbsp;23,&nbsp;22:06](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/d40b3c4?short_path=d421002#diff-d42100219c4c46b7370cd7b64f72c8df1311b71cbb7ebf8186127b1465c2674a) | 🟠&nbsp;Fix | [Badges, filter and the F button](badges.md) | Clicking the top bar button could crash Mod Organizer | Came with the larger button: Python cleaned up the function behind it |
| [Dec&nbsp;23,&nbsp;22:17](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/f5ccd34?short_path=49b5ea9#diff-49b5ea99a994a2367eb8c0f128224f7e4e74be258b338ec678e299b6a9e305c4) | 🟢&nbsp;New | [Storage: nothing hidden](storage.md) | If the plugin crashes Mod Organizer, it says so at the next start and helps you report it | A crash leaves nothing in a normal log |
| [Dec&nbsp;23,&nbsp;23:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/e888112?short_path=f925336#diff-f925336ce1f7ef9820b525d4d2284f83503a8f92dd01a28e0cf02a321c8fe6c9) | 🟢&nbsp;New | [Load order](load-order.md) | The Load order tab: finds plugins in the wrong place, sorts with LOOT, shows what moved, and can put your order back | LOOT sorts well, but you have to remember it, and going back was up to you |
| [Dec&nbsp;23,&nbsp;23:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/e888112?short_path=8e1c6a5#diff-8e1c6a54b6d785425ef775838e9290d560c5b1e39d8e8468c303506cdcdbc4f5) | 🟠&nbsp;Fix | [Missing a mod? It tells you which one](missing-mod.md) | Names in LOOT's list with a # in them, or on several lines, are read right | Found while comparing the small reader with a full one |
| [Dec&nbsp;23,&nbsp;23:09](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/0a512bc?short_path=a0df75d#diff-a0df75d31c63a8e5d55fc9dd325a064b032b60ced588a0be1bd57f797593ffaf) | 🟢&nbsp;New | [The installer](installer.md) | An Effect line: what the files of an option do, and if they only do something in a tool | A file name like ".patch" says nothing by itself |
| [Dec&nbsp;24,&nbsp;16:07](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/d2b2ad2?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [The window: columns, tooltips and settings](window.md) | The plugin can be shown in other languages: a translation is one text file | subirs, who translates Mod Organizer tools into Russian, offered to translate it |
| Dec&nbsp;24,&nbsp;17:56 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Updates](updates.md) | The Updates tab: finds outdated files by the file itself, not by the version number | Mod Organizer's "newest version" often isn't the newest |
| Dec&nbsp;24,&nbsp;18:16 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Updates](updates.md) | Not for your game: a newer file for another game version isn't called an update | Fuz Ro D'oh 2.5 was called outdated, but 2.6 is for a newer game |
| Dec&nbsp;24,&nbsp;18:53 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Updates](updates.md) | A list of which version is for which game | Asked while looking at Fuz Ro D'oh |
| Dec&nbsp;24,&nbsp;18:53 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [Updates](updates.md) | A page's version was mixed up with the version of your own file | Seen in the first real check |
| Dec&nbsp;24,&nbsp;19:07 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Updates](updates.md) | With your own Nexus key: which file replaces yours, and which one is for your game. For personal use, not in the public plugin | Mod Organizer can't safely give a plugin the list of files |
| Dec&nbsp;24,&nbsp;19:24 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Updates](updates.md) | Which version is for which game: every known version, in a box that stays in place and scrolls | The user liked the list and wanted it the same for every mod |
| Dec&nbsp;24,&nbsp;19:42 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Updates](updates.md) | With a key, the versions of the mod you select are asked for by themselves | It wasn't clear that Check now was needed first |
| Dec&nbsp;24,&nbsp;19:42 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [The window: columns, tooltips and settings](window.md) | Moving a window was choppy while mods were read in the background | Reported by the user |
| Dec&nbsp;24,&nbsp;19:55 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Only what changed](updating.md) | Asks if you only want what changed when you install a newer version of a mod | Asked by the user. Community Shaders 2.1.2: 298 of 390 files are the same |
| Dec&nbsp;24,&nbsp;20:34 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Doesn't slow MO2 down](speed.md) | First speed pass: the work in the background is 2 to 6 times faster | Before the windows are redesigned |
| Dec&nbsp;24,&nbsp;21:17 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [The window: columns, tooltips and settings](window.md) | A menu on the left instead of twelve tabs, in the color of your theme | The row of tabs was full |
| Dec&nbsp;24,&nbsp;21:17 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Updates](updates.md) | The page says what to do with each mod, and one button does it | First page of the new look |
| Dec&nbsp;24,&nbsp;21:49 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Badges, filter and the F button](badges.md) | The F and the pencil can be in the Flags column | They say something about a mod, like Mod Organizer's own flags |
| Dec&nbsp;24,&nbsp;22:01 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [Badges, filter and the F button](badges.md) | Folded separators show the icons of the mods inside | In a folded list there was nothing to see |
| Dec&nbsp;24,&nbsp;22:27 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [Updates](updates.md) | Check now with a key doesn't crash Mod Organizer any more | Python threw away functions that were still waiting for an answer |
| Dec&nbsp;24,&nbsp;22:46 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Wrong tags and reports](wrong-tags.md) | Tags from the community, with a choice after an update: all, keep yours, or none | A corrected tag only helped the person who corrected it |
| Dec&nbsp;24,&nbsp;23:00 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Updates](updates.md) | Update a mod from here: a button, or double-click it | Going to Nexus and back for every mod was a detour |
| Dec&nbsp;24,&nbsp;23:09 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [Updates](updates.md) | No more false alarms for other editions of the same version, and versions made for a newer game are recognized | On a real list, 9 of the 17 weren't news |
| Dec&nbsp;24,&nbsp;23:34 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Only what changed](updating.md) | Update + my changes: your settings go into the new version, and you can check them in the editor | Keeping the old file missed new settings, taking the new one lost yours |
| Dec&nbsp;24,&nbsp;23:34 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Only what changed](updating.md) | A simpler question, with a button to see what is changing | It had too many ifs and ands |
| Dec&nbsp;24,&nbsp;23:47 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Only what changed](updating.md) | See what is changing: your copy and the update side by side, in red and blue | You could only see which files, not what is different in them |
| Dec&nbsp;25,&nbsp;00:10 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Only what changed](updating.md) | A mod you updated stays in the list for a week, with Undo update. The question says that you can undo it | The undo button left the list together with the mod |
| Dec&nbsp;25,&nbsp;00:23 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Patch-only changes, with undo](patch-only-changes.md) | A "Make a backup" box in every question that makes one, and a setting for how it starts | Some people would rather save the space |
| Dec&nbsp;25,&nbsp;00:36 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [Only what changed](updating.md) | An updated mod still said "Ready to install". Mod Organizer's note named the old download | Found with the first real update |
| Dec&nbsp;25,&nbsp;00:40 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Storage: nothing hidden](storage.md) | "What it remembers" is its own page now: Memory and Backups | Nobody looks for their backups under Storage |
| Dec&nbsp;25,&nbsp;01:00 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [Storage: nothing hidden](storage.md) | The history has every file now, and long lists open with a click | It stopped after 25 files with "… and 2 more" |
| Dec&nbsp;25,&nbsp;01:20 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Storage: nothing hidden](storage.md) | Release space: packs backups, and lets go of the oldest | Clearing everything was the only way to make it smaller |
| Dec&nbsp;25,&nbsp;01:20 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Doesn't slow MO2 down](speed.md) | The installer index stays packed. Ticking a big group is quick | Found by filling a test copy with 1 GB |
| Dec&nbsp;25,&nbsp;01:24 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Storage: nothing hidden](storage.md) | Total memory: turns red over a size you pick, and says what to do | So you see it before it gets too big |
| Dec&nbsp;25,&nbsp;01:50 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Storage: nothing hidden](storage.md) | Memory and Backups are two panels, and a backup can be used right there | All you could do with a backup was clear it |
| Dec&nbsp;25,&nbsp;01:59 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Updates](updates.md) | Says so when a mod has only one main file | A list of every old version looks like a choice |
| Dec&nbsp;25,&nbsp;02:08 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Load order](load-order.md) | Problems and turned off plugins on top, and you can turn them on from here | They were at the very bottom of 295 lines |
| Dec&nbsp;25,&nbsp;02:24 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Load order](load-order.md) | Drag plugins to move them, or to turn them on or off. The list moves while you drag | It tells you what a move would cause before you let go |
| Dec&nbsp;25,&nbsp;02:35 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Load order](load-order.md) | A padlock for each plugin: LOOT can't move the locked ones | Sometimes you know better than LOOT |
| Dec&nbsp;25,&nbsp;03:11 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Load order](load-order.md) | A locked plugin stays behind the plugin that matters to it, not at a number | A number says nothing when everything around it moves |
| Dec&nbsp;25,&nbsp;03:23 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Doesn't slow MO2 down](speed.md) | The Load order page stays smooth with thousands of plugins | Dragging stuttered in a test with 3,000 |
| Dec&nbsp;25,&nbsp;04:00 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [FOMODs](fomods-tab.md) | Tighter rules: patches named after a mod you have are found, and character looks don't count as patches | Few people report wrong tags, so a real list was searched for them |
| Dec&nbsp;25,&nbsp;04:08 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [FOMODs](fomods-tab.md) | New FOMODs page: groups, one panel that explains the patch, and the tags always in view | A hub showed 709 patches you can't use between the 30 you have |
| Dec&nbsp;25,&nbsp;04:37 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Mods: your whole list](mods-page.md) | The Mods page: the whole mod list with the standard tags and MO2 categories. [+] shows plugins and config files | Every page showed a part of the mods, none showed all of them |
| Dec&nbsp;25,&nbsp;07:31 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Tags](tags.md) | One list of tags for every page, in sets with their own color. Each one explains itself when you point at it | Every page had its own colors, and a box had to explain them |
| Dec&nbsp;25,&nbsp;07:31 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Tags](tags.md) | Needs patch and Missing master pulse red. Unclear is now Please Define, and asks what the option is | Only what matters should move, and few people report wrong tags |
| Dec&nbsp;25,&nbsp;07:31 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Mods: your whole list](mods-page.md) | ON and OFF: one button in front of the tags. It warns if other mods need the one you turn off | You had to go back to the mod list for it |
| Dec&nbsp;25,&nbsp;07:31 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [FOMODs](fomods-tab.md) | A click on a tag does what it says, and the box with the tags is gone | The tags explain themselves now |
| Dec&nbsp;25,&nbsp;07:31 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Unavailable](unavailable.md) | The Unavailable page replaces All patch options: options and patches apart, with your own separators | The FOMODs page already shows what you can use. This shows what you're missing |
| Dec&nbsp;25,&nbsp;07:31 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Config files](config-files.md) | New Config files page: one list, your own labels, and an editor next to it. Edited is a tag instead of Current projects | Six columns, and a second view for the same files |
| Dec&nbsp;25,&nbsp;07:31 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [The window: columns, tooltips and settings](window.md) | Right-click menus that fit what you clicked | One long menu for everything |
| Dec&nbsp;25,&nbsp;07:31 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Load order](load-order.md) | Turn a plugin on or off with a click on its tag | The tag already said whether it was on |
| Dec&nbsp;25,&nbsp;07:31 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Preferences](preferences.md) | Replaced instead of Overridden, and no legend | The same word on every page |
| Dec&nbsp;25,&nbsp;07:57 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [The window: columns, tooltips and settings](window.md) | A right-click on a tag shows only what fits that tag. The list of all tags is a step further | It opened a list of 17 tags every time |
| Dec&nbsp;25,&nbsp;07:57 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Tags](tags.md) | Smaller tooltips on tags, with only the meaning | They covered the text behind them |
| Dec&nbsp;25,&nbsp;08:02 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Unavailable](unavailable.md) | Options on top, patches below, and the mod search on the whole right side. An empty list folds down | The lists were narrow, and the search was squeezed in below them |
| Dec&nbsp;25,&nbsp;08:02 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Preferences](preferences.md) | The same layout: your choices, the replaced files below, and a panel that explains the choice | Six columns that were too narrow to read, and nine buttons |
| Dec&nbsp;25,&nbsp;08:15 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [The window: columns, tooltips and settings](window.md) | Hold Shift and drag to select every line you pass. While Shift is held, nothing opens. Right-click works for several lines | Selecting many lines took many clicks, and one could open or switch something by accident |
| Dec&nbsp;25,&nbsp;14:25 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Make a FOMOD (experimental)](make-a-fomod.md) | The FOMOD maker has its own page, with your saved projects on top | It was in the right-click menu of a mod it had nothing to do with |
| Dec&nbsp;25,&nbsp;14:25 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [The window: columns, tooltips and settings](window.md) | The experimental pages have their own part of the menu | So you can see at once what is still being tested |
| Dec&nbsp;25,&nbsp;14:32 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Tags](tags.md) | Tags you set: a page with every tag, label and ignored option of yours, and a way to take them off | They were spread over three pages, and hard to find again |
| Dec&nbsp;25,&nbsp;14:38 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [The window: columns, tooltips and settings](window.md) | Dragging over a list only selects while Shift is held | A drag without Shift selected lines too |
| Dec&nbsp;25,&nbsp;14:42 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Load order](load-order.md) | The game's own plugins have a grey padlock | The empty column looked like something was missing |
| Dec&nbsp;25,&nbsp;14:46 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Load order](load-order.md) | The Creation Club plugins are together in one line that folds open | There are more than 70, and nothing about them can be changed |
| Dec&nbsp;25,&nbsp;14:54 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Wrong tags and reports](wrong-tags.md) | Report your set tags: a button on the page with your tags, and what a report does for others | Few people report a wrong tag, because changing it already solves it for them |
| Dec&nbsp;25,&nbsp;14:58 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Tags](tags.md) | Please Define: pick an answer, then Set, or Set and report | One click saved it right away, and a window came up every time |
| Dec&nbsp;25,&nbsp;15:04 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Updates](updates.md) | Fill in which game version a file is for, and report it | "Not written down" was the end of it, while the answer is often on the page |
| Dec&nbsp;25,&nbsp;15:05 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Updates](updates.md) | A downloaded file says itself which game version it is for | It was already read from the file, but the list still asked you |
| Dec&nbsp;25,&nbsp;15:09 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Updates](updates.md) | Send report, when a file says it is not for your game | The next person can then see it before downloading |
| Dec&nbsp;25,&nbsp;15:13 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Updates](updates.md) | Only the version that works is used for an update | If the newest download was for another game, an older one that did work was passed over |
| Dec&nbsp;25,&nbsp;15:15 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Updates](updates.md) | It says that the compatibility check failed, and goes on with the version that works | You have to know why you get another version than the newest |
| Dec&nbsp;25,&nbsp;15:22 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Updates](updates.md) | Report an issue, for any version in the list | An author or the plugin can be wrong about a version that has an answer too |
| Dec&nbsp;25,&nbsp;15:32 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [The window: columns, tooltips and settings](window.md) | The window opens on the page you were on last | It always started on FOMODs |
| Dec&nbsp;25,&nbsp;15:36 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [Tags](tags.md) | Please Define on the Mods page asks in a panel next to the list | A click took you to another page, and you had to find your way back for the next mod |
| Dec&nbsp;25,&nbsp;15:43 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [The window: columns, tooltips and settings](window.md) | The window can be minimized, maximized and full screen (F11) | It only had a close button |
| Dec&nbsp;25,&nbsp;15:43 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [The window: columns, tooltips and settings](window.md) | Columns with tags grow back when the window gets bigger | After the window had been narrow once, tags stayed cut off |
| Dec&nbsp;25,&nbsp;15:47 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [Mods: your whole list](mods-page.md) | Fill them in: gives mods the category they have on Nexus | The steps for doing it in Mod Organizer were followed, and nothing happened |
| Dec&nbsp;25,&nbsp;15:54 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [FOMODs](fomods-tab.md) | Extras of the mod itself get their tag by themselves, unless the text says it is a patch for something | The plugin wrote that it was not a patch, and then still asked |
| Dec&nbsp;25,&nbsp;15:59 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Mods: your whole list](mods-page.md) | A mod with Please Define shows the options it is about when you open it | You saw the tag, but not what it was for |
| Dec&nbsp;25,&nbsp;16:05 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [FOMODs](fomods-tab.md) | A double click on a mod opens its installer | It did nothing, and the button for it is on the other side of the window |
| Dec&nbsp;25,&nbsp;16:27 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [The installer](installer.md) | A new look for the installer, with the tags from the other pages, a purple light for last time, and what changes on each line | It showed everything at once, and a big key with twenty tags took up the top half |
| Dec&nbsp;25,&nbsp;16:27 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [The installer](installer.md) | Pages open more than twice as fast | It worked out again for every option what the whole page allows |
| Dec&nbsp;25,&nbsp;16:32 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [The installer](installer.md) | The left and right arrow keys turn the pages | Quicker than going back and forth to the buttons |
| Dec&nbsp;25,&nbsp;16:40 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [The installer](installer.md) | The page dots show if there is something left to do, and a check if you changed something | They had eight meanings, and red stayed red after you had picked the patch |
| Dec&nbsp;25,&nbsp;16:42 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [The installer](installer.md) | (module key): point at it to see what the dots, the light and the tag colors mean | The old key was always open and took up a lot of room |
| Dec&nbsp;25,&nbsp;16:42 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [The installer](installer.md) | Step 1 of 4 stood next to five page dots | Your picks can add a page, and the text was not updated |
| Dec&nbsp;25,&nbsp;16:45 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [The installer](installer.md) | Without the mouse: up and down go through the options, Space ticks, Enter installs on the summary | Going over an option never picks it, and holding a key never installs |
| Dec&nbsp;25,&nbsp;16:53 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [The window: columns, tooltips and settings](window.md) | Up and down go through the list you clicked last | They went to the next button in the menu, and that opened another page |
| Dec&nbsp;25,&nbsp;17:03 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [The window: columns, tooltips and settings](window.md) | Mark lines with Shift, go on with the arrow keys | To select several mods without the mouse |
| Dec&nbsp;25,&nbsp;17:03 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [The installer](installer.md) | Shift ticks an option, Shift with up or down ticks several boxes | So that it works the same as in the lists |
| Dec&nbsp;25,&nbsp;17:12 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Config files](config-files.md) | A green tag for the file the game uses | Replaced only said which ones it does not use |
| Dec&nbsp;25,&nbsp;17:12 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [Config files](config-files.md) | Two tabs above the text: this mod, and the one in use | To see and change what is really in effect without searching for it |
| Dec&nbsp;25,&nbsp;17:26 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [The window: columns, tooltips and settings](window.md) | A click on a tag on the left picks only that one | Every click added one, so the list was nearly always empty |

[↑ Navigator](#timeline)

---

**Where this comes from:** the builds since 2.0 come from the history on GitHub, and you can open each one. The ones before that were on one PC only, and come from the project's own log. Changes to the documentation aren't listed. Builds marked "not out yet" are finished, and come with the next update.

[← All features](README.md) · [Main page](../../README.md)
