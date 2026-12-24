# How it was made: The window: columns, tooltips and settings

<!-- navigator -->

| ← [Badges, filter and the F button](badges.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Doesn't slow MO2 down](speed.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Dragging a column](#dragging-a-column) · [Hiding a column](#hiding-a-column) · [Tooltips](#tooltips) · [The Settings tab](#the-settings-tab) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · **The window: columns, tooltips and settings** (you are here) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** small things that you only notice when they're wrong, and that you meet on every tab.

## The idea

The tabs show long lists. On one real mod list that was about 60 FOMODs, 1,900 patch options and 400 config files. If you can't read a name without dragging something first, the rest doesn't matter much.

## Dragging a column

This took five builds, because "share the space" can mean many things:

1. An edge only traded space with the column next to it. Once that one was as narrow as it could get, the edge stopped.
2. Every column to the right gave a little. Better, but columns you didn't touch moved too.
3. Only the side you drag towards gives way, and no column gets narrower than its own name.
4. The edge now follows the mouse exactly. Before that, each step was worked out from the last one, so small differences added up while you were dragging.
5. The columns push each other from the far end, one after another. The one next to your mouse shrinks last, because that's probably the one you're reading.

## Hiding a column

Right-click a column's name to hide it. The risk is that you forget about it, so a yellow dot stays where it was. Hover over it to see what's hidden, and click it to bring it back.

## Tooltips

Every column name and button says what it does when you hover over it. Long tooltips used to be one line that ran off the screen, so they wrap now.

## The Settings tab

Mod Organizer has a place for plugin settings, but it only shows names and values. The Settings tab has the same switches, with a sentence about what each one does.

**The window can open by itself** when a patch is needed or a check found something. A window that just appears is annoying if you don't know why, so a line at the top says which mod it's about. You can turn it off.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. From the next update on, the same notes are in the code too, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Dragging a column](#dragging-a-column) | [`_col_moved`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L2119-L2156)<br><sub>__init__.py</sub> | Moves a column edge with the mouse. The columns give way from the far end, so the one you're reading shrinks last. |
| [Hiding a column](#hiding-a-column) | [`HiddenDots`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L2285-L2339)<br><sub>__init__.py</sub> | A yellow dot where a column is hidden, so you don't forget about it. |
| [Tooltips](#tooltips) | [`_TipWrap`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L371-L392)<br><sub>installer.py</sub> | Long tooltips would run off the screen as one line. This wraps them, only in this plugin's windows. |
| [The Settings tab](#the-settings-tab) | [`PatchWatchDialog.show_why`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L4262-L4267)<br><sub>__init__.py</sub> | When the window opens by itself, this line at the top says why. |
|  | [`PatchWatchDialog._build_settings`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L4293-L4359)<br><sub>__init__.py</sub> | The same switches as in MO2's own settings, each with a sentence that says what it does. |

<!-- /code -->

<!-- timeline -->

## Timeline

7 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;22,&nbsp;16:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7ba5746?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.0](TIMELINE.md#20-its-own-installer) | Two panes on every tab, favourites, and a tooltip on every button | So every tab works the same way |
| [Dec&nbsp;22,&nbsp;20:40](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b058e2a) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | Dragging a column shares the space between the others | Before, only the next one gave way, and then the edge got stuck |
| [Dec&nbsp;22,&nbsp;20:46](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7be4922) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | Only the side you drag towards gives way. Every column name has a tooltip |  |
| [Dec&nbsp;22,&nbsp;20:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/ab04606) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | The edge follows the mouse exactly | Each step started from the last one, so small differences added up |
| [Dec&nbsp;23,&nbsp;12:15](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c5bfae1?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | The Settings tab, and a line that says why the window opened by itself | A window that just appears should explain itself |
| [Dec&nbsp;23,&nbsp;13:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/5f56fa6?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Columns push each other from the far end | So the one next to your mouse shrinks last |
| [Dec&nbsp;23,&nbsp;14:22](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7dc98f5?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Hide columns. A dot marks where one is hidden | Not everyone needs every column, and a hidden one shouldn't be lost |

<!-- /timeline -->

## What isn't certain

- How it looks depends on your Mod Organizer theme. Not every theme was tried.
- Very narrow windows can still cut off long texts.

**What it's meant to do:** Let you read what you need, without fighting the window.

**What to expect:** Your column widths and hidden columns are remembered. If a column seems to be missing, look for the yellow dot.

---

Code: [`__init__.py`](../../fomod_config_manager/__init__.py)

[← All features](README.md) · [Main page](../../README.md)
