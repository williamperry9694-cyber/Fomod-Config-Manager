# How it was made: Storage: nothing hidden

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

## What isn't certain

- The list shows what this plugin does. It can't see what Mod Organizer or your tools do to the same files.
- Reading many files at once is one line, not one line for each file.

**What it's meant to do:** Let you see and clear everything the plugin does and keeps.

**What to expect:** You can look up what was written and when, and clear it without touching a mod. Cleared files go to the recycle bin. Single entries, like a tag or an installer choice, are removed for good, and the window says so.

---

Code: [`memory.py`](../../fomod_config_manager/memory.py) · [`engine.py`](../../fomod_config_manager/engine.py) · [`crashlog.py`](../../fomod_config_manager/crashlog.py)

[← All features](README.md) · [Main page](../../README.md)
