# How it was made: The window: columns, tooltips and settings

<!-- navigator -->

| ← [Badges, filter and the F button](badges.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Doesn't slow MO2 down](speed.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [The new look](#the-new-look) · [Without a theme](#without-a-theme) · [Minimize and maximize](#minimize-and-maximize) · [The arrow keys](#the-arrow-keys) · [Dragging a column](#dragging-a-column) · [Hiding a column](#hiding-a-column) · [Tooltips](#tooltips) · [The experimental pages](#the-experimental-pages) · [Right-click](#right-click) · [Shift and drag](#shift-and-drag) · [Marking with the keys](#marking-with-the-keys) · [The last page](#the-last-page) · [The Settings tab](#the-settings-tab) · [Author support](#author-support) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · **The window: columns, tooltips and settings** (you are here) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** small things that you only notice when they're wrong, and that you meet on every tab.

## The idea

The tabs show long lists. On one real mod list that was about 60 FOMODs, 1,900 patch options and 400 config files. If you can't read a name without dragging something first, the rest doesn't matter much.

## The new look

The window had twelve tabs in one row, and the row was full. So the tabs became a menu on the left: the eight you work in on top, and Memory and Backups, Storage, Paths, History and Settings small at the bottom. The numbers that used to be in the tabs' names are on the right of the menu, and they're yellow when something needs you.

The pages change one at a time, so that each one can be tried before the next. **Updates** was first:

- One colored button per page: the one you most likely came for.
- The list says what to do ("Update", "Ready to install", "Have a look") instead of only what's wrong.
- The button next to a mod does what makes sense for that mod: install the file you already downloaded, or open the right file on Nexus.
- The long explanation at the top is now a tooltip on the title.

The colors come from your Mod Organizer theme: the menu uses the color that theme gives to a selected line.

One thing went wrong on the way. Qt doesn't count how high wrapped text gets, so in a small window two texts were drawn over each other. Now the height is worked out first, and the side scrolls if it doesn't fit.

## Without a theme

In four lists, a line you selected turned white, with white text on it. It only happened if Mod Organizer has no theme, or one that doesn't say how a selected line looks. Everything was tested with themes that do. subirs found it, and also why: as soon as a style sheet says anything about a selected line, Qt leaves its own color out. Those lists only asked for more room between the lines.

Now they always say the colors too: the main color of your theme, the same one the menu has. If you switch themes while the window is open, they change with it. The headings on the Updates page were too dark for a light theme, and that's fixed as well.

## Minimize and maximize

The window has the normal three buttons now: minimize, maximize and close. **F11** makes it fill the whole screen, without a title bar, and F11 again brings it back. If it was maximized when you closed it, it opens maximized the next time.

It used to have only a close button, because it belongs to Mod Organizer's window. It still does, so it stays on top of Mod Organizer and closes with it. If you minimize Mod Organizer, this window goes with it.

Minimized, it needs its own button on the taskbar. Windows doesn't give one to a window that belongs to another, so the plugin asks for it.

Trying it out at full size showed an old mistake: once the window had been narrow, the columns with tags stayed narrow, also after making it bigger. "Needs patch" was cut off to "eds pat". Now they get their room back first, unless you dragged the columns yourself.

## The arrow keys

Up and down go through the list you clicked last. A button that you click keeps the keyboard, so after you had opened a page, up and down went to the next button in the menu. That opened another page each time.

Now they go to the page itself. Every page remembers the part you used last: a list, or a text to scroll. If you haven't clicked in it yet, it starts with the first list. It works from the search field too: type something, then press down. The plugin's other windows with a list do the same.

## Dragging a column

This took six builds, because "share the space" can mean many things:

1. An edge only traded space with the column next to it. Once that one was as narrow as it could get, the edge stopped.
2. Every column to the right gave a little. Better, but columns you didn't touch moved too.
3. Only the side you drag towards gives way, and no column gets narrower than its own name.
4. The edge now follows the mouse exactly. Before that, each step was worked out from the last one, so small differences added up while you were dragging.
5. The columns push each other from the far end, one after another. The one next to your mouse shrinks last, because that's probably the one you're reading.
6. An edge could still get stuck on its way to the left. Qt never lets the dragged column get smaller than 30 pixels, and then stops reporting, even when the columns before it have room. Now the plugin follows the mouse itself.

## Hiding a column

Right-click a column's name to hide it. The risk is that you forget about it, so a yellow dot stays where it was. Hover over it to see what's hidden, and click it to bring it back.

## Tooltips

Every column name and button says what it does when you hover over it. Long tooltips used to be one line that ran off the screen, so they wrap now.

**Tags have small ones.** The first version had the tag's name, what it means and what a click does. That covered the text behind it, and the name was already on the tag. Now it's only the meaning, in small text. The mouse turns into a hand if you can click the tag.

## The experimental pages

The form 43 converter and the FOMOD maker have their own part of the menu, with a line above it, and they're a bit further in. One heading says that they're experimental, instead of the same small word under each of them.

## Right-click

A right-click used to open the same menu everywhere. Now it depends on what's under the mouse: a mod, a plugin, a config file, an option, a label, or an empty spot. It only shows what you can do with that one thing, and for several selected mods, what you can do with all of them.

A right-click on a tag is only about that tag. On **Needs patch** you can install the patch, ignore it, or say that the tag is wrong. That used to open a list of 17 tags every time. The list is still there, but one step further, because most people only need the first two or three answers.

Preferences, Mod checks and Updates have buttons for the selected line. A right-click there shows the same ones, so there's nothing extra to learn.

## Shift and drag

Hold Shift and drag over a list, and every line you pass is selected. It works in all the lists of the plugin's own windows. Go back, and the last ones are let go again. With Ctrl too, it's added to what was already selected.

**While Shift is held, a click only selects.** Nothing opens, no tag works as a button, and no plugin is moved in the load order. Without that, selecting ten plugins could turn one off by accident.

**It only works while Shift is held.** Lists like these normally also select when you drag without it, and that's turned off, so a slip of the mouse doesn't select anything. Let go of Shift while dragging, and it stops at that line.

## Marking with the keys

| Key | What it does |
|---|---|
| Shift | Marks the line you're on. Again: takes the mark away |
| Up, down | Move on. Marked lines stay marked |
| Shift + up or down | Marks one line after the other. Back lets them go again |
| Esc | Lets all marks go |

Marking a line doesn't open or change anything. A dashed outline shows the line you're on, because otherwise you couldn't find it between the marked ones. A right-click on a marked line is for all of them.

**Without a mark, the arrow keys work as usual.** They only keep your selection once you've marked something. A click on another line also ends it.

**The mark comes when you let go of Shift.** While you hold it, it could still become a Shift+click. Headings, and the files under a mod, are skipped.

**The tags on the left** of Mods and Config files work the same way: a click shows only that tag, and another click on it shows everything again. Ctrl or Shift adds a tag, to see what has both. Before, every click added one, so going from one tag to the next nearly always left you with an empty list.

Headings are skipped, and so are lines of another kind. If a mod is open and shows its files, dragging over it selects mods, not the files in between. The page hears about the new selection when you let go, so nothing is loaded for every line you pass.

A right-click on the selected lines then works for all of them: turn mods on or off, ignore options or give them a tag, lock plugins, label files, leave updates as they are, or add mods to your favourites.

## The last page

The window opens on the page you were on last, also after Mod Organizer was closed. Before, it always started on FOMODs. Every instance has its own last page.

Sometimes the window opens by itself, to tell you about a missing patch or a problem. It shows the page that's about that. But that isn't a page you chose, so it isn't remembered.

It's saved by name and not by number, because the numbers change when a page is added.

## The Settings tab

Mod Organizer has a place for plugin settings, but it only shows names and values. The Settings tab has the same switches, with a sentence about what each one does.

**The window can open by itself** when a patch is needed or a check found something. A window that just appears is annoying if you don't know why, so a line at the top says which mod it's about. You can turn it off.

## Author support

The last page in the menu says who made this, with a link to Ko-fi. It's small on purpose. It's the only place in the plugin that mentions it: nothing pops up, and nothing reminds you.

With every new page, the menu got longer, and with this one the window had to be 824 pixels high. That doesn't fit on many laptops. So in a low window, the lines in the menu move closer together.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [The new look](#the-new-look) | [`accent`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/look.py#L23-L37)<br><sub>look.py</sub> | The color a theme gives a selected line is its main color. Orange themes give an orange menu, green ones a green menu. |
|  | [`Menu`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/look.py#L141-L268)<br><sub>look.py</sub> | The menu. A page's title says what's in it ("Updates (14)"): the menu shows that number on the right. |
|  | [`Side.fit`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/look.py#L315-L317)<br><sub>look.py</sub> | Qt doesn't count how high wrapped text gets, so without this the texts are pushed over each other. |
| [Without a theme](#without-a-theme) | [`airy`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/look.py#L53-L59)<br><sub>look.py</sub> | As soon as a style sheet says anything about a selected line, Qt leaves the theme's own color for it out. The text still gets the color for a selected line. Without a theme that was white on white. So the colors are always said here. |
| [Minimize and maximize](#minimize-and-maximize) | [`full_window`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/look.py#L327-L331)<br><sub>look.py</sub> | A window that belongs to another one has no minimize and maximize buttons, and no button on the taskbar. Without that last one, Windows puts a minimized window in the corner of the screen as a small bar. It still belongs to MO2: it closes with it. |
| [The arrow keys](#the-arrow-keys) | [`Arrows`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/arrows.py#L12-L77)<br><sub>arrows.py</sub> | After a click on a button, the button keeps the keyboard. In a group of buttons, like the menu, up and down then went to the next button, and that opened another page. Now they go to the part of the page you clicked last. A page you haven't clicked in yet starts with its first list. |
| [Dragging a column](#dragging-a-column) | [`_col_moved`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L2375-L2413)<br><sub>\_\_init\_\_.py</sub> | Moves a column edge with the mouse. The columns give way from the far end, so the one you're reading shrinks last. How far it goes is measured from the mouse, not taken from Qt. |
| [Hiding a column](#hiding-a-column) | [`HiddenDots`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L2553-L2607)<br><sub>\_\_init\_\_.py</sub> | A yellow dot where a column is hidden, so you don't forget about it. |
| [Tooltips](#tooltips) | [`_TipWrap`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L383-L419)<br><sub>installer.py</sub> | Long tooltips would run off the screen as one line. This wraps them, only in this plugin's windows. It's attached to what's in a window, never to the window itself or to all of MO2: Python would then be asked about every step of moving a window, and has to wait its turn while mods are read in the background. |
| [Right-click](#right-click) | [`FomodsPage._opt_row_menu`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/fomodpage.py#L286-L324)<br><sub>fomodpage.py</sub> | A right-click on a tag is about that tag: do what it asks for, or say that it's wrong. The answers that fit are on top. The list of all tags is one step further, because few people need it. Next to the tag, the menu is about the option. |
|  | [`ModsPage._mods_menu`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modspage.py#L662-L724)<br><sub>modspage.py</sub> | What you get depends on what you clicked: a mod, a plugin, a config file, a separator, or nothing. What can't be done isn't in the menu. |
| [Shift and drag](#shift-and-drag) | [`Sweep`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/sweep.py#L33-L297)<br><sub>sweep.py</sub> | While Shift is held, a click only selects. The list never sees it, so nothing opens, no tag works as a button, and no plugin is dragged by accident. Without Shift, dragging selects nothing. If the mouse was too fast and skipped a line, that one is selected too. Going back lets lines go again. |
| [Marking with the keys](#marking-with-the-keys) | [`Sweep._one`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/sweep.py#L98-L110)<br><sub>sweep.py</sub> | In a list of tags, a click picks only that tag, and another click on it lets it go. Ctrl or Shift adds one to the others. Qt adds with every click, so going from one tag to the next picked both, and hardly anything has both. |
|  | [`Sweep._keys`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/sweep.py#L115-L147)<br><sub>sweep.py</sub> | Shift marks the line you're on, and then the arrow keys only move, so the marked lines stay. Without a mark they select, as in any other list. The mark is set when Shift is let go, because before that it could still become a Shift+click or Shift+arrow. |
| [The last page](#the-last-page) | [`PatchWatch.display`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L1973-L1993)<br><sub>\_\_init\_\_.py</sub> | Opens on the page you were on last. A page that the window opened by itself, to tell you something, doesn't count. |
| [The Settings tab](#the-settings-tab) | [`PatchWatchDialog.show_why`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L3713-L3718)<br><sub>\_\_init\_\_.py</sub> | When the window opens by itself, this line at the top says why. |
|  | [`PatchWatchDialog._build_settings`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L3746-L3900)<br><sub>\_\_init\_\_.py</sub> | The same switches as in MO2's own settings, each with a sentence that says what it does. |
| [Author support](#author-support) | [`build`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/authorpage.py#L14-L47)<br><sub>authorpage.py</sub> | This page is the only place that mentions it. Nothing pops up, and nothing reminds you. |

<!-- /code -->

<!-- timeline -->

## Timeline

30 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;22,&nbsp;16:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7ba5746?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.0](TIMELINE.md#20-its-own-installer) | Two panes on every tab, favourites, and a tooltip on every button | So every tab works the same way |
| [Dec&nbsp;22,&nbsp;20:40](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b058e2a) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | Dragging a column shares the space between the others | Before, only the next one gave way, and then the edge got stuck |
| [Dec&nbsp;22,&nbsp;20:46](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7be4922) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | Only the side you drag towards gives way. Every column name has a tooltip |  |
| [Dec&nbsp;22,&nbsp;20:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/ab04606) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | The edge follows the mouse exactly | Each step started from the last one, so small differences added up |
| [Dec&nbsp;23,&nbsp;12:15](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c5bfae1?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | The Settings tab, and a line that says why the window opened by itself | A window that just appears should explain itself |
| [Dec&nbsp;23,&nbsp;13:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/5f56fa6?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Columns push each other from the far end | So the one next to your mouse shrinks last |
| [Dec&nbsp;23,&nbsp;14:22](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7dc98f5?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Hide columns. A dot marks where one is hidden | Not everyone needs every column, and a hidden one shouldn't be lost |
| [Dec&nbsp;24,&nbsp;16:07](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/d2b2ad2?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The plugin can be shown in other languages: a translation is one text file | subirs, who translates Mod Organizer tools into Russian, offered to translate it |
| [Dec&nbsp;24,&nbsp;19:42](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/afa988f) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Moving a window was choppy while mods were read in the background | Reported by the user |
| [Dec&nbsp;24,&nbsp;21:17](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/8b4bc14?short_path=713c855#diff-713c855450bb57489bb1e2e614c0eb30e6af6b2719c3d5569f57880c71079619) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A menu on the left instead of twelve tabs, in the color of your theme | The row of tabs was full |
| [Dec&nbsp;25,&nbsp;07:31](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/dbaa337) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Right-click menus that fit what you clicked | One long menu for everything |
| [Dec&nbsp;25,&nbsp;07:57](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c9906c3?short_path=713c855#diff-713c855450bb57489bb1e2e614c0eb30e6af6b2719c3d5569f57880c71079619) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | A right-click on a tag shows only what fits that tag. The list of all tags is a step further | It opened a list of 17 tags every time |
| [Dec&nbsp;25,&nbsp;08:15](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/8aa9bc9) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Hold Shift and drag to select every line you pass. While Shift is held, nothing opens. Right-click works for several lines | Selecting many lines took many clicks, and one could open or switch something by accident |
| [Dec&nbsp;25,&nbsp;14:25](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2cb08a4) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The experimental pages have their own part of the menu | So you can see at once what is still being tested |
| [Dec&nbsp;25,&nbsp;14:38](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/66635e4) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Dragging over a list only selects while Shift is held | A drag without Shift selected lines too |
| [Dec&nbsp;25,&nbsp;15:32](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/908820b) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The window opens on the page you were on last | It always started on FOMODs |
| [Dec&nbsp;25,&nbsp;15:43](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2659685) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The window can be minimized, maximized and full screen (F11) | It only had a close button |
| [Dec&nbsp;25,&nbsp;15:43](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2659685) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Columns with tags grow back when the window gets bigger | After the window had been narrow once, tags stayed cut off |
| [Dec&nbsp;25,&nbsp;16:53](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/930a851) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Up and down go through the list you clicked last | They went to the next button in the menu, and that opened another page |
| [Dec&nbsp;25,&nbsp;17:03](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7213d35) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Mark lines with Shift, go on with the arrow keys | To select several mods without the mouse |
| [Dec&nbsp;25,&nbsp;17:26](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/84b33ca) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | A click on a tag on the left picks only that one | Every click added one, so the list was nearly always empty |
| [Dec&nbsp;25,&nbsp;18:11](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/64d8363) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Author support: a small page with a link to Ko-fi | For people who want to say thanks. Nothing pops up |
| [Dec&nbsp;25,&nbsp;18:11](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/64d8363) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | In a low window, the pages in the menu move closer together | With all the new pages, the window had to be 824 pixels high |
| [Dec&nbsp;25,&nbsp;18:18](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c658c86) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | All the new pages checked in a test language: two words in the installer could not be translated | So that a translation covers everything |
| [Dec&nbsp;25,&nbsp;19:04](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/0ed6b0c) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | A column edge no longer gets stuck halfway when you drag it to the left | It stopped once it had moved as far as its own column is wide, even with room left |
| [Dec&nbsp;25,&nbsp;19:07](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/404041e) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Russian, translated by subirs | The first language besides English. What is newer than the translation still shows in English |
| [Dec&nbsp;25,&nbsp;20:26](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/e426e32) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Moving the window is smooth, also while mods are read in the background | A glowing tag could freeze it for 0.2 seconds, again and again |
| [Dec&nbsp;26,&nbsp;12:09](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/6a477e0?short_path=713c855#diff-713c855450bb57489bb1e2e614c0eb30e6af6b2719c3d5569f57880c71079619) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | A selected line in four lists can be seen again without a Mod Organizer theme | It was white on white. Found by subirs |
| [Dec&nbsp;26,&nbsp;12:20](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/0b969d7?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The Russian translation by subirs is complete | It covered a bit more than half |
| [Dec&nbsp;26,&nbsp;12:20](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/4636d57) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | The menu gets wider if names in another language need it | Memory and Backups was cut off in Russian |

<!-- /timeline -->

## What isn't certain

- How it looks depends on your Mod Organizer theme. Not every theme was tried.
- Very narrow windows can still cut off long texts.

**What it's meant to do:** Let you read what you need, without fighting the window.

**What to expect:** Your column widths and hidden columns are remembered. If a column seems to be missing, look for the yellow dot.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>__init__.py</code> (5 parts)</summary>

**`PatchWatch.display`**: Opens on the page you were on last. A page that the window opened by itself, to tell you something, doesn't count. [Lines 1973 to 1993](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L1973-L1993)

```python
def display(self, start_tab=None, why=None):
    """start_tab: None = the page you were on last. why: set when the window opens by itself, and shown at the top."""
    if self._dialog is None:
        self._dialog = PatchWatchDialog(self, self._parentWidget())
    if not self._print[0] and self._ready and not self.scanning():          # never read before
        self._rescan_async()
    self._dialog.show_scanning(self.scanning())
    self._dialog.refresh()
    self._dialog.by_itself = bool(why)
    self._dialog.tabs.setCurrentIndex(self._dialog.last_page() if start_tab is None else start_tab)
    self._dialog.by_itself = False
    self._dialog.show_why(why)
    self.look()
    QTimer.singleShot(200, self._dialog.get_ready)
    if self._dialog.isMinimized():                  # back to how it was: normal, maximized or full screen
        self._dialog.setWindowState(self._dialog.windowState() & ~Qt.WindowState.WindowMinimized)
    if not self._dialog.isVisible():
        look.on_taskbar(self._dialog)
    self._dialog.show()
    self._dialog.raise_()
    self._dialog.activateWindow()
```

**`_col_moved`**: Moves a column edge with the mouse. The columns give way from the far end, so the one you're reading shrinks last. How far it goes is measured from the mouse, not taken from Qt. [Lines 2375 to 2413](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L2375-L2413)

```python
def _col_moved(t, i, old, new):
    """Drag an edge and it pushes the columns on that side together, starting at the far end: the last one shrinks
    down to its own name, then the next one in, and so on. The table's right edge stays put.
    Worked out from the widths when the drag started (Qt reports start width + mouse distance), so
    each step is exactly as far as the mouse moved."""
    if getattr(t, '_pw_sizing', False) or not getattr(t, '_pw_sized', False):
        return
    h = t.header()
    n = h.count()
    t._pw_sizing = True
    try:
        after = next((c for c in range(i + 1, n) if not t.isColumnHidden(c)), None)
        if after is None:
            h.resizeSection(i, old)                 # the right border doesn't move
            return
        cur = [h.sectionSize(c) for c in range(n)]
        cur[i] = old
        drag = getattr(t, '_pw_drag', None)
        if getattr(t, '_pw_pressed', False):
            if drag is None or drag[0] != i:
                drag = t._pw_drag = (i, list(cur))
            base = list(drag[1])
            new = base[i] + t._pw_press.dx              # the mouse itself: Qt stops at the column's own smallest width
        else:
            base = cur                               # resized from code: step from where it is now
        widths = list(base)
        d = new - base[i]
        if d >= 0:
            # dragged right: this column grows, the right-most column makes room first
            widths[i] = base[i] + d - _push(t, widths, range(n - 1, i, -1), d)
        else:
            # dragged left: the left-most column makes room first, the one right of the edge gets it
            widths[after] += -d - _push(t, widths, range(0, i + 1), -d)
        for c in range(n):
            if h.sectionSize(c) != widths[c]:
                h.resizeSection(c, widths[c])
    finally:
        t._pw_sizing = False
    _save_props(t)
```

**`HiddenDots`**: A yellow dot where a column is hidden, so you don't forget about it. [Lines 2553 to 2607](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L2553-L2607)

```python
class HiddenDots(QObject):
    """Keeps a dot above the names at every place where columns of this table are hidden."""

    def __init__(self, t):
        super().__init__(t)
        self.t, self.dots, self.watched = t, [], []
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.place)
        t.header().sectionResized.connect(lambda *_: self.timer.start(0))
        t.installEventFilter(self)

    def eventFilter(self, obj, ev):
        if ev.type() in (QEvent.Type.Resize, QEvent.Type.Move, QEvent.Type.Show, QEvent.Type.Hide):
            self.timer.start(0)
        return False

    def _page(self):
        """What the dots are drawn on: the tab page (or window) the table is in, so they can sit above the table."""
        w = self.t.parentWidget()
        while w is not None and not w.isWindow() and not isinstance(w.parentWidget(), QStackedWidget):
            if w not in self.watched:                   # a divider moving it counts too
                self.watched.append(w)
                w.installEventFilter(self)
            w = w.parentWidget()
        return w

    def place(self):
        t = self.t
        for d in self.dots:
            d.hide()
            d.deleteLater()
        self.dots = []
        page = self._page()
        if page is None or not t.isVisible():
            return
        h, n = t.header(), t.columnCount()
        gaps, run = [], []
        for c in range(n):
            if t.isColumnHidden(c):
                if c not in t._pw_locked:
                    run.append(c)
            else:
                if run:
                    gaps.append((run, h.sectionViewportPosition(c)))
                run = []
        if run:
            gaps.append((run, t.viewport().width()))
        for cols, x in gaps:
            d = _Dot(t, cols, page)
            at = h.viewport().mapTo(page, QPoint(x, 0))
            d.move(max(0, at.x() - d.width() // 2), max(0, at.y() - d.height() - 1))
            d.show()
            d.raise_()
            self.dots.append(d)
```

**`PatchWatchDialog.show_why`**: When the window opens by itself, this line at the top says why. [Lines 3713 to 3718](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L3713-L3718)

```python
def show_why(self, why):
    self._why = why
    self.why.setVisible(bool(why))
    if why:
        self.why_text.setText(tr('Opened by itself because ') + why['text'])
        self._why_go()
```

**`PatchWatchDialog._build_settings`**: The same switches as in MO2's own settings, each with a sentence that says what it does. [Lines 3746 to 3900](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py#L3746-L3900)

<details><summary>Show all 155 lines</summary>

```python
def _build_settings(self):
    w = QWidget()
    lay = QVBoxLayout(w)
    lay.addWidget(self._intro(tr('<b>Plugin settings.</b> Changes are saved straight away. These are the same settings as in '
                                 'MO2\'s own Settings → Plugins.')))
    outer, page = lay, QWidget()                    # the switches scroll, so the window can stay small
    lay = QVBoxLayout(page)
    lay.setContentsMargins(0, 0, 0, 0)
    self._set_boxes = {}
    me, inst = self.p.name(), self.p.name() + tr(' Installer')

    def head(text):
        l = QLabel(f'<b>{text}</b>')
        l.setContentsMargins(0, 10, 0, 0)
        lay.addWidget(l)

    def tick(plugin, key, label, note):
        c = QCheckBox(label)
        c.setToolTip(note)
        c.clicked.connect(lambda on: self._set(plugin, key, bool(on), label))
        lay.addWidget(c)
        n = QLabel(note)
        n.setWordWrap(True)
        n.setContentsMargins(24, 0, 0, 4)
        n.setStyleSheet('color: #8a8a8a')
        lay.addWidget(n)
        self._set_boxes[(plugin, key)] = c
    head(tr('Language'))
    self.set_lang = QComboBox()
    self.set_lang.setMaximumWidth(320)
    self.set_lang.setToolTip(tr('The language of this window and the installer. Changes after you restart MO2'))
    self.set_lang.activated.connect(self._set_language)
    lay.addWidget(self.set_lang)
    self.set_lang_note = QLabel()
    self.set_lang_note.setWordWrap(True)
    self.set_lang_note.setContentsMargins(24, 0, 0, 4)
    self.set_lang_note.setStyleSheet('color: #8a8a8a')
    self.set_lang_note.setTextFormat(Qt.TextFormat.RichText)
    lay.addWidget(self.set_lang_note)
    if nexuskey.offered():
        head(tr('Your Nexus key (optional)'))
        row = QHBoxLayout()
        self.key_box = QLineEdit()
        self.key_box.setEchoMode(QLineEdit.EchoMode.Password)
        self.key_box.setMaximumWidth(320)
        self.key_box.setToolTip(tr('Paste the key here. It\'s hidden, and can\'t be shown again after you save it'))
        self.key_box.returnPressed.connect(self._save_key)
        row.addWidget(self.key_box)
        self.key_save = QPushButton(tr('Save key'))
        self.key_save.setToolTip(tr('Checks the key with Nexus, then keeps it in Windows\' Credential Manager'))
        self.key_save.clicked.connect(self._save_key)
        self.key_remove = QPushButton(tr('Remove key'))
        self.key_remove.setToolTip(tr('Deletes the key from this PC. To cancel the key itself, do that on Nexus'))
        self.key_remove.clicked.connect(self._remove_key)
        b = QPushButton(tr('Get a key…'))
        b.setToolTip(tr('Opens the API keys page of your Nexus account, in your browser. The personal key is at the bottom'))
        b.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(nexuskey.KEYS_PAGE)))
        for x in (self.key_save, self.key_remove, b):
            row.addWidget(x)
        row.addStretch()
        lay.addLayout(row)
        self.key_note = QLabel()
        n = QLabel(tr('With it, the Updates tab sees all files of a mod: which one replaces yours, and which one is for your game version. '
                      'A key gives access to your Nexus account, so keep it to yourself. It\'s kept by Windows, not in a file, and only sent to Nexus.'))
        for x in (self.key_note, n):
            x.setWordWrap(True)
            x.setContentsMargins(24, 0, 0, 4)
            lay.addWidget(x)
        n.setStyleSheet('color: #8a8a8a')
    head(tr('Opening by itself'))
    tick(me, 'popup_on_change', tr('Open this window when a new patch or a problem turns up'),
         tr('After you install a mod or turn a plugin on. A line at the top says why it opened. When this is off, '
            'everything is still found and logged in History.'))
    head(tr('Installing mods'))
    tick(inst, 'enabled', tr('Use this plugin\'s installer for FOMOD mods'),
         tr('When this is off, MO2 uses its own FOMOD installer, and new choices aren\'t saved until the next scan works them out.'))
    tick(inst, 'ask_updates', tr('Ask if I only want what changed when I update a mod'),
         tr('For mods without a FOMOD installer. The ones with an installer have Swap for this. When this is off, MO2 asks its own question.'))
    tick(me, 'check_installs', tr('Check every mod after it\'s installed'),
         tr('Looks for KID files in the wrong folder, missing masters and DLLs made for another game version (Mod checks tab).'))
    head(tr('Backups'))
    tick(me, backups.SETTING, tr('Make a backup before changing a mod\'s files'),
         tr('Every question that changes files has a "Make a backup" box, and this is how the box starts. You can still change it each time. '
            'Without a backup, a change can\'t be undone.'))
    from . import community
    head(tr('Tags from the community'))
    kinds = (community.ALL, community.MINE, community.NONE)
    self.set_tags = toggle_row([community.LABELS[k] for k in kinds], lambda i: self.p.choose_tags(kinds[i]), tips=[community.TIPS[k] for k in kinds])
    self.set_tags.setContentsMargins(24, 2, 0, 0)
    self.set_tags_show = QPushButton(tr('Show what changed…'))
    self.set_tags_show.clicked.connect(lambda: self.p.tag_news(self._show_tag_news, True))
    self.set_tags.addSpacing(16)
    self.set_tags.addWidget(self.set_tags_show)
    self.set_tags.addStretch()
    lay.addLayout(self.set_tags)
    self.set_tags_note = QLabel()
    self.set_tags_note.setWordWrap(True)
    self.set_tags_note.setContentsMargins(24, 0, 0, 4)
    self.set_tags_note.setStyleSheet('color: #8a8a8a')
    lay.addWidget(self.set_tags_note)
    head(tr('Config files'))
    tick(me, 'find_edits', tr('Find config files you edited outside this plugin'),
         tr('Each scan compares new and changed config files with their mod\'s download. The ones you edited show up in '
            'Config files with the tag Edited.'))
    head(tr('Updates'))
    tick(me, 'check_self', tr('Look once a day if there\'s a newer version of this plugin'),
         tr('Asks Nexus for the version on the plugin\'s own page, through Mod Organizer. Nothing is downloaded by itself.'))
    head(tr('In MO2\'s own window'))
    tick(me, 'toolbar_button', tr('Show a button on MO2\'s top bar'),
         tr('The green F, next to your programs. It opens this window.'))
    tick(me, 'content_icon', tr('Show the green F badge in MO2\'s mod list'),
         tr('Click a mod\'s badge to open this window at that mod. Also adds "Contains FOMOD" to the Filter panel. '
            'Takes effect after you restart MO2.'))
    tick(me, 'edited_icon', tr('Show a blue pencil in MO2\'s mod list for config files you edited'),
         tr('Click it to open the file you edited last, with its place in Config files behind it. Also adds "Contains File '
            'Edited" to the Filter panel. Takes effect after you restart MO2.'))
    self.set_flags = toggle_row([tr('Flags'), tr('Content')], lambda i: self._set_place(i == 0),
                                tips=(tr('Next to MO2\'s own flags, such as notes'), tr('With the other kinds of content, such as textures')))
    self.set_flags.insertWidget(0, QLabel(tr('Show these two in the column:')))
    self.set_flags.setContentsMargins(24, 0, 0, 4)
    self.set_flags.addStretch()
    lay.addLayout(self.set_flags)
    head(tr('If something goes wrong'))
    tick(me, 'crash_catcher', tr('Tell me at the next start if this plugin crashed MO2'),
         tr('Keeps one small file with your clicks in this plugin, and what was running if MO2 crashes. Only crashes that point at '
            'this plugin are mentioned. Nothing is sent unless you report it.'))
    head(tr('Game version for the DLL check'))
    row = QHBoxLayout()
    self.set_ver = QLineEdit()
    self.set_ver.setMaximumWidth(220)
    self.set_ver.setToolTip(tr('Leave it empty to use the version MO2 reports'))
    self.set_ver.editingFinished.connect(self._set_version)
    row.addWidget(self.set_ver)
    self.set_ver_note = QLabel()
    self.set_ver_note.setStyleSheet('color: #8a8a8a')
    row.addWidget(self.set_ver_note, 1)
    lay.addLayout(row)
    lay.addStretch()
    area = QScrollArea()
    area.setWidgetResizable(True)
    area.setFrameShape(QFrame.Shape.NoFrame)
    area.setWidget(page)
    for x in (page, area.viewport()):               # the tab's own background
        x.setAutoFillBackground(False)
    outer.addWidget(area, 1)
    lay = outer
    self.set_note = QLabel()
    b1 = QPushButton(tr('Folders and tools…'))
    b1.setToolTip(tr('Data folder, history file, 7-Zip, BodySlide and the external program are on the Paths tab'))
    b1.clicked.connect(lambda: self.tabs.setCurrentIndex(self.TAB_PATHS))
    b2 = QPushButton(tr('Restore defaults'))
    b2.setToolTip(tr('Turn every tick above back on and use the game version MO2 reports'))
    b2.clicked.connect(self._set_defaults)
    lay.addLayout(self._bar(self.set_note, b1, b2))
    return w
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/__init__.py)

</details>

<details><summary><code>arrows.py</code> (1 part)</summary>

**`Arrows`**: After a click on a button, the button keeps the keyboard. In a group of buttons, like the menu, up and down then went to the next button, and that opened another page. Now they go to the part of the page you clicked last. A page you haven't clicked in yet starts with its first list. [Lines 12 to 77](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/arrows.py#L12-L77)

<details><summary>Show all 66 lines</summary>

```python
class Arrows(QObject):
    def __init__(self, win):
        super().__init__(win)
        self.win, self.last = win, {}                   # {page: the part you used last}
        for kind in (QAbstractButton, QLineEdit):
            for w in win.findChildren(kind):
                if not isinstance(w.parent(), (QComboBox, QAbstractSpinBox)) and not isinstance(w, QRadioButton) and w.window() is win:
                    w.installEventFilter(self)
        QApplication.instance().focusChanged.connect(self._focus)

    def _page(self):
        tabs = getattr(self.win, 'tabs', None)          # the main window has pages, the other windows are one
        return tabs.currentWidget() if tabs is not None else self.win

    def _focus(self, _old, now):
        """The part of the page that has the keyboard: remembered, for when a button takes it over"""
        try:
            page = self._page()
        except RuntimeError:                            # the window is gone
            return
        while now is not None and now is not page:
            if isinstance(now, QAbstractScrollArea) and page.isAncestorOf(now):
                self.last[page] = now
                return
            now = now.parentWidget()

    def part(self):
        page = self._page()
        got = self.last.get(page)
        if got is not None:
            try:
                if got.isVisible() and got.isEnabled():
                    return got
            except RuntimeError:                        # it's gone
                pass
            self.last.pop(page)
        side = [getattr(self.win, n, None) for n in ('mtags', 'cuse')]         # a filter, not the list itself
        seen = [w for w in page.findChildren(QAbstractScrollArea) if w.isVisible() and not isinstance(w, QHeaderView) and w not in side]
        lists = [w for w in seen if isinstance(w, QAbstractItemView)]
        return min(lists or seen, key=lambda w: (w.mapTo(page, w.rect().topLeft()).x() // 40, w.mapTo(page, w.rect().topLeft()).y()), default=None)

    def go(self, key, mods=Qt.KeyboardModifier.NoModifier):
        """True if there was something to go through"""
        w = self.part()
        if w is None:
            return False
        now = w.currentItem() if isinstance(w, QTreeWidget) else None
        fresh = isinstance(w, QTreeWidget) and not w.selectedItems() and (now is None or bool(now.flags() & Qt.ItemFlag.ItemIsSelectable))
        w.setFocus()
        if fresh:                                       # nothing picked yet: begin with the first line
            it = now or w.topLevelItem(0)           # Qt may be on a line without selecting it
            while it is not None and not (it.flags() & Qt.ItemFlag.ItemIsSelectable):
                it = w.itemBelow(it)
            if it is not None:
                w.setCurrentItem(it)
                return True
        QApplication.sendEvent(w, QKeyEvent(QEvent.Type.KeyPress, key, mods))
        return True

    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Type.KeyPress and ev.key() in (Qt.Key.Key_Up, Qt.Key.Key_Down) and not (
                ev.modifiers() & ~(Qt.KeyboardModifier.KeypadModifier | Qt.KeyboardModifier.ShiftModifier)):
            menu = getattr(self.win, 'menu', None)
            if self.go(ev.key(), ev.modifiers()) or menu is not None and menu.isAncestorOf(obj):
                return True                             # and in the menu never to another page
        return False
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/arrows.py)

</details>

<details><summary><code>authorpage.py</code> (1 part)</summary>

**`build`**: This page is the only place that mentions it. Nothing pops up, and nothing reminds you. [Lines 14 to 47](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/authorpage.py#L14-L47)

```python
def build():
    w = QWidget()
    out = QVBoxLayout(w)
    box = QFrame()
    box.setObjectName('author')
    box.setFixedWidth(460)
    box.setStyleSheet('QFrame#author { border: 1px solid rgba(128, 128, 128, 90); border-radius: 8px; } QFrame#author QLabel { background: transparent; border: none; }')
    lay = QVBoxLayout(box)
    lay.setContentsMargins(28, 24, 28, 22)
    lay.setSpacing(12)

    def add(x):
        x.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        lay.addWidget(x)
    pic = QLabel()
    pic.setPixmap(entry.icon().pixmap(64, 64))
    add(pic)
    add(QLabel('<b style="font-size:large">Fomod &amp; Config Manager</b><br><span style="color:#a9a9ad">' + tr('made by {name}', name='Reiji_Kishigami') + '</span>'))
    text = QLabel(tr('If this saves you time and you\'d like to say thanks, you can buy me a coffee. It\'s never expected, and the mod stays free either way.'))
    text.setWordWrap(True)
    add(text)
    b = look.style(QPushButton(tr('Support me on Ko-fi')), 'main')
    b.setToolTip(tr('Opens in your browser:') + '\n' + KOFI)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(KOFI)))
    lay.addWidget(b)
    row = QHBoxLayout()
    row.addStretch(1)
    row.addWidget(box)
    row.addStretch(1)
    out.addStretch(2)
    out.addLayout(row)
    out.addStretch(3)
    return w
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/authorpage.py)

</details>

<details><summary><code>fomodpage.py</code> (1 part)</summary>

**`FomodsPage._opt_row_menu`**: A right-click on a tag is about that tag: do what it asks for, or say that it's wrong. The answers that fit are on top. The list of all tags is one step further, because few people need it. Next to the tag, the menu is about the option. [Lines 286 to 324](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/fomodpage.py#L286-L324)

```python
def _opt_row_menu(self, tree, pos, item=None):
    """item: only its "The tag is wrong" part, for the link in the panel"""
    from . import installer as ins
    m = ui()
    it = item or tree.itemAt(pos)
    r = it.data(0, m.MOD_ROLE) if it is not None else None
    if not isinstance(r, dict):
        return
    menu, mod, st = tags.Menu(self), r['installer'], r['status']
    many = [x for x in (y.data(0, m.MOD_ROLE) for y in tree.selectedItems()) if isinstance(x, dict)]
    if item is None and len(many) > 1 and r in many:
        self._many_part(menu, many)
        return menu.show_at(tree, pos)
    if item is not None:
        self._wrong_part(menu, menu, r)
        return menu.show_at(tree, pos)
    on_tag = tags.chip_at(tree, pos, 2, m.CHIP_ROLE) is not None
    if st == engine.STATUS_INFO and on_tag:
        self._define_part(menu, r)
    self._do_part(menu, mod, st)
    if st == engine.STATUS_WAIT:
        menu.acts.update({a: (lambda p=p: ins.open_find(p)) for a, p in ins.add_find_actions(menu, r.get('missing') or []).items()})
    if st == engine.STATUS_IGNORED:
        menu.add(tr('Stop ignoring it'), lambda: self._unignore([r]))
    elif st == engine.STATUS_TODO or st == engine.STATUS_INFO and not on_tag:
        menu.add(tr('Ignore it'), lambda: self._ignore_keys({it.data(0, m.KEY_ROLE)}))
    if not menu.isEmpty():
        menu.addSeparator()
    if on_tag or not it.data(2, m.CHIP_ROLE):
        sub = menu.addMenu(tr('All tags') if st == engine.STATUS_INFO else tr('The tag is wrong') if on_tag else tr('Give it a tag'))
        self._wrong_part(menu, sub, r)
    if on_tag:
        menu.add(tr('How tags are picked'), lambda: QDesktopServices.openUrl(QUrl(HOW)))
    else:
        menu.add(tr('Run its installer again…'), lambda: self.p.reinstall(mod))
        url = self.mod_url(mod)
        if url:
            menu.add(tr('Open its Nexus page'), lambda: QDesktopServices.openUrl(QUrl(url)))
    menu.show_at(tree, pos)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/fomodpage.py)

</details>

<details><summary><code>installer.py</code> (1 part)</summary>

**`_TipWrap`**: Long tooltips would run off the screen as one line. This wraps them, only in this plugin's windows. It's attached to what's in a window, never to the window itself or to all of MO2: Python would then be asked about every step of moving a window, and has to wait its turn while mods are read in the background. [Lines 383 to 419](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L383-L419)

```python
class _TipWrap(QObject):
    """Shows the plugin's own tooltips wrapped to a readable width."""

    def attach(self, widget):
        for w in widget.findChildren(QWidget):
            if not w.isWindow():
                w.installEventFilter(self)              # a second time does nothing

    def eventFilter(self, obj, ev):
        t = ev.type()
        if t == QEvent.Type.ChildPolished:              # something new in the window
            try:
                w = ev.child()
                if isinstance(w, QWidget) and not w.isWindow():
                    w.installEventFilter(self)
                    self.attach(w)
            except Exception:
                pass
            return False
        if t != QEvent.Type.ToolTip:
            return False
        try:
            from PyQt6.QtWidgets import QToolTip
            if not isinstance(obj, QWidget):
                return False
            view = obj.parent() if isinstance(obj.parent(), QAbstractItemView) else None
            if view is not None and obj is view.viewport():
                idx = view.indexAt(ev.pos())
                text = idx.data(Qt.ItemDataRole.ToolTipRole) if idx.isValid() else None
            else:
                text = obj.toolTip()
            if not text or len(str(text)) <= 80 or str(text).lstrip().startswith('<'):
                return False
            QToolTip.showText(ev.globalPos(), wrap_tip(str(text)), obj)
            return True
        except Exception:
            return False
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py)

</details>

<details><summary><code>look.py</code> (5 parts)</summary>

**`accent`**: The color a theme gives a selected line is its main color. Orange themes give an orange menu, green ones a green menu. [Lines 23 to 37](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/look.py#L23-L37)

```python
def accent(app=None):
    app = app or QApplication.instance()
    sheet = app.styleSheet() if app is not None else ''
    if sheet.startswith('file:///'):                    # MO2 only gives Qt the place of the file
        try:
            path = sheet[8:] if re.match(r'file:///[A-Za-z]:', sheet) else sheet[7:]
            with open(os.path.normpath(path), encoding='utf-8', errors='replace') as f:
                sheet = f.read()
        except OSError:
            sheet = ''
    for m in re.finditer(r'([^{}]*::item[^{}]*:selected[^{}]*)\{([^{}]*)\}', re.sub(r'/\*.*?\*/', '', sheet, flags=re.S)):
        c = re.search(r'background(?:-color)?\s*:\s*(#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3})\b', m[2])
        if c and ':disabled' not in m[1]:
            return c[1] if len(c[1]) == 7 else '#' + ''.join(x * 2 for x in c[1][1:])
    return FALLBACK
```

**`airy`**: As soon as a style sheet says anything about a selected line, Qt leaves the theme's own color for it out. The text still gets the color for a selected line. Without a theme that was white on white. So the colors are always said here. [Lines 53 to 59](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/look.py#L53-L59)

```python
def airy(tree):
    """A list with more room between the lines"""
    c, room = accent(), 'padding: 5px 4px; border: none; margin: 0px;'
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    tree.setProperty('airy', True)
    tree.setStyleSheet(f'QTreeView::item {{ {room} }} QTreeView::item:hover {{ {room} background: rgba({r}, {g}, {b}, 60); }} '
                       f'QTreeView::item:selected {{ {room} background: {c}; color: {readable(c)}; }}')
```

**`Menu`**: The menu. A page's title says what's in it ("Updates (14)"): the menu shows that number on the right. [Lines 141 to 268](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/look.py#L141-L268)

<details><summary>Show all 128 lines</summary>

```python
class Menu(QFrame):
    def __init__(self, tabs, often, seldom, numbers, icon, testing=(), own=()):
        """often, seldom: the pages, in order. numbers: the pages whose number is worth showing. testing: the experimental ones, in a part of their own.
        own: what you made yourself, also in a part of its own"""
        super().__init__()
        self.setObjectName('menu')
        self.setFixedWidth(196)
        self.on, self.soft = readable(accent()), _soft(text_color())
        self.tabs, self.numbers, self.buttons, self.badges = tabs, numbers, {}, {}
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 12, 8, 8)
        lay.setSpacing(2)
        head = QHBoxLayout()
        head.setContentsMargins(8, 0, 0, 10)
        pic = QLabel()
        pic.setPixmap(icon.pixmap(28, 28))
        head.addWidget(pic)
        head.addWidget(QLabel('<b>Fomod &amp;<br>Config Manager</b>'), 1)
        lay.addLayout(head)
        lay.addLayout(self._line())
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        for i in often:
            lay.addWidget(self._button(i))
        if own:
            lay.addSpacing(5)
            lay.addLayout(self._line())
            for i in own:
                lay.addWidget(self._button(i))
        if testing:
            lay.addSpacing(5)
            lay.addLayout(self._line())
            head = QLabel(tr('Experimental'))
            head.setStyleSheet(f'background: transparent; font-weight: normal; font-size: 8pt; color: {EXPERIMENTAL}; padding-left: 12px')
            lay.addWidget(head)
            inner = QVBoxLayout()                       # further in than the others
            inner.setContentsMargins(14, 0, 0, 0)
            inner.setSpacing(2)
            for i in testing:
                inner.addWidget(self._button(i))
            lay.addLayout(inner)
            lay.addSpacing(6)
        lay.addStretch(1)
        self.news = QPushButton()                       # only there when there's something to tell
        self.news.setObjectName('news')
        self.news.setCursor(Qt.CursorShape.PointingHandCursor)
        self.news.clicked.connect(lambda: self._news and self._news())
        self._news = None
        self.news.hide()
        lay.addWidget(self.news)
        lay.addSpacing(6)
        lay.addLayout(self._line())
        for i in seldom:
            lay.addWidget(self._button(i, True))
        tabs.menu = self
        for i in self.buttons:
            self.say(i, tabs.tabText(i))
        for b in self.buttons.values():
            b.ensurePolished()
        # longer names in another language: the menu gets wider, up to a point
        self.setFixedWidth(min(260, max([196] + [b.fontMetrics().horizontalAdvance(b.text()) + 46 for b in self.buttons.values()])))
        tabs.currentChanged.connect(self._now)
        self._now(tabs.currentIndex())

    @staticmethod
    def _line():
        """A thin line, in from both sides, with some room under it."""
        line = QFrame()
        line.setObjectName('line')
        line.setFixedHeight(1)
        row = QHBoxLayout()
        row.setContentsMargins(12, 0, 12, 8)
        row.addWidget(line)
        return row

    def _button(self, i, small=False):
        b = _Page(28 if small else 36)
        b.setCheckable(True)
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        b.setProperty('small' if small else 'big', True)
        row = QHBoxLayout(b)
        row.setContentsMargins(0, 0, 12, 0)
        row.addStretch(1)
        n = QLabel()
        n.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        row.addWidget(n)
        self.group.addButton(b, i)
        self.buttons[i], self.badges[i] = b, n
        b.clicked.connect(lambda _=False: (self.tabs.tabBarClicked.emit(i), self.tabs.setCurrentIndex(i)))
        return b

    def say(self, i, text):
        """'FOMODs (73) · 1 need patch' -> FOMODs, 1 in yellow. 'Updates (14)' -> Updates, 14."""
        if i not in self.buttons:
            return
        b, n = self.buttons[i], self.badges[i]
        b.setText(re.split(r' \(| ·', text)[0].replace('&', '&&'))
        found, warn = re.findall(r'\d+', text), '⚠' in text or ('·' in text and i in self.numbers)
        num = (found[-1] if warn else found[0]) if found and (warn or i in self.numbers) else ''
        n.setText('' if num == '0' else num)
        n.setProperty('warn', warn)
        b.setToolTip(text)
        self._color(i)

    def tell(self, text, small='', tip='', do=None):
        """A box above the last pages. No text: no box."""
        self._news = do
        self.news.setVisible(bool(text))
        self.news.setText(text + (f'\n{small}' if small else ''))
        high = self.news.fontMetrics().lineSpacing() * (1 + bool(small)) + 2
        self.news.setToolTip(tip)
        c = QColor(accent())
        self.news.setStyleSheet(f'QPushButton#news {{ text-align: left; padding: 6px 11px; min-height: {high}px; max-height: {high}px; border: 1px solid {c.name()}; border-radius: 6px; color: {EXPERIMENTAL}; font-weight: bold; '
                                f'background: rgba({c.red()}, {c.green()}, {c.blue()}, 38); }} QPushButton#news:hover, QPushButton#news:focus {{ background: rgba({c.red()}, {c.green()}, {c.blue()}, 85); }}')

    def recolor(self):
        self.on, self.soft = readable(accent()), _soft(text_color())
        self._now(self.tabs.currentIndex())

    def _color(self, i):
        n, on = self.badges[i], self.buttons[i].isChecked()
        n.setStyleSheet('background: transparent; color: ' + (self.on if on else WARN if n.property('warn') else self.soft))

    def _now(self, i):
        if i in self.buttons:
            self.buttons[i].setChecked(True)
        for k in self.buttons:
            self._color(k)
```

</details>

**`Side.fit`**: Qt doesn't count how high wrapped text gets, so without this the texts are pushed over each other. [Lines 315 to 317](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/look.py#L315-L317)

```python
def fit(self):
    page = self.widget()
    page.setMinimumHeight(max(0, page.layout().heightForWidth(self.viewport().width())))
```

**`full_window`**: A window that belongs to another one has no minimize and maximize buttons, and no button on the taskbar. Without that last one, Windows puts a minimized window in the corner of the screen as a small bar. It still belongs to MO2: it closes with it. [Lines 327 to 331](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/look.py#L327-L331)

```python
def full_window(w):
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QKeySequence, QShortcut
    w.setWindowFlags(w.windowFlags() | Qt.WindowType.WindowTitleHint | Qt.WindowType.WindowSystemMenuHint | Qt.WindowType.WindowMinMaxButtonsHint | Qt.WindowType.WindowCloseButtonHint)
    QShortcut(QKeySequence('F11'), w, activated=lambda: w.setWindowState(w.windowState() ^ Qt.WindowState.WindowFullScreen))
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/look.py)

</details>

<details><summary><code>modspage.py</code> (1 part)</summary>

**`ModsPage._mods_menu`**: What you get depends on what you clicked: a mod, a plugin, a config file, a separator, or nothing. What can't be done isn't in the menu. [Lines 662 to 724](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modspage.py#L662-L724)

<details><summary>Show all 63 lines</summary>

```python
def _mods_menu(self, pos):
    m, at = ui(), self.modlist.itemAt(pos)
    line, t = tags.tag_at(self.modlist, pos)
    if t is not None and isinstance(line.data(0, m.MOD_ROLE), str) and len(self.modlist.selectedItems()) < 2:
        return self._mod_tag_menu(line.data(0, m.MOD_ROLE), t, pos)
    menu, acts = QMenu(self), {}

    def add(text, do, to=None):
        a = (to or menu).addAction(text.replace('&', '&&'))
        acts[a] = do
        return a

    def every(on):
        for i in range(self.modlist.topLevelItemCount()):
            g = self.modlist.topLevelItem(i)
            if g.data(0, m.GROUP_ROLE):
                g.setExpanded(on)
    go = at.data(0, GO_ROLE) if at is not None else None
    mod = at.data(0, m.MOD_ROLE) if at is not None else None
    if go and go[0] == 'ask':
        add(tr('Define it here') if go[2] == 'info' else tr('Show it here'), lambda go=go: self.ask_about(go[3], go[1], go[2]))
        if go[2] in askpage.STATUS:
            add(tr('Show on the FOMODs page'), lambda go=go: self._show_fomod(go[3]))
        elif not go[4]:
            add(tr('Show on the Updates page') if go[2] == 'update' else tr('Show on the Mod checks page'), lambda go=go: self._tag_page(go[3], go[2]))
        go = go[4]                                          # and what you can do with the file itself
    if go and go[0] == 'plugin':
        add(tr('Show in the load order'), lambda: self.show_plugin(go[1]))
        r = next((r for r in getattr(self, '_load_rows', None) or [] if r['name'] == go[1]), None)
        if r and not loadorder.fixed(go[1]):
            off = r['state'] == 'off'

            def switch():
                want = self._load_ask_on([go[1]]) if off else self._load_ask_off([go[1]])
                if want:
                    self._load_change(None, **{'on' if off else 'off': want})
            add(tr('Turn on') if off else tr('Turn off'), switch)
    elif go:
        add(tr('Open in the editor'), lambda: self.open_editor(go[3], go[1], go[2], go[4]))
        add(tr('Show on the Config files page'), lambda: self.open_config(go[1], go[2]))
        add(tr('Open folder'), lambda: self._open_path(go[3], folder=True))
    elif acts:
        pass
    elif isinstance(mod, str):
        self._mod_actions(menu, add, mod)
    elif at is not None and at.data(0, m.GROUP_ROLE):
        self._mm_sep_menu(add, at)
        menu.addSeparator()
        add(tr('Close') if at.isExpanded() else tr('Open'), lambda: at.setExpanded(not at.isExpanded()))
        add(tr('Close all others'), lambda: (every(False), at.setExpanded(True)))
        menu.addSeparator()
        add(tr('Open all'), lambda: every(True))
    else:
        add(tr('New separator…'), lambda: self._mm_new())
        add(tr('Open all'), lambda: every(True))
        add(tr('Close all'), lambda: every(False))
        if self._mfilter:
            add(tr('Show all mods again'), lambda: self.mtags.clearSelection())
    if not acts:
        return
    got = menu.exec(self.modlist.viewport().mapToGlobal(pos))
    if got in acts:
        acts[got]()
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modspage.py)

</details>

<details><summary><code>sweep.py</code> (3 parts)</summary>

**`Sweep`**: While Shift is held, a click only selects. The list never sees it, so nothing opens, no tag works as a button, and no plugin is dragged by accident. Without Shift, dragging selects nothing. If the mouse was too fast and skipped a line, that one is selected too. Going back lets lines go again. [Lines 33 to 297](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/sweep.py#L33-L297)

<details><summary>Show all 265 lines</summary>

```python
class Sweep(QObject):
    """The mouse, for one list."""

    def __init__(self, view):
        super().__init__(view)
        self.view, self.first, self.last, self.anchor, self.live, self.moved, self.at, self.before = view, None, None, None, False, False, None, None
        self.still = self.over = False                  # a drag without Shift, and what's left of one after Shift was let go
        self.keep = self.tap = False                    # keep: lines are marked, so the arrow keys only move. tap: Shift is down, and nothing else yet
        self.start = None                               # where Shift + arrow keys began
        self.ring = Ring(view)
        self.roll = QTimer(self)
        self.roll.setInterval(35)
        self.roll.timeout.connect(self._scroll)
        view.installEventFilter(self)
        view.viewport().installEventFilter(self)

    def eventFilter(self, o, ev):
        t = ev.type()
        if o is not self.view and t == QEvent.Type.Paint:
            QTimer.singleShot(0, self._ring)
            return False
        if o is self.view and t in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease, QEvent.Type.FocusOut) and self._keys(t, ev):
            return True
        if t in (QEvent.Type.MouseButtonPress, QEvent.Type.Wheel):
            self.tap = False
        if t == QEvent.Type.KeyPress:
            return bool(o is self.view and ev.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and ev.modifiers() & Qt.KeyboardModifier.ShiftModifier)
        if t not in (QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonRelease, QEvent.Type.MouseMove, QEvent.Type.MouseButtonDblClick) or o is self.view:
            return False
        if self.live:
            if t == QEvent.Type.MouseMove:
                if not ev.buttons() & Qt.MouseButton.LeftButton:            # let go outside the window
                    self._end()
                    return True
                if not ev.modifiers() & Qt.KeyboardModifier.ShiftModifier:  # Shift was let go: it stops right here
                    self._end()
                    self.over = True
                    return True
                self.at = ev.position().toPoint()
                self._over()
            elif t == QEvent.Type.MouseButtonRelease and ev.button() == Qt.MouseButton.LeftButton:
                self._end()
            return True
        if t == QEvent.Type.MouseMove:                                      # without Shift, dragging selects nothing
            return bool(ev.buttons() & Qt.MouseButton.LeftButton and (self.still or self.over))
        if ev.button() != Qt.MouseButton.LeftButton:
            return False
        if t == QEvent.Type.MouseButtonRelease and self.over:
            self.over = False
            return True
        self.over = False
        ix = self.view.indexAt(ev.position().toPoint())
        if not ev.modifiers() & Qt.KeyboardModifier.ShiftModifier:
            if t == QEvent.Type.MouseButtonPress:
                self.anchor = QPersistentModelIndex(ix.siblingAtColumn(0)) if ix.isValid() else None
                self.keep = bool(ev.modifiers() & Qt.KeyboardModifier.ControlModifier)
                self.still = not (self.view.dragEnabled() and ix.isValid())             # lists where you can move lines still do that
            return self._one(t, ix, ev)
        if t != QEvent.Type.MouseButtonRelease and ix.isValid() and self.view.selectionMode() != QAbstractItemView.SelectionMode.NoSelection:
            self._start(ix, ev)
        return True

    # NOTE: In a list of tags, a click picks only that tag, and another click on it lets it go. Ctrl or Shift adds one to the others. Qt
    # adds with every click, so going from one tag to the next picked both, and hardly anything has both.
    # More: docs/how-it-was-made/window.md#marking-with-the-keys
    def _one(self, t, ix, ev):
        v = self.view
        if v.selectionMode() != QAbstractItemView.SelectionMode.MultiSelection or t == QEvent.Type.MouseButtonRelease \
                or ev.modifiers() & Qt.KeyboardModifier.ControlModifier:
            return False
        ix, model = ix.siblingAtColumn(0), v.selectionModel()
        v.setFocus(Qt.FocusReason.MouseFocusReason)
        self.over = True                                # and nothing more until the button is let go
        if self._can(ix):
            off = [(x.row(), x.parent()) for x in model.selectedRows()] == [(ix.row(), ix.parent())]
            model.setCurrentIndex(ix, _FLAG.NoUpdate)
            model.select(ix, (_FLAG.Clear if off else _FLAG.ClearAndSelect) | _FLAG.Rows)
        return True

    # NOTE: Shift marks the line you're on, and then the arrow keys only move, so the marked lines stay. Without a mark they select, as in
    # any other list. The mark is set when Shift is let go, because before that it could still become a Shift+click or Shift+arrow.
    # More: docs/how-it-was-made/window.md#marking-with-the-keys
    def _keys(self, t, ev):
        """True: handled here, the list doesn't see it"""
        v, Mod = self.view, Qt.KeyboardModifier
        if t == QEvent.Type.FocusOut or v.selectionMode() == QAbstractItemView.SelectionMode.NoSelection or getattr(v, 'live', False):
            self.tap, self.start = False, None
            return False
        if ev.key() == Qt.Key.Key_Shift:
            if ev.isAutoRepeat():
                return False
            if t == QEvent.Type.KeyPress:
                self.tap, self.start = not ev.modifiers() & (Mod.ControlModifier | Mod.AltModifier), None
            else:
                if self.tap:
                    self._mark()
                self.tap, self.start = False, None
            return False
        if t == QEvent.Type.KeyRelease:
            return False
        self.tap = False
        self.keep = self.keep and v.selectionModel().hasSelection()
        mods = ev.modifiers() & ~Mod.KeypadModifier
        if ev.key() in (Qt.Key.Key_Up, Qt.Key.Key_Down) and mods == Mod.ShiftModifier:
            self._row(ev.key() == Qt.Key.Key_Down)
            return True
        if self.keep and mods == Mod.NoModifier:
            if ev.key() in _MOVES and v.selectionMode() == QAbstractItemView.SelectionMode.ExtendedSelection:
                QApplication.sendEvent(v, QKeyEvent(t, ev.key(), Mod.ControlModifier))      # with Ctrl, a list moves without selecting
                return True
            if ev.key() == Qt.Key.Key_Escape:                               # lets the marks go. The next Esc closes the window
                self.keep = False
                self._select(v.currentIndex(), _FLAG.ClearAndSelect)
                return True
        return False

    def _can(self, ix):
        return ix.isValid() and bool(ix.flags() & Qt.ItemFlag.ItemIsSelectable) and not any(ix.data(r) for r in HEADS)

    def _select(self, ix, how):
        ix = ix.siblingAtColumn(0)
        self.view.selectionModel().select(ix, (how if self._can(ix) else _FLAG.Clear) | _FLAG.Rows)
        self.view.viewport().update()

    def _mark(self):
        """Marks the line you're on, or takes its mark away again"""
        v, ix = self.view, self.view.currentIndex().siblingAtColumn(0)
        if not self._can(ix):
            return
        on = v.selectionModel().isSelected(ix)
        if self.keep or v.selectionMode() == QAbstractItemView.SelectionMode.MultiSelection:
            self._select(ix, _FLAG.Deselect if on else _FLAG.Select)
        elif not on:
            self._select(ix, _FLAG.ClearAndSelect)
        self.keep = v.selectionModel().hasSelection()
        v.viewport().update()

    def _row(self, down):
        """Shift and an arrow key: one line further, all in a row. Going back lets them go again."""
        v, now = self.view, self.view.currentIndex().siblingAtColumn(0)
        if not now.isValid():
            return
        if self.start is None or not self.start.isValid():
            multi = v.selectionMode() == QAbstractItemView.SelectionMode.MultiSelection
            self.before = QItemSelection(v.selectionModel().selection()) if self.keep or multi else QItemSelection()
            self.start = QPersistentModelIndex(now) if self._can(now) else None
        deep, ix = _deep(_index(self.start)) if self.start is not None else None, self._next(now, down).siblingAtColumn(0)
        while ix.isValid() and not (self._can(ix) and (deep is None or _deep(ix) == deep)):     # not the headings, or the files under a mod
            ix = self._next(ix, down).siblingAtColumn(0)
        if not ix.isValid():
            ix = now
        if self.start is None:
            if not self._can(ix):
                return
            self.start = QPersistentModelIndex(ix)
        self._pick(_index(self.start), ix)
        self.anchor, self.keep = self.start, True
        v.selectionModel().setCurrentIndex(ix, _FLAG.NoUpdate)
        v.scrollTo(ix)
        if hasattr(v, 'itemSelectionChanged'):
            v.itemSelectionChanged.emit()

    def _ring(self):
        try:
            v, ix = self.view, self.view.currentIndex()
            r = v.visualRect(ix) if self.keep and ix.isValid() and v.selectionModel().hasSelection() else None
            if r is None or r.height() <= 0:
                self.ring.hide()
                return
            r.setLeft(0)
            r.setWidth(v.viewport().width())
            if self.ring.geometry() != r:
                self.ring.setGeometry(r)
            if self.ring.isHidden():
                self.ring.show()
                self.ring.raise_()
        except RuntimeError:                            # the list is gone
            pass

    def _start(self, ix, ev):
        v = self.view
        v.setFocus(Qt.FocusReason.MouseFocusReason)
        keep = ev.modifiers() & Qt.KeyboardModifier.ControlModifier or v.selectionMode() == QAbstractItemView.SelectionMode.MultiSelection
        self.before = v.selectionModel().selection() if keep else QItemSelection()
        self.first = self.last = QPersistentModelIndex(ix.siblingAtColumn(0))
        self.live, self.moved, self.at = True, False, ev.position().toPoint()
        self.roll.start()

    def _next(self, ix, down):
        v = self.view
        if isinstance(v, QTreeView):
            return v.indexBelow(ix) if down else v.indexAbove(ix)
        return ix.sibling(ix.row() + (1 if down else -1), ix.column())

    def _between(self, a, b):
        """The lines from a to b that can be selected: no headings, and only lines of the same kind (mods, or the files under them)"""
        v, out, deep = self.view, [], None
        down, ix = v.visualRect(b).y() >= v.visualRect(a).y(), a
        while ix.isValid():
            if ix.flags() & Qt.ItemFlag.ItemIsSelectable and not any(ix.data(r) for r in HEADS):
                n = _deep(ix)
                deep = n if deep is None else deep
                if n == deep:
                    out.append(ix)
            if ix == b:
                break
            ix = self._next(ix, down).siblingAtColumn(0)
        return out

    def _pick(self, a, b):
        """Selects them. The page hears about it when you let go, so that nothing is filled in while you're still dragging."""
        got, m = QItemSelection(self.before), self.view.model()
        for ix in self._between(a, b):
            got.select(ix, m.index(ix.row(), m.columnCount(ix.parent()) - 1, ix.parent()))
        self.view.blockSignals(True)
        try:
            self.view.selectionModel().select(got, _FLAG.ClearAndSelect)
        finally:
            self.view.blockSignals(False)
        self.view.viewport().update()

    def _over(self):
        v = self.view
        if not self.first.isValid():                                        # the list was filled again meanwhile
            self.live = False
            self.roll.stop()
            return
        ix = v.indexAt(QPoint(max(0, min(self.at.x(), v.viewport().width() - 1)), max(0, min(self.at.y(), v.viewport().height() - 1)))).siblingAtColumn(0)
        if not ix.isValid() or ix == self.last and self.moved:
            return
        if not self.moved and ix == self.first:
            return
        self.moved, self.last = True, QPersistentModelIndex(ix)
        self._pick(_index(self.first), ix)

    def _scroll(self):
        if not QApplication.keyboardModifiers() & Qt.KeyboardModifier.ShiftModifier:
            return
        y, h, bar = self.at.y(), self.view.viewport().height(), self.view.verticalScrollBar()
        step = -1 if y < EDGE else 1 if y > h - EDGE else 0
        if step and self.moved:
            per = 1 if self.view.verticalScrollMode() == QAbstractItemView.ScrollMode.ScrollPerItem else 12
            bar.setValue(bar.value() + step * per)
            self._over()

    def _end(self):
        self.live = False
        self.roll.stop()
        v = self.view
        if not self.first.isValid():
            return
        if not self.moved:                                                  # a Shift+click: from the line you clicked before, up to this one
            start = self.anchor if self.anchor is not None and self.anchor.isValid() else None
            start = _index(start) if start else v.currentIndex().siblingAtColumn(0)
            if v.selectionMode() == QAbstractItemView.SelectionMode.MultiSelection or not start.isValid():
                start = _index(self.first)
            self._pick(start, _index(self.first))
        else:
            self.anchor = self.first
        self.keep = len(v.selectionModel().selectedRows()) > 1               # so the arrow keys don't undo it
        got = self.last if self.last.isValid() else self.first
        if _index(got).flags() & Qt.ItemFlag.ItemIsSelectable and not any(_index(got).data(r) for r in HEADS):
            v.selectionModel().setCurrentIndex(_index(got), _FLAG.NoUpdate)
        if hasattr(v, 'itemSelectionChanged'):
            v.itemSelectionChanged.emit()
```

</details>

**`Sweep._one`**: In a list of tags, a click picks only that tag, and another click on it lets it go. Ctrl or Shift adds one to the others. Qt adds with every click, so going from one tag to the next picked both, and hardly anything has both. [Lines 98 to 110](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/sweep.py#L98-L110)

```python
def _one(self, t, ix, ev):
    v = self.view
    if v.selectionMode() != QAbstractItemView.SelectionMode.MultiSelection or t == QEvent.Type.MouseButtonRelease \
            or ev.modifiers() & Qt.KeyboardModifier.ControlModifier:
        return False
    ix, model = ix.siblingAtColumn(0), v.selectionModel()
    v.setFocus(Qt.FocusReason.MouseFocusReason)
    self.over = True                                # and nothing more until the button is let go
    if self._can(ix):
        off = [(x.row(), x.parent()) for x in model.selectedRows()] == [(ix.row(), ix.parent())]
        model.setCurrentIndex(ix, _FLAG.NoUpdate)
        model.select(ix, (_FLAG.Clear if off else _FLAG.ClearAndSelect) | _FLAG.Rows)
    return True
```

**`Sweep._keys`**: Shift marks the line you're on, and then the arrow keys only move, so the marked lines stay. Without a mark they select, as in any other list. The mark is set when Shift is let go, because before that it could still become a Shift+click or Shift+arrow. [Lines 115 to 147](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/sweep.py#L115-L147)

```python
def _keys(self, t, ev):
    """True: handled here, the list doesn't see it"""
    v, Mod = self.view, Qt.KeyboardModifier
    if t == QEvent.Type.FocusOut or v.selectionMode() == QAbstractItemView.SelectionMode.NoSelection or getattr(v, 'live', False):
        self.tap, self.start = False, None
        return False
    if ev.key() == Qt.Key.Key_Shift:
        if ev.isAutoRepeat():
            return False
        if t == QEvent.Type.KeyPress:
            self.tap, self.start = not ev.modifiers() & (Mod.ControlModifier | Mod.AltModifier), None
        else:
            if self.tap:
                self._mark()
            self.tap, self.start = False, None
        return False
    if t == QEvent.Type.KeyRelease:
        return False
    self.tap = False
    self.keep = self.keep and v.selectionModel().hasSelection()
    mods = ev.modifiers() & ~Mod.KeypadModifier
    if ev.key() in (Qt.Key.Key_Up, Qt.Key.Key_Down) and mods == Mod.ShiftModifier:
        self._row(ev.key() == Qt.Key.Key_Down)
        return True
    if self.keep and mods == Mod.NoModifier:
        if ev.key() in _MOVES and v.selectionMode() == QAbstractItemView.SelectionMode.ExtendedSelection:
            QApplication.sendEvent(v, QKeyEvent(t, ev.key(), Mod.ControlModifier))      # with Ctrl, a list moves without selecting
            return True
        if ev.key() == Qt.Key.Key_Escape:                               # lets the marks go. The next Esc closes the window
            self.keep = False
            self._select(v.currentIndex(), _FLAG.ClearAndSelect)
            return True
    return False
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/sweep.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
