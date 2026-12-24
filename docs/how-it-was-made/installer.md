# How it was made: The installer

**In short:** it's a FOMOD installer written from scratch, which knows what you have, what you picked last time, and what each option is for.

## The idea

You install a patch hub, pick the patches for the mods you have, and move on. Fifty mods later you install it again, and every tick is gone. The installer already asks all the questions, so it should also remember the answers, and point at the options that matter for your list.

![The installer: page dots, a key of all tags, and what the selected option needs](../images/installer.png)

*The finished installer. The page dots, the tags and the "Needs" list all come from the steps below.*

## Reading the installer

A FOMOD is a script (`ModuleConfig.xml`) inside the download. It lists pages, groups and options, which files each option installs, and conditions like "only if this plugin is active".

The first building block was a reader for that format, made from its public description. It can answer three questions for any set of ticks:

1. Which pages are visible?
2. Which options are required, recommended or not usable?
3. Which files get installed, and which one wins if two options bring the same file?

It works without Mod Organizer or a window, so it can be tested on its own.

## Remembering your choices

After an install, your choices are saved in the mod's own `meta.ini`. They stay with the mod if you move or copy it. When you install it again, they're looked up in this order:

1. **The saved choices.**
2. **FOMOD Plus's saved choices,** if you used it before. Only its saved data is read, none of its code is used.
3. **The files you have.** For every option: are all of its files in the mod? If so, it was probably picked.

The third one has a catch: two options can install files with the same names. Then the contents are compared (see [Preferences](preferences.md)). If that doesn't settle it either, the installer says it can't tell instead of guessing.

![Saved choices, then FOMOD Plus, then your files](../images/making/installer-memory.png)

*Mock-up. The mod and its options are made up, and the files are shortened. The order of the three steps is real.*

## Giving every option a tag

Roughly, these are the questions it asks:

| Question | Tag |
|---|---|
| Did you set a tag yourself? | Yours wins |
| Is it a patch for another mod, and you have that mod? | **Needs patch**, or **Patch ✓** once it's installed |
| ...but another version is ticked in a pick-one group? | **Other one picked** |
| ...but something you ticked already brings it? | **Covered** |
| ...but the author says it's old, or only for some setups? | **Read first** |
| Is it a patch for a mod you don't have? | **Not needed yet**, or **Not needed** if it's ticked |
| Is it made for another game version? | **Wrong version** |
| Is it about how things look? | **Look** |
| Anything else | Language, Version, Setting, Extra... |

How it decides what counts as a real patch is on the [FOMODs tab page](fomods-tab.md#what-counts-as-a-patch). The page dots add up the tags on each page: gold if something needs you, purple if something can be unticked, and so on.

## What went wrong first

![A made-up page: at first almost everything said Needs patch, now only the real patch does](../images/making/installer-tags.png)

*Mock-up. A made-up installer that puts several real mistakes on one page. An early version didn't show exactly this.*

- **It called too much a patch.** Outfits, standalone versions and a mod's own extras all showed as "Needs patch". The rules were tightened, and checked against 62 real installers.
- **"Install Everything" confused it.** That option installs every patch without ticking any, so all of them showed as missing. Now it also looks at which files are there, and at which pages your pick hides. darkphoenixff4 reported it.
- **Flipping pages was slow.** Every tag had its own style, and hovering read files from the disk. Now a window has one shared style, and the file lists are read once in the background.
- **It blocked options.** If an installer marks an option as not usable, most installers won't let you tick it. The author can't know every setup, so here you can pick it anyway. You're told why it was marked, and the choice is remembered.

![The summary page before Install, with what changed since last time](../images/installer-summary.png)

*The summary page: the same rules, run once more, show what will change before you install.*

## If it fails

If an installer can't be read, you get the error and can use Mod Organizer's own installer instead.

## What isn't certain

- The tags are the plugin's best reading. FOMODs don't say "this is a patch", so some tags will be wrong.
- Choices worked out from your files can be wrong if two options look alike. Saved choices don't have this problem.
- It was tried on the installers of one real mod list. An unusual installer can still behave differently.

**What it's meant to do:** Remember what you picked, and point at the options that matter for your mods.

**What to expect:** Last time's choices are filled in, and most tags are right. When a tag or a choice looks odd, trust the author's description, and right-click the tag to fix it.

---

Code: [`fomod.py`](../../fomod_config_manager/fomod.py) · [`installer.py`](../../fomod_config_manager/installer.py) · [`engine.py`](../../fomod_config_manager/engine.py)

[← All features](README.md) · [Main page](../../README.md)
