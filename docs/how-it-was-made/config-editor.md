# How it was made: Built-in config editor

<!-- navigator -->

| ← [Config files and Current projects](config-files.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Paths: every folder in one place](paths.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Every version is an ordinary file](#every-version-is-an-ordinary-file) · [Saving safely](#saving-safely) · [Show original](#show-original) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · **Built-in config editor** (you are here) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** a small editor that never saves without keeping what was there before.

## The idea

Editing a setting is easy. Getting back to how it was, two weeks later, isn't. So the editor was built around its history, not the other way round.

![The editor: original, yours, and history](../images/config-editor.png)

*The finished editor, with two changed lines.*

## Every version is an ordinary file

Before the first save, the original is copied. Every save after that adds another version. They're plain files with a date as their name, in a folder called `Config Changes`:

```
Config Changes\<mod>\<file>\
    2026-12-23 14-05-10.ini        an older version
    2026-12-23 14-20-31.ini        a newer one
    your copy - Instance 1.ini     your latest version
```

You can open them with any program, even without the plugin. If you delete one by hand, it leaves the history. Put it back, and it's listed again. The folder *is* the history, so the two can't disagree.

## Saving safely

- **JSON and TOML are checked before saving,** because one missing comma can make a mod ignore the whole file.
- **The file's text encoding and line endings are kept.** Some mods can't read a file if those change.
- **Restoring is a save too,** so you can undo it.

## Show original

The original is on the left, yours is in the middle, and the history is on the right. The changes show up in the original as you type.

- **Where the texts differ** is worked out with a standard line comparison. The parts at the top and bottom that are the same are skipped first, so typing stays quick in long files.
- **Your new value is written behind the old line,** so you see both without comparing two places.
- **The panes scroll together,** also when you added or removed lines.

![First yours, original, history. Now original, yours, history](../images/making/editor-layout.png)

*Mock-up. Drawn from the two real versions of the window, with a made-up file.*

Yours was on the left at first. Having it in the middle makes the order natural: before, now, history.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. From the next update on, the same notes are in the code too, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Every version is an ordinary file](#every-version-is-an-ordinary-file) | [`Backups`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/editor.py#L139-L289)<br><sub>editor.py</sub> | The history of one file: ordinary files with a date as their name. The folder is the history. |
| [Saving safely](#saving-safely) | [`write_text`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/editor.py#L27-L32)<br><sub>editor.py</sub> | Writes the file with the same encoding and line endings it had. Some mods need that. |
|  | [`validate`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/editor.py#L35-L49)<br><sub>editor.py</sub> | Checks JSON and TOML before saving. One missing comma can make a mod ignore the whole file. |
|  | [`EditorDialog.save`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/editor.py#L763-L795)<br><sub>editor.py</sub> | Keeps the version from before, then saves. |
|  | [`EditorDialog._restore`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/editor.py#L865-L883)<br><sub>editor.py</sub> | Going back to an old version is a save too, so you can undo that as well. |
| [Show original](#show-original) | [`line_changes`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/editor.py#L375-L389)<br><sub>editor.py</sub> | Finds which lines differ. Equal parts at the top and bottom are skipped, so typing stays quick. |
|  | [`OriginalView`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/editor.py#L406-L431)<br><sub>editor.py</sub> | The original, with your new value written behind each line you changed. |

<!-- /code -->

<!-- timeline -->

## Timeline

4 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;22,&nbsp;15:20 | 🟢&nbsp;New | [2.0](TIMELINE.md#20-its-own-installer) | An editor that backs up before every save, with history and compare | Editing is easy, getting back isn't |
| [Dec&nbsp;23,&nbsp;17:00](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/4add82f?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | The history is an ordinary folder, "Config Changes". A trash can deletes one version | So the folder and the list can't disagree |
| [Dec&nbsp;23,&nbsp;17:14](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/f9426af?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Show original, with your changes shown in it as you type | So you see what you replaced without looking it up |
| [Dec&nbsp;23,&nbsp;17:28](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/f525ff0?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Yours moves to the middle: original, yours, history | It follows the order in which things happened |

<!-- /timeline -->

## What isn't certain

- The check covers how JSON and TOML are written, not whether a value makes sense to the mod. Other file types aren't checked.
- If a file was edited before the plugin first saw it, its "original" is that edited version, unless the scan found the real one in the download.

**What it's meant to do:** Let you try settings without being afraid of losing the old ones.

**What to expect:** Any version you saved here can be put back. Whether a setting does what you hoped still has to be tried in the game.

---

Code: [`editor.py`](../../fomod_config_manager/editor.py)

[← All features](README.md) · [Main page](../../README.md)
