# How it was made: Paths: every folder in one place

<!-- navigator -->

| ← [Built-in config editor](config-editor.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Mod checks](mod-checks.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Asking instead of guessing](#asking-instead-of-guessing) · [Moving the files](#moving-the-files) · [What went wrong first](#what-went-wrong-first) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · **Paths: every folder in one place** (you are here)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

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

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. From the next update on, the same notes are in the code too, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Asking instead of guessing](#asking-instead-of-guessing) | [`PatchWatch.mo2_paths`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L510-L529)<br><sub>__init__.py</sub> | Asks MO2 where its folders are, so any setup works. |
| [Moving the files](#moving-the-files) | [`PatchWatch.set_paths`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L607-L654)<br><sub>__init__.py</sub> | Moves the plugin's files to another folder. A file that's already there is never overwritten. |
| [What went wrong first](#what-went-wrong-first) | [`PatchWatch._migrate`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L191-L247)<br><sub>__init__.py</sub> | The plugin had other names before. This moves the files from under those names, once. |

<!-- /code -->

<!-- timeline -->

## Timeline

3 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;22,&nbsp;17:46](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2f996af?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | Folders come from Mod Organizer. The plugin's own files go in a folder inside each instance | Guessing a folder layout only works for the person who wrote it |
| [Dec&nbsp;22,&nbsp;17:55](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/8fd02c4?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | The Paths tab: every folder in one place, and you can change the plugin's own | So you can see what it uses, and fix it |
| [Dec&nbsp;22,&nbsp;17:55](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/8fd02c4?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | ⚪&nbsp;Undone | [2.1](TIMELINE.md#21-getting-the-tags-right) | The folder inside each instance, after nine minutes. All instances share one again | Otherwise each one keeps its own copy of the same information |

<!-- /timeline -->

## What isn't certain

- Mod Organizer's own folders are as sure as its answer. 7-Zip and BodySlide are looked for in the usual places, so an unusual one may not be found.
- Several instances sharing one folder is the default. It was built for one setup with five instances.

**What it's meant to do:** Work with any folder layout, without you having to set anything up.

**What to expect:** Most people never need this tab. If a tool isn't found, point to it here once.

---

Code: [`__init__.py`](../../fomod_config_manager/__init__.py)

[← All features](README.md) · [Main page](../../README.md)
