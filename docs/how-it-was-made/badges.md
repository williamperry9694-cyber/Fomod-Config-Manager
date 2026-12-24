# How it was made: Badges, filter and the F button

**In short:** two icons in Mod Organizer's own mod list, made clickable.

## The idea

Andyg65 suggested it: you should see which mods came from a FOMOD without opening another window, and be able to filter for them.

## The badge and the filter

Mod Organizer lets plugins add their own kinds of content to the **Content** column. That's normally used for things like "has textures" or "has scripts". The plugin adds two: **FOMOD** (the orange F) and **File Edited** (the blue pencil). Each one comes with a filter, so that part was free.

A mod counts as a FOMOD if its choices are saved, or if the scan found that its download is one. That's why mods from before you had this plugin are included.

**The tricky part:** Mod Organizer asks "what's in this list of files?" and doesn't always say which mod it belongs to. If so, the plugin compares the names at the top of the list with your mod folders, and only answers if exactly one fits.

![Turning on the Content column, and the orange F in the mod list](../images/fomod-badge-steps.png)

## Clicking a badge

Mod Organizer has no way for plugins to react to a click on an icon, and doesn't say where it drew them. The icons also shrink when the column is narrow.

So the plugin finds the badge **by its colour**. It draws that one cell again, out of sight, and looks for the orange or blue part. Then it knows if your click was on the badge or next to it.

That led to its own bug: some themes make the selected row orange too. So the cell is drawn as if it's *not* selected.

![On an orange selected row everything matches. Drawn unselected, only the F does](../images/making/badge-colour.png)

## Being a good guest

Neither the button on the top bar nor the click is an official feature. So:

- if a part it needs isn't there, it does nothing
- if clicking ever causes an error, it's switched off until the next start
- none of Mod Organizer's files are changed
- each can be turned off in the Settings tab

---

Code: [`content.py`](../../fomod_config_manager/content.py) · [`entry.py`](../../fomod_config_manager/entry.py)

[← All features](README.md) · [Main page](../../README.md)
