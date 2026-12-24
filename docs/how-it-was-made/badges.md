# How it was made: Badges, filter and the F button

<!-- navigator -->

| ← [Form converter (experimental)](../form-converter.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [The window: columns, tooltips and settings](window.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [The badge and the filter](#the-badge-and-the-filter) · [Clicking a badge](#clicking-a-badge) · [A new face](#a-new-face) · [Being a good guest](#being-a-good-guest) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** **Badges, filter and the F button** (you are here) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** two icons in Mod Organizer's own mod list, made clickable.

## The idea

Andyg65 suggested it: you should see which mods came from a FOMOD without opening another window, and be able to filter for them.

## The badge and the filter

Mod Organizer lets plugins add their own kinds of content to the **Content** column. That's normally used for things like "has textures" or "has scripts". The plugin adds two: **FOMOD** (the F) and **File Edited** (the blue pencil). Each one comes with a filter, so that part was free.

A mod counts as a FOMOD if its choices are saved, or if the scan found that its download is one. That's why mods from before you had this plugin are included.

**The tricky part:** Mod Organizer asks "what's in this list of files?" and doesn't always say which mod it belongs to. If so, the plugin compares the names at the top of the list with your mod folders, and only answers if exactly one fits.

![Turning on the Content column, and the orange F in the mod list](../images/fomod-badge-steps.png)

## Clicking a badge

Mod Organizer has no way for plugins to react to a click on an icon, and doesn't say where it drew them. The icons also shrink when the column is narrow.

So the plugin finds the badge **by its colour**. It draws that one cell again, out of sight, and looks for the green F or the blue pencil. Then it knows if your click was on the badge or next to it.

That led to its own bug. The first F was orange, and some themes make the selected row orange too. So the cell is drawn as if it's *not* selected:

![On an orange selected row everything matches. Drawn unselected, only the F does](../images/making/badge-colour.png)

*Mock-up. The F is the real icon, and the green marks come from the real colour check. The two grey icons and the row colour are stand-ins.*

**The new F needed one more step.** Mod Organizer colours whole rows green or red when mods conflict, and now the F is green and its frame is red. So the plugin looks at the row's own colour first, and only counts what stands out from it:

![An ordinary, a green and an orange row. The F is found on all three](../images/making/badge-any-row.png)

*Mock-up. The icon and the colour check are the real ones, the rows are drawn.*

## A new face

The first icon was a plain white F on an orange tile, made to be readable at 16 pixels. It did that, but it could have been anybody's. In one evening it turned into something that fits the game better:

![Eight steps, from the plain orange F to the rose vine](../images/making/icon-drafts.png)

Every step was tried at its real size before it counted, because most ideas look good when they're large. Thin vines disappear at 16 pixels, and so does a rose with twenty petals. That's why there are two:

- **The detailed one** is for the top bar, Nexus and GitHub. The button's picture is drawn slightly larger than Mod Organizer asks for, because a square icon looks small in its wide buttons.
- **The simple one** is for the mod list and other tiny places: thicker lines, fewer curls, and a plain frame.

The letter is based on Great Vibes, a typeface with an open licence. The vines, leaves and rose were drawn for this icon.

## Being a good guest

Neither the button on the top bar nor the click is an official feature. So:

- if a part it needs isn't there, it does nothing
- if clicking ever causes an error, it's switched off until the next start
- none of Mod Organizer's files are changed
- each can be turned off in the Settings tab

It still went wrong once, in a build that was never released. Making the button slightly larger took one extra line, and because of that line Python took the button for something nobody used anymore. It emptied the function behind it while Mod Organizer still showed the button, and the next click closed Mod Organizer. The crash file led to the exact spot. Now the plugin holds on to the button itself, and there's a test that clicks it 30 times with a memory clean-up before and after each click.

<!-- timeline -->

## Timeline

8 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;23,&nbsp;10:16](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7fc8be2) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | The orange F in Mod Organizer's mod list, with a filter | Suggested by Andyg65 |
| [Dec&nbsp;23,&nbsp;14:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/da29a76) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | An F button on the top bar. Clicking a mod's F opens the window at that mod | The Tools menu was a long way to go |
| [Dec&nbsp;23,&nbsp;14:04](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2cca89f) | 🟠&nbsp;Fix | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Clicking the F works with orange themes | The plugin looks for orange, and the selected row was orange too |
| [Dec&nbsp;23,&nbsp;14:12](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b2e1862) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | The blue pencil for mods with edited config files | The same idea, for your own changes |
| [Dec&nbsp;23,&nbsp;21:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/72f6edf) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A new icon: the F is a green rose vine in a red and black frame. A detailed one for large sizes, a simple one for small | The plain orange F could have been anybody's |
| [Dec&nbsp;23,&nbsp;21:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/72f6edf) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Badges can be clicked on coloured rows | Mod Organizer colours rows when mods conflict, and the icon could get lost in it |
| [Dec&nbsp;23,&nbsp;21:59](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/5f2392a) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The top bar button shows the detailed icon, slightly larger | A square icon looked smaller than its neighbours |
| [Dec&nbsp;23,&nbsp;22:06](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/d40b3c4) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Clicking the top bar button could crash Mod Organizer | Came with the larger button: Python cleaned up the function behind it |

<!-- /timeline -->

## What isn't certain

- Clicking a badge relies on how Mod Organizer looks today. It was tried on version 2.5.2, and a later version could break it.
- It looks for a colour, so a theme with similar green or blue icons could confuse it. On a green row with very narrow columns (icons under about 9 pixels) the F can't always be clicked.
- If two mods have the very same files at the top, it may not know which is which, and shows no badge.

**What it's meant to do:** Show at a glance which mods are FOMODs or have your edits, and get you there in one click.

**What to expect:** The badges and filters should work on Mod Organizer 2.5 and up. If a click does nothing, everything can still be reached through the window.

---

Code: [`content.py`](../../fomod_config_manager/content.py) · [`entry.py`](../../fomod_config_manager/entry.py)

[← All features](README.md) · [Main page](../../README.md)
