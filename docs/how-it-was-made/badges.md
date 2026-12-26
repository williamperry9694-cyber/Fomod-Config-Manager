# How it was made: Badges, filter and the F button

<!-- navigator -->

| ← [Categories](categories.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [The window: columns, tooltips and settings](window.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [The badge and the filter](#the-badge-and-the-filter) · [Clicking a badge](#clicking-a-badge) · [In the Flags column](#in-the-flags-column) · [A new face](#a-new-face) · [Being a good guest](#being-a-good-guest) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · **Badges, filter and the F button** (you are here) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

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

## In the Flags column

The F and the pencil say something about a mod, like Mod Organizer's own flags do. The Content column is for what's inside it. So there's a setting now: show them in **Flags** or in **Content**. It's new, so Content stays the normal place for now.

Mod Organizer's flags are a fixed list, and plugins can't add to it. So the plugin draws these two itself:

- A see-through layer lies exactly over the Flags column, and clicks go through it to the list.
- Mod Organizer puts its flags at fixed places. The tooltip has one line for each of them, so counting the lines tells where the next free place is.
- The filters still come from Mod Organizer. It has a kind of content that's only for the filter and never drawn.
- Because the plugin draws the icons, it knows where they are. In this column it doesn't have to look for a colour when you click.

**Why a layer?** The usual way is to replace what draws each cell. But then Mod Organizer has to ask Python once for every row, each time you scroll, and wait whenever Python is busy reading mods. The layer is asked once for the whole column.

**Folded separators** were forgotten at first. Mod Organizer shows the icons of everything inside a folded separator on its own line. The first build only drew them next to the mods, so in a folded list there was nothing to see. Now a separator shows them too. Clicking them does nothing special, because it isn't clear which mod you'd mean.

If the layer ever fails, it goes away, and the icons are back in the Content column after a restart.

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

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [The badge and the filter](#the-badge-and-the-filter) | [`FomodContent._mod_of`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/content.py#L81-L94)<br><sub>content.py</sub> | MO2 doesn't say which mod it's asking about, so it's worked out from the names at the top of the file list. |
|  | [`register`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/content.py#L120-L136)<br><sub>content.py</sub> | Adds the F and the pencil to MO2's Content column. The filters come with them. |
| [Clicking a badge](#clicking-a-badge) | [`_badge_span`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/entry.py#L96-L127)<br><sub>entry.py</sub> | Finds the badge by its colour, because MO2 doesn't say where it drew it. |
|  | [`_BadgeClick._plain_cell`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/entry.py#L314-L332)<br><sub>entry.py</sub> | Draws the cell again, out of sight and not selected. A selected row can have the badge's own colour. |
| [In the Flags column](#in-the-flags-column) | [`FomodContent.getAllContents`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/content.py#L99-L102)<br><sub>content.py</sub> | With the icons in the Flags column (entry.FlagIcons), these are for the Filter panel only. |
|  | [`FlagIcons`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/entry.py#L139-L237)<br><sub>entry.py</sub> | MO2's flags are a fixed list, so this draws the F and the pencil itself, on a see-through layer over that column. One layer for the whole column: asking Python once for every row made the list choppy while mods are being read. |
|  | [`FlagIcons.spans`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/entry.py#L189-L213)<br><sub>entry.py</sub> | A folded separator shows the icons of everything inside it, like MO2 does with its own. |
| [A new face](#a-new-face) | [`icon`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/entry.py#L29-L38)<br><sub>entry.py</sub> | Two versions of the icon: the simple one stays readable where the detailed one can't. |
|  | [`_enlarge`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/entry.py#L84-L91)<br><sub>entry.py</sub> | A square icon looks small in MO2's wide buttons, so it gets a little extra. |
| [Being a good guest](#being-a-good-guest) | [`show_button`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/entry.py#L47-L79)<br><sub>entry.py</sub> | Puts the F button on MO2's top bar. If the bar isn't found, nothing happens. |
|  | [`_BadgeClick.eventFilter`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/entry.py#L336-L372)<br><sub>entry.py</sub> | Watches for clicks on a badge. If this ever fails, it switches itself off until the next start. |

<!-- /code -->

<!-- timeline -->

## Timeline

10 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;23,&nbsp;10:16](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7fc8be2?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | The orange F in Mod Organizer's mod list, with a filter | Suggested by Andyg65 |
| [Dec&nbsp;23,&nbsp;14:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/da29a76?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | An F button on the top bar. Clicking a mod's F opens the window at that mod | The Tools menu was a long way to go |
| [Dec&nbsp;23,&nbsp;14:04](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2cca89f) | 🟠&nbsp;Fix | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | Clicking the F works with orange themes | The plugin looks for orange, and the selected row was orange too |
| [Dec&nbsp;23,&nbsp;14:12](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b2e1862?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | The blue pencil for mods with edited config files | The same idea, for your own changes |
| [Dec&nbsp;23,&nbsp;21:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/72f6edf?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A new icon: the F is a green rose vine in a red and black frame. A detailed one for large sizes, a simple one for small | The plain orange F could have been anybody's |
| [Dec&nbsp;23,&nbsp;21:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/72f6edf?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Badges can be clicked on coloured rows | Mod Organizer colours rows when mods conflict, and the icon could get lost in it |
| [Dec&nbsp;23,&nbsp;21:59](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/5f2392a?short_path=d421002#diff-d42100219c4c46b7370cd7b64f72c8df1311b71cbb7ebf8186127b1465c2674a) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The top bar button shows the detailed icon, slightly larger | A square icon looked smaller than its neighbours |
| [Dec&nbsp;23,&nbsp;22:06](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/d40b3c4?short_path=d421002#diff-d42100219c4c46b7370cd7b64f72c8df1311b71cbb7ebf8186127b1465c2674a) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Clicking the top bar button could crash Mod Organizer | Came with the larger button: Python cleaned up the function behind it |
| [Dec&nbsp;24,&nbsp;21:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b3bc6e3?short_path=d421002#diff-d42100219c4c46b7370cd7b64f72c8df1311b71cbb7ebf8186127b1465c2674a) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The F and the pencil can be in the Flags column | They say something about a mod, like Mod Organizer's own flags |
| [Dec&nbsp;24,&nbsp;22:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/db0145a?short_path=d421002#diff-d42100219c4c46b7370cd7b64f72c8df1311b71cbb7ebf8186127b1465c2674a) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Folded separators show the icons of the mods inside | In a folded list there was nothing to see |

<!-- /timeline -->

## What isn't certain

- Clicking a badge relies on how Mod Organizer looks today. It was tried on version 2.5.2, and a later version could break it.
- It looks for a colour, so a theme with similar green or blue icons could confuse it. On a green row with very narrow columns (icons under about 9 pixels) the F can't always be clicked.
- If two mods have the very same files at the top, it may not know which is which, and shows no badge.

**What it's meant to do:** Show at a glance which mods are FOMODs or have your edits, and get you there in one click.

**What to expect:** The badges and filters should work on Mod Organizer 2.5 and up. If a click does nothing, everything can still be reached through the window.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>content.py</code> (3 parts)</summary>

**`FomodContent._mod_of`**: MO2 doesn't say which mod it's asking about, so it's worked out from the names at the top of the file list. [Lines 81 to 94](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/content.py#L81-L94)

```python
def _mod_of(self, tree):
    """Which mod folder this file tree is."""
    for getter in ('name', 'path'):
        try:
            n = str(getattr(tree, getter)() or '').replace('\\', '/').rstrip('/').split('/')[-1].lower()
        except Exception:
            n = ''
        if n and (n in self._names or os.path.isdir(os.path.join(self._mods_path(), n))):
            return n
    try:
        top = frozenset(e.name().lower() for e in tree if e.name().lower() != 'meta.ini')
    except Exception:
        return None
    return self._sig.get(top)
```

**`FomodContent.getAllContents`**: With the icons in the Flags column (entry.FlagIcons), these are for the Filter panel only. [Lines 99 to 102](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/content.py#L99-L102)

```python
def getAllContents(self):
    hide = self._tool._on('icons_in_flags')
    return [mobase.ModDataContent.Content(CONTENT_ID, 'FOMOD', ICON, hide),
            mobase.ModDataContent.Content(EDITED_ID, 'File Edited', EDITED_ICON, hide)]
```

**`register`**: Adds the F and the pencil to MO2's Content column. The filters come with them. [Lines 120 to 136](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/content.py#L120-L136)

```python
def register(tool):
    """Add the content type to MO2 (2.5+). Returns the feature, or None if this MO2 can't."""
    try:
        feat = FomodContent(tool)
        gf = tool._org.gameFeatures()
        try:
            gf.registerFeature(feat, 0, False)
        except TypeError:
            gf.registerFeature([tool._org.managedGame().gameName()], feat, 0, False)
        engine.act('read', tool._org.modsPath(), 'Added "FOMOD" to MO2\'s filters' + ('' if tool._on('icons_in_flags') else ' and Content column'))
        return feat
    except Exception as e:
        try:
            tool._history.add('FOMOD content icon unavailable', [f'This MO2 doesn\'t accept it: {e}'])
        except Exception:
            pass
        return None
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/content.py)

</details>

<details><summary><code>entry.py</code> (8 parts)</summary>

**`icon`**: Two versions of the icon: the simple one stays readable where the detailed one can't. [Lines 29 to 38](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/entry.py#L29-L38)

```python
def icon():
    """The plugin's own icon: detailed in the top bar, simple where it's tiny (menus, window titles)."""
    i = QIcon()
    big = QPixmap(APP_ICON)
    for z in (16, 20, 24):
        i.addPixmap(QPixmap(ICON).scaled(z, z, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
    for z in range(28, 129, 4):                         # the top bar's button can be any size: have one that fits
        i.addPixmap(big.scaled(z, z, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
    i.addPixmap(big)
    return i
```

**`show_button`**: Puts the F button on MO2's top bar. If the bar isn't found, nothing happens. [Lines 47 to 79](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/entry.py#L47-L79)

```python
def show_button(tool, on):
    """Add or remove the top bar button. Returns True if it's there afterwards."""
    window = _state['window']
    bar = _toolbar(window) if window is not None else None
    if bar is None:
        return False
    for a in bar.actions():
        if a.objectName() == BUTTON:
            bar.removeAction(a)
            a.deleteLater()
    _state['button'] = None
    if not on:
        return False
    a = QAction(icon(), 'Fomod && Config Manager', bar)
    a.setObjectName(BUTTON)
    a.setToolTip(tr('Open Fomod & Config Manager'))
    a.setStatusTip(tr('Open Fomod & Config Manager: patches, installer choices and config files'))
    a.triggered.connect(lambda _=False: tool.display())
    _state['button'] = a
    # MO2 keeps your programs' buttons right before its last separator: join them there
    seps = [x for x in bar.actions() if x.isSeparator()]
    if seps:
        bar.insertAction(seps[-1], a)
    else:
        bar.addAction(a)
    if _state['bar'] is not bar:
        _state['bar'] = bar
        bar.iconSizeChanged.connect(_enlarge)           # MO2 can change the size of its buttons while it runs
    _enlarge()
    b = bar.widgetForAction(a)
    if b is not None and hasattr(b, 'pressed'):
        crashcatch.watch(b, 'MO2\'s top bar', 'F')
    return True
```

**`_enlarge`**: A square icon looks small in MO2's wide buttons, so it gets a little extra. [Lines 84 to 91](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/entry.py#L84-L91)

```python
def _enlarge(_size=None):
    """The button's icon is square, so in MO2's wide buttons it looks smaller than the rest: give it a little extra."""
    bar, a = _state['bar'], _state['button']
    b = bar.widgetForAction(a) if bar is not None and a is not None else None
    if b is not None and hasattr(b, 'setIconSize'):
        z = bar.iconSize()
        side = round(min(z.width(), z.height()) * 1.12)
        b.setIconSize(QSize(max(side, z.width()), side))
```

**`_badge_span`**: Finds the badge by its colour, because MO2 doesn't say where it drew it. [Lines 96 to 127](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/entry.py#L96-L127)

```python
def _badge_span(image, blue=False):
    """Where the F badge (or the blue pencil) is drawn in a picture of the cell: (left, right) in pixels, or None. Found
    by its colour (the F is green): MO2 doesn't tell plugins where it puts each icon, and shrinks them to a few pixels when
    the column is narrow. MO2 also colours whole rows (green and red for conflicts), so only what differs from the row counts."""
    edge = Counter(image.pixelColor(min(1, image.width() - 1), y).rgb() for y in range(image.height())).most_common(1)[0][0]
    row = QColor(edge)

    def ours(x, y):
        c = image.pixelColor(x, y)
        r, g, b = c.red(), c.green(), c.blue()
        if abs(r - row.red()) + abs(g - row.green()) + abs(b - row.blue()) < 50:
            return False
        if blue:
            return b > 150 and b - r > 75 and b - g > 40 and g - r > 25
        return g > 62 and g - r > 26 and g - b > 26

    spans, start, last = [], None, None
    for x in range(image.width()):
        if sum(ours(x, y) for y in range(image.height())) >= 2:
            if start is None or x - last > 2:
                start = x
                spans.append([x, x])
            spans[-1][1] = last = x
    r = image.devicePixelRatio()
    spans = [(a, b) for a, b in spans if (3 if blue else 2) * r <= b - a + 1 <= 20 * r]     # wider: a row coloured by the user
    if not spans:
        return None
    a, b = spans[-1]                                    # content types of plugins come last
    if not blue:                                        # the F is inside a frame, which is part of the badge too
        w = (b - a + 1) / F_WIDTH
        a, b = max(0, a - F_LEFT * w), min(image.width() - 1, b + (1 - F_LEFT - F_WIDTH) * w)
    return a, b
```

**`FlagIcons`**: MO2's flags are a fixed list, so this draws the F and the pencil itself, on a see-through layer over that column. One layer for the whole column: asking Python once for every row made the list choppy while mods are being read. [Lines 139 to 237](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/entry.py#L139-L237)

<details><summary>Show all 99 lines</summary>

```python
class FlagIcons(QWidget):
    """The F and the blue pencil in MO2's Flags column, after MO2's own flags. Clicks go through to the list."""

    def __init__(self, view, tool):
        super().__init__(view)
        self.view, self.tool, self.known, self.asked = view, tool, (set(), set()), False
        self.drawn = [0, 0, 0]                          # times drawn, and the rows and icons of the last time
        self.col = _column(view, 'Flags', 2)
        self.pics = {'fomod': QIcon(ICON), 'edited': QIcon(EDITED_ICON)}
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        h = view.header()
        for s in (h.sectionResized, h.sectionMoved, h.geometriesChanged, view.horizontalScrollBar().valueChanged):
            s.connect(self.place)
        self.place()
        QTimer.singleShot(1000, lambda: (self.place(), self.raise_()))      # once MO2's window has settled

    def note(self):
        """One line in the activity log, for when somebody doesn't see the icons."""
        g, (fomod, edited) = self.geometry(), self._mods()
        engine.act('open', 'MO2 window', f'Flags column: {"shown" if self.isVisible() else "hidden"}, {g.width()}x{g.height()} at {g.x()},{g.y()}. Drawn '
                   f'{self.drawn[0]} times, last: {self.drawn[2]} icons in {self.drawn[1]} rows. Known: {len(fomod)} FOMODs, {len(edited)} edited')

    def place(self, *_a):
        """Exactly over the column, wherever it was moved to."""
        h, port = self.view.header(), self.view.viewport().geometry()
        r = QRect(port.x() + h.sectionViewportPosition(self.col), port.y(), h.sectionSize(self.col), port.height()).intersected(port)
        self.setVisible(not h.isSectionHidden(self.col) and not r.isEmpty())
        if self.geometry() != r:
            self.setGeometry(r)
            self.raise_()

    def _mods(self):
        c = getattr(self.tool, '_content', None)
        if c is not None and c._fomod is not None:
            self.known, self.asked = (c._fomod, c._edited), False
        elif c is not None and not self.asked:          # not read yet, or something changed: read it once, draw the last ones until then
            self.asked = True
            QTimer.singleShot(300, self._read)
        return self.known

    def _read(self):
        c = getattr(self.tool, '_content', None)
        if c is not None and c._fomod is None:
            c._load()
        self.update()

    # NOTE: A folded separator shows the icons of everything inside it, like MO2 does with its own.
    # More: docs/how-it-was-made/badges.md#in-the-flags-column
    def spans(self, ix, folded=True):
        """{'fomod' or 'edited': (left, right)} in this cell. MO2 puts its flags at 4, 24, 44... if there's room for them."""
        first, model = ix.sibling(ix.row(), 0), ix.model()
        kids = model.rowCount(first)
        inside = [model.index(i, 0, first) for i in range(kids)] if kids and folded and not self.view.isExpanded(first) else []
        names = {str(x.data() or '').lower() for x in [first] + inside}
        kinds = [k for k, key, mods in zip(('fomod', 'edited'), ('content_icon', 'edited_icon'), self._mods())
                 if not names.isdisjoint(mods) and self.tool._on(key)]
        if not kinds:
            return {}
        # The tooltip has one line for each of MO2's flags. Notes have their own text in it, in italics. A separator has one line without a flag.
        flags = set()
        for x in [ix] + [k.sibling(k.row(), self.col) for k in inside]:
            for t in str(x.data(Qt.ItemDataRole.ToolTipRole) or '').split('<br>'):
                if t.strip() and (t.startswith('<i>') or not (kids and x == ix)):
                    flags.add('note' if t.startswith('<i>') else t)
        n = len(flags)
        width = self.view.header().sectionSize(self.col)
        start = 4 + n * (min(16, max(1, width // n - 4)) + 4) if n else 4
        size = min(16, (width - start) // len(kinds) - 4)
        if size < 8:                                    # no room left: over the last flags, or they couldn't be seen at all
            size = min(12, max(4, width // len(kinds) - 4))
            start = max(0, width - len(kinds) * (size + 2))
            return {k: (start + i * (size + 2), start + i * (size + 2) + size) for i, k in enumerate(kinds)}
        return {k: (start + i * (size + 4), start + i * (size + 4) + size) for i, k in enumerate(kinds)}

    def paintEvent(self, _e):
        try:
            v, h = self.view, self.view.header()
            left = h.sectionViewportPosition(self.col)
            off = left + v.viewport().x() - self.x()    # not 0 if the column is partly scrolled out
            ix, bottom = v.indexAt(QPoint(max(left, 0) + 1, 1)), self.height()
            p, rows, icons = QPainter(self), 0, 0
            try:
                while ix.isValid():
                    ix = ix.sibling(ix.row(), self.col)
                    r = v.visualRect(ix)
                    if r.top() > bottom:
                        break
                    rows += 1
                    for k, (a, b) in self.spans(ix).items():
                        icons += 1
                        self.pics[k].paint(p, QRect(off + a, r.top() + (r.height() - (b - a)) // 2, b - a, b - a))
                    ix = v.indexBelow(ix)
            finally:
                p.end()
            self.drawn = [self.drawn[0] + 1, rows, icons]
        except Exception as e:
            QTimer.singleShot(0, lambda e=e: _flags_off(self.tool, e))
```

</details>

**`FlagIcons.spans`**: A folded separator shows the icons of everything inside it, like MO2 does with its own. [Lines 189 to 213](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/entry.py#L189-L213)

```python
def spans(self, ix, folded=True):
    """{'fomod' or 'edited': (left, right)} in this cell. MO2 puts its flags at 4, 24, 44... if there's room for them."""
    first, model = ix.sibling(ix.row(), 0), ix.model()
    kids = model.rowCount(first)
    inside = [model.index(i, 0, first) for i in range(kids)] if kids and folded and not self.view.isExpanded(first) else []
    names = {str(x.data() or '').lower() for x in [first] + inside}
    kinds = [k for k, key, mods in zip(('fomod', 'edited'), ('content_icon', 'edited_icon'), self._mods())
             if not names.isdisjoint(mods) and self.tool._on(key)]
    if not kinds:
        return {}
    # The tooltip has one line for each of MO2's flags. Notes have their own text in it, in italics. A separator has one line without a flag.
    flags = set()
    for x in [ix] + [k.sibling(k.row(), self.col) for k in inside]:
        for t in str(x.data(Qt.ItemDataRole.ToolTipRole) or '').split('<br>'):
            if t.strip() and (t.startswith('<i>') or not (kids and x == ix)):
                flags.add('note' if t.startswith('<i>') else t)
    n = len(flags)
    width = self.view.header().sectionSize(self.col)
    start = 4 + n * (min(16, max(1, width // n - 4)) + 4) if n else 4
    size = min(16, (width - start) // len(kinds) - 4)
    if size < 8:                                    # no room left: over the last flags, or they couldn't be seen at all
        size = min(12, max(4, width // len(kinds) - 4))
        start = max(0, width - len(kinds) * (size + 2))
        return {k: (start + i * (size + 2), start + i * (size + 2) + size) for i, k in enumerate(kinds)}
    return {k: (start + i * (size + 4), start + i * (size + 4) + size) for i, k in enumerate(kinds)}
```

**`_BadgeClick._plain_cell`**: Draws the cell again, out of sight and not selected. A selected row can have the badge's own colour. [Lines 314 to 332](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/entry.py#L314-L332)

```python
def _plain_cell(self, ix, cell):
    """The cell as MO2 draws it, but not selected and not under the mouse: a theme can give those rows any colour."""
    v = self.view
    o = QStyleOptionViewItem()
    o.initFrom(v)
    o.widget = v
    o.rect = QRect(0, 0, cell.width(), cell.height())
    o.state = QStyle.StateFlag.State_Enabled
    o.decorationSize = v.iconSize()
    r = v.devicePixelRatioF()
    image = QImage(max(1, round(cell.width() * r)), max(1, round(cell.height() * r)), QImage.Format.Format_RGB32)
    image.setDevicePixelRatio(r)
    image.fill(v.palette().base().color())
    p = QPainter(image)
    try:
        v.itemDelegateForIndex(ix).paint(p, o, ix)
    finally:
        p.end()
    return image
```

**`_BadgeClick.eventFilter`**: Watches for clicks on a badge. If this ever fails, it switches itself off until the next start. [Lines 336 to 372](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/entry.py#L336-L372)

```python
def eventFilter(self, obj, ev):
    try:
        t = ev.type()
        if t == QEvent.Type.Resize and _state['flags'] is not None:
            QTimer.singleShot(0, _state['flags'].place)
        if t == QEvent.Type.MouseButtonPress:
            self.mod = None
            if ev.button() == Qt.MouseButton.LeftButton and ev.modifiers() == Qt.KeyboardModifier.NoModifier:
                self.seen = (None, {})              # look again: the icons may have changed
                self.mod = self._mod_at(ev.position().toPoint(), note=True)
                if self.mod:
                    crashcatch.step(f'Clicked the {"pencil" if self.mod[1] == "edited" else "F"} of "{self.mod[0]}" in MO2\'s mod list')
        elif t == QEvent.Type.MouseButtonRelease and self.mod:
            mod, self.mod = self.mod, None
            if self._mod_at(ev.position().toPoint()) == mod:        # not a drag that started on it
                QTimer.singleShot(0, lambda: self.tool.open_edited(mod[0]) if mod[1] == 'edited'
                                  else self.tool.show_mod(mod[0]))
        elif t == QEvent.Type.ToolTip:
            hit = self._mod_at(ev.pos())
            if hit:                                 # anywhere else MO2 shows its own
                QToolTip.showText(ev.globalPos(), self._tip(*hit), self.view.viewport())
                return True
        elif t in (QEvent.Type.MouseMove, QEvent.Type.HoverMove, QEvent.Type.Leave):
            hand = t != QEvent.Type.Leave and self._mod_at(ev.position().toPoint()) is not None
            if hand != self.hand:
                self.hand = hand
                if hand:
                    self.view.viewport().setCursor(Qt.CursorShape.PointingHandCursor)
                else:
                    self.view.viewport().unsetCursor()
        elif t == QEvent.Type.MouseButtonDblClick and self._mod_at(ev.position().toPoint()):
            return True                             # or MO2's own mod window would open on top
    except Exception as e:
        from . import crashlog
        self.view.viewport().removeEventFilter(self)
        crashlog.log('Clicking the F badge stopped working (switched off until the next start)', repr(e))
    return False
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/entry.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
