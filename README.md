<img src="docs/images/icon.png" width="140" align="right" alt="The plugin's icon: an F made of a green rose vine">

# Fomod & Config Manager

**A FOMOD installer for Mod Organizer 2 that remembers your choices, tells you when a patch you need is waiting in a mod you already installed, and puts every mod's config files in one place with a safe, backed-up editor.**

MO2 2.5+ · Skyrim Special Edition / Anniversary Edition · Python plugin, no DLLs · MIT licence

## Jump to

<table>
<tr>
<th align="left">Start here</th>
<th align="left">Installing mods</th>
<th align="left">Settings and files</th>
<th align="left">Checking and fixing</th>
</tr>
<tr valign="top">
<td>
<a href="#why">Why</a><br>
<a href="#whats-new-in-22">What's new in 2.2</a><br>
<a href="#install">Install</a><br>
<a href="#requirements">Requirements</a><br>
<a href="#known-limits">Known limits</a><br>
<a href="#where-updates-come-out">Where updates come out</a><br>
<a href="docs/how-it-was-made/README.md">How it was made</a><br>
<a href="docs/how-it-was-made/TIMELINE.md">Timeline</a><br>
<a href="#support">Support</a>
</td>
<td>
<a href="#the-installer">The installer</a><br>
<a href="#missing-a-mod-it-tells-you-which-one">Find a missing mod</a><br>
<a href="#fomods-tab">FOMODs tab</a><br>
<a href="#all-patch-options">All patch options</a><br>
<a href="#patch-only-changes-with-undo">Patches without reinstalling</a><br>
<a href="#make-a-fomod-experimental">Make a FOMOD</a>
</td>
<td>
<a href="#preferences">Preferences</a><br>
<a href="#config-files">Config files</a><br>
<a href="#built-in-config-editor">Config editor</a><br>
<a href="#paths-every-folder-in-one-place">Paths</a>
</td>
<td>
<a href="#mod-checks">Mod checks</a><br>
<a href="#load-order">Load order</a><br>
<a href="#forms-old-skyrim-plugins-experimental">Forms (experimental)</a><br>
<a href="#storage-nothing-hidden">Storage and history</a><br>
<a href="#doesnt-slow-mo2-down">Speed</a><br>
<a href="#found-a-wrong-tag-fix-it-and-report-it">Report a wrong tag</a>
</td>
</tr>
</table>

![The installer](docs/images/installer.png)

---

## Why

You install a big patch hub, pick the patches for the mods you have, and move on. Fifty mods later you install one of the mods that hub had a patch for, and never go back.

Fomod & Config Manager watches for that. Every time you install, remove or enable something, it re-checks every FOMOD you own and tells you which ones now have a patch you need. One click reopens the installer with your old choices already selected.

It has its own installer, written from scratch from the public FOMOD format.

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

---

## What's new in 2.2

- **Names the missing mod:** when a plugin is missing, you're told which mod it comes from, with a link to its page or a web search ([how it works](#missing-a-mod-it-tells-you-which-one)).
- **Never locks an option:** ones the mod author marks "not usable" can be picked, say which plugin they need, and are listed on the summary page.
- **Settings tab**, and a line at the top that says why whenever the window opens by itself.
- **Language support:** the window and the installer can be shown in other languages. It follows Mod Organizer's language, or the one you pick in the Settings tab. There are no finished translations yet, and [anyone can make one](docs/translating.md): it's a single text file. (On GitHub now, on Nexus with the next upload.)
- **History by day:** one page per day, with a date drop-down and a search bar that looks through every day.
- **One click to get in:** an F button on MO2's top bar opens the window, and clicking a mod's F badge opens it at that mod.
- **File Edited badge:** mods with config files you edited get a blue pencil in MO2's Content column. Click it to open the file you edited last. There's a *Contains File Edited* filter too.
- **FOMOD badge and filter:** mods installed from a FOMOD get an F in MO2's Content column, and the Filter panel gets **Contains FOMOD** (suggested by Andyg65; there's a setting to turn it off).
- **See which files changed:** every change in the FOMODs tab opens up to list the files that were added, replaced or removed.
- **Better tags:** options that switch a feature on or off show as *Setting*; version ranges like "1.5.97-1.6+" are read properly, and a plain "VR" option is marked *Wrong version*.
- **Patched** replaces *Up to date* for mods with nothing waiting.
- **Swap and Merge** no longer fail on .7z downloads or read-only files, and they mark the download as installed in MO2.
- **Fixing KID files** (Mod checks tab) lists exactly what was changed, and a fixed file no longer comes back as a problem after the next scan.

