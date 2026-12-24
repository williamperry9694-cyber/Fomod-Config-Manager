# How it was made: Built-in config editor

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

## What isn't certain

- The check covers how JSON and TOML are written, not whether a value makes sense to the mod. Other file types aren't checked.
- If a file was edited before the plugin first saw it, its "original" is that edited version, unless the scan found the real one in the download.

**What it's meant to do:** Let you try settings without being afraid of losing the old ones.

**What to expect:** Any version you saved here can be put back. Whether a setting does what you hoped still has to be tried in the game.

---

Code: [`editor.py`](../../fomod_config_manager/editor.py)

[← All features](README.md) · [Main page](../../README.md)
