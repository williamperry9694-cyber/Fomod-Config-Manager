# How it was made: Updates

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

## The four questions

| Question | Then it's |
|---|---|
| Is a newer file of the same thing in your downloads? | **Newer one downloaded** |
| Does Nexus list your file under Old files? | **Outdated** |
| Was it removed or archived? | **Not on Nexus** |
| Does the page have a higher version, and did it change after your file was uploaded? | **Maybe** |

Anything else is **Up to date**. The page's version is only a reason to look, never proof, which is why the last one says "Maybe". On the same list this gave 7 outdated, 1 downloaded and 7 maybes, instead of 37.

If you've looked at one and it's fine, **Leave it as it is** hides it until something newer is out.

SKSE is never called outdated: it has to match your game version exactly.

## Does it fit your game?

A newer DLL can be made for a newer game. Before you install a file from your downloads, the tab reads its DLLs and says if one fits your game version. For a file you don't have yet it can't know, so it warns you to read the page first.

## Asking Nexus

Nothing is asked until you press **Check now** or **Check this one**. It goes through Mod Organizer's own connection, so the plugin never sees your login. Only the numbers of the mod and the file are sent.

Nexus has a limit per hour. So it asks about up to 80 files each time, the ones that were checked longest ago first, and skips what was checked in the last 12 hours. If Nexus stops answering, it stops too.

## What went wrong first

- **The version numbers.** The first idea was to clean up Mod Organizer's list: leave out the ones where "newest" is lower. The user pointed out that the number itself is often wrong, so the rest couldn't be trusted either.
- **The page's date.** 59 pages had changed more than two days after the file was uploaded, but 51 of those files were still current. Authors also change a page to fix a typo.
- **The list of files.** Mod Organizer can give a plugin all files of a mod, which would show exactly what replaces yours. But its code for that hands out memory that's already been freed, which can crash it. Asking about one file at a time doesn't use that code.

## What isn't certain

- It can say that your file is outdated, but not always which file replaces it. You see that on the page.
- An author who leaves the old file under Main files makes it look current. The "Maybe" is there for that.
- It doesn't download or install anything.
