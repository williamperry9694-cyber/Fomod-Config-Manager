# How it was made: Paths: every folder in one place

**In short:** Mod Organizer is asked for its folders, instead of guessing where they are.

## The idea

Everyone's setup is different: portable or not, downloads on another drive, several instances. A plugin that assumes a certain layout works for its author and breaks for others.

## Asking instead of guessing

Mod Organizer tells plugins where its folders are: the instance, mods, downloads, overwrite, profile and game. The tab shows those answers with an **Open** button. They're read-only here, because they belong to Mod Organizer.

The plugin's own things can be changed: where it keeps its files, the history file, and which 7-Zip, BodySlide and text editor it uses. An empty box means automatic, and shows what was found.

![The Paths tab: Mod Organizer's folders at the top, the plugin's own below](../images/paths.png)

## Moving the files

If you pick another folder, the plugin offers to move what it has. If a file with the same name is already there, it isn't overwritten. Both stay where they are, and you're told.

## What went wrong first

The first idea was one folder per instance, inside that instance. It sounded tidy, but it was undone the same day: with several instances, each would have to read every download again. Now they share one folder, and only the parts that belong to one instance carry its name.

![First a folder for each instance, now one shared folder](../images/making/paths-shared.png)

*Mock-up. Three instances are only an example.*

The plugin has also had two other names. Files from under the old names are moved over once, so nobody lost their history.

## What isn't certain

- Mod Organizer's own folders are as sure as its answer. 7-Zip and BodySlide are looked for in the usual places, so an unusual one may not be found.
- Several instances sharing one folder is the default. It was built for one setup with five instances.

**What it's meant to do:** Work with any folder layout, without you having to set anything up.

**What to expect:** Most people never need this tab. If a tool isn't found, point to it here once.

---

Code: [`__init__.py`](../../fomod_config_manager/__init__.py)

[← All features](README.md) · [Main page](../../README.md)