![The FOMOD badge and filter, step by step](docs/images/fomod-badge-steps.png)

![Show only your FOMOD mods with the filter](docs/images/fomod-filter-steps.png)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

## What's new in 2.1

- **"Needs patch" is far more accurate:** only real patches for another mod you have. The installer's own plugins, the mod being installed and its family, and the base game / Creation Club never count; options whose only requirements are their plugin's masters count only when named after the other mod or called a patch. Checked against 62 real installers.
- **New tags:** *Other one picked* (pick-one group) and *Covered* (a merged / all-in-one patch you ticked covers it); tags update as you click. Forced options show *(required by the installer)*. **Read first** replaces *Needs patch* when the author says a patch is old, replaced or only for some setups; **Add-on** marks optional tweaks built on another patch from the same installer.
- **Every option gets a tag, colour-matched to the page dots:** gold = needs you (! Needs patch, ⚠ Conflicts, ⚠ Read first, ⚠ Wrong version), green = patches sorted, blue = looks, teal = your choice (Setting, Version, Extra, Language, Add-on, Recommended, Can't detect), grey = nothing to do.
- **○ Not needed (purple):** a patch you have installed whose mod is no longer active is marked by the scan and in the installer, so you know you can untick it. **Remove unneeded patches** (next to Install needed patches) takes just those files out, with Revert change to undo.
- **Change markers:** a ticked patch stays *Needs patch* until it's installed; ✚ adding / − removing show what Install will change.
- **Fix a wrong tag yourself:** right-click an option or its tag → pick what it should be. It's remembered, and the summary page lists all your tag changes with one **Report these on GitHub** button.
- **Page dots** in five colours with a legend.
- **Preferences:** *Can't tell* settled by comparing file contents (*Either (identical)*, **Set my choice**); a **conflicts window** (make yours win, hide the other copy, mark expected, edit / compare / open in your own editor); **Used by** names the mods that read each choice.
- **Hide columns:** right-click any column name to hide it. A dot marks where a column is hidden, and clicking it brings them all back.
- **Current projects:** a view in the Config files tab with just the files you've edited, from every mod together, last one first.
- **Your copy is always kept:** the plugin stores its own copy of every config file you edit. If a mod update replaces the file, **Put my copy back** restores your version and still keeps the copy.
- **Forms tab (experimental):** finds plugins made for the 2011 Skyrim (form 43) and converts the ones it safely can. You see everything it will change first, and the original is kept.
- **Clean up what it remembers:** Storage → What it remembers lists everything the plugin has saved, and lets you clear any of it.
- **Config files:** the other mod of a conflict is highlighted, and the Conflict cell links to the winning file.
- **Tables:** dragging a column edge pushes the columns on that side together from the far end, one after another (never narrower than their name); tooltips on every column name; a progress bar for background scans.
- **New:** **Make a FOMOD** (experimental), FOMOD Plus choice import, external program setting in the Paths tab.

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

## Features

### The installer
- **Remembers what you picked.** When you reinstall, last time's choices are already selected and shown in **purple** with a *↺ last time* tag.
- **Works out old choices.** For mods installed before you had this plugin, it works out what you picked from the files you have.
- **Switching from FOMOD Plus?** The choices it saved are imported automatically on first start (read from its saved data in `fomod.db` and `meta.ini`; none of its code is used and nothing of its is changed). Use one installer or the other: if both are installed, MO2 only opens one of them.
- **Patch options are marked:** *Needs patch*, *Patch ✓*, *Not needed yet*, *Other one picked* (a pick-one group where another version is already ticked), *Covered* (a merged / all-in-one patch you ticked already covers it).
- **Needs patch only means a real patch:** an option that needs an active plugin from a *different* mod you have. Plugins the installer ships itself (like `Lux - Resources.esp` for Lux), plugins from the mod being installed or its own family, and the base game or Creation Club never count, so a mod's own optional extras are never flagged as patches.
- **Page dots** jump to any page, with a legend: patch needed (!), patches ticked, looks, options, nothing to choose.
- **Select needed patches** ticks every patch you need on a page and tells you what it changed.
- **Hover any option** to see what it needs, which files it installs and what they conflict with.
- **A summary page before Install**, including what changed since last time.
- **Use MO2's normal installer** hands any mod back to MO2's own installer.

![Summary page: what changed since last time](docs/images/installer-summary.png)

[How this was made](docs/how-it-was-made/installer.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Missing a mod? It tells you which one
When an option needs a plugin you don't have, a file name like `Cloaks.esp` doesn't tell you what to install. So it works out which mod the file comes from.

LOOT, the load order tool, saves a masterlist on your PC: a community-kept list of thousands of plugins, and many entries include the name of the mod and a link to its page. The missing file is looked up there. It only reads the file: LOOT doesn't have to be running and nothing is sent anywhere.

Where it looks, in order:
1. **Your mods:** you may have it already, just turned off.
2. **Your downloads:** it may be downloaded but not installed.
3. **LOOT's masterlist:** the mod's name and its page.
4. **Your other installers:** if another FOMOD has an option for the same plugin, the name used there.
5. **Nothing found?** *Search for it* opens a web search for the exact file name, your game and nexusmods.

It never downloads anything for you. Without LOOT it still works, but knows fewer mods. The FOMODs tab and Mod checks use the same lookup.

<a href="docs/images/find-missing-mod.png"><img src="docs/images/guide-missing-mod.png" alt="Picture guide: find a missing mod"></a>

<details>
<summary><h3>Click here to open the guide</h3></summary>

![Finding a missing mod, step by step](docs/images/find-missing-mod.png)

</details>

[How this was made](docs/how-it-was-made/missing-mod.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Make a FOMOD (experimental)
Right-click a mod → **Make a FOMOD from this mod**. An editor laid out like the installer: pages with dots, groups, options with descriptions and pictures, and **Needs** for patches. **Preview installer** shows it exactly as players will see it, and **Pack into downloads** writes a standard FOMOD zip (works in MO2's own installer and Vortex too). Your installed mod is never changed. If the mod came from Nexus, it reminds you to share only your own work or with the author's permission. This is new: feedback and bug reports are very welcome.

See the [picture guide](#fomods-tab) under **FOMODs tab**.

[How this was made](docs/how-it-was-made/make-a-fomod.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### FOMODs tab
Every mod you installed with a FOMOD. The ones that need a patch are listed at the top. Pick one to see each patch option, what it's for, and why it is or isn't needed.

![FOMODs tab](docs/images/fomods-tab.png)

This is also where you can make your own FOMOD: right-click a mod and pick **Make a FOMOD from this mod**.

<a href="docs/images/make-a-fomod.png"><img src="docs/images/guide-make-a-fomod.png" alt="Picture guide: make your own FOMOD"></a>

<details>
<summary><h3>Click here to open the guide</h3></summary>

![Making a FOMOD, step by step](docs/images/make-a-fomod.png)

</details>

[How this was made](docs/how-it-was-made/fomods-tab.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### All patch options
Every patch option inside every FOMOD you own, grouped by the mod it patches or by installer. Search for a mod and see every installer that has a patch for it, with the requirements it meets and misses.

![All patch options](docs/images/all-patch-options.png)

[How this was made](docs/how-it-was-made/fomods-tab.md#all-patch-options)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Preferences
The choices that aren't patches: body type, armor style, texture size, physics presets.
- See which of your picks are **overridden** by a mod lower in your list, file by file.
- Your copy is shown next to the one the game actually loads.
- **Used by** names the mods in your load order that read each choice (FSMP, CBPC, BodySlide, Pandora…), in red when none is installed.
- A **conflicts window** shows every copy of every file and lets you **make yours win**, **hide the other copy** or mark it **expected**, and edit, compare or open files in your own editor.
- *Can't tell* choices are settled by comparing file contents in the background, or by **Set my choice**.
- **Compare** them, **open BodySlide**, or **change your choices**.

![Preferences](docs/images/preferences.png)

[How this was made](docs/how-it-was-made/preferences.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Config files
The `.ini`, `.toml`, `.yaml` and distributor files your mods ship.
- Each file is **linked to the mods and DLLs it affects**.
- Conflicts are paired: the winning copy (green) and the losing copy (orange).
- **Filter** by file type, and **★ star** the mods you edit often.

![Config files](docs/images/config-files.png)

**Current projects** gathers every file you've edited, from all your mods.
- Files you changed in another program are found by the scan and marked **Edited outside**.
- If an update replaces your version, **Put my copy back** restores it.

![Current projects](docs/images/current-projects.png)

[How this was made](docs/how-it-was-made/config-files.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Built-in config editor
- Line numbers, find, and JSON/TOML checking.
- The original is **backed up before your first save**, and every saved version is kept.
- You can compare or restore any saved version.
- **Show original** puts the original next to yours, and each change shows up in it as you type.

![Config editor](docs/images/config-editor.png)

[How this was made](docs/how-it-was-made/config-editor.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Mod checks
Runs after each install and catches common *crashes on launch* and *mod does nothing* causes:
- missing masters
- SKSE DLLs built for another game version
- KID files in the wrong folder
- installers that couldn't be read

![Mod checks](docs/images/mod-checks.png)

[How this was made](docs/how-it-was-made/mod-checks.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Load order
*Coming with the next update.*
- **Watches your load order** and says what's wrong: a missing master, a plugin that loads before one it needs, or one that goes against LOOT's list.
- **Sort with LOOT** saves your order first, lets LOOT sort, and shows only the plugins that really moved. Then you keep it or put yours back.
- **Saved orders** let you go back later too.

LOOT does the sorting, so you need to have it. Watching works without it.

![Load order](docs/images/load-order.png)

[How this was made](docs/how-it-was-made/load-order.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Forms: old Skyrim plugins (experimental)
Finds plugins made for the 2011 Skyrim (form 43) and converts the ones it safely can.
- **Read first:** select a plugin to see exactly what would change and what stays the same.
- **Repairs weapons:** the game misreads the critical hit data of old weapons. It's moved to the new layout, with the same values.
- **Backed up and checked:** the original is kept, the result is compared entry by entry, and **Put original back** undoes it.
- **Doesn't guess:** if something in the file isn't laid out the way it knows, it says what and leaves the file alone.

**Can it convert mods made for the original Skyrim (Legendary Edition)?** Their plugin, usually yes:
- **Most should convert.** Plugins from the original game are normally form 43, and a few are older.
- **Weapons and ammo get repaired** along the way. Weapons keep their critical effect, and ammo gets the weight Special Edition added.
- **Some will be refused.** Very early mods can have fields that were dropped later. If the converter meets something it doesn't recognize, it says **Won't convert**, tells you why, and leaves the file alone. From the next update, **Report it…** sends what it didn't recognize to GitHub, so a later version can learn it.

**The rest of the mod isn't converted.** Old meshes, animations, `.bsa` archives and SKSE plugins (`.dll`) can still need work or a new version. A Special Edition version of a mod is always better.

<details>
<summary><b>See it step by step</b> (click to open)</summary>

![Converting an old plugin, step by step](docs/images/forms-steps.png)

</details>

**[How the form converter works →](docs/form-converter.md)** What it changes byte by byte, why, and how it was tested.

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Storage: nothing hidden
Every file and folder the plugin reads or writes, with when and why, plus a full activity log. There's also a plain-text **history** of every install, reinstall and choice change.

**What it remembers** lists everything the plugin has saved, says what you'd lose, and lets you clear any of it.

![Storage](docs/images/storage.png)
![What it remembers](docs/images/storage-remembers.png)
![History](docs/images/history.png)

[How this was made](docs/how-it-was-made/storage.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Patch-only changes, with undo
Adding a patch to a mod you already have no longer needs a reinstall: **Install needed patches** in the FOMODs tab adds just the files that change. And when you install a mod that's already installed (a reinstall or a new version), MO2's *Merge / Replace* question is replaced by the plugin's own **Swap / Merge / Rename**. **Swap** writes only the files that really differ, removes only what the old version had, and leaves everything else alone. Everything overwritten is backed up, every change is listed per mod, and **Revert change** puts the mod back exactly as it was.

![Install needed patches](docs/images/install-needed-patches.png)

![Open in installer: straight to the patch](docs/images/open-in-installer.png)

![Swap / Merge / Rename](docs/images/swap-merge-rename.png)

[How this was made](docs/how-it-was-made/patch-only-changes.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Paths: every folder in one place

![The Paths tab](docs/images/paths.png)

The folders MO2 reports (instance, mods, downloads, overwrite, profile, game) with an **Open** button each, plus where the plugin keeps its own files and which 7-Zip and BodySlide it uses, all changeable right in the window.

[How this was made](docs/how-it-was-made/paths.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Doesn't slow MO2 down
Scans run in the background and results are cached, so the window opens instantly even with hundreds of mods.

[How this was made](docs/how-it-was-made/speed.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

---

### Found a wrong tag? Fix it and report it

![Reporting a wrong tag, step by step](docs/images/report-steps.png)

Right-click the tag, pick what it should be, and it's fixed for you straight away. Before you install, one link sends all your changes to [GitHub Issues](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/issues) in a single report. **The more reports people send, the better the rules get for everyone.**

[How this was made](docs/how-it-was-made/wrong-tags.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

## Where updates come out

- **GitHub gets live updates:** fixes and new features land here as soon as they're ready, so this repo always has the newest version.
- **Nexus gets batch updates:** once a set of changes has been tested, they're bundled into one numbered release on [Nexus](https://www.nexusmods.com/skyrimspecialedition/mods/204623).

Want the latest fix right away? Grab it from GitHub. Prefer stable, tested releases? Stay with Nexus.

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

## Install

1. Close MO2.
2. Copy the **`fomod_config_manager`** folder into your MO2 **`plugins`** folder, so you have `plugins\fomod_config_manager\__init__.py`.
3. Start MO2.
   - The tool is the **F** button on the top bar (orange now, a green rose vine from the next update), and in the **Tools** menu (puzzle-piece icon).
   - The installer opens automatically for FOMOD mods.

The first start scans your downloads once in the background. After that it only reads what changed.

**Uninstall:** delete `plugins\fomod_config_manager\`. Saved choices stay in each mod's `meta.ini` and do no harm.

The full guide (every tab, every setting, where each file lives) is in [`fomod_config_manager/README.md`](fomod_config_manager/README.md).

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

---

## Requirements

- Mod Organizer 2 **2.5.0 or newer** (developed and tested on 2.5.2)
- Skyrim Special Edition / Anniversary Edition. The mod checks are Skyrim-specific; other games are untested.
- `.7z` / `.rar` downloads are read with Windows' built-in `tar.exe`, or 7-Zip if installed.

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

## Other languages

On GitHub now, and on Nexus with the next upload. The plugin follows Mod Organizer's language, or the one you pick in the Settings tab. A translation is one text file, and what isn't translated yet is shown in English. [How to translate it](docs/translating.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

## Known limits

- Very large non-zip archives (over about 1.2 GB) are skipped during scans to keep them fast. Their choices are recorded the next time you reinstall them through the plugin.
- **A "Needs patch" that isn't a patch for another mod?** Right-click the option or its tag and pick what it should be: it's fixed for you straight away. Before you install, the summary page lists your tag changes with **Report these on GitHub** — one [GitHub issue](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/issues) with all of them. Please send all reports to GitHub Issues.
- **Did it crash Mod Organizer?** From the next update, the plugin tells you at the next start if a crash points at it, and **Report it…** fills in what's known.
- **Found a bug?** The **Report an issue…** button (main window, installer, Make a FOMOD and config editor) opens a GitHub issue with your version, what you had selected and the kind of problem filled in. If the plugin just ran into an error, the entry from its own **crash log** is added too.
- If the contents check can't tell two pick-one options apart (download missing or changed), the row says *Can't tell* until you use **Set my choice**.

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

---

## Support

If this saves you time and you'd like to say thanks, you can buy me a coffee on [Ko-fi](https://ko-fi.com/reiji_kishigami). It's never expected, and the mod stays free either way.

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

## Licence

MIT. See [LICENSE](LICENSE). Reuse, fork and include it in modlists freely.

By **Reiji_Kishigami**, built with Claude.

Thanks to [FOMOD Plus](https://github.com/aglowinthefield/mo2-fomod-plus) by aglowinthefield for inspiring the idea.

<details>
<summary><b>Bug assists</b> (click to open)</summary>

Thanks to everyone who reported a bug:

- **darkphoenixff4**: the "Permission denied" error with Swap, the missing name suggestions, downloads not being marked as installed, and patches showing as missing after "Install Everything"
- **BoinkDonk**: downloads not being marked as installed, and Rename not working like MO2's
- **xdjzer0x**: reporting problems that got fixed

### 🐞 Found a bug? Please report it on [GitHub Issues](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/issues)

That's where I'd prefer to get bug reports, so none of them get lost in the comments.

</details>

<details>
<summary><b>Ideas</b> (click to open)</summary>

- **Andyg65**: the FOMOD badge and filter
- **IAmJustANeromalHuman**: a way to make your own FOMODs

</details>

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>
