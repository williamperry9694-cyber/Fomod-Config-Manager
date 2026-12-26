<img src="docs/images/icon.png" width="140" align="right" alt="The plugin's icon: an F made of a green rose vine">

# Fomod & Config Manager

**One window for your mods, patches, config files and load order in Mod Organizer 2, with a FOMOD installer that remembers your choices and tells you when a mod you already have holds a patch you need.**

MO2 2.5+ · Skyrim Special Edition / Anniversary Edition · Python plugin, no DLLs · MIT licence

## Jump to

<table>
<tr>
<th align="left">Start here</th>
<th align="left">Your mods</th>
<th align="left">Installing mods</th>
<th align="left">Settings, checks and backups</th>
</tr>
<tr valign="top">
<td>
<a href="#why">Why</a><br>
<a href="#whats-new-in-30">What's new in 3.0</a><br>
<a href="#install">Install</a><br>
<a href="#coming-from-22">Coming from 2.2</a><br>
<a href="#requirements">Requirements</a><br>
<a href="#other-languages">Other languages</a><br>
<a href="#known-limits">Known limits</a><br>
<a href="docs/how-it-was-made/README.md">How it was made</a><br>
<a href="docs/how-it-was-made/TIMELINE.md">Timeline</a><br>
<a href="#support">Support</a>
</td>
<td>
<a href="#mods-your-whole-list">Mods</a><br>
<a href="#moving-mods-and-conflicts">Moving mods, and conflicts</a><br>
<a href="#load-order">Load order</a><br>
<a href="#updates">Updates</a><br>
<a href="#tags">Tags</a><br>
<a href="#categories">Categories</a>
</td>
<td>
<a href="#the-installer">The installer</a><br>
<a href="#fomods">FOMODs</a><br>
<a href="#unavailable">Unavailable</a><br>
<a href="#missing-a-mod-it-tells-you-which-one">Find a missing mod</a><br>
<a href="#only-what-changed-with-undo">Only what changed, with undo</a><br>
<a href="#make-a-fomod-experimental">Make a FOMOD</a>
</td>
<td>
<a href="#preferences">Preferences</a><br>
<a href="#config-files">Config files</a><br>
<a href="#mod-checks">Mod checks</a><br>
<a href="#forms-old-skyrim-plugins-experimental">Form 43 converter</a><br>
<a href="#memory-and-backups">Memory and Backups</a><br>
<a href="#doesnt-slow-mo2-down">Speed</a>
</td>
</tr>
</table>

![The Mods page](docs/images/mods-page.png)

---

## Why

You install a big patch hub, pick the patches for the mods you have, and move on. Fifty mods later you install one of the mods that hub had a patch for, and never go back.

Fomod & Config Manager watches for that. Every time you install, remove or enable something, it asks every FOMOD you own again, and tells you which ones now have a patch you need. One click adds it.

It has its own installer, written from scratch from the public FOMOD format.

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

---

## What's new in 3.0

Nearly every page is new.

- **Mods page:** your whole mod list, with tags that say what needs you. Drag mods and separators right there, and see the conflicts change while you drag.
- **Load order page:** it shows what's wrong and why. Drag plugins, turn them on or off, lock them so LOOT can't move them, sort with LOOT, and go back to an earlier order.
- **Updates page:** which mods are outdated, judged by the file you installed. It also looks whether the new one is for your game version.
- **Config files:** if two mods have the same settings file, click the one you want. Your mod order stays the same.
- **Only what changed:** install a newer version of a mod, and only the files that differ are written. You can keep the settings you changed.
- **The installer looks different:** every option has a tag, a purple light marks what you picked last time, and each line says what will be added or removed. It works without the mouse too.
- **One set of tags on every page.** Point at a tag to read what it means, click it to do something about it.
- **Unavailable page:** the options and patches you can't pick yet, and which mod they need.
- **Categories page**, and **Tags you set:** everything you tagged yourself, in one place.
- **Memory and Backups:** everything the plugin remembers, and everything you can go back to.
- **Form 43 converter** (experimental): converts plugins made for the 2011 Skyrim, the ones it safely can.
- **Faster:** pages open right away, only what you changed is checked again, and nothing runs while you play.
- **Other languages:** Russian by subirs, complete since 3.0.1. [Anyone can add one](docs/translating.md).

