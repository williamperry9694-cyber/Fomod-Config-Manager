# How it was made: The window: columns, tooltips and settings

<!-- navigator -->

| ← [Badges, filter and the F button](badges.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Doesn't slow MO2 down](speed.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [The new look](#the-new-look) · [Minimize and maximize](#minimize-and-maximize) · [The arrow keys](#the-arrow-keys) · [Dragging a column](#dragging-a-column) · [Hiding a column](#hiding-a-column) · [Tooltips](#tooltips) · [The experimental pages](#the-experimental-pages) · [Right-click](#right-click) · [Shift and drag](#shift-and-drag) · [Marking with the keys](#marking-with-the-keys) · [The last page](#the-last-page) · [The Settings tab](#the-settings-tab) · [Author support](#author-support) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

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
| [The new look](#the-new-look) | `accent` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>look.py</sub> | The color a theme gives a selected line is its main color. Orange themes give an orange menu, green ones a green menu. |
|  | `Menu` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>look.py</sub> | The menu. A page's title says what's in it ("Updates (14)"): the menu shows that number on the right. |
|  | `Side.fit` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>look.py</sub> | Qt doesn't count how high wrapped text gets, so without this the texts are pushed over each other. |
| [Minimize and maximize](#minimize-and-maximize) | `full_window` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>look.py</sub> | A window that belongs to another one has no minimize and maximize buttons, and no button on the taskbar. Without that last one, Windows puts a minimized window in the corner of the screen as a small bar. It still belongs to MO2: it closes with it. |
| [The arrow keys](#the-arrow-keys) | `Arrows` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>arrows.py</sub> | After a click on a button, the button keeps the keyboard. In a group of buttons, like the menu, up and down then went to the next button, and that opened another page. Now they go to the part of the page you clicked last. A page you haven't clicked in yet starts with its first list. |
| [Dragging a column](#dragging-a-column) | [`_col_moved`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L2214-L2251)<br><sub>\_\_init\_\_.py</sub> | Moves a column edge with the mouse. The columns give way from the far end, so the one you're reading shrinks last. How far it goes is measured from the mouse, not taken from Qt. |
| [Hiding a column](#hiding-a-column) | [`HiddenDots`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L2382-L2436)<br><sub>\_\_init\_\_.py</sub> | A yellow dot where a column is hidden, so you don't forget about it. |
| [Tooltips](#tooltips) | [`_TipWrap`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/installer.py#L379-L400)<br><sub>installer.py</sub> | Long tooltips would run off the screen as one line. This wraps them, only in this plugin's windows. It's attached to what's in a window, never to the window itself or to all of MO2: Python would then be asked about every step of moving a window, and has to wait its turn while mods are read in the background. |
| [Right-click](#right-click) | `FomodsPage._opt_row_menu` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>fomodpage.py</sub> | A right-click on a tag is about that tag: do what it asks for, or say that it's wrong. The answers that fit are on top. The list of all tags is one step further, because few people need it. Next to the tag, the menu is about the option. |
|  | `ModsPage._mods_menu` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>modspage.py</sub> | What you get depends on what you clicked: a mod, a plugin, a config file, a separator, or nothing. What can't be done isn't in the menu. |
| [Shift and drag](#shift-and-drag) | `Sweep` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>sweep.py</sub> | While Shift is held, a click only selects. The list never sees it, so nothing opens, no tag works as a button, and no plugin is dragged by accident. Without Shift, dragging selects nothing. If the mouse was too fast and skipped a line, that one is selected too. Going back lets lines go again. |
| [Marking with the keys](#marking-with-the-keys) | `Sweep._one` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>sweep.py</sub> | In a list of tags, a click picks only that tag, and another click on it lets it go. Ctrl or Shift adds one to the others. Qt adds with every click, so going from one tag to the next picked both, and hardly anything has both. |
|  | `Sweep._keys` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>sweep.py</sub> | Shift marks the line you're on, and then the arrow keys only move, so the marked lines stay. Without a mark they select, as in any other list. The mark is set when Shift is let go, because before that it could still become a Shift+click or Shift+arrow. |
| [The last page](#the-last-page) | [`PatchWatch.display`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L1689-L1703)<br><sub>\_\_init\_\_.py</sub> | Opens on the page you were on last. A page that the window opened by itself, to tell you something, doesn't count. |
| [The Settings tab](#the-settings-tab) | [`PatchWatchDialog.show_why`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L4381-L4386)<br><sub>\_\_init\_\_.py</sub> | When the window opens by itself, this line at the top says why. |
|  | [`PatchWatchDialog._build_settings`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L4414-L4507)<br><sub>\_\_init\_\_.py</sub> | The same switches as in MO2's own settings, each with a sentence that says what it does. |
| [Author support](#author-support) | `build` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>authorpage.py</sub> | This page is the only place that mentions it. Nothing pops up, and nothing reminds you. |

<!-- /code -->

<!-- timeline -->

## Timeline

27 changes, oldest first. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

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
| Dec&nbsp;24,&nbsp;19:42 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Moving a window was choppy while mods were read in the background | Reported by the user |
| Dec&nbsp;24,&nbsp;21:17 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A menu on the left instead of twelve tabs, in the color of your theme | The row of tabs was full |
| Dec&nbsp;25,&nbsp;07:31 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Right-click menus that fit what you clicked | One long menu for everything |
| Dec&nbsp;25,&nbsp;07:57 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | A right-click on a tag shows only what fits that tag. The list of all tags is a step further | It opened a list of 17 tags every time |
| Dec&nbsp;25,&nbsp;08:15 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Hold Shift and drag to select every line you pass. While Shift is held, nothing opens. Right-click works for several lines | Selecting many lines took many clicks, and one could open or switch something by accident |
| Dec&nbsp;25,&nbsp;14:25 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The experimental pages have their own part of the menu | So you can see at once what is still being tested |
| Dec&nbsp;25,&nbsp;14:38 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Dragging over a list only selects while Shift is held | A drag without Shift selected lines too |
| Dec&nbsp;25,&nbsp;15:32 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The window opens on the page you were on last | It always started on FOMODs |
| Dec&nbsp;25,&nbsp;15:43 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The window can be minimized, maximized and full screen (F11) | It only had a close button |
| Dec&nbsp;25,&nbsp;15:43 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Columns with tags grow back when the window gets bigger | After the window had been narrow once, tags stayed cut off |
| Dec&nbsp;25,&nbsp;16:53 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Up and down go through the list you clicked last | They went to the next button in the menu, and that opened another page |
| Dec&nbsp;25,&nbsp;17:03 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Mark lines with Shift, go on with the arrow keys | To select several mods without the mouse |
| Dec&nbsp;25,&nbsp;17:26 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | A click on a tag on the left picks only that one | Every click added one, so the list was nearly always empty |
| Dec&nbsp;25,&nbsp;18:11 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Author support: a small page with a link to Ko-fi | For people who want to say thanks. Nothing pops up |
| Dec&nbsp;25,&nbsp;18:11 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | In a low window, the pages in the menu move closer together | With all the new pages, the window had to be 824 pixels high |
| Dec&nbsp;25,&nbsp;18:18 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | All the new pages checked in a test language: two words in the installer could not be translated | So that a translation covers everything |
| Dec&nbsp;25,&nbsp;19:04 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | A column edge no longer gets stuck halfway when you drag it to the left | It stopped once it had moved as far as its own column is wide, even with room left |
| Dec&nbsp;25,&nbsp;19:07 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Russian, translated by subirs | The first language besides English. What is newer than the translation still shows in English |
| Dec&nbsp;25,&nbsp;20:26 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Moving the window is smooth, also while mods are read in the background | A glowing tag could freeze it for 0.2 seconds, again and again |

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

**`PatchWatch.display`**: Opens on the page you were on last. A page that the window opened by itself, to tell you something, doesn't count. [Lines 1689 to 1703](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L1689-L1703)

```python
def display(self, start_tab=0, why=None):
    """why: set when the window opens by itself, and shown at the top."""
    if self._dialog is None:
        self._dialog = PatchWatchDialog(self, self._parentWidget())
    if not self._rows and not self.scanning():
        self._rescan_async()
    self._dialog.show_scanning(self.scanning())
    self._dialog.refresh()
    self._dialog.tabs.setCurrentIndex(start_tab)
    self._dialog.show_why(why)
    if self._dialog.isMinimized():
        self._dialog.showNormal()
    self._dialog.show()
    self._dialog.raise_()
    self._dialog.activateWindow()
```

**`_col_moved`**: Moves a column edge with the mouse. The columns give way from the far end, so the one you're reading shrinks last. How far it goes is measured from the mouse, not taken from Qt. [Lines 2214 to 2251](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L2214-L2251)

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

**`HiddenDots`**: A yellow dot where a column is hidden, so you don't forget about it. [Lines 2382 to 2436](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L2382-L2436)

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

**`PatchWatchDialog.show_why`**: When the window opens by itself, this line at the top says why. [Lines 4381 to 4386](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L4381-L4386)

```python
def show_why(self, why):
    self._why = why
    self.why.setVisible(bool(why))
    if why:
        self.why_text.setText(tr('Opened by itself because ') + why['text'])
        self._why_go()
```

**`PatchWatchDialog._build_settings`**: The same switches as in MO2's own settings, each with a sentence that says what it does. [Lines 4414 to 4507](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L4414-L4507)

<details><summary>Show all 94 lines</summary>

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
    head(tr('Opening by itself'))
    tick(me, 'popup_on_change', tr('Open this window when a new patch or a problem turns up'),
         tr('After you install a mod or turn a plugin on. A line at the top says why it opened. When this is off, '
            'everything is still found and logged in History.'))
    head(tr('Installing mods'))
    tick(inst, 'enabled', tr('Use this plugin\'s installer for FOMOD mods'),
         tr('When this is off, MO2 uses its own FOMOD installer, and new choices aren\'t saved until the next scan works them out.'))
    tick(me, 'check_installs', tr('Check every mod after it\'s installed'),
         tr('Looks for KID files in the wrong folder, missing masters and DLLs made for another game version (Mod checks tab).'))
    head(tr('Config files'))
    tick(me, 'find_edits', tr('Find config files you edited outside this plugin'),
         tr('Each scan compares new and changed config files with their mod\'s download. The ones you edited show up in '
            'Config files → Current projects.'))
    head(tr('In MO2\'s own window'))
    tick(me, 'toolbar_button', tr('Show a button on MO2\'s top bar'),
         tr('The green F, next to your programs. It opens this window.'))
    tick(me, 'content_icon', tr('Show the green F badge in MO2\'s Content column'),
         tr('Click a mod\'s badge to open this window at that mod. Also adds "Contains FOMOD" to the Filter panel. '
            'Takes effect after you restart MO2.'))
    tick(me, 'edited_icon', tr('Show a blue pencil in MO2\'s Content column for config files you edited'),
         tr('Click it to open the file you edited last, with its place in Config files behind it. Also adds "Contains File '
            'Edited" to the Filter panel. Takes effect after you restart MO2.'))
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

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py)

</details>

<details><summary><code>installer.py</code> (1 part)</summary>

**`_TipWrap`**: Long tooltips would run off the screen as one line. This wraps them, only in this plugin's windows. It's attached to what's in a window, never to the window itself or to all of MO2: Python would then be asked about every step of moving a window, and has to wait its turn while mods are read in the background. [Lines 379 to 400](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/installer.py#L379-L400)

```python
class _TipWrap(QObject):
    """Shows the plugin's own tooltips wrapped to a readable width (only in the plugin's windows)."""

    def eventFilter(self, obj, ev):
        if ev.type() != QEvent.Type.ToolTip:
            return False
        try:
            from PyQt6.QtWidgets import QAbstractItemView, QToolTip, QWidget
            if not isinstance(obj, QWidget) or type(obj.window()).__name__ not in OUR_WINDOWS:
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

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/installer.py)

</details>

The parts in `arrows.py` and `authorpage.py` and `fomodpage.py` and `look.py` and `modspage.py` and `sweep.py` aren't out yet. They show up here with the next update.

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
