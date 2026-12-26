# How it was made: The installer

<!-- navigator -->

| ← [Doesn't slow MO2 down](speed.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Missing a mod? It tells you which one](missing-mod.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Reading the installer](#reading-the-installer) · [Remembering your choices](#remembering-your-choices) · [Giving every option a tag](#giving-every-option-a-tag) · [What does an option do?](#what-does-an-option-do) · [The new look](#the-new-look) · [The page dots](#the-page-dots) · [Without the mouse](#without-the-mouse) · [What went wrong first](#what-went-wrong-first) · [If it fails](#if-it-fails) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** **The installer** (you are here) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** it's a FOMOD installer written from scratch, which knows what you have, what you picked last time, and what each option is for.

## The idea

You install a patch hub, pick the patches for the mods you have, and move on. Fifty mods later you install it again, and every tick is gone. The installer already asks all the questions, so it should also remember the answers, and point at the options that matter for your list.

![The installer: page dots, a key of all tags, and what the selected option needs](../images/installer.png)

*The finished installer. The page dots, the tags and the "Needs" list all come from the steps below.*

## Reading the installer

A FOMOD is a script (`ModuleConfig.xml`) inside the download. It lists pages, groups and options, which files each option installs, and conditions like "only if this plugin is active".

The first building block was a reader for that format, made from its public description. It can answer three questions for any set of ticks:

1. Which pages are visible?
2. Which options are required, recommended or not usable?
3. Which files get installed, and which one wins if two options bring the same file?

It works without Mod Organizer or a window, so it can be tested on its own.

## Remembering your choices

After an install, your choices are saved in the mod's own `meta.ini`. They stay with the mod if you move or copy it. When you install it again, they're looked up in this order:

1. **The saved choices.**
2. **FOMOD Plus's saved choices,** if you used it before. Only its saved data is read, none of its code is used.
3. **The files you have.** For every option: are all of its files in the mod? If so, it was probably picked.

The third one has a catch: two options can install files with the same names. Then the contents are compared (see [Preferences](preferences.md)). If that doesn't settle it either, the installer says it can't tell instead of guessing.

![Saved choices, then FOMOD Plus, then your files](../images/making/installer-memory.png)

*Mock-up. The mod and its options are made up, and the files are shortened. The order of the three steps is real.*

## Giving every option a tag

Roughly, these are the questions it asks:

| Question | Tag |
|---|---|
| Did you set a tag yourself? | Yours wins |
| Is it a patch for another mod, and you have that mod? | **Needs patch**, or **Installed** once you have it |
| ...but another version is ticked in a pick-one group? | **Other option picked** |
| ...but something you ticked already brings it? | **Covered** |
| ...but the author says it's old, or only for some setups? | **Read first** |
| Is it a patch for a mod you don't have? | **Not needed yet**, or **Not needed** if it's ticked |
| Is it made for another game version? | **Wrong version** |
| Is it about how things look? | **Look** |
| Anything else | Language, Version, Setting, Extra... |

How it decides what counts as a real patch is on the [FOMODs tab page](fomods-tab.md#what-counts-as-a-patch). The [page dots](#the-page-dots) add up the tags on each page.

## What does an option do?

"Installs 1 file: DesyncBirdsOfPrey_All.patch" is true, but it only helps if you know what a `.patch` is. So the panel has an **Effect** line, which says what each kind of file does:

![An option with one .patch file: nothing changes in the game yet, DynDOLOD.exe reads it](../images/effect.png)

It goes by the file's name and place, not by what's in it. Some files do nothing in the game until a tool uses them, like DynDOLOD's `.patch` files or BodySlide's. If that's all an option has, it says **Nothing changes in the game yet**, so you don't look for a change that isn't there. If it doesn't know a kind of file, it says that too.

## The new look

The first window did a lot, but it showed all of it at once: a key with twenty tags in as many colors, four lines of explanation, and rows of grey buttons. The page itself only got the lower half.

**The first sample went too far the other way.** It had a menu with the pages on the left, like the main window. The answer was that it no longer felt like an installer. Everybody who mods knows that layout: the options on the left, a picture and a text on the right, Back, Next and Cancel below. So that stayed.

What makes this installer different is on the lines themselves:

- **A small purple light** in front of everything you picked last time. It stays on if you untick it, so you can always see what you had.
- **A tag on every option.** They have the names and colors from the rest of the plugin. Only the teal ones are special to the installer, because only an installer asks for them: Look, Setting, Version, Language, Extra, Add-on and Recommended.
- **At the end of the line** what changes: "will be added" or "will be removed".
- **The page dots,** which show where there's still something to do.
- **On the right** what the tag means for you, what the option needs and from which mod, what it does in your game, and who wins if another mod has the same files.

A right-click shows the answers that fit that tag. The full list of tags is one step further.

You can also do it all [without the mouse](#without-the-mouse).

The summary has three boxes: added, removed, and the same as last time. A click on a line goes to that option.

It also got faster. For every option, it worked out again what the whole page allows. Now it remembers that while a page is being drawn. On the biggest installer in the test, a page takes 0.14 seconds instead of 0.32.

## The page dots

The dots had eight meanings. Teal only said "this page has choices of your own", so it looked important while there was nothing to do. And red stayed red after you had ticked the patch, so a page never looked finished.

Now a dot answers one question: **is there still something to do here?**

| Dot | What it says |
|---|---|
| Red, with a number | That many needed patches aren't picked yet |
| Yellow, **!** | Something to check: read it first, or a ticked patch you don't need |
| Purple, **?** | The plugin has a question for you. It stays until you answer it, or tick the option |
| Green | You've been here, and nothing is left to do |
| Green, with a check | The same, and you changed something here |
| Hollow | You haven't been here yet, and there's nothing special |

"Changed" means different from last time. For a new mod, it means different from what the installer picks by itself. Red, yellow and purple also show on pages you haven't been to, so you can see from the first page where you're needed.

The white ring is the page you're on. The square is the summary. It turns green if every page is.

Behind the dots stands **(module key)**, in small teal text. Point at it to see what every dot, the purple light and the tag colors mean. The old key was always open and took up a quarter of the window.

## Without the mouse

| Key | What it does |
|---|---|
| Left, right | The page before, the next page |
| Up, down | The option above or below, also in the next group |
| Space, or Shift | Ticks or unticks that option |
| Shift + up or down | Ticks one box after the other. Back puts them back to how they were |
| Enter | Next. On the summary: Install |

**Going over an option never picks it.** Normally the arrow keys change your pick in a "pick one" group. If you only look around, you can lose a choice without noticing. Here that takes Space or Shift. For the same reason, Shift with an arrow key only moves in such a group.

**The arrows stop at the summary, and Enter only counts once if you hold it.** Otherwise a key that's held a bit too long would go through every page and install. In the name field the keys work on the text, as usual.

## What went wrong first

![A made-up page: at first almost everything said Needs patch, now only the real patch does](../images/making/installer-tags.png)

*Mock-up. A made-up installer that puts several real mistakes on one page. An early version didn't show exactly this.*

- **It called too much a patch.** Outfits, standalone versions and a mod's own extras all showed as "Needs patch". The rules were tightened, and checked against 62 real installers.
- **"Install Everything" confused it.** That option installs every patch without ticking any, so all of them showed as missing. Now it also looks at which files are there, and at which pages your pick hides. darkphoenixff4 reported it.
- **Flipping pages was slow.** Every tag had its own style, and hovering read files from the disk. Now a window has one shared style, and the file lists are read once in the background.
- **It blocked options.** If an installer marks an option as not usable, most installers won't let you tick it. The author can't know every setup, so here you can pick it anyway. You're told why it was marked, and the choice is remembered.

![The summary page before Install, with what changed since last time](../images/installer-summary.png)

*The summary page: the same rules, run once more, show what will change before you install.*

## If it fails

If an installer can't be read, you get the error and can use Mod Organizer's own installer instead.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Reading the installer](#reading-the-installer) | [`Dep.evaluate`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/fomod.py#L53-L57)<br><sub>fomod.py</sub> | Answers a condition like "only if this plugin is active". Conditions can hold other conditions. |
|  | [`parse`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/fomod.py#L216-L259)<br><sub>fomod.py</sub> | Turns the installer script (ModuleConfig.xml) into pages, groups and options. No window or MO2 needed, so it can be tested alone. |
|  | [`Session`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/fomod.py#L311-L456)<br><sub>fomod.py</sub> | One run through an installer: what's ticked, which pages that shows, and which files it installs. |
|  | [`Session.is_visible`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/fomod.py#L337-L342)<br><sub>fomod.py</sub> | A page can depend on what you ticked before it, so this is asked again after every tick. |
|  | [`Session.plan`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/fomod.py#L418-L435)<br><sub>fomod.py</sub> | Which files get installed with these ticks, in order. If two options bring the same file, the higher priority wins. |
| [Remembering your choices](#remembering-your-choices) | [`load_fomodplus_db`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py#L1005-L1037)<br><sub>engine.py</sub> | Reads choices that FOMOD Plus saved, if you used it. Only its data is read, none of its code is used. |
|  | [`infer_record`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py#L1196-L1259)<br><sub>engine.py</sub> | No saved choices? Then work them out: an option whose files are all in the mod was probably picked. |
|  | [`previous_from_record`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/fomod.py#L468-L475)<br><sub>fomod.py</sub> | Turns saved choices back into ticks. They're kept by page and group name, so a newer version may have more pages. |
|  | [`PatchWatchInstaller.onInstallationEnd`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L2288-L2300)<br><sub>installer.py</sub> | Only now is the install really done, so only now are your choices saved in the mod's meta.ini. |
|  | [`PatchWatchInstaller._install`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L2324-L2590)<br><sub>installer.py</sub> | The whole install from start to finish: read the installer, look up your last choices, show the window, hand the files to MO2. |
| [Giving every option a tag](#giving-every-option-a-tag) | [`wrong_version`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py#L352-L367)<br><sub>engine.py</sub> | Is this option made for another game version? Understands ranges like "1.5.97-1.6+". |
|  | [`caution`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py#L975-L982)<br><sub>engine.py</sub> | Finds the sentence where the author says a patch is old or only for some setups: "Read first". |
|  | [`covered_by`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py#L1069-L1080)<br><sub>engine.py</sub> | A merged patch can replace several single ones. Those then show as "Covered", not as missing. |
|  | [`InstallerDialog._auto_tag`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L1503-L1585)<br><sub>installer.py</sub> | Decides an option's tag by asking questions in a fixed order. The first one that fits wins. |
| [What does an option do?](#what-does-an-option-do) | [`effects`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/filekinds.py#L59-L75)<br><sub>filekinds.py</sub> | Sorts an option's files by what they do. File names alone don't tell you much, and some files only do something in a tool, not in the game. |
| [The new look](#the-new-look) | [`TAGS`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L45-L71)<br><sub>installer.py</sub> | The names and colors are the ones from the other pages. Only the teal ones are the installer's own, because only an installer asks for those choices. |
|  | [`_in_one_go`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L698-L708)<br><sub>installer.py</sub> | Which options a page allows depends on everything you picked before it, so it takes a while to work out. It was asked again for every option. Now it's remembered while a page is being drawn, because nothing can change in between. |
|  | [`InstallerDialog._turn`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L1911-L1915)<br><sub>installer.py</sub> | The left and right arrow keys turn the pages. They stop at the summary: installing always takes a real click or Enter. While you type a name they move in the text, as usual. |
|  | [`Light`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/instlook.py#L33-L57)<br><sub>instlook.py</sub> | What you picked last time has a small purple light in front of it. It stays on if you untick it, so you can always see what you had. |
| [The page dots](#the-page-dots) | [`DOT_COLOURS`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L40-L40)<br><sub>installer.py</sub> | A dot only answers one question: is there still something to do on that page? What kind of choices it has doesn't matter for that, so those have no color of their own. |
|  | [`module_key`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L617-L647)<br><sub>installer.py</sub> | What every dot, light and tag color means. The pictures are made by the same code that draws them in the window, so the key can't say something else than what you see. |
|  | [`InstallerDialog._page_info`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L1591-L1637)<br><sub>installer.py</sub> | Adds up the tags on a page for its dot. Red: patches to pick. Yellow: something to check. Purple: something to define. Something you only have to read is done once you've been there. A question stays until it's answered. |
| [Without the mouse](#without-the-mouse) | [`InstallerDialog._move`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L1920-L1934)<br><sub>installer.py</sub> | Up and down go from option to option, also into the next group. Going over an option never picks it: that's what Space is for. In a normal installer the arrows change your pick in a "pick one" group, and then it's easy to lose a choice without noticing. |
|  | [`InstallerDialog._row`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L1988-L2007)<br><sub>installer.py</sub> | Shift and an arrow key tick one box after the other, and going back puts them back to how they were. In a "pick one" group it only moves: ticking them all is impossible, and it would leave you with the last one. |
| [What went wrong first](#what-went-wrong-first) | [`InstallerDialog._own_risk`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L1089-L1100)<br><sub>installer.py</sub> | Options the author marked "not usable" can still be picked. The summary lists them, so you know. |
|  | [`InstallerDialog._everything`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L1155-L1165)<br><sub>installer.py</sub> | "Install Everything" brings patches in without ticking them, so they'd look missing without this. |
|  | [`InstallerDialog._show_summary`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L2038-L2096)<br><sub>installer.py</sub> | The last page: runs the same rules once more, to show what will change before you install. |
| [If it fails](#if-it-fails) | [`PatchWatchInstaller.install`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L2305-L2319)<br><sub>installer.py</sub> | If anything goes wrong in here, you see the error and can use MO2's own installer instead. |

<!-- /code -->

<!-- timeline -->

## Timeline

28 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;22,&nbsp;14:45 | 🟢&nbsp;New | [2.0](TIMELINE.md#20-its-own-installer) | The first installer of its own, written from the public FOMOD format | The plugin shouldn't depend on another installer |
| Dec&nbsp;22,&nbsp;14:45 | 🟢&nbsp;New | [2.0](TIMELINE.md#20-its-own-installer) | Choices are saved in each mod. For mods you already have, they're worked out from the files | On the first start this filled in 62 mods at once |
| [Dec&nbsp;22,&nbsp;18:31](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/3998803?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | It always opens on top, and pages turn faster | It could hide behind another window, and hovering read files from the disk |
| [Dec&nbsp;22,&nbsp;18:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/0c98488?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | Page dots you can click, coloured by what's on the page | So you can go straight to the page that needs you |
| [Dec&nbsp;22,&nbsp;18:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/0c98488?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | The short freeze when changing pages | Every tag had its own style, and all of them were worked out again |
| [Dec&nbsp;22,&nbsp;18:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/67ef892?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | A dot is only yellow while a patch isn't ticked | Otherwise it asks for attention after you've dealt with it |
| [Dec&nbsp;22,&nbsp;21:13](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/87197f5?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | The tag "Other one picked". Tags change while you click | In a pick-one group, the options you didn't pick aren't missing |
| [Dec&nbsp;22,&nbsp;21:32](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c7d369c?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | Choices saved by FOMOD Plus are imported | Switching shouldn't mean starting over. Only its saved data is read |
| [Dec&nbsp;22,&nbsp;21:47](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7331bad?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | The tag "Covered" | A merged patch already brings the single ones |
| [Dec&nbsp;22,&nbsp;22:08](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/daa755d?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | The tag "Read first" | Some authors write that a patch is old, or only for some setups |
| [Dec&nbsp;22,&nbsp;22:12](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/6289373?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | The tag "Add-on" | An extra for another patch isn't a patch you need |
| [Dec&nbsp;22,&nbsp;22:38](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2ef7960?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | Every option gets a tag, and the dots use the same colours | An option without a tag left you wondering whether it had been checked |
| [Dec&nbsp;22,&nbsp;22:42](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/cb028ce?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | "Not needed" gets its own purple | It isn't a warning, just something you can untick |
| [Dec&nbsp;22,&nbsp;23:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/d90adc1) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | It fits on small screens | Dots and buttons ran off the edge |
| [Dec&nbsp;22,&nbsp;23:06](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/011e885) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | A key of all tags, next to the options | Colours only help if you know what they mean |
| [Dec&nbsp;22,&nbsp;23:13](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/236cb21?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | "✚ adding" and "− removing" show what Install will change | A ticked patch looked as if it was installed already |
| [Dec&nbsp;23,&nbsp;08:45](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/9463f1e) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | "Install as" suggests names, like Mod Organizer does | Reported by darkphoenixff4 |
| [Dec&nbsp;23,&nbsp;10:16](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7fc8be2?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | The tag "Setting", and version ranges like "1.5.97-1.6+" | A range that includes your version was marked as wrong |
| [Dec&nbsp;23,&nbsp;12:15](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c5bfae1?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | No option is ever locked. You're told why it was marked | The author can't know every setup, so it's your decision |
| [Dec&nbsp;23,&nbsp;23:09](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/0a512bc?short_path=a0df75d#diff-a0df75d31c63a8e5d55fc9dd325a064b032b60ced588a0be1bd57f797593ffaf) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | An Effect line: what the files of an option do, and if they only do something in a tool | A file name like ".patch" says nothing by itself |
| [Dec&nbsp;25,&nbsp;16:27](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/24ddfb0) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | A new look for the installer, with the tags from the other pages, a purple light for last time, and what changes on each line | It showed everything at once, and a big key with twenty tags took up the top half |
| [Dec&nbsp;25,&nbsp;16:27](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/24ddfb0) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Pages open more than twice as fast | It worked out again for every option what the whole page allows |
| [Dec&nbsp;25,&nbsp;16:32](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/0bbf143) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The left and right arrow keys turn the pages | Quicker than going back and forth to the buttons |
| [Dec&nbsp;25,&nbsp;16:40](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/da40aa0) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The page dots show if there is something left to do, and a check if you changed something | They had eight meanings, and red stayed red after you had picked the patch |
| [Dec&nbsp;25,&nbsp;16:42](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7b51b9c) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | (module key): point at it to see what the dots, the light and the tag colors mean | The old key was always open and took up a lot of room |
| [Dec&nbsp;25,&nbsp;16:42](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7b51b9c) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Step 1 of 4 stood next to five page dots | Your picks can add a page, and the text was not updated |
| [Dec&nbsp;25,&nbsp;16:45](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/3058bcb) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Without the mouse: up and down go through the options, Space ticks, Enter installs on the summary | Going over an option never picks it, and holding a key never installs |
| [Dec&nbsp;25,&nbsp;17:03](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7213d35) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Shift ticks an option, Shift with up or down ticks several boxes | So that it works the same as in the lists |

<!-- /timeline -->

## What isn't certain

- The tags are the plugin's best reading. FOMODs don't say "this is a patch", so some tags will be wrong.
- Choices worked out from your files can be wrong if two options look alike. Saved choices don't have this problem.
- It was tried on the installers of one real mod list. An unusual installer can still behave differently.

**What it's meant to do:** Remember what you picked, and point at the options that matter for your mods.

**What to expect:** Last time's choices are filled in, and most tags are right. When a tag or a choice looks odd, trust the author's description, and right-click the tag to fix it.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>engine.py</code> (5 parts)</summary>

**`wrong_version`**: Is this option made for another game version? Understands ranges like "1.5.97-1.6+". [Lines 352 to 367](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py#L352-L367)

```python
def wrong_version(option, game_version='', group=''):
    """The option is made for another game version (LE / VR, or 1.5.97 on a 1.6 game). A range that takes in your
    version is fine, and what the option itself says counts before what its group is called."""
    for text in (option or '', group or ''):
        if re.search(r'\bVR\s+only\b', text, re.I):
            return tr('VR only')
        if fits_version(text, game_version):
            return None
        if text == option and VR_ALONE.fullmatch(text):
            return 'VR'
        m = WRONGVER.search(text)
        if not m and str(game_version).startswith('1.6'):
            m = WRONGVER_OLDSE.search(text)
        if m:
            return m.group(0)
    return None
```

**`caution`**: Finds the sentence where the author says a patch is old or only for some setups: "Read first". [Lines 975 to 982](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py#L975-L982)

```python
def caution(desc):
    """The sentence of an option's description that says it's old / replaced / only for some setups, or ''."""
    if not desc:
        return ''
    for sent in re.split(r'(?<=[.!?])\s+|\n+', desc):
        if CAUTION.search(sent):
            return sent.strip()
    return ''
```

**`load_fomodplus_db`**: Reads choices that FOMOD Plus saved, if you used it. Only its data is read, none of its code is used. [Lines 1005 to 1037](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py#L1005-L1037)

```python
def load_fomodplus_db(instance_dir):
    """FOMOD Plus's fomod.db (a JSON list in the MO2 instance folder) -> {key: record}, keyed by
    'name:<display name lower>' and 'id:<nexus mod id>'."""
    path = os.path.join(instance_dir, 'fomod.db')
    if not os.path.isfile(path):
        return {}
    try:
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
    except Exception:
        return {}
    act('read', path, 'Read FOMOD Plus choices (for importing)')
    out = {}
    for m in data if isinstance(data, list) else []:
        steps, order = {}, []
        for o in m.get('options') or []:
            sk = o.get('step') or ''
            if sk not in steps:
                steps[sk] = {}
                order.append(sk)
            grp = steps[sk].setdefault(o.get('group') or '', [])
            if o.get('selectionState') == 'Selected' and o.get('name'):
                grp.append(o['name'])
        if not order:
            continue
        rec = {'v': 1, 'source': 'imported', 'from': 'FOMOD Plus',
               'steps': [{'name': sk, 'groups': [{'name': g, 'selected': sel} for g, sel in steps[sk].items()]}
                         for sk in order]}
        if m.get('displayName'):
            out['name:' + m['displayName'].strip().lower()] = rec
        if m.get('modId'):
            out[f'id:{m["modId"]}'] = rec
    return out
```

**`covered_by`**: A merged patch can replace several single ones. Those then show as "Covered", not as missing. [Lines 1069 to 1080](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py#L1069-L1080)

```python
def covered_by(rows):
    """A patch you need is already covered when a merged patch you installed from the same installer needs
    every mod it needs, and more ("Merged patch - All-in-One" covers the single "Dawnstar" patch). Marked as
    the other option picked, with the merged one named."""
    done = [r for r in rows if r['status'] == STATUS_DONE and r.get('_outside')
            and is_merged(r['option'], r.get('dests'))]
    for r in rows:
        if r['status'] != STATUS_TODO or not r.get('_outside'):
            continue
        big = next((d for d in done if d is not r and set(r['_outside']) < set(d['_outside'])), None)
        if big is not None:
            r['status'], r['covered_by'] = STATUS_ALT, big['option']
```

**`infer_record`**: No saved choices? Then work them out: an option whose files are all in the mod was probably picked. [Lines 1196 to 1259](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py#L1196-L1259)

<details><summary>Show all 64 lines</summary>

```python
def infer_record(raw_xml, names, mod_files):
    """Work out which options an already-installed mod was installed with, from its files.
    Returns (record dict, number of groups we couldn't decide)."""
    try:
        from . import fomod as fm
    except ImportError:
        import fomod as fm
    m = fm.parse(raw_xml)
    prefix = ''
    for n in names:
        nn = norm(n)
        if nn.endswith('fomod/moduleconfig.xml'):
            prefix = n.replace('\\', '/')[:len(n) - len('fomod/moduleconfig.xml')]
            break
    have = set(mod_files)

    def present(ops):
        exp = fm.expand(ops, names, prefix)
        tg = [k for k in exp if not k.startswith('fomod/')]
        if not tg:
            return None, 0
        hit = sum(1 for k in tg if k in have or (k.endswith('_kid.ini') and
                                               'keyworditemdistributor/' + k.split('/')[-1] in have))
        return hit == len(tg) or (len(tg) > 10 and hit >= 0.9 * len(tg)), len(tg)

    # flags that conditional installs prove were set (their files are present)
    evidence = set()
    for dep, ops in m.conditional:
        ok, n = present(ops)
        if ok:
            for it in dep.items:
                if isinstance(it, tuple) and it[0] == 'flag':
                    evidence.add((it[1], it[2]))
    steps, unsure = [], 0
    for st in m.steps:
        groups = []
        for g in st.groups:
            scores = []
            for p in g.plugins:
                ok, n = present(p.files)
                if ok is None:      # no files: judge by flags it sets
                    fl = set(p.flags.items())
                    ok = bool(fl) and fl <= evidence
                    n = len(fl) if ok else 0
                scores.append((p.name, bool(ok), n))
            if g.type == 'SelectAll':
                picked = [p.name for p in g.plugins]
            else:
                picked = [nm for nm, ok, n in scores if ok]
                if g.type in ('SelectExactlyOne', 'SelectAtMostOne') and len(picked) > 1:
                    best = max(n for nm, ok, n in scores if ok)
                    top = [nm for nm, ok, n in scores if ok and n == best]
                    if len(top) == 1:
                        picked = top
                    else:
                        picked, unsure = None, unsure + 1
            if picked is None:
                groups.append({'name': g.name, 'selected': [], 'unsure': True})
            else:
                groups.append({'name': g.name, 'selected': picked})
        steps.append({'name': st.name, 'groups': groups})
    import datetime
    return ({'v': 1, 'source': 'scanned', 'date': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
             'steps': steps, 'flags': {}}, unsure)
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/engine.py)

</details>

<details><summary><code>filekinds.py</code> (1 part)</summary>

**`effects`**: Sorts an option's files by what they do. File names alone don't tell you much, and some files only do something in a tool, not in the game. [Lines 59 to 75](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/filekinds.py#L59-L75)

```python
def effects(files):
    """files: paths inside the mod. [(name, how many, what they do, flag)], most important first."""
    n, stems = {}, {os.path.splitext(f)[0].lower() for f in files if f.lower().endswith(('.esp', '.esm', '.esl'))}
    for f in files:
        p = f.replace('\\', '/').strip('/')
        k = next((i for i, x in enumerate(KINDS) if x[0].search(p)), None)
        if k is None:
            ext = os.path.splitext(p)[1].lower()
            if ext == '.ini' and '/' not in p:
                k = (tr('Game settings'), tr('Load with the plugin of the same name.') if p[:-4].lower() in stems else
                     tr('Settings in the game\'s own format, or for a mod that reads this file.'), '')
            else:
                k = (tr('{ext} files', ext=ext or tr("Other")), tr('The installer doesn\'t say what these do, and this plugin doesn\'t know this kind.'), '')
        n[k] = n.get(k, 0) + 1
    known = [(KINDS[k][1], c, KINDS[k][2], KINDS[k][3], k) for k, c in n.items() if isinstance(k, int)]
    other = [(*k[:2], c, k[2]) for k, c in n.items() if not isinstance(k, int)]
    return [x[:4] for x in sorted(known, key=lambda x: x[4])] + [(a, c, b, f) for a, b, c, f in other]
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/filekinds.py)

</details>

<details><summary><code>fomod.py</code> (6 parts)</summary>

**`Dep.evaluate`**: Answers a condition like "only if this plugin is active". Conditions can hold other conditions. [Lines 53 to 57](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/fomod.py#L53-L57)

```python
def evaluate(self, env):
    if not self.items:
        return True
    res = (self._one(i, env) for i in self.items)
    return all(res) if self.op != 'Or' else any(res)
```

**`parse`**: Turns the installer script (ModuleConfig.xml) into pages, groups and options. No window or MO2 needed, so it can be tested alone. [Lines 216 to 259](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/fomod.py#L216-L259)

```python
def parse(raw):
    """ModuleConfig.xml bytes/str -> Module. Raises ValueError on unreadable XML."""
    x = _strip_ns(_decode(raw))
    x = re.sub(r'^[^<]+', '', x)
    try:
        root = ET.fromstring(x)
    except ET.ParseError as e:
        raise ValueError(tr('ModuleConfig.xml is not valid XML: {e}', e=e))
    m = Module()
    m.name = (root.findtext('moduleName') or '').strip()
    img = root.find('moduleImage')
    m.image = npath(img.get('path')) if img is not None else ''
    m.required = _parse_files(root.find('requiredInstallFiles'))
    steps_el = root.find('installSteps')
    if steps_el is not None:
        steps = []
        for st in steps_el.findall('installStep'):
            s = Step(st.get('name') or '')
            vis = st.find('visible')
            if vis is not None:
                inner = vis.find('dependencies')
                s.visible = _parse_dep(inner if inner is not None else vis)
            gl = st.find('optionalFileGroups')
            groups = []
            if gl is not None:
                for g in gl.findall('group'):
                    grp = Group(g.get('name') or '', g.get('type') or 'SelectAny')
                    pl = g.find('plugins')
                    plugins = []
                    if pl is not None:
                        for p in pl.findall('plugin'):
                            plugins.append(_parse_plugin(p))
                        grp.plugins = _sorted(plugins, pl.get('order') or 'Ascending', lambda p: p.name)
                    groups.append(grp)
                groups = _sorted(groups, gl.get('order') or 'Ascending', lambda g: g.name)
            s.groups = groups
            steps.append(s)
        m.steps = _sorted(steps, steps_el.get('order') or 'Ascending', lambda s: s.name)
    cfi = root.find('conditionalFileInstalls')
    if cfi is not None:
        pats = cfi.find('patterns')
        for pat in (pats.findall('pattern') if pats is not None else []):
            m.conditional.append((_parse_dep(pat.find('dependencies')) or Dep(), _parse_files(pat.find('files'))))
    return m
```

**`Session`**: One run through an installer: what's ticked, which pages that shows, and which files it installs. [Lines 311 to 456](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/fomod.py#L311-L456)

<details><summary>Show all 146 lines</summary>

```python
class Session:
    """Selections for one install, step by step. Keys: (step index, group index) -> [plugin names]."""

    def __init__(self, module, env, previous=None, own_before=None):
        self.m = module
        self.env = env
        self.sel = {}
        self.own_before = own_before or {}    # not-usable options you picked anyway last time, same keys
        self.previous = previous or {}        # {(step name, group name): [option names]} lowercased keys
        self.visited = set()
        self.own_risk = set()                 # (i, gi, name) picked although the installer calls it not usable

    # flags as of the start of step i (from visible earlier steps' selections)
    def flags_before(self, i):
        flags = {}
        for si in range(i):
            if not self.is_visible(si, flags):
                continue
            for gi, g in enumerate(self.m.steps[si].groups):
                for p in g.plugins:
                    if p.name in self.sel.get((si, gi), []):
                        flags.update(p.flags)
        return flags

    # NOTE: A page can depend on what you ticked before it, so this is asked again after every tick.
    # More: docs/how-it-was-made/installer.md#reading-the-installer
    def is_visible(self, i, flags=None):
        st = self.m.steps[i]
        if st.visible is None:
            return True
        self.env.flags = self.flags_before(i) if flags is None else flags
        return st.visible.evaluate(self.env)

    def visible_steps(self):
        return [i for i in range(len(self.m.steps)) if self.is_visible(i)]

    def types(self, i):
        """{(gi, plugin name): type} for step i, evaluated with the flags at that point."""
        self.env.flags = self.flags_before(i)
        return {(gi, p.name): p.type_for(self.env)
                for gi, g in enumerate(self.m.steps[i].groups) for p in g.plugins}

    def prev_for(self, i, gi):
        st, g = self.m.steps[i], self.m.steps[i].groups[gi]
        return self.previous.get((st.name.lower(), g.name.lower()))

    def defaults(self, i, use_previous=True):
        """Starting selection for each group of step i."""
        self.sel.update(self.default_pick(i, use_previous))

    def default_pick(self, i, use_previous=True):
        """What defaults() would select on step i, without changing anything."""
        out = {}
        types = self.types(i)
        for gi, g in enumerate(self.m.steps[i].groups):
            names = [p.name for p in g.plugins]
            usable = [n for n in names if types[(gi, n)] != NOT_USABLE]
            forced = [n for n in names if types[(gi, n)] == REQUIRED]
            prev = self.prev_for(i, gi) if use_previous else None
            if g.type == 'SelectAll':
                pick = list(names)
            elif prev is not None:
                pl = [p.lower() for p in prev]
                own = {x.lower() for x in self.own_before.get((self.m.steps[i].name.lower(), g.name.lower()), ())}
                pick = [n for n in names if n.lower() in pl and (n in usable or n.lower() in own)]
            else:
                pick = [n for n in usable if types[(gi, n)] == RECOMMENDED]
            pick = list(dict.fromkeys(forced + pick))
            if g.type in ('SelectExactlyOne', 'SelectAtMostOne') and len(pick) > 1:
                pick = pick[:1]
            if g.type in ('SelectExactlyOne', 'SelectAtLeastOne') and not pick and usable:
                pick = [usable[0]]
            out[(i, gi)] = pick
        return out

    def nothing_usable(self, i, gi, types=None):
        """Every option of this group is marked not usable: then nothing has to be picked."""
        types = self.types(i) if types is None else types
        g = self.m.steps[i].groups[gi]
        return bool(g.plugins) and all(types.get((gi, p.name)) == NOT_USABLE for p in g.plugins)

    def problems(self, i):
        out = []
        types = self.types(i)
        for gi, g in enumerate(self.m.steps[i].groups):
            n = len(self.sel.get((i, gi), []))
            if self.nothing_usable(i, gi, types):
                continue
            if g.type in ('SelectExactlyOne', 'SelectAtLeastOne') and n == 0 and g.plugins:
                out.append(tr('"{name}": pick {what} option', name=g.name, what=tr("one") if g.type == "SelectExactlyOne" else tr("at least one")))
        return out

    def final_flags(self):
        return self.flags_before(len(self.m.steps))

    def chosen(self):
        """[(step name, group name, [names])] for visible steps."""
        out = []
        for i in self.visible_steps():
            st = self.m.steps[i]
            for gi, g in enumerate(st.groups):
                out.append((st.name, g.name, list(self.sel.get((i, gi), []))))
        return out

    # NOTE: Which files get installed with these ticks, in order. If two options bring the same file, the higher
    # priority wins.
    # More: docs/how-it-was-made/installer.md#reading-the-installer
    def plan(self):
        """Ordered FileOps to install (lowest priority first; later ones overwrite)."""
        ops = list(self.m.required)
        vis = set(self.visible_steps())
        for i, st in enumerate(self.m.steps):
            types = self.types(i) if i in vis else {}
            for gi, g in enumerate(st.groups):
                picked = set(self.sel.get((i, gi), [])) if i in vis else set()
                for p in g.plugins:
                    usable = types.get((gi, p.name), OPTIONAL) != NOT_USABLE
                    for f in p.files:
                        if p.name in picked or f.always or (f.if_usable and usable and i in vis):
                            ops.append(f)
        self.env.flags = self.final_flags()
        for dep, files in self.m.conditional:
            if dep.evaluate(self.env):
                ops += files
        return sorted(ops, key=lambda f: (f.priority, f.order))

    def _steps_record(self):
        out = []
        for i in self.visible_steps():
            st = self.m.steps[i]
            types, groups = self.types(i), []
            for gi, g in enumerate(st.groups):
                rec = {'name': g.name, 'selected': list(self.sel.get((i, gi), []))}
                own = [n for n in rec['selected'] if types.get((gi, n)) == NOT_USABLE]
                if own:
                    rec['not_usable'] = own
                groups.append(rec)
            out.append({'name': st.name, 'groups': groups})
        return out

    def record(self, archive=''):
        import datetime
        return {'v': 1, 'source': 'installer', 'archive': archive,
                'date': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
                'steps': self._steps_record(),
                'flags': self.final_flags()}
```

</details>

**`Session.is_visible`**: A page can depend on what you ticked before it, so this is asked again after every tick. [Lines 337 to 342](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/fomod.py#L337-L342)

```python
def is_visible(self, i, flags=None):
    st = self.m.steps[i]
    if st.visible is None:
        return True
    self.env.flags = self.flags_before(i) if flags is None else flags
    return st.visible.evaluate(self.env)
```

**`Session.plan`**: Which files get installed with these ticks, in order. If two options bring the same file, the higher priority wins. [Lines 418 to 435](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/fomod.py#L418-L435)

```python
def plan(self):
    """Ordered FileOps to install (lowest priority first; later ones overwrite)."""
    ops = list(self.m.required)
    vis = set(self.visible_steps())
    for i, st in enumerate(self.m.steps):
        types = self.types(i) if i in vis else {}
        for gi, g in enumerate(st.groups):
            picked = set(self.sel.get((i, gi), [])) if i in vis else set()
            for p in g.plugins:
                usable = types.get((gi, p.name), OPTIONAL) != NOT_USABLE
                for f in p.files:
                    if p.name in picked or f.always or (f.if_usable and usable and i in vis):
                        ops.append(f)
    self.env.flags = self.final_flags()
    for dep, files in self.m.conditional:
        if dep.evaluate(self.env):
            ops += files
    return sorted(ops, key=lambda f: (f.priority, f.order))
```

**`previous_from_record`**: Turns saved choices back into ticks. They're kept by page and group name, so a newer version may have more pages. [Lines 468 to 475](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/fomod.py#L468-L475)

```python
def previous_from_record(rec):
    out = {}
    for st in (rec or {}).get('steps', []):
        for g in st.get('groups', []):
            if g.get('unsure'):
                continue          # couldn't tell from the files: let the installer's defaults decide
            out[((st.get('name') or '').lower(), (g.get('name') or '').lower())] = list(g.get('selected', []))
    return out
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/fomod.py)

</details>

<details><summary><code>installer.py</code> (15 parts)</summary>

**`DOT_COLOURS`**: A dot only answers one question: is there still something to do on that page? What kind of choices it has doesn't matter for that, so those have no color of their own. [Lines 40 to 40](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L40-L40)

```python
DOT_COLOURS = {'need': tags.RED, 'warn': tags.YELLOW, 'define': '#ab49a6', 'done': '#3f9b57', 'fresh': '#8a8a8f'}
```

**`TAGS`**: The names and colors are the ones from the other pages. Only the teal ones are the installer's own, because only an installer asks for those choices. [Lines 45 to 71](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L45-L71)

```python
TAGS = {
    'need': (tags.name('todo'), 'need', tr('You have the mod this patch is for, and it isn\'t installed.')),
    'conflict': (tr('Conflicts'), 'warn', tr('The author says not to use this with a mod you have.')),
    'check': (tr('Read first'), 'warn', tr('A patch for a mod you have, but the author says it\'s old, replaced, or only '
              'for some setups. Read the description before ticking it.')),
    'wrongver': (tr('Wrong version'), 'warn', tr('Made for another version of the game or of the other mod.')),
    'nodetect': (tags.name('info'), 'define', tr('A patch for a mod with no plugin (textures, animations…), so only you '
                 'know if you have it. Tick it if you do.')),
    'patch': (tags.name('done'), 'info', tr('A patch for a mod you have. You have this one.')),
    'unneeded': (tags.name('unneeded'), 'info', tr('Ticked, but the mod it patches isn\'t active, so you can untick it.')),
    'wait': (tags.name('wait'), 'info', tr('A patch for a mod you don\'t have (or haven\'t enabled).')),
    'covered': (tr('Covered'), 'info', tr('A merged patch you ticked already covers the same mods (and more), so this one '
                'isn\'t needed.')),
    'alt': (tags.name('alt'), 'info', tr('A patch for a mod you have, but this group allows only one pick and another '
            'option is picked, so this one isn\'t needed.')),
    'skip': (tags.name('ignored'), 'info', tr('On your Fomod & Config Manager ignore list.')),
    'required': (tr('Required'), 'info', tr('The installer always installs this one.')),
    'look': (tr('Look'), 'choice', tr('A choice about how things look: textures, outfits, body, colours.')),
    'setting': (tr('Setting'), 'choice', tr('Turns a feature on or off, or changes a value.')),
    'version': (tr('Version'), 'choice', tr('Picks an edition of the mod itself (lite / full, with or without a plugin…).')),
    'extra': (tr('Extra'), 'choice', tr('An optional extra that only uses this mod\'s own files.')),
    'language': (tr('Language'), 'choice', tr('A translation.')),
    'addon': (tr('Add-on'), 'choice', tr('An optional tweak on top of another patch from this installer. Tick it only if '
              'you want what it describes.')),
    'recommended': (tr('Recommended'), 'choice', tr('The mod author recommends this option.')),
    'notpatch': (tr('Not a patch'), 'choice', tr('Not a patch for another mod.')),
}
```

**`module_key`**: What every dot, light and tag color means. The pictures are made by the same code that draws them in the window, so the key can't say something else than what you see. [Lines 617 to 647](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L617-L647)

```python
def module_key():
    """The key, as a tooltip"""
    from PyQt6.QtCore import QBuffer, QByteArray, QIODevice

    def pic(w):
        w.resize(w.sizeHint() if isinstance(w, instlook.Tag) else w.size())
        px = QPixmap(w.size())
        px.fill(Qt.GlobalColor.transparent)
        w.render(px, flags=QWidget.RenderFlag.DrawChildren)
        data = QByteArray()
        buf = QBuffer(data)
        buf.open(QIODevice.OpenModeFlag.WriteOnly)
        px.save(buf, 'PNG')
        w.deleteLater()
        return f'<img src="data:image/png;base64,{bytes(data.toBase64()).decode()}">'
    if not _KEY:
        def dot(kind, sign='', here=False, square=False):
            return pic(_Dot(kind, sign, here, None, square))

        def table(title, rows):
            return f'<p style="margin-bottom:2px"><b>{title}</b></p><table cellspacing="0" cellpadding="1">' + ''.join(
                f'<tr><td style="vertical-align:middle" align="center">{a}</td><td style="vertical-align:middle; white-space:nowrap">&nbsp;{b}</td></tr>' for a, b in rows) + '</table>'
        _KEY.append(table(tr('Pages'), (
            (dot('need', '2'), tr('needed patches that aren\'t picked yet')), (dot('warn', '!'), tr('something to check')), (dot('define', '?'), tr('a question for you')),
            (dot('done'), tr('nothing left to do')), (dot('done', '✓'), tr('nothing left to do, and you changed something')), (dot('fresh'), tr('not visited yet')),
            (dot('done', here=True), tr('the page you\'re on')), (dot('fresh', square=True), tr('the summary'))))
            + table(tr('Options'), (
                (pic(instlook.Light(True)), tr('you picked this last time')),
                (pic(chip_label('need')), tr('pick this one')), (pic(chip_label('check')), tr('yellow: check it first')), (pic(chip_label('nodetect')), tr('the plugin isn\'t sure, so tell it')),
                (pic(chip_label('wait')), tr('dark purple: just so you know')), (pic(chip_label('setting')), tr('teal: your own choice')))))
    return _KEY[0]
```

**`_in_one_go`**: Which options a page allows depends on everything you picked before it, so it takes a while to work out. It was asked again for every option. Now it's remembered while a page is being drawn, because nothing can change in between. [Lines 698 to 708](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L698-L708)

```python
def _in_one_go(fn):
    @functools.wraps(fn)
    def run(self, *a, **k):
        if self._memo is not None:
            return fn(self, *a, **k)
        self._memo = {}
        try:
            return fn(self, *a, **k)
        finally:
            self._memo = None
    return run
```

**`InstallerDialog._own_risk`**: Options the author marked "not usable" can still be picked. The summary lists them, so you know. [Lines 1089 to 1100](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L1089-L1100)

```python
def _own_risk(self):
    """Picked options the installer calls not usable: [(option, note, plugins it adds)]."""
    out = []
    for i in self.s.visible_steps():
        types = self.s.types(i)
        for gi, g in enumerate(self.m.steps[i].groups):
            for p in g.plugins:
                if p.name in self.s.sel.get((i, gi), []) and types.get((gi, p.name)) == fm.NOT_USABLE:
                    files = fm.expand(p.files, self.ctx['names'], self.ctx['prefix'])
                    out.append((p.name, self._risk_note(i, gi, p),
                                [v[1] for v in files.values() if v[1].lower().endswith(engine.PLUGIN_EXTS)]))
    return out
```

**`InstallerDialog._everything`**: "Install Everything" brings patches in without ticking them, so they'd look missing without this. [Lines 1155 to 1165](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L1155-L1165)

```python
def _everything(self, p, picked):
    """The ticked "Install Everything" option that already puts in every file this one has."""
    for (i2, g2), names in picked.items():
        if i2 >= len(self.m.steps) or g2 >= len(self.m.steps[i2].groups):
            continue
        for q in self.m.steps[i2].groups[g2].plugins:
            if q is not p and q.name in names and engine.EVERYTHING.search(q.name):
                mine = self._files_of(p)
                if mine and set(mine) <= set(self._files_of(q)):
                    return q.name
    return None
```

**`InstallerDialog._auto_tag`**: Decides an option's tag by asking questions in a fixed order. The first one that fits wins. [Lines 1503 to 1585](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L1503-L1585)

<details><summary>Show all 83 lines</summary>

```python
def _auto_tag(self, i, gi, p, sel=None):
    """The plugin's own tag for an option (before any tag you set yourself)."""
    sel = self.s.sel if sel is None else sel
    g = self.m.steps[i].groups[gi]
    try:
        ty = self._types(i).get((gi, p.name))
    except Exception:
        ty = None
    ticked = p.name in sel.get((i, gi), []) or ty == fm.REQUIRED or g.type == 'SelectAll'
    scan = self._scan_status(g.name, p.name)
    other = g.type in ('SelectExactlyOne', 'SelectAtMostOne') and any(
        x != p.name for x in sel.get((i, gi), []))
    if scan == engine.STATUS_TODO and not other and not self.ctx['ignored'](p.name, g.name):
        return 'patch' if ticked and self._installed_before(i, gi, p) else 'need'   # same verdict as the scan
    if scan == engine.STATUS_UNNEEDED and ticked:
        return 'unneeded'
    deps = self._outside_deps(i, gi, p)
    wrong = engine.wrong_version(p.name, self.s.env.game_version, g.name)
    look = self._is_look(i, gi, p)
    if deps and not look:
        if self.ctx['ignored'](p.name, g.name):
            return 'skip'
        if all(self.s.env.plugin_state(d) == 'Active' for d in deps):
            if wrong:
                return 'wrongver'
            if engine.conflict_with(p.desc, self._active_names()):
                return 'conflict'
            if engine.STANDALONE.search(p.desc or ''):
                return 'extra'               # a standalone variant made for that mod, not a patch
            if ticked:      # "Patch ✓" once it's installed; ticked but not installed yet stays "Needs patch"
                return 'patch' if (self._installed_before(i, gi, p) or ty == fm.REQUIRED) else 'need'
            picked = sel.get((i, gi), [])
            if g.type in ('SelectExactlyOne', 'SelectAtMostOne') and any(
                    self._outside_deps(i, gi, q) and all(self.s.env.plugin_state(d) == 'Active'
                                                        for d in self._outside_deps(i, gi, q))
                    for q in g.plugins if q.name in picked):
                return 'alt'                 # pick-one group: another patch is picked (not "None")
            if self._covering(i, gi, p, sel):
                return 'covered'             # a ticked merged patch covers the same mods
            if engine.caution(p.desc):
                return 'check'               # the author says it's old / replaced / only for some setups
            if self._addon_to(i, gi, p):
                return 'addon'               # needs another patch from this installer: a tweak on top
            return 'need'
        if ticked and ty != fm.REQUIRED and g.type != 'SelectAll':
            if not any(self.s.env.plugin_state(d) == 'Active' for d in deps):
                return 'unneeded'            # none of the mods it's for are active
            if self._installed_before(i, gi, p):
                return 'patch'               # one listed name missing isn't proof (often an "if you have X" note)
        return 'wait'
    # not a patch for another mod
    if ty == fm.REQUIRED or g.type == 'SelectAll':
        return 'required'
    if re.fullmatch(r'\s*(?:none|nothing|no(?:ne)?\s*(?:patch|thanks)?|skip|disabled?|off)\s*', p.name, re.I) or (
            not p.files and not self._deps(i, gi, p) and engine.NOTHING.search(p.name)):
        return 'notpatch'
    if wrong:
        return 'wrongver'
    if engine.conflict_with(p.desc, self._active_names()):
        return 'conflict'
    if not self._deps(i, gi, p) and not look and (engine.PATCHY.search(p.name) or engine.PATCHY.search(g.name)):
        if engine.RETIRED.search(p.desc or ''):
            return 'check'                   # the installer says it isn't needed any more
        if self._named(p.name) and not other and not engine.caution(p.desc):     # named after a mod you have, as in the scan
            return 'patch' if ticked and self._installed_before(i, gi, p) else 'need'
    if not deps and (engine.MANUAL.search(p.desc or '') or
                     (engine.PATCHY.search(p.name) and not self._deps(i, gi, p) and not look)):
        return 'patch' if ticked and self._installed_before(i, gi, p) else 'nodetect'      # you had it last time: no need to ask again
    if engine.LANGUAGE.search(p.name):
        return 'language'
    if self._visual(i, gi, p) or (deps and look):
        return 'look'
    if self._addon_to(i, gi, p):
        return 'addon'
    if ty == fm.RECOMMENDED:
        return 'recommended'
    if not self._deps(i, gi, p) and engine.is_setting(p.name, p.desc):
        return 'setting'
    if engine.VERSIONY.search(p.name) or engine.names_version(p.name):
        return 'version'
    if self._deps(i, gi, p):
        return 'extra'
    return 'setting'
```

</details>

**`InstallerDialog._page_info`**: Adds up the tags on a page for its dot. Red: patches to pick. Yellow: something to check. Purple: something to define. Something you only have to read is done once you've been there. A question stays until it's answered. [Lines 1591 to 1637](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L1591-L1637)

```python
def _page_info(self, i):
    """(what its dot says, tooltip, how many)"""
    st, seen, here = self.m.steps[i], i in self.s.visited, self.stack.currentIndex() == 0 and self._cur() == i
    sel = self.s.sel if seen else self.s.default_pick(i)
    try:
        types = self._types(i)
    except Exception:
        types = {}
    need, ticked, read, untick, ask, mine = 0, 0, [], 0, 0, 0
    for gi, g in enumerate(st.groups):
        for p in g.plugins:
            on = p.name in sel.get((i, gi), [])
            if types.get((gi, p.name)) == fm.NOT_USABLE and not on:
                continue
            ck = self._chip_key(i, gi, p, sel)
            if ck == 'need':
                need += not on
                ticked += on
            elif ck in WARN and (on or ck != 'wrongver' and (here or not seen)):
                read.append(ck)
            elif ck == 'unneeded':
                untick += 1
            elif ck == 'nodetect':
                ask += not on
            elif ck != 'notpatch' and TAGS[ck][1] == 'choice':
                mine += g.type != 'SelectAll'
    name, bits = st.name or tr('Page'), []
    if need:
        bits.append(tr('{need} needed patch{es} not picked yet', need=need, es='es' * (need != 1)))
    if read:
        bits.append(tr('{n} to check ({what})', n=len(read), what=', '.join(sorted({TAGS[k][0] for k in read}))))
    if untick:
        bits.append(tr("{red} ticked patch{es} for mods you don't have active (you can untick)", red=untick, es='es' * (untick != 1)))
    if ask:
        bits.append(tr("{ask} the plugin isn't sure about", ask=ask))
    kind = 'need' if need else 'warn' if read or untick else 'define' if ask else 'done' if seen else 'fresh'
    if ticked:
        bits.append(tr('{n} needed patch{es} picked', n=ticked, es='es' * (ticked != 1)))
    if kind in ('done', 'fresh') and mine:
        bits.append(tr('{n} choice{s} of your own', n=mine, s='s' * (mine != 1)))
    if seen and self._changed(i):
        bits.append(tr('you changed something here'))
    elif kind == 'done':
        bits.append(tr('nothing left to do'))
    elif kind == 'fresh':
        bits.append(tr('not visited yet'))
    return kind, f'{name}: ' + ' · '.join(bits), need or len(read) + untick or ask
```

**`InstallerDialog._turn`**: The left and right arrow keys turn the pages. They stop at the summary: installing always takes a real click or Enter. While you type a name they move in the text, as usual. [Lines 1911 to 1915](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L1911-L1915)

```python
def _turn(self, by):
    if by > 0 and self.stack.currentIndex() == 0:
        self._next()
    elif by < 0 and self.b_back.isEnabled():
        self._back()
```

**`InstallerDialog._move`**: Up and down go from option to option, also into the next group. Going over an option never picks it: that's what Space is for. In a normal installer the arrows change your pick in a "pick one" group, and then it's easy to lose a choice without noticing. [Lines 1920 to 1934](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L1920-L1934)

```python
def _move(self, by):
    at = QApplication.focusWidget()
    if at in (self.name_edit, self.name_box):
        n = self.name_box.currentIndex() + by
        if 0 <= n < self.name_box.count():
            self.name_box.setCurrentIndex(n)
        return
    area = self.p_text if at is self.p_text else self.summary if self.stack.currentIndex() == 1 else None
    if area is not None:
        bar = area.verticalScrollBar()
        bar.setValue(bar.value() + by * 3 * bar.singleStep())
        return
    now = next((n for n, x in enumerate(self._walk) if x[0] is at), self._at)
    if 0 <= now + by < len(self._walk):
        self._stand(now + by)
```

**`InstallerDialog._row`**: Shift and an arrow key tick one box after the other, and going back puts them back to how they were. In a "pick one" group it only moves: ticking them all is impossible, and it would leave you with the last one. [Lines 1988 to 2007](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L1988-L2007)

```python
def _row(self, by):
    self._tap = False
    if self.stack.currentIndex() == 1 or QApplication.focusWidget() in (self.name_edit, self.name_box, self.p_text) or not self._walk:
        return
    at = QApplication.focusWidget()
    now = next((n for n, x in enumerate(self._walk) if x[0] is at), self._at)
    if self._from is None:
        self._from, self._had = now, {}
    to = max(0, min(now + by, len(self._walk) - 1))
    mine = range(min(self._from, to), max(self._from, to) + 1)
    for n, (b, _line, _gi, p) in enumerate(self._walk):
        if p is None or not isinstance(b, instlook.Check) or not b.isEnabled():
            continue
        if n in mine:
            self._had.setdefault(n, b.isChecked())
            b.setChecked(True)
        elif n in self._had:
            b.setChecked(self._had.pop(n))
    if to != now:
        self._stand(to)
```

**`InstallerDialog._show_summary`**: The last page: runs the same rules once more, to show what will change before you install. [Lines 2038 to 2096](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L2038-L2096)

```python
@_in_one_go
def _show_summary(self):
    self.stack.setCurrentIndex(1)
    self._pv_timer.stop()
    for b in (self.b_need, self.need_note, self.b_prev, self.prev_light, self.b_clear):
        b.setVisible(False)
    self.note.setText('')
    self.b_back.setEnabled(bool(self.order))
    self.b_next.setText(tr('Close preview') if self.ctx.get('preview') else tr('Install'))
    self._title(tr('Summary'), tr('This is a preview: nothing is installed.') if self.ctx.get('preview') else tr('This is what changes when you press Install.'))
    self._refresh_dots()
    self.p_img.setVisible(self._set_pix(self.p_img, self.m.image, 220))
    QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
    try:
        plan = self.s.plan()
        files = fm.expand(plan, self.ctx['names'], self.ctx['prefix'])
        conflicts = self.ctx['conflicts'](list(files))
    finally:
        QApplication.restoreOverrideCursor()
    added, removed, same, reads, asks = [], [], [], [], []
    for i in self.s.visible_steps():
        types = self._types(i)
        for gi, g in enumerate(self.m.steps[i].groups):
            prev = self.s.prev_for(i, gi)
            was = None if prev is None else {x.lower() for x in prev}
            now = {x.lower() for x in self.s.sel.get((i, gi), [])}
            for n, p in enumerate(g.plugins):
                k, on = p.name.lower(), p.name.lower() in now
                ck, row = self._chip_key(i, gi, p), (i, gi, n)
                if on and not p.files and not p.flags and (types.get((gi, p.name)) == fm.REQUIRED or g.type == 'SelectAll'):
                    continue                        # only a text on a page
                if on and was is not None and k in was:
                    same.append(row)
                elif on:
                    added.append(row)
                elif was and k in was:
                    removed.append(row)
                if ck in WARN and on:
                    reads.append(row)
                if ck == 'nodetect' and not on and not (was and k in was):
                    asks.append(row)
    changes = [(st, g, prev, sel) for st, g, sel in self.s.chosen() for prev in [self.s.previous.get((st.lower(), g.lower()))] if prev is not None
               for prev in [[x for x in prev if x.lower() != 'none']] if {x.lower() for x in prev} != {x.lower() for x in sel if x.lower() != 'none'}]
    page = QWidget()
    pl = QVBoxLayout(page)
    again = bool(self.s.previous)
    for title, color, rows, light in ((tr('+ Will be added ({n})', n=len(added)) if again else tr('+ Will be installed ({n})', n=len(added)), '#7ddc8a', added, False),
                                      (tr('− Will be removed ({n})', n=len(removed)), '#ff7b72', removed, True),
                                      (tr('Same as last time ({n})', n=len(same)), '', same, True)):
        if rows:
            pl.addWidget(self._sum_box(title, color, rows, light, 6 if light and not color else 40))
    if not (added or removed or same):
        pl.addWidget(self._grey(tr('Nothing is picked.')))
    pl.addStretch()
    self.summary.setWidget(page)
    self.summary.setFocus()
    wrap_tips(page)
    self._sum_text(files, conflicts, reads, asks)
    self._summary_changes = changes
```

**`PatchWatchInstaller.onInstallationEnd`**: Only now is the install really done, so only now are your choices saved in the mod's meta.ini. [Lines 2288 to 2300](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L2288-L2300)

```python
def onInstallationEnd(self, result, new_mod):
    try:
        if result == mobase.InstallResult.SUCCESS and new_mod is not None and self._pending:
            rec = self._pending
            new_mod.setPluginSetting(engine.KEY, 'choices', json.dumps(rec, ensure_ascii=False))
            engine.act('write', os.path.join(new_mod.absolutePath(), 'meta.ini'),
                       f'Saved your installer choices ([Plugins] {engine.KEY}\\choices)')
            SHARED['records'][new_mod.name()] = rec
    except Exception as e:
        tool = SHARED.get('tool')
        if tool:
            tool._history.add(tr('Fomod & Config Manager Installer: could not save choices'), [str(e)])
    self._pending = None
```

**`PatchWatchInstaller.install`**: If anything goes wrong in here, you see the error and can use MO2's own installer instead. [Lines 2305 to 2319](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L2305-L2319)

```python
def install(self, name, tree, version, nexus_id):
    self._version = str(version or '')
    try:
        return self._install(name, tree)
    except Exception as e:
        import traceback
        msg = f'{e}\n\n{traceback.format_exc()[-1500:]}'
        tool = SHARED.get('tool')
        if tool:
            tool._history.add(tr('Fomod & Config Manager Installer error: {name}', name=name), [str(e)])
        r = QMessageBox.question(self._parentWidget(), tr('Fomod & Config Manager Installer'),
                                 tr("Fomod & Config Manager couldn't run this installer:\n{msg}\n\nUse MO2's normal installer instead?", msg=msg))
        if r == QMessageBox.StandardButton.Yes:
            return mobase.InstallResult.NOT_ATTEMPTED
        return mobase.InstallResult.FAILED
```

**`PatchWatchInstaller._install`**: The whole install from start to finish: read the installer, look up your last choices, show the window, hand the files to MO2. [Lines 2324 to 2590](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py#L2324-L2590)

<details><summary>Show all 267 lines</summary>

```python
def _install(self, name, tree):
    files = walk_tree(tree)
    prefix, mc_path, info_path = find_fomod(files)
    if mc_path is None:
        return self._install_update(name, tree, files) if self._is_update() else mobase.InstallResult.NOT_ATTEMPTED
    want = [files[mc_path]] + ([files[info_path]] if info_path else [])
    paths = self._manager().extractFiles(want, True)
    engine.act('read', self._archive or str(name), 'Installer: read ModuleConfig.xml'
               + (' + info.xml' if info_path else '') + f' (MO2 temp: {os.path.dirname(paths[0])})')
    with open(paths[0], 'rb') as f:
        raw = f.read()
    module = fm.parse(raw)
    info = {}
    if info_path and len(paths) > 1:
        with open(paths[1], 'rb') as f:
            info = fm.parse_info(f.read())
    names = list(files)

    # images, extracted in one go
    img_paths = {pl.image for st in module.steps for g in st.groups for pl in g.plugins if pl.image}
    if module.image:
        img_paths.add(module.image)
    lower = {p.lower(): p for p in files}
    img_entries, img_keys = [], []
    for ip in img_paths:
        real = lower.get((prefix + ip).lower()) or lower.get(ip.lower())
        if real:
            img_entries.append(files[real])
            img_keys.append(ip.lower())
    images = {}
    if img_entries:
        try:
            got = self._manager().extractFiles(img_entries, True)
            images = dict(zip(img_keys, got))
            engine.act('read', self._archive or str(name), f'Installer: read {len(got)} option images (MO2 temp)')
        except Exception:
            images = {}

    # plugin states / game info
    pl = self._org.pluginList()

    def plugin_state(n):
        try:
            st = pl.state(n.strip())     # some installers write names with a stray space
        except Exception:
            return 'Missing'
        if st == mobase.PluginState.ACTIVE:
            return 'Active'
        if st == mobase.PluginState.INACTIVE:
            return 'Inactive'
        return 'Missing'
    game = self._org.managedGame()
    try:
        gv = game.gameVersion()
    except Exception:
        gv = ''
    try:
        gdir = game.gameDirectory().absolutePath()
        skse = any(os.path.exists(os.path.join(gdir, x)) for x in ('skse64_loader.exe', 'sksevr_loader.exe',
                                                                    'skse_loader.exe'))
    except Exception:
        skse = True
    env = fm.Env(plugin_state, gv, skse)

    # previous choices: saved record, else worked out from the installed files
    previous, prev_source = {}, ''
    mod_name = self._current.name() if (self._reinstall and self._current is not None) else str(name)
    mods_path = self._org.modsPath()
    rec = SHARED['records'].get(mod_name)
    if rec is None and self._current is not None:
        try:
            raw_rec = self._current.pluginSetting(engine.KEY, 'choices', '')
            for old in engine.OLD_NAMES:
                raw_rec = raw_rec or self._current.pluginSetting(old, 'choices', '')
            parsed = engine.parse_record(raw_rec) if raw_rec else None
            rec = parsed['rec'] if parsed else None
        except Exception:
            rec = None
    if rec is None:
        meta = engine.read_meta(os.path.join(mods_path, mod_name))
        rec = meta['choices']['rec'] if meta.get('choices') else None
    if rec is None and self._current is not None and os.path.isdir(os.path.join(mods_path, mod_name)):
        try:
            have = set()
            base = os.path.join(mods_path, mod_name)
            for r, ds, fs in os.walk(base):
                for x in fs:
                    have.add(engine.norm(os.path.relpath(os.path.join(r, x), base)))
            rec, _ = engine.infer_record(raw, names, have)
        except Exception:
            rec = None
    own_before = {}
    if rec:
        previous = fm.previous_from_record(rec)
        own_before = fm.own_from_record(rec)
        prev_source = rec.get('source', '')
    session = fm.Session(module, env, previous, own_before)

    # baseline deps: plugins most options require (the installer's own main plugin)
    from collections import Counter
    allp = [p for st in module.steps for g in st.groups for p in g.plugins]
    freq = Counter(d.lower() for p in allp for d in set(p.file_deps()))
    baseline = {d for d, c in freq.items() if len(allp) >= 4 and c >= 0.6 * len(allp)}
    tool = SHARED.get('tool')
    ign = tool._store.ignores() if tool else []
    # masters read from the patch plugins inside the archive (Fomod & Config Manager's index)
    known_deps = {}
    if tool and self._archive and os.path.exists(self._archive):
        try:
            res = tool._scanner.cached(self._archive) or {}
            for o in res.get('options', []):
                known_deps[(o['group'].lower(), o['option'].lower())] = o['deps']
        except Exception:
            pass

    def ignored(option, group):
        o, g = option.lower(), group.lower()
        return any(m == mod_name.lower() and opt in (o, '*', g) for m, opt, r in ign)

    # conflicts: which enabled mods already have these files
    ml = self._org.modList()
    try:
        order = [m for m in ml.allModsByProfilePriority()
                 if ml.state(m) & mobase.ModState.ACTIVE and not m.endswith('_separator') and m != mod_name]
    except Exception:
        order = []
    my_pos = len(order) + 1
    if self._reinstall:
        try:
            my_prio = ml.priority(mod_name)
            my_pos = sum(1 for m in order if ml.priority(m) < my_prio)
        except Exception:
            pass

    # file lists of the enabled mods: the ones the scanner remembers, the rest read once in the
    # background, so previews never touch the disk while you flip pages
    tool = SHARED.get('tool')
    scanner = getattr(tool, '_scanner', None)
    lists = {}
    ready = {'done': False}

    def build():
        for m in list(order):
            try:
                lists[m] = scanner._files(mods_path, m) if scanner is not None else engine.walk_set(
                    os.path.join(mods_path, m))
            except Exception:
                lists[m] = set()
        ready['done'] = True
    aside.start(build)

    def conflicts(targets):
        """None while the file lists are still being read."""
        if not ready['done']:
            return None
        want = [engine.norm(t) for t in targets]
        hits = {}
        for idx, m in enumerate(order):
            fs = lists.get(m) or ()
            n = sum(1 for t in want if t in fs)
            if n:
                hits[(idx, m)] = n
        return [(m, n, idx < my_pos) for (idx, m), n in sorted(hits.items(), key=lambda kv: -kv[1])]

    def origin(d):
        try:
            return pl.origin(d.strip())
        except Exception:
            return ''

    prev_rec = rec
    from . import community
    ctx = {'origin': origin, 'name': str(name), 'page': community.page_of_download(self._archive)
           or community.page_of(engine.read_meta(os.path.join(mods_path, mod_name))['general']), 'names': names, 'prefix': prefix, 'images': images, 'baseline': baseline,
           'ignored': ignored, 'conflicts': conflicts, 'reinstall': self._reinstall,
           'prev_source': prev_source, 'auto': [], 'known_deps': known_deps,
           'active_names': lambda: active_names(self._org),
           'name_options': name_choices(name, module, self._archive or '')}
    # open on top of whatever window started it (the tool window, a message box, or MO2 itself),
    # so it can never end up hidden behind another window while it blocks the rest of MO2
    tdlg = getattr(SHARED.get('tool'), '_dialog', None)
    parent = tdlg if (tdlg is not None and tdlg.isVisible()) else self._parentWidget()
    dlg = InstallerDialog(parent, module, session, info, ctx)
    dlg.setWindowModality(Qt.WindowModality.ApplicationModal)

    def front():
        dlg.raise_()
        dlg.activateWindow()
    QTimer.singleShot(0, front)
    QTimer.singleShot(400, front)
    jump = SHARED.pop('jump_to', None)
    if jump:
        QTimer.singleShot(50, lambda: dlg.jump_to(*jump))
    res = dlg.exec()
    if res == InstallerDialog.USE_MO2:
        return mobase.InstallResult.NOT_ATTEMPTED
    if res != QDialog.DialogCode.Accepted:
        return mobase.InstallResult.CANCELED

    new_name = dlg.result_name
    if new_name and new_name != str(name):
        try:
            name.update(new_name, mobase.GuessQuality.USER)
        except Exception:
            pass

    # already installed: our own Swap / Merge / Rename instead of MO2's question
    target = mod_name if self._reinstall else (new_name or str(name))
    if tool and os.path.isdir(os.path.join(mods_path, target)):
        if target != mod_name:              # installing a download over a mod of the same name
            rec_t = SHARED['records'].get(target)
            if rec_t is None:
                m_t = engine.read_meta(os.path.join(mods_path, target))
                rec_t = (m_t.get('choices') or {}).get('rec')
            prev_rec = rec_t
        new_map = fm.expand(session.plan(), names, prefix)
        old_map = tool.old_plan(target, prev_rec, self._archive, module, names, prefix)
        remove = {k: v[1] for k, v in old_map.items() if k not in new_map} if old_map is not None else {}
        ex = ExistsDialog(parent, target, len(new_map), len(remove), old_map is not None, mods_path,
                          ctx.get('name_options', []))
        pick = ex.exec()
        if pick == ExistsDialog.RENAME:
            try:
                name.update(ex.new_name.text().strip(), mobase.GuessQuality.USER)
            except Exception:
                pass
            tool._history.add(tr('Install as a separate mod: {new_name}', new_name=ex.new_name.text().strip()),
                              [tr('"{target}" is already installed and was left untouched.', target=target)])
        elif pick in (ExistsDialog.SWAP, ExistsDialog.MERGE):
            swap = pick == ExistsDialog.SWAP

            def fetch(srcs):
                have = [x for x in srcs if x in files]
                got = self._manager().extractFiles([files[x] for x in have], True) if have else []
                return dict(zip(have, got))
            new_rec = session.record(os.path.basename(self._archive or ''))
            lines = [f'🎨 {g}: {", ".join(p) or tr("(none)")} → {", ".join(s) or tr("(none)")}'
                     for st, g, p, s in getattr(dlg, '_summary_changes', [])]
            ok = tool.swap_or_merge(target, new_map, remove if swap else {}, fetch, prev_rec, new_rec,
                                    tr('Swap') if swap else tr('Merge'), lines, parent=parent,
                                    archive=self._archive, version=getattr(self, '_version', ''), keep=ex.keep.isChecked())
            if ok:
                SHARED['applied'] = target
                mark_download_installed(self._archive)
            return mobase.InstallResult.CANCELED
        else:
            return mobase.InstallResult.CANCELED          # closed with X

    plan = session.plan()
    mapping = fm.expand(plan, names, prefix)
    out = tree.createOrphanTree()
    for key, (src, tgt) in mapping.items():
        e = files.get(src)
        if e is None:
            continue
        out.copy(e, tgt, mobase.IFileTree.InsertPolicy.REPLACE)
    rec = session.record(os.path.basename(self._archive or ''))
    self._pending = rec
    lines = [tr('{n} files from {n2} choice groups', n=len(mapping), n2=len(session.chosen()))]
    if ctx['auto']:
        lines.append(tr('Selected by "Select needed patches": ') + ', '.join(f'"{a}"' for a in ctx['auto']))
    for st, g, p, s in getattr(dlg, '_summary_changes', []):
        lines.append(f'🎨 {g}: {", ".join(p) or tr("(none)")} → {", ".join(s) or tr("(none)")}')
    SHARED['last'] = {'mod': new_name or str(name), 'lines': lines, 'record': rec}
    engine.act('write', os.path.join(self._org.modsPath(), new_name or str(name)),
               f'Installer: MO2 installs {len(mapping)} files from {os.path.basename(self._archive or "")}')
    return out
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/installer.py)

</details>

<details><summary><code>instlook.py</code> (1 part)</summary>

**`Light`**: What you picked last time has a small purple light in front of it. It stays on if you untick it, so you can always see what you had. [Lines 33 to 57](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/instlook.py#L33-L57)

```python
class Light(QWidget):
    def __init__(self, on, parent=None):
        super().__init__(parent)
        self.on = on
        self.setFixedSize(18, 20)
        if on:
            self.setToolTip(tr('You picked this last time.'))

    def paintEvent(self, _e):
        if not self.on:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        mid = QPointF(self.width() / 2, self.height() / 2)
        g = QRadialGradient(mid, 9)
        for at, a in ((0, 210), (.42, 150), (1, 0)):
            c = QColor('#a64dff')
            c.setAlpha(a)
            g.setColorAt(at, c)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(g)
        p.drawEllipse(mid, 9, 9)
        p.setBrush(QColor(LIGHT))
        p.drawEllipse(mid, 3.8, 3.8)
        p.end()
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/instlook.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
