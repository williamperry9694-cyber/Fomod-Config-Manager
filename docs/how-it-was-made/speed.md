# How it was made: Doesn't slow MO2 down

**In short:** read things once, in the background, and remember them.

## The idea

The plugin wants to know what's in every mod and every installer. With hundreds of mods that's a lot of files, and Mod Organizer should never freeze because of it.

## In the background

A scan starts by asking Mod Organizer for your mod and plugin list. That has to happen in the main program, and it's quick. The slow part, reading files, runs next to it. When it's done, the window is updated. Until then you see the last results, which are saved between starts.

![Mod Organizer only does the two short parts, the rest runs next to it](../images/making/speed-lanes.png)

*Mock-up. The lengths are not measured. They only show what waits for what.*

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

## What went wrong first

The installer used to stall when you changed pages. The cause wasn't the reading: each coloured tag had a style of its own, and the window had to work them all out again. With one shared style, the stall was gone.

## What isn't certain

- There are no measured times on this page. How fast a scan is depends on your drive, your mods and your downloads.
- The first scan reads everything, so it's slower than the ones after it.

**What it's meant to do:** Never make Mod Organizer wait for this plugin.

**What to expect:** The window opens with the last results, and new ones follow. You may notice the drive being busy during the first scan or a full rescan.

---

Code: [`engine.py`](../../fomod_config_manager/engine.py) · [`__init__.py`](../../fomod_config_manager/__init__.py)

[← All features](README.md) · [Main page](../../README.md)
