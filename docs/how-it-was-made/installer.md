# How it was made: The installer

<!-- navigator -->

| ← [Doesn't slow MO2 down](speed.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Missing a mod? It tells you which one](missing-mod.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Reading the installer](#reading-the-installer) · [Remembering your choices](#remembering-your-choices) · [Giving every option a tag](#giving-every-option-a-tag) · [What does an option do?](#what-does-an-option-do) · [What went wrong first](#what-went-wrong-first) · [If it fails](#if-it-fails) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** **The installer** (you are here) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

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
| Is it a patch for another mod, and you have that mod? | **Needs patch**, or **Patch ✓** once it's installed |
| ...but another version is ticked in a pick-one group? | **Other one picked** |
| ...but something you ticked already brings it? | **Covered** |
| ...but the author says it's old, or only for some setups? | **Read first** |
| Is it a patch for a mod you don't have? | **Not needed yet**, or **Not needed** if it's ticked |
| Is it made for another game version? | **Wrong version** |
| Is it about how things look? | **Look** |
| Anything else | Language, Version, Setting, Extra... |

How it decides what counts as a real patch is on the [FOMODs tab page](fomods-tab.md#what-counts-as-a-patch). The page dots add up the tags on each page: gold if something needs you, purple if something can be unticked, and so on.

## What does an option do?

> **Coming with the next update.**

"Installs 1 file: DesyncBirdsOfPrey_All.patch" is true, but it only helps if you know what a `.patch` is. So the panel has an **Effect** line, which says what each kind of file does:

![An option with one .patch file: nothing changes in the game yet, DynDOLOD.exe reads it](../images/effect.png)

It goes by the file's name and place, not by what's in it. Some files do nothing in the game until a tool uses them, like DynDOLOD's `.patch` files or BodySlide's. If that's all an option has, it says **Nothing changes in the game yet**, so you don't look for a change that isn't there. If it doesn't know a kind of file, it says that too.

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

The parts that do the work. The links open the exact lines on GitHub. From the next update on, the same notes are in the code too, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Reading the installer](#reading-the-installer) | [`Dep.evaluate`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/fomod.py#L49-L53)<br><sub>fomod.py</sub> | Answers a condition like "only if this plugin is active". Conditions can hold other conditions. |
|  | [`parse`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/fomod.py#L209-L252)<br><sub>fomod.py</sub> | Turns the installer script (ModuleConfig.xml) into pages, groups and options. No window or MO2 needed, so it can be tested alone. |
|  | [`Session`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/fomod.py#L302-L442)<br><sub>fomod.py</sub> | One run through an installer: what's ticked, which pages that shows, and which files it installs. |
|  | [`Session.is_visible`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/fomod.py#L326-L331)<br><sub>fomod.py</sub> | A page can depend on what you ticked before it, so this is asked again after every tick. |
|  | [`Session.plan`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/fomod.py#L404-L421)<br><sub>fomod.py</sub> | Which files get installed with these ticks, in order. If two options bring the same file, the higher priority wins. |
| [Remembering your choices](#remembering-your-choices) | [`load_fomodplus_db`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L855-L887)<br><sub>engine.py</sub> | Reads choices that FOMOD Plus saved, if you used it. Only its data is read, none of its code is used. |
|  | [`infer_record`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L1041-L1104)<br><sub>engine.py</sub> | No saved choices? Then work them out: an option whose files are all in the mod was probably picked. |
|  | [`previous_from_record`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/fomod.py#L451-L458)<br><sub>fomod.py</sub> | Turns saved choices back into ticks. They're kept by page and group name, so a newer version may have more pages. |
|  | [`PatchWatchInstaller.onInstallationEnd`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L1863-L1875)<br><sub>installer.py</sub> | Only now is the install really done, so only now are your choices saved in the mod's meta.ini. |
|  | [`PatchWatchInstaller._install`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L1895-L2160)<br><sub>installer.py</sub> | The whole install from start to finish: read the installer, look up your last choices, show the window, hand the files to MO2. |
| [Giving every option a tag](#giving-every-option-a-tag) | [`wrong_version`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L242-L257)<br><sub>engine.py</sub> | Is this option made for another game version? Understands ranges like "1.5.97-1.6+". |
|  | [`caution`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L827-L834)<br><sub>engine.py</sub> | Finds the sentence where the author says a patch is old or only for some setups: "Read first". |
|  | [`covered_by`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L917-L928)<br><sub>engine.py</sub> | A merged patch can replace several single ones. Those then show as "Covered", not as missing. |
|  | [`InstallerDialog._auto_tag`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L1373-L1449)<br><sub>installer.py</sub> | Decides an option's tag by asking questions in a fixed order. The first one that fits wins. |
|  | [`InstallerDialog._page_info`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L1452-L1509)<br><sub>installer.py</sub> | Adds up the tags on a page for its dot. Gold means something there needs you. |
| [What does an option do?](#what-does-an-option-do) | `effects` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>filekinds.py</sub> | Sorts an option's files by what they do. File names alone don't tell you much, and some files only do something in a tool, not in the game. |
| [What went wrong first](#what-went-wrong-first) | [`InstallerDialog._own_risk`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L959-L970)<br><sub>installer.py</sub> | Options the author marked "not usable" can still be picked. The summary lists them, so you know. |
|  | [`InstallerDialog._everything`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L1020-L1030)<br><sub>installer.py</sub> | "Install Everything" brings patches in without ticking them, so they'd look missing without this. |
|  | [`InstallerDialog._show_summary`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L1725-L1796)<br><sub>installer.py</sub> | The last page: runs the same rules once more, to show what will change before you install. |
| [If it fails](#if-it-fails) | [`PatchWatchInstaller.install`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L1878-L1893)<br><sub>installer.py</sub> | If anything goes wrong in here, you see the error and can use MO2's own installer instead. |

<!-- /code -->

<!-- timeline -->

## Timeline

20 changes, oldest first. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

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
| Dec&nbsp;23,&nbsp;23:09 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | An Effect line: what the files of an option do, and if they only do something in a tool | A file name like ".patch" says nothing by itself |

<!-- /timeline -->

## What isn't certain

- The tags are the plugin's best reading. FOMODs don't say "this is a patch", so some tags will be wrong.
- Choices worked out from your files can be wrong if two options look alike. Saved choices don't have this problem.
- It was tried on the installers of one real mod list. An unusual installer can still behave differently.

**What it's meant to do:** Remember what you picked, and point at the options that matter for your mods.

**What to expect:** Last time's choices are filled in, and most tags are right. When a tag or a choice looks odd, trust the author's description, and right-click the tag to fix it.

---

Code: [`fomod.py`](../../fomod_config_manager/fomod.py) · [`installer.py`](../../fomod_config_manager/installer.py) · [`engine.py`](../../fomod_config_manager/engine.py)

[← All features](README.md) · [Main page](../../README.md)
