# How it was made: Badges, filter and the F button

<!-- navigator -->

| ← [Form converter (experimental)](../form-converter.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [The window: columns, tooltips and settings](window.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [The badge and the filter](#the-badge-and-the-filter) · [Clicking a badge](#clicking-a-badge) · [A new face](#a-new-face) · [Being a good guest](#being-a-good-guest) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** **Badges, filter and the F button** (you are here) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** two icons in Mod Organizer's own mod list, made clickable.

> **Coming with the next update:** the green rose vine F, and everything about it on this page. Version 2.2 has the orange F.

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

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. From the next update on, the same notes are in the code too, above each part.

| Section | Code | What happens there |
|---|---|---|
| [The badge and the filter](#the-badge-and-the-filter) | [`FomodContent._mod_of`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/content.py#L78-L91)<br><sub>content.py</sub> | MO2 doesn't say which mod it's asking about, so it's worked out from the names at the top of the file list. |
|  | [`register`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/content.py#L112-L128)<br><sub>content.py</sub> | Adds the F and the pencil to MO2's Content column. The filters come with them. |
| [Clicking a badge](#clicking-a-badge) | [`_badge_span`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/entry.py#L49-L69)<br><sub>entry.py</sub> | Finds the badge by its colour, because MO2 doesn't say where it drew it. |
|  | [`_BadgeClick._plain_cell`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/entry.py#L134-L152)<br><sub>entry.py</sub> | Draws the cell again, out of sight and not selected. A selected row can have the badge's own colour. |
| [A new face](#a-new-face) | `icon` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>entry.py</sub> | Two versions of the icon: the simple one stays readable where the detailed one can't. |
|  | `_enlarge` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>entry.py</sub> | A square icon looks small in MO2's wide buttons, so it gets a little extra. |
| [Being a good guest](#being-a-good-guest) | [`show_button`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/entry.py#L23-L46)<br><sub>entry.py</sub> | Puts the F button on MO2's top bar. If the bar isn't found, nothing happens. |
|  | [`_BadgeClick.eventFilter`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/entry.py#L154-L186)<br><sub>entry.py</sub> | Watches for clicks on a badge. If this ever fails, it switches itself off until the next start. |

<!-- /code -->

<!-- timeline -->

## Timeline

8 changes, oldest first. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;23,&nbsp;10:16](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7fc8be2?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | The orange F in Mod Organizer's mod list, with a filter | Suggested by Andyg65 |
| [Dec&nbsp;23,&nbsp;14:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/da29a76?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | An F button on the top bar. Clicking a mod's F opens the window at that mod | The Tools menu was a long way to go |
| [Dec&nbsp;23,&nbsp;14:04](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2cca89f) | 🟠&nbsp;Fix | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Clicking the F works with orange themes | The plugin looks for orange, and the selected row was orange too |
| [Dec&nbsp;23,&nbsp;14:12](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b2e1862?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | The blue pencil for mods with edited config files | The same idea, for your own changes |
| Dec&nbsp;23,&nbsp;21:54 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A new icon: the F is a green rose vine in a red and black frame. A detailed one for large sizes, a simple one for small | The plain orange F could have been anybody's |
| Dec&nbsp;23,&nbsp;21:54 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Badges can be clicked on coloured rows | Mod Organizer colours rows when mods conflict, and the icon could get lost in it |
| Dec&nbsp;23,&nbsp;21:59 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The top bar button shows the detailed icon, slightly larger | A square icon looked smaller than its neighbours |
| Dec&nbsp;23,&nbsp;22:06 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Clicking the top bar button could crash Mod Organizer | Came with the larger button: Python cleaned up the function behind it |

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
