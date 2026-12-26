# How it was made: Updates

<!-- navigator -->

| ← [Load order](load-order.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Only what changed](updating.md) → |
|:---|:---:|---:|

**On this page:** [Going by the file](#going-by-the-file) · [The questions](#the-questions) · [Does it fit your game?](#does-it-fit-your-game) · [Which version is for which game](#which-version-is-for-which-game) · [Fill it in yourself](#fill-it-in-yourself) · [If one of them is wrong](#if-one-of-them-is-wrong) · [Only the version that works](#only-the-version-that-works) · [One main file](#one-main-file) · [Asking Nexus](#asking-nexus) · [Your own Nexus key](#your-own-nexus-key) · [Updating from here](#updating-from-here) · [False alarms on a real list](#false-alarms-on-a-real-list) · [The crash on Check now](#the-crash-on-check-now) · [What went wrong first](#what-went-wrong-first) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · **Updates** (you are here) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

> **Coming with the next update.**

**In short:** it tells you which mods are outdated by looking at the file you installed, not at the version number on the page.

Mod Organizer can check for updates, and shows a "newest version" for each mod. On a real list of 253 mods that number was different for 37 of them. In 13 cases the "newest" was older than what was installed. One mod had 4.32, and its page said 1.0.

The number isn't really about your file. It's the version of the mod's *page*, typed by hand, and a page can hold many files. So this tab asks something else: **is the file you have still a current one?**

## Going by the file

Every file on Nexus has its own number, and Mod Organizer remembers which one you installed. The tab reads three things from what's already on your PC:

- **the file's number.** A file that's uploaded later always gets a higher one.
- **the file's name.** Without its version, "Lux (main) 7.0" and "Lux (main) 7.1" are the same thing. "OBody NG" and "OBody NG Configuration File" aren't.
- **when it was uploaded.** Nexus puts that in the file name.

If your downloads have a newer file of the same thing, the tab says so without asking anybody.

## The questions

| Question | Then it's |
|---|---|
| Is a newer file of the same thing in your downloads? | **Newer one downloaded** |
| Does Nexus list your file under Old files? | **Outdated** |
| Was it removed or archived? | **Not on Nexus** |
| Is yours right for your game, and the newer one not? | **Not for your game** |
| Does the page have a higher version, and did it change after your file was uploaded? | **Maybe** |

Anything else is **Up to date**. The page's version is only a reason to look, never proof, which is why the last one says "Maybe". On the same list this gave 7 outdated, 1 downloaded and 7 maybes, instead of 37.

If you've looked at one and it's fine, **Leave it as it is** hides it until something newer is out.

SKSE is never called outdated: it has to match your game version exactly.

## Does it fit your game?

The newest file isn't always the right one. Fuz Ro D'oh 2.5 is under Old files on Nexus, so the tab first called it outdated. But 2.5 is made for game version 1.6.1170, and the newer 2.6 for 1.7.104. On a 1.6.1170 game, 2.5 is the right one.

So the tab compares three game versions:

| | Where it's read |
|---|---|
| **Your game** | Mod Organizer |
| **Your file** | its DLL, which says which versions it's for. Without one: the description of the file |
| **The new one** | its DLL, if it's in your downloads. If not, the mod's page: the changelog line of that version, or a sentence like "Compatible only with..." |

If yours fits and the new one doesn't, it says **Not for your game**: "There's a new update (2.6), but it's not for your game version". You don't have to do anything. The line that says so is shown, with a link to the page in case you want it anyway.

A page can be out of date, so the tab is careful with it:

- It only counts if your DLL is made for one exact version. Then the author makes a file for each game version. Most DLLs work with several.
- If a page says the new one *does* fit, you still get told to read it first. PapyrusUtil's page still called 1.6.1170 the newest version of the game after 1.7.104 was out.
- If the page says nothing, it stays **Outdated**, with a note that yours is made for one version only.

## Which version is for which game

Some authors write it down, version by version. The tab collects that in a small list: from the changelog on the mod's page, from what the author wrote about each file you downloaded, and from the DLL of the one you have. For Fuz Ro D'oh:

| Version | Game | |
|---|---|---|
| 2.6 | 1.7.104 | |
| 2.5 | 1.6.1170 | yours |
| 2.4 | 1.6.1130 | |
| 1.7 | 1.5.97 | |

The list has its own box: always in the same spot and eight lines high, and it scrolls if there are more. Every version that's known of is in it. If nobody wrote down which game it's for, it says so.

It then names the newest one that's known to be for your game. "You have it" is only added if every higher version is known to be for another game version. Few pages have such a list: on a real list of 76 mods with a DLL, only this one had it for every version. The best place is the files page itself, where each file has its own description, but Mod Organizer can't safely give a plugin that list (see "What went wrong first").

## Fill it in yourself

Often nobody wrote it down. The box used to say "not written down", and that was the end of it. Now there's a **Please Define** button. It opens a small window with the game versions that matter, and a link to the mod's page, because that's where the answer usually is.

**If you've downloaded the file, you don't have to fill in anything.** The plugin unpacks its DLL and reads which game it's made for. The box then says "read from the file". It can't do that before the download, because Nexus only shows the names of the files. And a mod without a DLL has nothing to read: those rarely depend on the game version.

**If the file isn't for your game, there's a Send report button next to it.** It opens a filled-in GitHub page with the game versions that the file names. You don't have to look up anything. The use of it: once it's in the list that comes with the plugin, the next person sees it before downloading. The button isn't there if it's in that list already.

**What you fill in counts as if the author had written it.** So "Update" can turn into "Not for your game", or the warning goes away. It says "you said" next to it, and you can change it or take it back. Nothing changes in the mod itself.

**Set and report** also opens a filled-in page on GitHub. Reported versions are checked by hand and go into a list that comes with the plugin, so the next person with that mod doesn't have to look it up. That list is still empty.

The plugin can't check your answer. If you say a file is for your game and it isn't, a mod with a DLL can stop the game from starting. With backups turned on, you can undo the update.

## If one of them is wrong

Authors make mistakes, and the plugin can read a line the wrong way. So **Report an issue** is always there, under the list, for every mod. You pick the version that's wrong, tick what it should be, and choose **Set** or **Set and report**.

What was read from the file itself can only be reported, not changed. The file knows it better than anyone's answer. "Something else on this page" is for everything that isn't about a version: then you write what's wrong, and the report also gets the list as you saw it.

A report needs a short note, and nothing else. At first you had to tick a game version, but that isn't always what's wrong. Then nothing was needed, but that would have brought in empty reports. **Set** does need one, because otherwise there's nothing to set.

It's small purple text. As a purple button it looked like one more tag.

"The new one: ✗ 1.5.97" stood next to a green Update button, because the newest file wasn't the one you'd get. Now it's "The newest one: ✗", with the version you do get under it.

## Only the version that works

A downloaded file that isn't for your game is never used for an update. The plugin takes the newest one that does work:

1. The newest file in your downloads that passes the check.
2. If none does, the newest one on Nexus that its author says is for your game.
3. If there's none either, yours stays, and the mod says "Not for your game".

It's also checked right after the Update button downloaded it, before anything is installed. If it fails, a line says so, and it goes on with the version that works: from your downloads, or else from Nexus. That's the only time a second download starts from one click, and only for a file whose author says it's for your game. If there's no such version, nothing changes in the mod.

The mod's own page shows it too, in yellow: **Compatibility check failed**, and which version is used instead. The failed file stays in your downloads, and you can still install it yourself from Mod Organizer's list.

At first only the very newest download was looked at. An older one that did work was passed over.

## One main file

On the first real list, 175 of 231 pages had a single main file. A list of every old version there looks like a choice that isn't one. So the box says "This mod has only one main file", with that file and yours.

One case needs a third line: the main file is for a newer game, and an older file on the same page is the newest one for yours. A test caught that.

## Asking Nexus

Nothing is asked until you press **Check now** or **Check again**. It goes through Mod Organizer's own connection, so the plugin never sees your login. Only the numbers of the mod and the file are sent. If your file is outdated and made for one exact game version, it also asks for the text of the mod's page.

Nexus has a limit per hour. So it asks about up to 80 files each time, the ones that were checked longest ago first, and skips what was checked in the last 12 hours. If Nexus stops answering, it stops too.

## Your own Nexus key

*Not in the public plugin.* Nexus allows a personal key for your own use and for testing, but a plugin for everybody has to be registered with them first. So this setting only shows up if there's a file called `personal_use.txt` in the plugin's folder, and that file isn't in the download.

With a key, one question gets the whole list of files on a mod's page. That settles most of what the tab otherwise has to guess:

- **Which file replaces yours.** Authors can say that when they upload a new one. If they didn't, a newer file with the same name is only a "Maybe".
- **Every version.** They're asked for when you select a mod, once every 12 hours at most. **Check now** does all of them.
- **Which one is for your game.** It reads what the author wrote about each file, and names the newest one that's for your version, with a link straight to it.
- **Whether a higher version on the page is about your file.** If there's no newer file of the same name, yours is up to date.

How the key is treated:

- It's kept in Windows' Credential Manager, not in a file. It never shows up in the history, the crash log or a report.
- It's only sent to `api.nexusmods.com`. If Nexus sends the plugin on to another address, it doesn't follow.
- It's checked when you save it, and only your name is shown. Nothing else of your account is kept.
- It only reads. It stops when your limit gets low, so there's some left for Mod Organizer.
- **Remove key** deletes it from the PC. Cancelling the key itself is done on Nexus.

## Updating from here

At first this tab only told you what to do, and you did it on Nexus. Now there's an **Update** button, and double-clicking a mod does the same:

1. If the file isn't in your downloads yet, Mod Organizer downloads it, with its own Nexus login.
2. When it's done, the question how to install it opens by itself: only what changed, everything, or as a separate mod. Mods with an installer open their installer.

It takes the newest file that's for your game version, which isn't always the newest one. A double click is easily done by accident, so that one asks first. So does the button if it isn't known which game version a file is for.

**Nexus only allows this for Premium members.** Mod Organizer doesn't tell the plugin if you are one. So the plugin looks if a new file shows up in your downloads, and if not, it says so and points to the button for the file's page.

Mod Organizer also doesn't say which download is done, only that one is. The number of the file is in the note it saves next to every download, so the plugin looks there. That's also how the list notices files you downloaded yourself.

## False alarms on a real list

The first full check of a real list showed 17 mods to look at. Only 8 of them were news. What was wrong with the rest:

- **"1.7.99+" for game 1.6.1170.** If a mod works with several game versions, the plugin was careful: a version that isn't named may still work. But if every version it names is newer than yours, it can't. That's a clear no now. "Previous versions still work" is a yes.
- **The 4K and the 1K edition.** Files are compared by name, without the version in it, and "4K" was taken for a version. The size counts now.
- **A "newer" file with the same or a lower version.** Authors upload the same version in several editions, one after the other. As long as your file is current on Nexus, only a higher version is news, or a file that the author says replaces yours.

If it isn't known whether a new version fits your game, the Update button isn't the colored one, and it asks first.

## The crash on Check now

With a key, **Check now** asks about hundreds of mods, three at a time. The first time it was used that way, Mod Organizer crashed as soon as the first answers came in. Selecting one mod had always worked.

Each question had a function waiting for its answer, and only Qt knew about that function. When Python cleans up, it looks for things nobody uses any more, and it took the waiting functions for garbage. Then the answer came, and Qt called a function that had been emptied. One question is usually answered before a clean-up. Hundreds aren't.

It didn't show up in the tests, because they ran on a newer Python and Qt than Mod Organizer has. With the same versions it crashed at the same spot, on the first try. Now:

- the plugin keeps a list of the questions that are on their way
- one connection is used for as long as Mod Organizer is open
- all tests also run on Mod Organizer's own versions of Python and Qt, with clean-ups far more often than normal

It's the same kind of mistake as [the button on the top bar](badges.md#being-a-good-guest). The crash record had the exact function in it, which is what made this quick to find.

## What went wrong first

- **The version numbers.** The first idea was to clean up Mod Organizer's list: leave out the ones where "newest" is lower. The user pointed out that the number itself is often wrong, so the rest couldn't be trusted either.
- **The page's date.** 59 pages had changed more than two days after the file was uploaded, but 51 of those files were still current. Authors also change a page to fix a typo.
- **Choppy windows.** With mods being read in the background, moving a window stuttered. The helper that wraps long tooltips looked at every event in Mod Organizer, and each time it had to wait for the reading. Now it's only attached to what's inside the plugin's windows, so moving one doesn't go through it at all: 36 ms per step became about 5.
- **Whose version is it?** Nexus's answer about a file has a "mod version" in it. That looked like the version of the page, but it's the file's own. So after a real check, Fuz Ro D'oh's page seemed to say 2.5, and it was called outdated again. The tests didn't notice, because their made-up answers had the same mistake.
- **The list of files.** Mod Organizer can give a plugin all files of a mod, which would show exactly what replaces yours. But its code for that hands out memory that's already been freed, which can crash it. Asking about one file at a time doesn't use that code.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Going by the file](#going-by-the-file) | `read` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>updates.py</sub> | Which file from Nexus a mod came from: its number, name and upload date. Nothing is asked online here. |
| [The questions](#the-questions) | `judge` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>updates.py</sub> | Where Nexus keeps your file decides. The page's version and date are only a reason to look, never proof. |
| [Does it fit your game?](#does-it-fit-your-game) | `PatchWatchDialog._update_game` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | Compares three game versions: yours, the one your file is made for, and what's known about the newer file. |
|  | `page_fit` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>updates.py</sub> | What a mod's page says about the game version of its newest file: the changelog line of that version, or a sentence like "Compatible only with 1.7.104". A page can be out of date, so a "yes" is never used as proof. |
|  | `fits` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>updates.py</sub> | Unpacks only the DLLs of a download, and reads from them which game versions they're for. |
| [Which version is for which game](#which-version-is-for-which-game) | `by_game` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>updates.py</sub> | Which version of a mod is for which game version: from the changelog on its page, and from what the author wrote about each file you downloaded. Mod Organizer can't give a plugin the whole list of files safely. |
| [Fill it in yourself](#fill-it-in-yourself) | `told` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>updates.py</sub> | What you fill in for a version is treated as if its author had written it with the file. So every check that reads those lines uses it too, and there's no second set of rules. |
| [If one of them is wrong](#if-one-of-them-is-wrong) | `WrongVersion` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>sayversion.py</sub> | The window of "Report an issue": any version in the list can be wrong, also when it has an answer already. |
| [Only the version that works](#only-the-version-that-works) | `PatchWatchDialog._after_failed` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | You pressed Update, and the file turned out to be for another game version. Then it goes on with the one that works, but only if the file itself or its author says that it does. Otherwise yours stays. |
| [One main file](#one-main-file) | `one_main` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>updates.py</sub> | Most pages have one main file. Then there's nothing to pick from, and a list of every old version only looks like it. |
| [Asking Nexus](#asking-nexus) | `PatchWatchDialog._ask_nexus` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | The only place that contacts Nexus for this tab, and only after a click. |
|  | `Asker` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>updates.py</sub> | Asks through MO2's own Nexus connection, a few at a time, and stops by itself if Nexus stops answering. MO2 can also give a mod's whole list of files, but its code for that hands out memory that's already freed, which can crash it. |
| [Your own Nexus key](#your-own-nexus-key) | `PatchWatchDialog._save_key` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | The key goes from this box to Windows' Credential Manager, and is only sent to api.nexusmods.com. The box is emptied. |
|  | `PatchWatchDialog._to_ask` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | With a key, the versions of the mod you select are asked for by themselves. Once per mod, and not again for 12 hours. |
|  | `load` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>nexuskey.py</sub> | The key is kept in Windows' own password store (Credential Manager), like MO2 keeps its own. It's never written to a file, the history, the crash log or a report. |
|  | `Lists` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>nexuskey.py</sub> | With a key, one question gets every file of a page. It stops by itself when Nexus says no, or when the limit gets low. |
|  | `look` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>updates.py</sub> | With the whole list of files, it can say which file replaces yours, and which one is for your game version. |
| [Updating from here](#updating-from-here) | `PatchWatchDialog._update_go` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>\_\_init\_\_.py</sub> | The Update button, and a double click on a mod. A double click is easily done by accident, so that one asks first. |
|  | `Getter` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>getting.py</sub> | Mod Organizer only says "a download is done", not which one. So the number of the file is looked up in the note it saves next to every download. |
| [The crash on Check now](#the-crash-on-check-now) | `_net` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>nexuskey.py</sub> | One connection for as long as MO2 is open, and the questions that are on their way are kept here. If only Qt knows the function that waits for an answer, Python can empty it as garbage, and MO2 crashes when the answer comes. |

<!-- /code -->

<!-- timeline -->

## Timeline

18 changes, oldest first. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;24,&nbsp;17:56 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The Updates tab: finds outdated files by the file itself, not by the version number | Mod Organizer's "newest version" often isn't the newest |
| Dec&nbsp;24,&nbsp;18:16 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Not for your game: a newer file for another game version isn't called an update | Fuz Ro D'oh 2.5 was called outdated, but 2.6 is for a newer game |
| Dec&nbsp;24,&nbsp;18:53 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A list of which version is for which game | Asked while looking at Fuz Ro D'oh |
| Dec&nbsp;24,&nbsp;18:53 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | A page's version was mixed up with the version of your own file | Seen in the first real check |
| Dec&nbsp;24,&nbsp;19:07 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | With your own Nexus key: which file replaces yours, and which one is for your game. For personal use, not in the public plugin | Mod Organizer can't safely give a plugin the list of files |
| Dec&nbsp;24,&nbsp;19:24 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Which version is for which game: every known version, in a box that stays in place and scrolls | The user liked the list and wanted it the same for every mod |
| Dec&nbsp;24,&nbsp;19:42 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | With a key, the versions of the mod you select are asked for by themselves | It wasn't clear that Check now was needed first |
| Dec&nbsp;24,&nbsp;21:17 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The page says what to do with each mod, and one button does it | First page of the new look |
| Dec&nbsp;24,&nbsp;22:27 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Check now with a key doesn't crash Mod Organizer any more | Python threw away functions that were still waiting for an answer |
| Dec&nbsp;24,&nbsp;23:00 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Update a mod from here: a button, or double-click it | Going to Nexus and back for every mod was a detour |
| Dec&nbsp;24,&nbsp;23:09 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | No more false alarms for other editions of the same version, and versions made for a newer game are recognized | On a real list, 9 of the 17 weren't news |
| Dec&nbsp;25,&nbsp;01:59 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Says so when a mod has only one main file | A list of every old version looks like a choice |
| Dec&nbsp;25,&nbsp;15:04 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Fill in which game version a file is for, and report it | "Not written down" was the end of it, while the answer is often on the page |
| Dec&nbsp;25,&nbsp;15:05 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | A downloaded file says itself which game version it is for | It was already read from the file, but the list still asked you |
| Dec&nbsp;25,&nbsp;15:09 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Send report, when a file says it is not for your game | The next person can then see it before downloading |
| Dec&nbsp;25,&nbsp;15:13 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Only the version that works is used for an update | If the newest download was for another game, an older one that did work was passed over |
| Dec&nbsp;25,&nbsp;15:15 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | It says that the compatibility check failed, and goes on with the version that works | You have to know why you get another version than the newest |
| Dec&nbsp;25,&nbsp;15:22 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Report an issue, for any version in the list | An author or the plugin can be wrong about a version that has an answer too |

<!-- /timeline -->

## What isn't certain

- It can say that your file is outdated, but not always which file replaces it. You see that on the page.
- An author who leaves the old file under Main files makes it look current. The "Maybe" is there for that.
- It doesn't download or install anything.

---

<!-- code parts -->

**Code:** the parts in `__init__.py` and `getting.py` and `nexuskey.py` and `sayversion.py` and `updates.py` aren't out yet. They show up here with the next update.

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
