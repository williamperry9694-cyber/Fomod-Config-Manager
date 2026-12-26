# How it was made: Updates

<!-- navigator -->

| ← [Load order](load-order.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Only what changed](updating.md) → |
|:---|:---:|---:|

**On this page:** [Going by the file](#going-by-the-file) · [The questions](#the-questions) · [Does it fit your game?](#does-it-fit-your-game) · [Which version is for which game](#which-version-is-for-which-game) · [Fill it in yourself](#fill-it-in-yourself) · [If one of them is wrong](#if-one-of-them-is-wrong) · [Only the version that works](#only-the-version-that-works) · [One main file](#one-main-file) · [Asking Nexus](#asking-nexus) · [The plugin itself](#the-plugin-itself) · [Your own Nexus key](#your-own-nexus-key) · [Updating from here](#updating-from-here) · [False alarms on a real list](#false-alarms-on-a-real-list) · [The crash on Check now](#the-crash-on-check-now) · [What went wrong first](#what-went-wrong-first) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · **Updates** (you are here) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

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

Nothing is asked about your mods until you press **Check now** or **Check again**. It goes through Mod Organizer's own connection, so the plugin never sees your login. Only the numbers of the mod and the file are sent. If your file is outdated and made for one exact game version, it also asks for the text of the mod's page.

Nexus has a limit per hour. So it asks about up to 80 files each time, the ones that were checked longest ago first, and skips what was checked in the last 12 hours. If Nexus stops answering, it stops too.

## The plugin itself

The page checked every mod except the one it's part of. This plugin isn't in the mod list: it sits in Mod Organizer's `plugins` folder. So nobody would have known about a new version.

Now it has its own part, always at the top of the list. You can fold it. Once a day at most, when you open the window, it asks Nexus for the version on the plugin's own page. That's one question, through Mod Organizer's own connection. If there's a newer version, the line says **Update**, and a box in the menu says which one is out. **Not now** hides the box until there's an even newer one.

- It doesn't ask while you play. Without an answer, it tries again after six hours.
- It can't update itself, because Mod Organizer has its files open. So the panel says how to do it, and opens the page.
- You can turn it off in Settings. **Check now** still asks then, because you clicked it.
- It goes by the version that's filled in on the mod's page. If that isn't changed with a new upload, nobody hears about it.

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
| [Going by the file](#going-by-the-file) | [`read`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L251-L311)<br><sub>updates.py</sub> | Which file from Nexus a mod came from: its number, name and upload date. Nothing is asked online here. |
| [The questions](#the-questions) | [`judge`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L440-L493)<br><sub>updates.py</sub> | Where Nexus keeps your file decides. The page's version and date are only a reason to look, never proof. |
| [Does it fit your game?](#does-it-fit-your-game) | [`PatchWatchDialog._update_game`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L4812-L4835)<br><sub>\_\_init\_\_.py</sub> | Compares three game versions: yours, the one your file is made for, and what's known about the newer file. |
|  | [`page_fit`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L144-L155)<br><sub>updates.py</sub> | What a mod's page says about the game version of its newest file: the changelog line of that version, or a sentence like "Compatible only with 1.7.104". A page can be out of date, so a "yes" is never used as proof. |
|  | [`fits`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L335-L338)<br><sub>updates.py</sub> | Unpacks only the DLLs of a download, and reads from them which game versions they're for. |
| [Which version is for which game](#which-version-is-for-which-game) | [`by_game`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L171-L204)<br><sub>updates.py</sub> | Which version of a mod is for which game version: from the changelog on its page, and from what the author wrote about each file you downloaded. Mod Organizer can't give a plugin the whole list of files safely. |
| [Fill it in yourself](#fill-it-in-yourself) | [`told`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L427-L431)<br><sub>updates.py</sub> | What you fill in for a version is treated as if its author had written it with the file. So every check that reads those lines uses it too, and there's no second set of rules. |
| [If one of them is wrong](#if-one-of-them-is-wrong) | [`WrongVersion`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/sayversion.py#L120-L184)<br><sub>sayversion.py</sub> | The window of "Report an issue": any version in the list can be wrong, also when it has an answer already. |
| [Only the version that works](#only-the-version-that-works) | [`PatchWatchDialog._after_failed`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L4603-L4618)<br><sub>\_\_init\_\_.py</sub> | You pressed Update, and the file turned out to be for another game version. Then it goes on with the one that works, but only if the file itself or its author says that it does. Otherwise yours stays. |
| [One main file](#one-main-file) | [`one_main`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L209-L225)<br><sub>updates.py</sub> | Most pages have one main file. Then there's nothing to pick from, and a list of every old version only looks like it. |
| [Asking Nexus](#asking-nexus) | [`PatchWatchDialog._ask_nexus`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L4967-L4991)<br><sub>\_\_init\_\_.py</sub> | The only place that contacts Nexus for this tab, and only after a click. |
|  | [`Asker`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L642-L755)<br><sub>updates.py</sub> | Asks through MO2's own Nexus connection, a few at a time, and stops by itself if Nexus stops answering. MO2 can also give a mod's whole list of files, but its code for that hands out memory that's already freed, which can crash it. |
| [The plugin itself](#the-plugin-itself) | [`Question`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/newversion.py#L70-L106)<br><sub>newversion.py</sub> | Only asks for the version on the plugin's own page, through MO2's own connection. Nothing is downloaded, and it can't replace itself: MO2 has its files open. |
| [Your own Nexus key](#your-own-nexus-key) | [`PatchWatchDialog._save_key`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L3947-L3968)<br><sub>\_\_init\_\_.py</sub> | The key goes from this box to Windows' Credential Manager, and is only sent to api.nexusmods.com. The box is emptied. |
|  | [`PatchWatchDialog._to_ask`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L4727-L4730)<br><sub>\_\_init\_\_.py</sub> | With a key, the versions of the mod you select are asked for by themselves. Once per mod, and not again for 12 hours. |
|  | [`load`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/nexuskey.py#L46-L58)<br><sub>nexuskey.py</sub> | The key is kept in Windows' own password store (Credential Manager), like MO2 keeps its own. It's never written to a file, the history, the crash log or a report. |
|  | [`Lists`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/nexuskey.py#L166-L229)<br><sub>nexuskey.py</sub> | With a key, one question gets every file of a page. It stops by itself when Nexus says no, or when the limit gets low. |
|  | [`look`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L368-L400)<br><sub>updates.py</sub> | With the whole list of files, it can say which file replaces yours, and which one is for your game version. |
| [Updating from here](#updating-from-here) | [`PatchWatchDialog._update_go`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L4906-L4934)<br><sub>\_\_init\_\_.py</sub> | The Update button, and a double click on a mod. A double click is easily done by accident, so that one asks first. |
|  | [`Getter`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/getting.py#L22-L140)<br><sub>getting.py</sub> | Mod Organizer only says "a download is done", not which one. So the number of the file is looked up in the note it saves next to every download. |
| [The crash on Check now](#the-crash-on-check-now) | [`_net`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/nexuskey.py#L82-L82)<br><sub>nexuskey.py</sub> | One connection for as long as MO2 is open, and the questions that are on their way are kept here. If only Qt knows the function that waits for an answer, Python can empty it as garbage, and MO2 crashes when the answer comes. |

<!-- /code -->

<!-- timeline -->

## Timeline

19 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;24,&nbsp;17:56](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/0de5bbc) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The Updates tab: finds outdated files by the file itself, not by the version number | Mod Organizer's "newest version" often isn't the newest |
| [Dec&nbsp;24,&nbsp;18:16](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/139000b) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Not for your game: a newer file for another game version isn't called an update | Fuz Ro D'oh 2.5 was called outdated, but 2.6 is for a newer game |
| [Dec&nbsp;24,&nbsp;18:53](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b4b9539) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A list of which version is for which game | Asked while looking at Fuz Ro D'oh |
| [Dec&nbsp;24,&nbsp;18:53](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b4b9539) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | A page's version was mixed up with the version of your own file | Seen in the first real check |
| [Dec&nbsp;24,&nbsp;19:07](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/40a8fa0) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | With your own Nexus key: which file replaces yours, and which one is for your game. For personal use, not in the public plugin | Mod Organizer can't safely give a plugin the list of files |
| [Dec&nbsp;24,&nbsp;19:24](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c70303f) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Which version is for which game: every known version, in a box that stays in place and scrolls | The user liked the list and wanted it the same for every mod |
| [Dec&nbsp;24,&nbsp;19:42](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/afa988f) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | With a key, the versions of the mod you select are asked for by themselves | It wasn't clear that Check now was needed first |
| [Dec&nbsp;24,&nbsp;21:17](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/8b4bc14?short_path=c431aa4#diff-c431aa4bd34b881783b01bf7c5ec7dd6a36f5ef07336509406798582d29fbd45) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The page says what to do with each mod, and one button does it | First page of the new look |
| [Dec&nbsp;24,&nbsp;22:27](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/4d37840?short_path=c431aa4#diff-c431aa4bd34b881783b01bf7c5ec7dd6a36f5ef07336509406798582d29fbd45) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Check now with a key doesn't crash Mod Organizer any more | Python threw away functions that were still waiting for an answer |
| [Dec&nbsp;24,&nbsp;23:00](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/5b1a7aa?short_path=c431aa4#diff-c431aa4bd34b881783b01bf7c5ec7dd6a36f5ef07336509406798582d29fbd45) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Update a mod from here: a button, or double-click it | Going to Nexus and back for every mod was a detour |
| [Dec&nbsp;24,&nbsp;23:09](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/6964937?short_path=c431aa4#diff-c431aa4bd34b881783b01bf7c5ec7dd6a36f5ef07336509406798582d29fbd45) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | No more false alarms for other editions of the same version, and versions made for a newer game are recognized | On a real list, 9 of the 17 weren't news |
| [Dec&nbsp;25,&nbsp;01:59](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/773e599?short_path=c431aa4#diff-c431aa4bd34b881783b01bf7c5ec7dd6a36f5ef07336509406798582d29fbd45) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Says so when a mod has only one main file | A list of every old version looks like a choice |
| [Dec&nbsp;25,&nbsp;15:04](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c2f06b3) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Fill in which game version a file is for, and report it | "Not written down" was the end of it, while the answer is often on the page |
| [Dec&nbsp;25,&nbsp;15:05](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/098772a) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | A downloaded file says itself which game version it is for | It was already read from the file, but the list still asked you |
| [Dec&nbsp;25,&nbsp;15:09](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b10407f) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Send report, when a file says it is not for your game | The next person can then see it before downloading |
| [Dec&nbsp;25,&nbsp;15:13](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c609f83) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Only the version that works is used for an update | If the newest download was for another game, an older one that did work was passed over |
| [Dec&nbsp;25,&nbsp;15:15](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c605c30) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | It says that the compatibility check failed, and goes on with the version that works | You have to know why you get another version than the newest |
| [Dec&nbsp;25,&nbsp;15:22](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/e910b66) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Report an issue, for any version in the list | An author or the plugin can be wrong about a version that has an answer too |
| [Dec&nbsp;26,&nbsp;00:23](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/322917e?short_path=c431aa4#diff-c431aa4bd34b881783b01bf7c5ec7dd6a36f5ef07336509406798582d29fbd45) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The plugin looks once a day if there is a newer version of itself, and shows it on top of the list and in the menu | It checked every mod except itself |

<!-- /timeline -->

## What isn't certain

- It can say that your file is outdated, but not always which file replaces it. You see that on the page.
- An author who leaves the old file under Main files makes it look current. The "Maybe" is there for that.
- It doesn't download or install anything.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>__init__.py</code> (6 parts)</summary>

**`PatchWatchDialog._save_key`**: The key goes from this box to Windows' Credential Manager, and is only sent to api.nexusmods.com. The box is emptied. [Lines 3947 to 3968](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L3947-L3968)

```python
def _save_key(self):
    key = nexuskey.clean(self.key_box.text())
    self.key_box.clear()
    if not key:
        return self._key_state(tr('⚠ That doesn\'t look like a key. Copy the whole thing from Nexus and paste it here.'))
    self.key_save.setEnabled(False)
    self.key_note.setText(tr('⏳ Checking it with Nexus…'))
    self._key_client = nexuskey.Client(key, '.'.join(map(str, VERSION)))

    def then(code, name):
        self.key_save.setEnabled(True)
        if code == 200:
            if nexuskey.save(key):
                self.p._history.add(tr('Saved your Nexus key'), [tr('It\'s in Windows\' Credential Manager, not in a file.')])
                self._key_state(tr('✓ Saved. Signed in as {name}. Now press Check now on the Updates tab.', name=html.escape(name)))
            else:
                self._key_state(tr('⚠ The key works, but Windows didn\'t save it. It\'s used until you close MO2.'))
        elif code == 401:
            self._key_state(tr('⚠ Nexus doesn\'t accept this key. Not saved.'))
        else:
            self._key_state(tr('⚠ Couldn\'t reach Nexus, so the key wasn\'t saved. Try again later.'))
    self._key_client.who(then)
```

**`PatchWatchDialog._after_failed`**: You pressed Update, and the file turned out to be for another game version. Then it goes on with the one that works, but only if the file itself or its author says that it does. Otherwise yours stays. [Lines 4603 to 4618](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L4603-L4618)

```python
def _after_failed(self):
    mod, version, when = self.after_failed or ('', '', 0)
    self.after_failed = None
    r = next((r for r in self._upd_rows if r['mod'] == mod), None)
    if not r:
        return
    f, here = self._update_target(r)
    if f and (f.get('fits') == 'ok' if here else f.get('fit') == 'yes') and time.time() - when < 120:
        if here:
            self.p.getter.install(os.path.join(self.p._org.downloadsPath(), f['file']), mod)
        elif not self.p.getter.start(r, f):
            return
        self.say_updates(tr('⚠ Compatibility check failed for {mod} {version}. Using the working version instead: {new}.', mod=mod, version=version, new=self._short_ver(f['version'])))
        self._fill_updates()
    else:
        self.say_updates(tr('⚠ Compatibility check failed for {mod} {version}. No newer version is known to work, so yours stays: {mine}.', mod=mod, version=version, mine=self._short_ver(r['version'])))
```

**`PatchWatchDialog._to_ask`**: With a key, the versions of the mod you select are asked for by themselves. Once per mod, and not again for 12 hours. [Lines 4727 to 4730](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L4727-L4730)

```python
def _to_ask(self, r):
    if not r or not r['fid'] or r['id'] == updates.SKSE or (r['game'], r['id']) in self._asked_by_itself or not self._has_key():
        return False
    return time.time() - (self.p.answers.files(r) or {}).get('time', 0) > updates.FRESH
```

**`PatchWatchDialog._update_game`**: Compares three game versions: yours, the one your file is made for, and what's known about the newer file. [Lines 4812 to 4835](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L4812-L4835)

```python
def _update_game(self, r):
    e, mine = html.escape, self._my_game()
    good, bad = '<span style="color:#7ddc8a">✓</span> ', '<span style="color:#ff7b72">✗</span> '
    rows = []
    if r['fits']:
        rows.append((tr('Your file'), (good if r['fits'] == 'ok' else bad) + (e(', '.join(r['builds'])) if r['builds'] else tr('several versions'))))
    elif r['says']:
        rows.append((tr('Your file'), e(r['says'][0])))
    higher = r['state'] in ('old', 'maybe', 'other', 'got')
    if higher and r['best'] and r['next'] and r['best']['fid'] != r['next']['fid'] and not (r['got'] and r['got']['fits'] != 'bad'):
        rows += [(tr('The newest one'), bad + (e(', '.join(r['new_builds'])) or tr('doesn\'t fit')) if r['new_fits'] == 'no' else tr('not known')), (e(self._short_ver(r['best']['version'])), good + e(', '.join(updates.names(' '.join(r['best']['says']))) or tr('fits')))]
    elif r['got'] and r['got']['fits']:
        rows.append((tr('The new one'), good + tr('fits') if r['got']['fits'] == 'ok' else bad + tr('doesn\'t fit')))
    elif higher and r['new_fits'] == 'no':
        rows.append((tr('The new one'), bad + (e(', '.join(r['new_builds'])) or tr('doesn\'t fit'))))
    elif higher and r['new_fits'] == 'yes' and r['next'] and r['next']['fit'] == 'yes':
        rows.append((tr('The new one'), good + e(', '.join(r['new_builds']))))
    elif higher and (r['fits'] or r['new_fits']):
        rows.append((tr('The new one'), tr('not known: read its page first')))
    if not rows:
        return ''
    out = tr('<p><b>Game version</b></p>') + '<table cellpadding="2">' + ''.join(
        f'<tr><td>{a}:&nbsp;</td><td>{b}</td></tr>' for a, b in [(tr('Your game'), e(mine))] + rows) + '</table>'
    return out
```

**`PatchWatchDialog._update_go`**: The Update button, and a double click on a mod. A double click is easily done by accident, so that one asks first. [Lines 4906 to 4934](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L4906-L4934)

```python
def _update_go(self, ask=False):
    if self._self_picked():
        return self._self_open('files')
    r = self._update_cur()
    if not r:
        return
    f, here = self._update_target(r)
    if f is None:
        return self.u_note.setText(tr('The new version of {mod} isn\'t for your game version, so there\'s nothing to update.', mod=r['mod']) if r['state'] in ('other', 'got') else
                                   tr('There\'s no newer file of {mod} known. "Check again" asks Nexus.', mod=r['mod']))
    if here:
        path = os.path.join(self.p._org.downloadsPath(), f['file'])
        if os.path.exists(path):
            return self.p.getter.install(path, r['mod'])
        return self.updates_scan()
    if f['fid'] in self.p.getter.wanted:
        return
    fits = {'yes': True, 'no': False}.get(f.get('fit')) if r['dll'] or f.get('fit') else ''        # '': no DLL, so it doesn't matter
    if ask or fits not in (True, ''):
        q = getting.Prompt(self, r['mod'], self._short_ver(r['version']), self._short_ver(f['version']), f['name'], self._day(f['date']), fits, self._my_game())
        got = q.exec()
        if got == q.PAGE:
            return self._update_page()
        if got != q.GO:
            return
    if self.p.getter.start(r, f):
        self._fill_updates()
    else:
        self._update_page()
```

**`PatchWatchDialog._ask_nexus`**: The only place that contacts Nexus for this tab, and only after a click. [Lines 4967 to 4991](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L4967-L4991)

```python
def _ask_nexus(self, one=False, by_itself=False):
    a = getattr(self, '_asker', None)
    if a is not None and a.running():
        if one:
            return
        a.stop()
        if not getattr(self, '_by_itself', False):
            return
    self._by_itself = by_itself
    rows = getattr(self, '_upd_rows', None) or []
    cur = self._update_cur()
    key = nexuskey.load() if nexuskey.offered() else ''
    todo = ([cur] if cur and cur['fid'] else []) if one else updates.due(rows, lists=self.p.answers)[:nexuskey.PER_PRESS] if key else updates.due(rows)[:updates.PER_PRESS]
    if not todo:
        return self._update_note(tr('Everything was checked in the last 12 hours. Use Check again to ask about a mod again.'))
    try:
        if key:
            self._asker = a = nexuskey.Lists(nexuskey.Client(key, '.'.join(map(str, VERSION))), self.p.answers, updates.domain, updates.game_lines, self._update_note, self._asked)
        else:
            self._asker = a = updates.Asker(self.p._org, self.p.answers, self._update_note, self._asked)
        a.start(todo)
    except Exception as e:
        self._asker = None
        crashlog.log('Error connecting to Nexus through MO2', traceback.format_exc())
        return self._update_note(tr('This MO2 doesn\'t let plugins ask Nexus: {e}', e=e))
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py)

</details>

<details><summary><code>getting.py</code> (1 part)</summary>

**`Getter`**: Mod Organizer only says "a download is done", not which one. So the number of the file is looked up in the note it saves next to every download. [Lines 22 to 140](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/getting.py#L22-L140)

<details><summary>Show all 119 lines</summary>

```python
class Getter:
    def __init__(self, tool, say, changed):
        """say(text): a line for the Updates page. changed(): there's something new in your downloads"""
        self.tool, self.say, self.changed, self.wanted, self.ready = tool, say, changed, {}, []
        self.waiting = False
        try:
            dm = tool._org.downloadManager()
            dm.onDownloadComplete(lambda _i: QTimer.singleShot(700, self.look))
            dm.onDownloadFailed(lambda _i: QTimer.singleShot(700, self.failed))
        except Exception as e:
            engine.act('open', 'MO2 downloads', f'This MO2 doesn\'t tell when a download is done: {e!r}')

    def start(self, r, f):
        """True if MO2 was asked to download this file of this mod."""
        if f['fid'] in self.wanted:
            return True
        try:
            org = self.tool._org
            if updates.domain(r) != updates.domain({'game': org.managedGame().gameShortName()}):
                return False                            # a mod made for another game: MO2 would look on the wrong site
            self.wanted[f['fid']] = {'mod': r['mod'], 'version': f['version'], 'id': str(r['id']), 'since': time.time()}
            engine.act('open', 'MO2 downloads', f'Asked MO2 to download file {f["fid"]} of mod {r["id"]}, to update {r["mod"]}')
            org.downloadManager().startDownloadNexusFile(int(r['id']), int(f['fid']))
        except Exception as e:
            self.wanted.pop(f['fid'], None)
            crashlog.log('Error starting a download in MO2', repr(e))
            return False
        self.say(tr('⏳ MO2 is downloading {mod}. When it\'s done, you\'re asked how to install it.', mod=r['mod']))
        QTimer.singleShot(NOTHING * 1000, lambda: self.check(f['fid']))
        return True

    def check(self, fid):
        """Did it start at all?"""
        w = self.wanted.get(fid)
        if w is None:
            return
        try:
            with os.scandir(self.tool._org.downloadsPath()) as d:
                if any(x.stat().st_mtime >= w['since'] - 2 for x in d if x.is_file()):
                    return
        except OSError:
            return
        self.wanted.pop(fid)
        self.changed()
        self.say(tr('⚠ The download of {mod} didn\'t start. Nexus only allows this for Premium members: use the Nexus button instead.', mod=w['mod']))

    def failed(self):
        if self.wanted:
            self.wanted.clear()
            self.changed()
            self.say(tr('⚠ The download failed. You can try it again in MO2\'s Downloads list.'))

    def look(self, tries=6):
        """A download is done: is it one of these?"""
        path = self.tool._org.downloadsPath()
        found = False
        if self.wanted:
            try:
                names = os.listdir(path)
            except OSError:
                names = []
            here = set(names)
            for n in names:
                if not n.lower().endswith('.meta') or n[:-5] not in here:
                    continue
                try:
                    if os.path.getmtime(os.path.join(path, n)) < min(w['since'] for w in self.wanted.values()) - 5:
                        continue
                except OSError:
                    continue
                g = updates.ini(os.path.join(path, n)).get('general', {})
                fid = int(g['fileid']) if (g.get('fileid') or '').isdigit() else 0
                w = self.wanted.get(fid)
                if w and g.get('modid') == w['id']:
                    self.wanted.pop(fid)
                    self.test(os.path.join(path, n[:-5]), w)
                    found = True
                if not self.wanted:
                    break
        if self.wanted and not found and tries > 1:     # MO2 may still be writing its note
            QTimer.singleShot(1000, lambda: self.look(tries - 1))
        self.changed()
        self.next()

    def test(self, path, w):
        """Before it's installed: is it for your game version? If not, it stays in your downloads and nothing changes."""
        def done(fit):
            if fit == 'bad':
                self.tool.update_failed(w['mod'], w['version'])
            else:
                self.install(path, w['mod'])
        game = str(self.tool._game_version())

        def work():
            fit = updates.fits(path, game)
            self.tool.answers.fits[updates.fit_key(path, game)] = fit       # so the page doesn't have to unpack it again
            return fit
        self.tool.run_bg(work, done)

    def install(self, path, mod):
        self.ready.append((path, mod))
        self.next()

    def next(self):
        """One at a time, and never on top of another installer."""
        if self.waiting or not self.ready:
            return
        if self.tool._busy or QApplication.activeModalWidget() is not None:
            QTimer.singleShot(1500, self.next)
            return
        path, mod = self.ready.pop(0)
        self.waiting = True
        try:
            self.tool.install_update(path, mod)
        finally:
            self.waiting = False
        self.changed()
        if self.ready:
            QTimer.singleShot(300, self.next)
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/getting.py)

</details>

<details><summary><code>newversion.py</code> (1 part)</summary>

**`Question`**: Only asks for the version on the plugin's own page, through MO2's own connection. Nothing is downloaded, and it can't replace itself: MO2 has its files open. [Lines 70 to 106](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/newversion.py#L70-L106)

```python
class Question(QObject):
    def __init__(self, org, known, then):
        super().__init__()
        self.known, self.then, self.open = known, then, True
        self.bridge = org.createNexusBridge()
        self.bridge.descriptionAvailable.connect(self._answer)
        self.bridge.requestFailed.connect(self._failed)
        self.late = QTimer(self)
        self.late.setSingleShot(True)
        self.late.timeout.connect(lambda: self._end(False))
        self.late.start(PATIENCE)
        known.tried = time.time()
        engine.act('read', 'nexusmods.com', 'Asking which version of this plugin is the newest')
        self.bridge.requestDescription(GAME, MOD, '')

    def _answer(self, _game, mod_id, _user, result):
        try:
            if not self.open or int(mod_id) != MOD:
                return
            v = re.search(r'\d+(?:\.\d+)*', str(dict(result).get('version') or ''))
            if v:
                self.known.latest, self.known.time = v[0], time.time()
            self._end(bool(v))
        except Exception as e:
            crashlog.log('Error reading an answer from Nexus', repr(e))
            self._end(False)

    def _failed(self, _game, mod_id, *_a):
        if self.open and int(mod_id) == MOD:
            self._end(False)

    def _end(self, ok):
        if self.open:
            self.open = False
            self.late.stop()
            self.known.save()
            self.then(ok)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/newversion.py)

</details>

<details><summary><code>nexuskey.py</code> (3 parts)</summary>

**`load`**: The key is kept in Windows' own password store (Credential Manager), like MO2 keeps its own. It's never written to a file, the history, the crash log or a report. [Lines 46 to 58](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/nexuskey.py#L46-L58)

```python
def load():
    w = _store()
    if w is None:
        return _kept[0]
    w.CredReadW.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.POINTER(ctypes.POINTER(_Cred))]
    w.CredFree.argtypes = [ctypes.c_void_p]
    got = ctypes.POINTER(_Cred)()
    if not w.CredReadW(NAME, 1, 0, ctypes.byref(got)):
        return _kept[0]
    try:
        return ctypes.string_at(got.contents.Blob, got.contents.BlobSize).decode('utf-8', 'replace')
    finally:
        w.CredFree(got)
```

**`_net`**: One connection for as long as MO2 is open, and the questions that are on their way are kept here. If only Qt knows the function that waits for an answer, Python can empty it as garbage, and MO2 crashes when the answer comes. [Lines 82 to 82](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/nexuskey.py#L82-L82)

```python
_net = {'manager': None, 'waiting': {}, 'n': 0}
```

**`Lists`**: With a key, one question gets every file of a page. It stops by itself when Nexus says no, or when the limit gets low. [Lines 166 to 229](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/nexuskey.py#L166-L229)

<details><summary>Show all 64 lines</summary>

```python
class Lists(QObject):
    """Works like updates.Asker, but asks for whole pages."""

    def __init__(self, client, answers, domain, lines, on_step, on_end):
        super().__init__()
        self.client, self.answers, self.domain, self.lines, self.on_step, self.on_end = client, answers, domain, lines, on_step, on_end
        self.todo, self.out, self.done, self.total, self.bad, self.stopped, self.round = [], 0, 0, 0, 0, '', 0

    def running(self):
        return bool(self.out or self.todo)

    def start(self, rows):
        if self.running() or not rows:
            return
        pages = {}
        for r in rows:
            pages.setdefault((self.domain(r), r['id']), r)
        self.todo, self.out, self.done, self.total, self.bad, self.stopped = list(pages.items()), 0, 0, len(pages), 0, ''
        self.round += 1
        engine.act('read', 'nexusmods.com', f'Asking for the files of {len(pages)} mods, with your key')
        self._next()

    def stop(self, why='you'):
        if not self.running() and why == 'you':
            return
        self.todo, self.out, self.stopped = [], 0, why
        self.round += 1                                 # answers that are still on their way don't count any more
        self._end()

    def _next(self):
        while self.todo and self.out < AT_ONCE:
            (domain, mid), r = self.todo.pop(0)
            self.out += 1
            self.client.get(f'/v1/games/{domain}/mods/{mid}/files.json', lambda code, d, r=r, n=self.round: self._answer(n, r, code, d))
        self.on_step()
        if not self.running():
            self._end()

    def _end(self):
        if self.done:
            self.answers.later()
        self.on_end()

    def _answer(self, n, r, code, data):
        if n != self.round:
            return
        self.out -= 1
        if code == 200 and isinstance(data, dict):
            self.answers.put_files(r, dict(pack(data, self.lines), time=int(time.time())))
            self.done, self.bad = self.done + 1, 0
        elif code in (403, 404):                        # the page is hidden or gone. A wrong key is 401
            self.answers.put_files(r, {'files': [], 'after': [], 'time': int(time.time()), 'closed': True})
            self.done, self.bad = self.done + 1, 0
        elif code == 401:
            return self.stop('key')
        elif code == 429:
            return self.stop('limit')
        else:
            self.bad += 1
        if self.bad >= AT_ONCE:
            return self.stop('quiet')
        if self.todo and self.client.left is not None and self.client.left < KEEP_FREE:
            return self.stop('limit')
        self._next()
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/nexuskey.py)

</details>

<details><summary><code>sayversion.py</code> (1 part)</summary>

**`WrongVersion`**: The window of "Report an issue": any version in the list can be wrong, also when it has an answer already. [Lines 120 to 184](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/sayversion.py#L120-L184)

<details><summary>Show all 65 lines</summary>

```python
class WrongVersion(SayVersion):
    """rows: [(version, what the plugin says, True if it was read from the file itself)]. After exec() the same as SayVersion,
    but .version is the one that was picked, or '' for something else."""

    def __init__(self, parent, r, rows, mine, said):
        self.rows, self.said, self.more = rows, said, None
        super().__init__(parent, r, rows[0][0] if rows else '', mine)
        self.setWindowTitle(tr('Report an issue'))
        self._other_one()

    def top(self, lay):
        head = QLabel(tr('<p><b>{mod}</b></p><p>Which one is wrong? If you know what it should be, tick it. '
                         '<a style="color:#6cb6ff" href="{link}">Its page on Nexus</a> usually says so.</p>', mod=html.escape(self.r['mod']), link=html.escape(updates.link(self.r))))
        head.setOpenExternalLinks(True)
        head.setWordWrap(True)
        lay.addWidget(head)
        self.which = QComboBox()
        for v, shown, _file in self.rows:
            self.which.addItem(f'{v}   {shown}', v)
        self.which.addItem(tr('Something else on this page'), '')
        lay.addWidget(self.which)

    def bottom(self, lay):
        self.more = QLineEdit()
        self.more.setPlaceholderText(tr('Note: what\'s wrong, or where does it say so?'))
        self.more.textChanged.connect(self._look)
        lay.addWidget(self.more)
        self.which.currentIndexChanged.connect(self._other_one)

    def row(self):
        return next((x for x in self.rows if x[0] == self.version), ('', '', False))

    def _other_one(self):
        self.version = self.which.currentData()
        old = [x.strip() for x in (self.said.get(self.version) or {}).get('text', '').split(',') if x.strip()]
        for v, b in self.boxes.items():
            b.setChecked(v in old)
            b.setEnabled(bool(self.version))
        self.other.setText(', '.join(x for x in old if x not in self.boxes))
        self.other.setEnabled(bool(self.version))
        self._look()

    def _look(self):
        super()._look()
        if self.more is None:
            return
        picked, file = self.picked(), self.row()[2]
        note = any(c.isalnum() for c in self.more.text())
        self.b_report.setEnabled(note)                  # no tick needed, something else can be wrong. But no empty reports
        self.b_set.setEnabled(self.b_set.isEnabled() and bool(self.version) and not file)
        self.b_report.setText(tr('Set and report') if self.b_set.isEnabled() else tr('Send report'))
        if not note:
            self.note.setText((tr('"Set" keeps your answer for you.') + ' ' if self.b_set.isEnabled() else '') + tr('To report it, write a short note first: what\'s wrong, or where it says so.'))
        elif not self.version or not (picked or self.other.text().strip()):
            self.note.setText(tr('Reporting opens a page on GitHub that\'s filled in. You can add more there before you send it.'))
        elif file and picked:
            self.note.setText(tr('This was read from the file itself, so your answer isn\'t used here. You can report it.'))

    def send(self):
        said = (self.row()[1] or 'not written down') + (' (read from the file)' if self.row()[2] else '') if self.version else 'something else is wrong'
        typed = self.other.text().strip()
        more = ' '.join(x for x in (self.more.text().strip(), f'(typed as game version: {typed})' if typed and not updates.names(typed) else '') if x)
        everything = '' if self.version else '\n**What the page shows:**\n' + '\n'.join(f'- {v}: {shown}' for v, shown, _file in self.rows)
        report(self.r, self.version, self.text, said, f'**What\'s wrong, or where it says so:** {more}{everything}',
               '' if self.text else f'Updates page: {self.r["mod"]} {self.version}'.strip())
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/sayversion.py)

</details>

<details><summary><code>updates.py</code> (9 parts)</summary>

**`page_fit`**: What a mod's page says about the game version of its newest file: the changelog line of that version, or a sentence like "Compatible only with 1.7.104". A page can be out of date, so a "yes" is never used as proof. [Lines 144 to 155](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L144-L155)

```python
def page_fit(lines, version, game_version):
    """('yes' / 'no' / '', the line that says so, the game versions it names)"""
    want = re.sub(r'(?:\.0)+$', '', version or '')
    said = []
    for line in lines or ():
        m = re.match(r'\W*(?:version\s*)?v?(\d+(?:\.\d+)*)\b(?!\.\d)', line, re.I)
        log = m and want and re.sub(r'(?:\.0)+$', '', m[1]) == want and not ADDED.search(line)
        if log or (ONLY.search(line) and not re.search(r'\b(?:if|not only)\b', line, re.I)):
            fit = 'yes' if engine.fits_version(line, game_version) else 'no'
            said.append((fit, line, names(line)))
    # one line that takes in your version is enough to not say "no"
    return next((s for s in said if s[0] == 'yes'), said[0] if said else ('', '', []))
```

**`by_game`**: Which version of a mod is for which game version: from the changelog on its page, and from what the author wrote about each file you downloaded. Mod Organizer can't give a plugin the whole list of files safely. [Lines 171 to 204](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L171-L204)

```python
def by_game(r, lines):
    """Every version that's known of: [(version, 'which game versions', fits: True / False / None, where)], highest first.
    where: 'page' / 'list' / 'file' (in your downloads) / 'mine'. An empty text = nobody wrote it down."""
    out, here, mine = {}, {f['fid'] for f in r['files']}, _plain(r['version'])
    for line in lines or ():
        m = re.match(r'\W*(?:version\s*)?v?(\d+(?:\.\d+)+)\b(?!\.\w)(.*)', line, re.I)
        if not m or len(line) > 160 or not re.search(r'\b(?:runtime|support|compatib|for|game|skyrim)', m[2], re.I):
            continue
        named = names(m[2])
        if named and _plain(m[1]) not in out:
            fits = engine.fits_version(m[2], r['game_version'])
            out[_plain(m[1])] = [(', '.join(named), True if fits else None if ADDED.search(m[2]) else False, 'page')]
    listed = {}                                         # what's written about the file itself counts before the page
    for f in [f for f in r.get('family') or [] if f['cat'] not in (REMOVED, ARCHIVED) and f['fid'] not in here] + r['files']:
        if not f['version']:
            continue
        v, text = _plain(f['version']), ' '.join(f['says'])
        fits = engine.fits_version(text, r['game_version']) if text else None
        row = (', '.join(names(text)), True if fits or (STILL.search(text) and r['fits'] == 'ok') else False if too_new(text, r['game_version']) else None if not text or ADDED.search(text) or not r['builds'] else False,
               'file' if f['fid'] in here else 'list')
        if row not in listed.setdefault(v, []):
            listed[v].append(row)
    for v, rows in listed.items():                      # a file nobody wrote anything about says nothing new
        out[v] = [x for x in rows if x[0]] or out.get(v) or rows[:1]
    if mine:
        own = (', '.join(r['builds']), r['fits'] == 'ok', 'mine') if r['builds'] else None
        out[mine] = [own] if own else [x[:2] + ('mine',) for x in out.get(mine) or [('', None, '')]]
    page = _plain(r.get('page'))
    if page and page not in out and newer(page, r['version']):
        out[page] = [('', None, 'page')]

    def high(v):
        return [int(n) for n in re.findall(r'\d+', v)]
    return [(v,) + row for v in sorted(out, key=high, reverse=True) for row in out[v]]
```

**`one_main`**: Most pages have one main file. Then there's nothing to pick from, and a list of every old version only looks like it. [Lines 209 to 225](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L209-L225)

```python
def one_main(r, got):
    """The lines of by_game() that matter if the page has a single main file: that one, yours, and
    the newest one for your game. None if it has more, or if
    nobody asked Nexus for the list yet."""
    main = [f for f in (got or {}).get('files', []) if f['cat'] == MAIN]
    if len(main) != 1:
        return None
    f, mine = main[0], _plain(r['version'])
    best = _plain(r['best']['version']) if r.get('best') else None        # an older file can be the newest one for your game
    v = _plain(f['version'])
    tried = {_plain(d['version']) for d in [r.get('got')] + (r.get('failed') or []) if d}
    rows = [x for x in r['by_game'] if x[0] and (x[0] in (v, best) or x[0] in tried) or x[3] == 'mine']
    if not any(x[0] == v for x in rows):                # it has another name than yours, so it isn't in that list
        text = ' '.join(f['says'])
        rows.insert(0, (v or f['name'], ', '.join(names(text)), True if engine.fits_version(text, r['game_version']) else False if too_new(text, r['game_version']) else None,
                        'mine' if v and v == mine else 'list'))
    return rows
```

**`read`**: Which file from Nexus a mod came from: its number, name and upload date. Nothing is asked online here. [Lines 251 to 311](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L251-L311)

<details><summary>Show all 61 lines</summary>

```python
def read(ctx, known=None):
    """[{mod, game, id, fid, file, name, version, date, ...}] for every mod from Nexus. Slow: runs in the background.
    known = answers about downloads that were unpacked before: {name|size|game version: what fits() said}"""
    t0 = time.perf_counter()
    down, by_file = {}, {}
    if os.path.isdir(ctx.downloads_path):
        there = os.listdir(ctx.downloads_path)
        here = set(there)
        for n in there:
            if not n.lower().endswith('.meta') or n[:-5] not in here:
                continue
            g = ini(os.path.join(ctx.downloads_path, n)).get('general', {})
            if not (g.get('fileid') or '').isdigit() or g.get('removed') == 'true':
                continue
            d = {'file': n[:-5], 'fid': int(g['fileid']), 'name': g.get('name') or n[:-5], 'version': g.get('version', ''),
                 'cat': int(g['filecategory']) if (g.get('filecategory') or '').isdigit() else 0,
                 'date': name_date(n[:-5]), 'says': game_lines(g.get('description'))}
            down.setdefault(g.get('modid', ''), []).append(d)
            by_file[n[:-5].lower()] = d
    out = []
    for mod in ctx.mods:
        m = ini(os.path.join(ctx.mods_path, mod, 'meta.ini'))
        g = m.get('general', {})
        mid = g.get('modid', '')
        if not mid.isdigit() or mid == '0':
            continue
        arch = os.path.basename((g.get('installationfile') or '').replace('\\', '/'))
        mine = by_file.get(arch.lower())
        fids = [int(v) for k, v in m.get('installedfiles', {}).items() if k.endswith('\\fileid') and v.isdigit() and v != '0']
        fid = mine['fid'] if mine else fids[0] if fids else 0
        r = {'mod': mod, 'game': g.get('gamename') or '', 'id': mid, 'fid': fid, 'file': arch,
             'name': mine['name'] if mine else re.sub(rf'[- ]{mid}[- ].*$', '', arch) or mod, 'version': g.get('version', ''),
             'date': name_date(arch), 'on': mod in ctx.enabled_mods, 'page_version': g.get('newestversion', ''),
             'page_date': iso(g.get('nexuslastmodified')), 'cat': int(g['nexusfilestatus']) if (g.get('nexusfilestatus') or '').isdigit() else 0,
             'asked': iso(g.get('lastnexusquery')), 'dll': has_dll(os.path.join(ctx.mods_path, mod)),
             'says': mine['says'] if mine else [], 'lines': game_lines(g.get('nexusdescription')), 'game_version': ctx.game_version}
        # files of the same thing you downloaded, for what their author says about game versions
        r['files'] = [d for d in down.get(mid, []) if d is mine or key(d['name']) == key(r['name'])]
        r['fits'], r['builds'] = own_dlls(os.path.join(ctx.mods_path, mod), ctx.game_version) if r['dll'] else ('', [])
        if mine and fids and mine['fid'] not in fids:   # updated without MO2's own install: its notes are about the old file
            r['cat'], r['asked'] = mine['cat'] or r['cat'], 0
        # a newer download of the same thing: same page, same name without the version, uploaded later (numbers only go up)
        same = [d for d in down.get(mid, []) if fid and d['fid'] > (max([fid] + fids) if fid in fids else fid) and key(d['name']) == key(r['name'])]
        r['got'], r['failed'] = None, []
        known = {} if known is None else known
        for d in sorted(same, key=lambda d: -d['fid']):     # the newest one that isn't made for another game version
            p = os.path.join(ctx.downloads_path, d['file'])
            k = fit_key(p, ctx.game_version)
            if k not in known:                          # unpacking it is slow, and the answer stays the same
                known[k] = fits(p, ctx.game_version)
            d['fits'] = known[k]
            if d['fits'] != 'bad':
                r['got'] = d
                break
            r['failed'].append(d)
        r['got'] = r['got'] or (r['failed'] or [None])[0]
        # files with another name on the same page that failed before: look() knows if they were meant to replace yours
        r['page_failed'] = [dict(d, fits='bad') for d in down.get(mid, []) if d not in same and known.get(fit_key(os.path.join(ctx.downloads_path, d['file']), ctx.game_version)) == 'bad']
        out.append(r)
    engine.act('read', ctx.mods_path, f'Updates: read which files {len(out)} mods came from. Took {time.perf_counter() - t0:.1f} s')
    return out
```

</details>

**`fits`**: Unpacks only the DLLs of a download, and reads from them which game versions they're for. [Lines 335 to 338](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L335-L338)

```python
def fits(archive, game_version):
    """'ok', 'bad', or '' if it has no DLL or can't be told. One DLL that fits is enough: installers often have several."""
    said = [engine.dll_verdict(info, game_version) for info in read_dlls(archive)] if game_version else []
    return 'ok' if 'ok' in said else 'bad' if 'bad' in said else ''
```

**`look`**: With the whole list of files, it can say which file replaces yours, and which one is for your game version. [Lines 368 to 400](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L368-L400)

```python
def look(r, got):
    """Adds what a page's list of files says: 'next' (what replaces yours) and 'best' (the newest one for your game)."""
    r['next'] = r['best'] = r['listed'] = None
    r['family'] = []
    if not got or not r['fid']:
        return
    files = {f['fid']: f for f in got['files']}
    r['listed'] = files.get(r['fid'], {'cat': REMOVED, 'date': 0, 'says': []})
    chain, now, after = [], r['fid'], {a: b for a, b in got['after'] if b > a}
    while now in after:                                 # what the author said replaces it, step by step
        now = after[now]
        if now in files:
            chain.append(files[now])
    line, grew = {r['fid']} | {f['fid'] for f in chain}, True
    while grew:                                         # and everything that came before, also under another name
        more = {a for a, b in got['after'] if b in line} - line
        line |= more
        grew = bool(more)
    mine = key(files[r['fid']]['name'] if r['fid'] in files else r['name'])
    r['family'] = [f for f in got['files'] if f['fid'] in line or key(f['name']) == mine]
    ids = {f['fid'] for f in r['family']} - {d['fid'] for d in r.get('failed') or ()}
    r['failed'] = (r.get('failed') or []) + [d for d in r.get('page_failed') or () if d['fid'] in ids and d['fid'] > r['fid']]
    later = [dict(f) for f in r['family'] if f['fid'] > r['fid'] and f['cat'] not in (REMOVED, ARCHIVED)]
    if r['listed']['cat'] not in (OLD, REMOVED, ARCHIVED):      # yours is current: only a higher version is news, unless the author said it replaces yours
        said = {f['fid'] for f in chain}
        later = [f for f in later if f['fid'] in said or not not_higher(f['version'], r['listed'].get('version') or r['version'])]
    current = [f for f in later if f['cat'] != OLD]
    r['next'] = max(current or later, key=lambda f: f['fid'], default=None)
    r['sure'] = bool(r['next'] and r['next']['fid'] in {f['fid'] for f in chain})
    for f in later:
        f['fit'] = file_fit(f, r)
    good = [f for f in later if f['fit'] == 'yes']
    r['best'] = max(good, key=lambda f: f['fid'], default=None)
```

**`told`**: What you fill in for a version is treated as if its author had written it with the file. So every check that reads those lines uses it too, and there's no second set of rules. [Lines 427 to 431](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L427-L431)

```python
def told(got, said):
    """The page's list of files, with what you said about a version instead of what was written. The saved list isn't changed."""
    if not said or not got:
        return got
    return dict(got, files=[dict(f, says=[line_of(said[_plain(f['version'])])]) if _plain(f['version']) in said else f for f in got['files']])
```

**`judge`**: Where Nexus keeps your file decides. The page's version and date are only a reason to look, never proof. [Lines 440 to 493](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L440-L493)

```python
def judge(r, said=None, page_said=None, files=None, yours=None):
    """Adds 'state' and 'checked' (seconds, 0 = never). said = what Nexus answered about this file, if it was asked, and
    page_said = what the mod's page said about game versions. yours = {version: the game versions you filled in for it}"""
    yours, files = yours or {}, told(files, yours)
    r['files'] = [dict(f, says=[line_of(yours[_plain(f['version'])])]) if _plain(f['version']) in yours else f for f in r.setdefault('files_read', r['files'])]
    said = said if said and said.get('fid') == r['fid'] else None
    look(r, files)
    if files and r['listed'] and files['time'] >= max(r['asked'], said['time'] if said else 0):
        cat, r['checked'], r['by'] = r['listed']['cat'], files['time'], 'us'
        r['date'] = r['listed']['date'] or r['date']
    elif said and said['time'] >= r['asked']:
        cat, r['checked'], r['by'] = said['cat'], said['time'], 'us'
        r['date'] = said.get('date') or r['date']
    else:
        cat, r['checked'], r['by'] = r['cat'], r['asked'] if r['cat'] else 0, 'mo2'
    # the answer about a file has a "mod_version" too, but that's the file's own: only the page knows the page's version
    page = page_said['version'] if page_said and page_said.get('version') and page_said['time'] >= r['asked'] else r['page_version']
    r['page'] = page
    r['higher'] = newer(page, r['version'])
    lines = [f'{v}: {line_of(t)}' for v, t in yours.items()] + list((page_said['lines'] if page_said else r['lines']) or [])
    r['by_game'] = by_game(r, lines)
    r['new_fits'], r['new_says'], r['new_builds'] = page_fit(lines, page, r['game_version'])
    n = r['next']
    if n and n['fit']:                                  # what's written about the file itself counts before the page
        r['new_fits'], r['new_says'], r['new_builds'] = n['fit'], '. '.join(n['says'])[:240], names(' '.join(n['says']))
    if n and any(d['fid'] == n['fid'] for d in r.get('failed') or ()):
        r['new_says'], r['new_builds'] = '', []         # its author was wrong about it, so don't repeat that
    r['new_mine'] = _plain((n or {}).get('version') or page) in yours
    if r['id'] == SKSE:
        r['state'] = 'skse'
    elif r['got']:
        r['state'] = 'got'
    elif cat == OLD:
        r['state'] = 'old'
    elif cat in (REMOVED, ARCHIVED):
        r['state'] = 'gone'
    elif not r['fid']:
        r['state'] = 'cant'
    elif not r['checked']:
        r['state'] = 'unchecked'
    elif r['listed'] and r['by'] == 'us' and files['time'] == r['checked']:
        r['state'] = 'old' if n and r['sure'] else 'maybe' if n else 'ok'      # no guessing from the page's version any more
    elif r['higher'] and not (r['date'] and r['page_date'] and r['page_date'] - r['date'] < 86400):
        r['state'] = 'maybe'                            # the page says more, and it changed after your file went up
    else:
        r['state'] = 'ok'
    if r['state'] == 'got' and r['got']['fits'] == 'bad' and r['best']:
        r['state'] = 'old'                              # what you downloaded doesn't work, but Nexus has one that does
    # Yours is right for your game and the newer one isn't: nothing to do. A page's word only counts if your DLL is made for
    # exactly your version, because then the author makes one file per game version.
    if r['fits'] == 'ok' and (r['got']['fits'] == 'bad' if r['state'] == 'got' else
                              r['state'] in ('old', 'maybe') and (r['builds'] or n) and r['new_fits'] == 'no' and not r['best']):
        r['state'] = 'other'
    return r
```

**`Asker`**: Asks through MO2's own Nexus connection, a few at a time, and stops by itself if Nexus stops answering. MO2 can also give a mod's whole list of files, but its code for that hands out memory that's already freed, which can crash it. [Lines 642 to 755](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py#L642-L755)

<details><summary>Show all 114 lines</summary>

```python
class Asker(QObject):
    def __init__(self, org, answers, on_step, on_end):
        super().__init__()
        self.answers, self.on_step, self.on_end = answers, on_step, on_end
        self.todo, self.out, self.done, self.total, self.bad, self.stopped = [], {}, 0, 0, 0, ''
        self.bridge = org.createNexusBridge()
        self.bridge.fileInfoAvailable.connect(self._answer)
        self.bridge.requestFailed.connect(self._failed)
        self.bridge.descriptionAvailable.connect(self._page)
        self.clock = QTimer(self)
        self.clock.setInterval(1000)
        self.clock.timeout.connect(self._tick)

    def running(self):
        return bool(self.out or self.todo)

    def start(self, rows):
        if self.running() or not rows:
            return
        self.todo, self.done, self.total, self.bad, self.stopped = list(rows), 0, len(rows), 0, ''
        engine.act('read', 'nexusmods.com', f'Asking about {len(rows)} files (only their numbers are sent)')
        self.clock.start()
        self._next()

    def stop(self, why='you'):
        self.todo, self.out, self.stopped = [], {}, why
        self._end()

    def _next(self):
        while self.todo and len(self.out) < AT_ONCE:
            r = self.todo.pop(0)
            self.out[(int(r['id']), r['fid'])] = (r, time.time())
            self.bridge.requestFileInfo(r['game'] or 'SkyrimSE', int(r['id']), r['fid'], '')
        self.on_step()
        if not self.running():
            self._end()

    def _end(self):
        if self.clock.isActive():
            self.clock.stop()
            if self.done:
                self.answers.later()
            self.on_end()

    def _take(self, mod_id, file_id):
        got = self.out.pop((int(mod_id), int(file_id)), None)
        return got[0] if got else None

    def _then_page(self, r):
        """The file is outdated, and yours is made for one game version: what does the page say about the new one?"""
        judge(r, self.answers.get(r), self.answers.page(r))
        if ask_page(r):
            self.out[(int(r['id']), 0)] = (r, time.time())
            self.bridge.requestDescription(r['game'] or 'SkyrimSE', int(r['id']), '')

    def _page(self, _game, mod_id, _user, result):
        try:
            r = self._take(mod_id, 0)
            if r is None:
                return
            res = dict(result)
            if res.get('description'):
                self.answers.put_page(r, game_lines(str(res['description'])), str(res.get('version') or ''))
            self._go_on()
        except Exception as e:
            crashlog.log('Error reading an answer from Nexus', repr(e))
            self.stop('error')

    def _answer(self, _game, mod_id, file_id, _user, result):
        try:
            r = self._take(mod_id, file_id)
            if r is None:
                return
            a = understand(result)
            if a:
                self.answers.put(r, a)
                self.done, self.bad = self.done + 1, 0
                self._then_page(r)
            else:
                self.bad += 1
            self._go_on()
        except Exception as e:
            crashlog.log('Error reading an answer from Nexus', repr(e))
            self.stop('error')

    def _failed(self, _game, mod_id, file_id, _user, code, _message):
        try:
            r = self._take(mod_id, file_id)
            if r is None:
                return
            if not int(file_id):                        # only the page's text: the answer about the file is already in
                return self._go_on()
            if int(code) in (203, 404):                 # it's not there any more
                self.answers.put(r, {'cat': REMOVED})
                self.done, self.bad = self.done + 1, 0
            else:
                self.bad += 1
            self._go_on()
        except Exception as e:
            crashlog.log('Error reading an answer from Nexus', repr(e))
            self.stop('error')

    def _tick(self):
        late = [k for k, (r, t) in self.out.items() if time.time() - t > PATIENCE]
        for k in late:
            del self.out[k]
            self.bad += 1
        if late:
            self._go_on()

    def _go_on(self):
        if self.bad >= AT_ONCE:                         # nobody's answering: not signed in, offline, or over the limit
            return self.stop('quiet')
        self._next()
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/updates.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