**3.0.1:** a selected line was invisible in some lists if Mod Organizer has no theme. That's fixed, and the Russian translation is complete. Both by subirs.

The full list is in the [timeline](docs/how-it-was-made/TIMELINE.md).

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

## Features

### Mods: your whole list
- **Tags next to every mod:** needs a patch, missing master, wrong place in the load order, has an update, and so on. Click one on the left to see only those mods.
- **Click a tag** and a panel next to the list says what it's about, with the buttons to fix it.
- **[+]** shows a mod's plugins and config files.
- **ON / OFF** turns a mod on or off. It warns you if other mods need the one you turn off.

[How this was made](docs/how-it-was-made/mods-page.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Moving mods, and conflicts
- **Drag** mods or whole separators. A teal copy stays where it was, and orange shows where it lands.
- **While you drag**, you see which files would come from another mod.
- **Green and red arrows** show how many mods it wins over and loses to. Click one to see which mods, and exactly which files.
- **Undo** puts everything back.

![Moving a mod](docs/images/moving-a-mod.png)

[How this was made](docs/how-it-was-made/managing-mods.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Load order
- **Says what's wrong:** a missing master, a plugin that loads before one it needs, or one that goes against LOOT's list.
- **Drag** plugins to move them, or to turn them on or off.
- **The padlock:** a locked plugin stays behind the plugin that matters to it, whatever LOOT does.
- **Sort with LOOT** saves your order first, then shows only the plugins that really moved. Keep it, or put yours back.
- **Saved orders** let you go back later too.

LOOT does the sorting, so you need to have it for that. Everything else works without it.

![Load order](docs/images/load-order-page.png)

[How this was made](docs/how-it-was-made/load-order.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Updates
A higher version number on a mod's page doesn't always mean your file is old. So this page looks at the file you installed.
- **What to do** is written next to each mod: update it, have a look, or leave it.
- **For your game?** It reads which game version a file is for, where that's written down, and tells you if the new one isn't for yours.
- **You press the button.** Nexus is only asked about your mods when you click **Check now** or **Check again**. It goes through Mod Organizer's own connection.
- **This plugin too:** once a day it looks if there's a newer version of itself, and shows it on top of the list and in the menu. You can turn that off in Settings.
- Downloading straight from here needs Nexus Premium, the same as in Mod Organizer. Otherwise it opens the mod's page.

[How this was made](docs/how-it-was-made/updates.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Tags
Every tag says one thing and looks the same on every page. Is one wrong? Right-click it and pick what it should be. It's fixed for you straight away, and **Tags you set** lists all of them, with a button to report them on GitHub. **The more reports people send, the better the tags get for everyone.**

[How this was made](docs/how-it-was-made/tags.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Categories
The Mod Organizer category of every mod on one page. A mod can have up to three. **Fill them in** gives mods without one the category they have on Nexus, where that's known.

[How this was made](docs/how-it-was-made/categories.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### The installer
- **Remembers what you picked.** Reinstall a mod and last time's choices are selected, with a purple light in front.
- **Works out old choices.** For mods you installed before you had this plugin, it works out what you picked from the files.
- **Every option has a tag:** Needs patch, Installed, Not needed yet, Please Define, and more. *Needs patch* only means a real patch, for another mod you have.
- **What changes** is on each line: will be added, will be removed.
- **The panel on the right** says what an option needs, what its files do in your game, and which mods it conflicts with.
- **A summary before Install.**
- **Without the mouse:** the arrow keys turn pages and go through the options, Space ticks, Enter installs.
- **Nothing is locked.** An option the author marked "not usable" can still be picked, and it says what it needs.
- **Switching from FOMOD Plus?** The choices it saved are imported on first start (its saved data only, none of its code). Use one installer or the other.
- **Use MO2's installer** hands any mod back to MO2's own installer.

![The installer](docs/images/installer.png)

![Summary: what changes when you press Install](docs/images/installer-summary.png)

[How this was made](docs/how-it-was-made/installer.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### FOMODs
Every mod you installed with a FOMOD, the ones that need a patch on top. Pick one to see each option, what it's for, and why you do or don't need it. **Install the needed patch** adds just those files. **Double-click** a mod to open its installer.

![FOMODs](docs/images/fomods-tab.png)

[How this was made](docs/how-it-was-made/fomods-tab.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Unavailable
The options and patches in your FOMODs that you can't use yet, because a file they need is missing. Click one, and the mod search on the right looks up which mod that file is from.

![Unavailable](docs/images/unavailable.png)

[How this was made](docs/how-it-was-made/unavailable.md)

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

It never downloads anything for you. Without LOOT it still works, but knows fewer mods. The FOMODs page, the Unavailable page and Mod checks use the same lookup.

<a href="docs/images/find-missing-mod.png"><img src="docs/images/guide-missing-mod.png" alt="Picture guide: find a missing mod"></a>

<details>
<summary><h3>Click here to open the guide</h3></summary>

![Finding a missing mod, step by step](docs/images/find-missing-mod.png)

</details>

[How this was made](docs/how-it-was-made/missing-mod.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Only what changed, with undo
- **A newer version of a mod:** it asks if you only want what changed, and shows which files that is. With **Update + my changes**, your own settings go into the new version.
- **A patch for a mod you have** is added without reinstalling anything.
- **Reinstalling a FOMOD:** *Swap* writes only the files that differ and removes only what the old version had. *Merge* and *Rename* are there too.
- **Undo:** what was there before is kept, and you can put it back. Each question has a **Make a backup** box.

<details>
<summary><b>See it step by step</b> (click to open)</summary>

![Updating a mod, step by step](docs/images/update-a-mod.png)

</details>

[How updating was made](docs/how-it-was-made/updating.md) · [How patch-only changes were made](docs/how-it-was-made/patch-only-changes.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Make a FOMOD (experimental)
Open the **FOMOD maker** page, or right-click a mod → **Make a FOMOD from this mod**. Your saved projects are on top. An editor laid out like the installer: pages with dots, groups, options with descriptions and pictures, and **Needs** for patches. **Preview installer** shows it exactly as players will see it, and **Pack into downloads** writes a standard FOMOD zip (works in MO2's own installer and Vortex too). Your installed mod is never changed. If the mod came from Nexus, it reminds you to share only your own work or with the author's permission. This is new: feedback and bug reports are very welcome.

<a href="docs/images/make-a-fomod.png"><img src="docs/images/guide-make-a-fomod.png" alt="Picture guide: make your own FOMOD"></a>

<details>
<summary><h3>Click here to open the guide</h3></summary>

![Making a FOMOD, step by step](docs/images/make-a-fomod.png)

</details>

[How this was made](docs/how-it-was-made/make-a-fomod.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Preferences
The choices that aren't patches: body type, armor style, texture size, physics presets.
- See which of your picks are **replaced** by a mod lower in your list, file by file, and what the game really loads.
- **Which one?** means the files don't show what you picked. Click the right one in the panel. You can undo it.
- **Conflicts** shows every copy of every file: make yours win, hide the other copy, compare or edit them.

![Preferences](docs/images/preferences.png)

[How this was made](docs/how-it-was-made/preferences.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Config files
The `.ini`, `.toml`, `.yaml`, `.json` and distributor files of all your mods in one list, with an editor next to it.
- **Which file is used:** if more than one mod has the same file, click the mod whose copy you want. The others are hidden the way Mod Organizer does it. Nothing is deleted, and your mod order stays the same.
- **Always backed up:** the original and every version you save are kept. You can compare and restore any of them.
- **Edited:** files you changed have a tag, also if you did it in another program. If a mod update replaces one, **Put my copy back** restores yours.
- **Labels:** make your own, with a name and a color.

![Config files](docs/images/config-files.png)

[How this was made](docs/how-it-was-made/config-files.md) · [How the editor was made](docs/how-it-was-made/config-editor.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Mod checks
Runs after each install and catches common causes of *crashes on launch* and *this mod does nothing*: missing masters, SKSE DLLs for another game version, KID files in the wrong folder, and installers that couldn't be read.

[How this was made](docs/how-it-was-made/mod-checks.md)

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
- **Some will be refused.** Very early mods can have fields that were dropped later. If the converter meets something it doesn't recognize, it says **Won't convert**, tells you why, and leaves the file alone. **Report it…** sends what it didn't recognize to GitHub, so a later version can learn it.

**The rest of the mod isn't converted.** Old meshes, animations, `.bsa` archives and SKSE plugins (`.dll`) can still need work or a new version. A Special Edition version of a mod is always better.

<details>
<summary><b>See it step by step</b> (click to open)</summary>

![Converting an old plugin, step by step](docs/images/forms-steps.png)

</details>

**[How the form converter works →](docs/form-converter.md)** What it changes byte by byte, why, and how it was tested.

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Memory and Backups
- **Memory:** everything the plugin remembers, what you'd lose without it, and a way to clear any of it.
- **Backups:** everything you can go back to: mods, config files, load orders and converted plugins.
- **Release space** packs backups, and lets go of the oldest ones if you want.

The **Storage** page lists every file and folder the plugin reads or writes, and **History** says in plain text what happened, day by day.

[How this was made](docs/how-it-was-made/storage.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

### Doesn't slow MO2 down
Mods are read in the background and remembered. After you change something, only the mods it's about are checked again. While you play, it waits.

[How this was made](docs/how-it-was-made/speed.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

---

## Install

1. Close MO2.
2. Copy the **`fomod_config_manager`** folder into your MO2 **`plugins`** folder, so you have `plugins\fomod_config_manager\__init__.py`.
3. Start MO2.
   - The green **F** on the top bar opens the window. It's in the **Tools** menu (puzzle-piece icon) too.
   - The installer opens by itself for FOMOD mods.

The first start reads your downloads once, in the background. After that it only reads what changed.

**Uninstall:** delete `plugins\fomod_config_manager\`. Saved choices stay in each mod's `meta.ini` and do no harm.

The full guide is in [`fomod_config_manager/README.md`](fomod_config_manager/README.md).

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

## Coming from 2.2

Close MO2, delete the old `plugins\fomod_config_manager` folder, and put the new one there. Your choices, edited files, backups and history are kept somewhere else, so they stay.

- **All patch options** is now split over **FOMODs** and **Unavailable**.
- **Current projects** is gone: files you edited have the tag **Edited** on the Config files page.
- **Unclear** is now called **Please Define**, and **Overridden** is called **Replaced**.
- The tabs on top are a menu on the left.

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

## Requirements

- Mod Organizer 2 **2.5.0 or newer** (developed and tested on 2.5.2)
- Skyrim Special Edition / Anniversary Edition. Other games are untested.
- `.7z` / `.rar` downloads are read with Windows' built-in `tar.exe`, or 7-Zip if installed.
- Optional: **LOOT**, for sorting and for the names of missing mods.

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

## Other languages

The plugin follows Mod Organizer's language, or the one you pick on the Settings page. A translation is one text file, and what isn't translated yet is shown in English.

- **Russian**, by **subirs**. All of it is translated.

[How to translate it](docs/translating.md)

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

## Known limits

- Very large downloads that aren't `.zip` (over about 1.2 GB) are skipped by scans to keep them fast. Their choices are saved the next time you reinstall them.
- Files packed inside a `.bsa` aren't compared, only loose files.
- A settings file you hide on the Config files page isn't in the mod any more, as far as an installer can tell. If a FOMOD option is only that one file, the plugin can think you didn't pick it.
- **A wrong tag?** Right-click it and pick what it should be.
- **Did it crash Mod Organizer?** The plugin tells you at the next start if a crash points at it, and **Report it…** fills in what's known.
- **Found a bug?** The **Report an issue…** button opens a [GitHub issue](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/issues) with your version and what you were looking at filled in.

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>

## Where updates come out

- **GitHub gets live updates:** fixes and new features land here first.
- **Nexus gets batch updates:** a tested set of changes, as one numbered release on [Nexus](https://www.nexusmods.com/skyrimspecialedition/mods/204623).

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
- **subirs**: selected lines that were invisible without a Mod Organizer theme, and why

### 🐞 Found a bug? Please report it on [GitHub Issues](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/issues)

That's where I'd prefer to get bug reports, so none of them get lost in the comments.

</details>

<details>
<summary><b>Ideas</b> (click to open)</summary>

- **Andyg65**: the FOMOD badge and filter
- **IAmJustANeromalHuman**: a way to make your own FOMODs

</details>

<details>
<summary><b>Translations</b> (click to open)</summary>

- **subirs**: Russian

</details>

<p align="right"><a href="#jump-to">↑ Back to the menu</a></p>
