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

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>engine.py</code> (5 parts)</summary>

**`wrong_version`**: Is this option made for another game version? Understands ranges like "1.5.97-1.6+". [Lines 242 to 257](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L242-L257)

```python
def wrong_version(option, game_version='', group=''):
    """The option is made for another game version (LE / VR, or 1.5.97 on a 1.6 game). A range that takes in your
    version is fine, and what the option itself says counts before what its group is called."""
    for text in (option or '', group or ''):
        if re.search(r'\bVR\s+only\b', text, re.I):
            return 'VR only'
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

**`caution`**: Finds the sentence where the author says a patch is old or only for some setups: "Read first". [Lines 827 to 834](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L827-L834)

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

**`load_fomodplus_db`**: Reads choices that FOMOD Plus saved, if you used it. Only its data is read, none of its code is used. [Lines 855 to 887](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L855-L887)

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

**`covered_by`**: A merged patch can replace several single ones. Those then show as "Covered", not as missing. [Lines 917 to 928](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L917-L928)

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

**`infer_record`**: No saved choices? Then work them out: an option whose files are all in the mod was probably picked. [Lines 1041 to 1104](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L1041-L1104)

<details><summary>Show all 64 lines</summary>

```python
def infer_record(raw_xml, names, mod_files, plugin_state=None, game_version=''):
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

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py)

</details>

<details><summary><code>fomod.py</code> (6 parts)</summary>

**`Dep.evaluate`**: Answers a condition like "only if this plugin is active". Conditions can hold other conditions. [Lines 49 to 53](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/fomod.py#L49-L53)

```python
def evaluate(self, env):
    if not self.items:
        return True
    res = (self._one(i, env) for i in self.items)
    return all(res) if self.op != 'Or' else any(res)
```

**`parse`**: Turns the installer script (ModuleConfig.xml) into pages, groups and options. No window or MO2 needed, so it can be tested alone. [Lines 209 to 252](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/fomod.py#L209-L252)

```python
def parse(raw):
    """ModuleConfig.xml bytes/str -> Module. Raises ValueError on unreadable XML."""
    x = _strip_ns(_decode(raw))
    x = re.sub(r'^[^<]+', '', x)
    try:
        root = ET.fromstring(x)
    except ET.ParseError as e:
        raise ValueError(f'ModuleConfig.xml is not valid XML: {e}')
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

**`Session`**: One run through an installer: what's ticked, which pages that shows, and which files it installs. [Lines 302 to 442](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/fomod.py#L302-L442)

<details><summary>Show all 141 lines</summary>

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
                out.append(f'"{g.name}": pick {"one" if g.type == "SelectExactlyOne" else "at least one"} option')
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

**`Session.is_visible`**: A page can depend on what you ticked before it, so this is asked again after every tick. [Lines 326 to 331](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/fomod.py#L326-L331)

```python
def is_visible(self, i, flags=None):
    st = self.m.steps[i]
    if st.visible is None:
        return True
    self.env.flags = self.flags_before(i) if flags is None else flags
    return st.visible.evaluate(self.env)
```

**`Session.plan`**: Which files get installed with these ticks, in order. If two options bring the same file, the higher priority wins. [Lines 404 to 421](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/fomod.py#L404-L421)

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

**`previous_from_record`**: Turns saved choices back into ticks. They're kept by page and group name, so a newer version may have more pages. [Lines 451 to 458](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/fomod.py#L451-L458)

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

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/fomod.py)

</details>

<details><summary><code>installer.py</code> (8 parts)</summary>

**`InstallerDialog._own_risk`**: Options the author marked "not usable" can still be picked. The summary lists them, so you know. [Lines 959 to 970](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L959-L970)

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

**`InstallerDialog._everything`**: "Install Everything" brings patches in without ticking them, so they'd look missing without this. [Lines 1020 to 1030](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L1020-L1030)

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

**`InstallerDialog._auto_tag`**: Decides an option's tag by asking questions in a fixed order. The first one that fits wins. [Lines 1373 to 1449](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L1373-L1449)

<details><summary>Show all 77 lines</summary>

```python
def _auto_tag(self, i, gi, p, sel=None):
    """The plugin's own tag for an option (before any tag you set yourself)."""
    sel = self.s.sel if sel is None else sel
    g = self.m.steps[i].groups[gi]
    try:
        ty = self.s.types(i).get((gi, p.name))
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
    if re.fullmatch(r'\s*(?:none|nothing|no(?:ne)?\s*(?:patch|thanks)?|skip|disabled?|off)\s*', p.name, re.I):
        return 'notpatch'
    if wrong:
        return 'wrongver'
    if engine.conflict_with(p.desc, self._active_names()):
        return 'conflict'
    if not deps and (engine.MANUAL.search(p.desc or '') or
                     (engine.PATCHY.search(p.name) and not self._deps(i, gi, p) and not look)):
        return 'nodetect'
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

**`InstallerDialog._page_info`**: Adds up the tags on a page for its dot. Gold means something there needs you. [Lines 1452 to 1509](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L1452-L1509)

```python
def _page_info(self, i):
    """(colour family, tooltip, gold count). Gold when anything on the page needs you; otherwise blue or
    teal (whichever kind of choice the page has more of), green when its patches are all sorted, else grey."""
    st = self.m.steps[i]
    sel = self.s.sel if i in self.s.visited else self.s.default_pick(i)
    try:
        types = self.s.types(i)
    except Exception:
        types = {}
    gold, need, patches, looks, choices, red, nt = [], 0, 0, 0, 0, 0, 0
    for gi, g in enumerate(st.groups):
        lk = ch = 0
        for p in g.plugins:
            if types.get((gi, p.name)) == fm.NOT_USABLE and p.name not in sel.get((i, gi), []):
                continue
            ck = self._chip_key(i, gi, p, sel)
            red += ck in RED
            if ck == 'wrongver' and p.name not in sel.get((i, gi), []):
                continue                     # not picked, so there's nothing for you to do about it
            if ck in GOLD:
                gold.append(ck)
                need += ck == 'need'
                nt += ck == 'need' and p.name in sel.get((gi_key := (i, gi)), [])
            if ck in ('patch', 'covered', 'required', 'need', 'alt', 'unneeded'):
                patches += ck in ('patch', 'covered', 'need')
            elif ck == 'look':
                lk += 1
            elif TAGS.get(ck, ('', ''))[1] == 'option':
                ch += 1
        n = lk + ch
        if g.type != 'SelectAll' and (n >= 2 or (n and g.type not in ('SelectExactlyOne',))):
            looks += lk
            choices += ch
    name = st.name or 'Page'
    self._pi_red = red
    if gold:
        warn = len(gold) - need
        bits = ([f'{need} patch{"es" * (need != 1)} for mods you have, not installed yet'
                 + (f' ({nt} ticked: installed when you press Install)' if nt else '')] if need else []) + \
               ([f'{warn} warning{"s" * (warn != 1)} to read (' + ', '.join(sorted({TAGS[k][0].lstrip('⚠! ')
                                                                                     for k in gold if k != 'need'})) + ')']
                if warn else [])
        if red:
            bits.append(f'{red} ticked patch{"es" * (red != 1)} not needed (purple ring)')
        return 'patch', f'{name}: ' + ' · '.join(bits), len(gold)
    if red:
        return 'untick', (f'{name}: {red} ticked patch{"es" * (red != 1)} for mods you don\'t have active '
                          '(you can untick)'), -red
    done = f' · {patches} patch{"es" * (patches != 1)} ticked ✓' if patches else ''
    if looks and looks >= choices:
        return 'look', f'{name}: {looks} choice{"s" * (looks != 1)} about how things look' + \
            (f', {choices} other' if choices else '') + done, 0
    if choices:
        return 'option', f'{name}: {choices} choice{"s" * (choices != 1)} up to you (settings, versions…)' + \
            (f', {looks} about looks' if looks else '') + done, 0
    if patches:
        return 'done', f'{name}{done}', 0
    return 'plain', f'{name}: nothing to choose', 0
```

**`InstallerDialog._show_summary`**: The last page: runs the same rules once more, to show what will change before you install. [Lines 1725 to 1796](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L1725-L1796)

<details><summary>Show all 72 lines</summary>

```python
def _show_summary(self):
    self.stack.setCurrentIndex(1)
    for b in (self.b_need, self.b_prev, self.b_clear):
        b.setVisible(False)
    self.note.setText('')
    self.b_back.setEnabled(bool(self.order))
    self.b_next.setText('Close preview' if self.ctx.get('preview') else 'Install')
    self.step_label.setText('<b>Summary</b>' + (' (preview: nothing is installed)' if self.ctx.get('preview') else ''))
    self._refresh_dots()
    self._set_pix(self.p_img, self.m.image, 220)
    self.p_text.setHtml('<i>Check your choices on the left, then press <b>Install</b>.</i>')
    QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
    try:
        plan = self.s.plan()
        files = fm.expand(plan, self.ctx['names'], self.ctx['prefix'])
        conflicts = self.ctx['conflicts'](list(files))
    finally:
        QApplication.restoreOverrideCursor()
    rows, changes = [], []
    for st, g, sel in self.s.chosen():
        prev = self.s.previous.get((st.lower(), g.lower()))
        mark = ''
        if prev is not None:
            prev = [x for x in prev if x.lower() != 'none']      # "None" picked = nothing picked
            pl, sl = {x.lower() for x in prev}, {x.lower() for x in sel}
            add = [x for x in sel if x.lower() not in pl]
            rem = [x for x in prev if x.lower() not in sl]
            if add or rem:
                mark = ' <b style="color:#d4a017">changed</b>'
                changes.append((st, g, prev, sel))
        rows.append(f'<tr><td>{html.escape(st)}</td><td>{html.escape(g)}</td>'
                    f'<td>{html.escape(", ".join(sel)) or "<i>none</i>"}{mark}</td></tr>')
    ch = ''.join(f'<li>{html.escape(g)}: {html.escape(", ".join(p) or "(none)")} → '
                 f'<b>{html.escape(", ".join(s) or "(none)")}</b></li>' for st, g, p, s in changes)
    conf = ''.join(f'<li>{html.escape(m)}: {n} file{"s" * (n != 1)} — {"yours wins" if win else "it wins"}</li>'
                   for m, n, win in conflicts[:15])
    auto = self.ctx['auto']
    store = getattr(SHARED.get('tool'), '_store', None)
    try:
        pend = store.pending_reports() if (store and not self.ctx.get('preview')) else []
    except Exception:
        pend = []
    rep = ''
    if pend:
        li = ''.join(f'<li>{html.escape(r["mod"])} → {html.escape(r["option"])}: '
                     f'{html.escape(engine.TAG_NAMES.get(r["auto"], r["auto"]))} → '
                     f'<b>{html.escape(engine.TAG_NAMES.get(r["yours"], r["yours"]))}</b></li>' for r in pend)
        rep = (f'<table width="100%" cellpadding=6 style="background:#3a3320"><tr><td>'
               f'<b>You changed {len(pend)} tag{"s" * (len(pend) != 1)}</b> (not reported yet):<ul>{li}</ul>'
               f'<a href="fcm:report-tags" style="color:#ffd166"><b>Report these on GitHub</b></a> — one issue with all of them, '
               f'so the rules get better for everyone. Optional: Install works either way.</td></tr></table>')
    risk = self._own_risk()
    rk = ''
    if risk:
        li = ''.join(f'<li><b>{html.escape(n)}</b>: {html.escape(why)}'
                     + (f' It adds {html.escape(", ".join(pl))}: leave that turned off until then, or the game may crash '
                        'on launch.' if pl else '') + '</li>' for n, why, pl in risk)
        rk = (f'<table width="100%" cellpadding=6 style="background:#3a3320"><tr><td><b>⚠ Picked although the installer '
              f'advises against it</b><ul>{li}</ul></td></tr></table>')
    self.summary.setHtml(
        rk + rep +
        f'<h3>Ready to install "{html.escape(self.name_edit.text())}"</h3>'
        f'<p>{len(files)} files will be installed.'
        + (f' Selected by "Select needed patches": {html.escape(", ".join(auto))}.' if auto else '') + '</p>'
        + (f'<p><b>Changed since last time:</b><ul>{ch}</ul></p>' if ch else
           ('<p>Same choices as last time.</p>' if self.s.previous else ''))
        + (f'<p><b>Files also provided by other mods:</b><ul>{conf}</ul></p>' if conf else
           '<p>No file conflicts with your other mods.</p>')
        + '<p><b>Your choices:</b></p><table border=0 cellspacing=4>'
        + '<tr><th align=left>Page</th><th align=left>Group</th><th align=left>Selected</th></tr>'
        + ''.join(rows) + '</table>')
    self._summary_changes = changes
```

</details>

**`PatchWatchInstaller.onInstallationEnd`**: Only now is the install really done, so only now are your choices saved in the mod's meta.ini. [Lines 1863 to 1875](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L1863-L1875)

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
            tool._history.add('Fomod & Config Manager Installer: could not save choices', [str(e)])
    self._pending = None
```

**`PatchWatchInstaller.install`**: If anything goes wrong in here, you see the error and can use MO2's own installer instead. [Lines 1878 to 1893](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L1878-L1893)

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
            tool._history.add(f'Fomod & Config Manager Installer error: {name}', [str(e)])
        r = QMessageBox.question(self._parentWidget(), 'Fomod & Config Manager Installer',
                                 f'Fomod & Config Manager couldn\'t run this installer:\n{msg}\n\n'
                                 'Use MO2\'s normal installer instead?')
        if r == QMessageBox.StandardButton.Yes:
            return mobase.InstallResult.NOT_ATTEMPTED
        return mobase.InstallResult.FAILED
```

**`PatchWatchInstaller._install`**: The whole install from start to finish: read the installer, look up your last choices, show the window, hand the files to MO2. [Lines 1895 to 2160](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py#L1895-L2160)

<details><summary>Show all 266 lines</summary>

```python
def _install(self, name, tree):
    files = walk_tree(tree)
    prefix, mc_path, info_path = find_fomod(files)
    if mc_path is None:
        return mobase.InstallResult.NOT_ATTEMPTED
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
    threading.Thread(target=build, daemon=True).start()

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

    from . import patcher
    prev_rec = rec
    ctx = {'origin': origin, 'name': str(name), 'names': names, 'prefix': prefix, 'images': images, 'baseline': baseline,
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
            tool._history.add(f'Install as a separate mod: {ex.new_name.text().strip()}',
                              [f'"{target}" is already installed and was left untouched.'])
        elif pick in (ExistsDialog.SWAP, ExistsDialog.MERGE):
            swap = pick == ExistsDialog.SWAP

            def fetch(srcs):
                have = [x for x in srcs if x in files]
                got = self._manager().extractFiles([files[x] for x in have], True) if have else []
                return dict(zip(have, got))
            new_rec = session.record(os.path.basename(self._archive or ''))
            lines = [f'🎨 {g}: {", ".join(p) or "(none)"} → {", ".join(s) or "(none)"}'
                     for st, g, p, s in getattr(dlg, '_summary_changes', [])]
            ok = tool.swap_or_merge(target, new_map, remove if swap else {}, fetch, prev_rec, new_rec,
                                    'Swap' if swap else 'Merge', lines, parent=parent,
                                    archive=self._archive, version=getattr(self, '_version', ''))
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
    lines = [f'{len(mapping)} files from {len(session.chosen())} choice groups']
    if ctx['auto']:
        lines.append('Selected by "Select needed patches": ' + ', '.join(f'"{a}"' for a in ctx['auto']))
    for st, g, p, s in getattr(dlg, '_summary_changes', []):
        lines.append(f'🎨 {g}: {", ".join(p) or "(none)"} → {", ".join(s) or "(none)"}')
    SHARED['last'] = {'mod': new_name or str(name), 'lines': lines, 'record': rec}
    engine.act('write', os.path.join(self._org.modsPath(), new_name or str(name)),
               f'Installer: MO2 installs {len(mapping)} files from {os.path.basename(self._archive or "")}')
    return out
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/installer.py)

</details>

The parts in `filekinds.py` aren't out yet. They show up here with the next update.

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
