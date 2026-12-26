# Fomod & Config Manager

**Version 3.0.0** · for Mod Organizer 2.5 or newer · Skyrim Special Edition / Anniversary Edition · by Reiji_Kishigami, built with Claude

One window for your mods, patches, config files and load order, with a FOMOD installer that remembers your choices and tells you when a mod you already have holds a patch you need.

Pictures, and how everything was made: https://github.com/williamperry9694-cyber/Fomod-Config-Manager

---

## Install

1. **Close Mod Organizer 2.**
2. Unzip the download into your MO2 folder, so you get `plugins\fomod_config_manager\__init__.py`. With several instances: into each one.
3. Start MO2.
   - The green **F** on the top bar opens the window. It's in the **Tools** menu too.
   - The installer opens by itself for FOMOD mods.

The first start reads all your FOMOD downloads once, in the background. That can take a minute or two. After that it only reads what changed.

`.zip` downloads need nothing extra. For `.7z` and `.rar` it uses Windows' own `tar.exe`, or 7-Zip if you have it. 7-Zip is much faster with big files.

**Coming from an older version:** close MO2, delete the old `plugins\fomod_config_manager` folder first, then unzip the new one. Your choices, edited files, backups and history are kept somewhere else, so they stay.

**Uninstall:** delete `plugins\fomod_config_manager\`. Your mods keep working, and MO2's own FOMOD installer takes over again.

---

## The pages

| Page | What it's for |
|---|---|
| **Mods** | Your whole mod list with tags. Drag mods and separators, see conflicts, turn mods on or off. |
| **FOMODs** | Every mod you installed with a FOMOD, the ones that need a patch on top. |
| **Unavailable** | Options and patches you can't pick yet, and which mod they need. |
| **Preferences** | The choices that aren't patches, and whether the game really loads what you picked. |
| **Config files** | All settings files of your mods, with an editor. If two mods have the same file, you pick which one is used. |
| **Mod checks** | Missing masters, DLLs for another game version, KID files in the wrong folder, downloads that couldn't be read. |
| **Load order** | What's wrong and why. Drag, lock, sort with LOOT, go back. |
| **Updates** | Which mods are outdated, and whether the new file is for your game version. |
| **Tags you set** | Every tag, label and ignored option you set yourself. |
| **Categories** | The MO2 category of every mod. |
| **Form 43 converter** (experimental) | Converts plugins made for the 2011 Skyrim, the ones it safely can. |
| **FOMOD maker** (experimental) | Make a FOMOD installer from a mod. |
| **Memory and Backups** | What the plugin remembers, and everything you can go back to. |
| **Storage** | Every file and folder it reads or writes, with a log. |
| **Paths** | Every folder in one place, and which 7-Zip, LOOT and BodySlide it uses. |
| **History** | What happened, day by day. |
| **Settings** | Language, opening by itself, backups, the icons in MO2. |

**On every page**
- **Point at a tag** to read what it means. **Click it** to do something about it. **Right-click it** if it's wrong.
- **Shift and drag** selects every line you pass. **Shift and the arrow keys** do the same.
- **Drag a column edge** to resize it. Right-click a column name to hide it.
- **F11** is full screen. The window opens on the page you were on last.

---

## What the tags mean

| Tag | Meaning |
|---|---|
| **Needs patch** | You have the mod this patch is for, and the patch isn't installed. |
| **Missing master** | A plugin needs another plugin you don't have, or that's turned off. The game can crash. |
| **Update** | There's a newer file. |
| **Load order** | A plugin is in the wrong place. |
| **Replaced** | Another mod's copy of the file is used. |
| **In use** | The game uses this copy. |
| **Mod check** | One of the checks found a problem. |
| **Please Define** | The plugin can't tell what this option is. You can say it. |
| **Which one?** | The plugin knows the options, but not which one you picked. |
| **Installed** | The patch is there. |
| **Not needed yet** | The mod this patch is for isn't installed. |
| **Not needed** | You have the patch, but the mod it's for is gone or off. |
| **Edited** | A settings file you changed. |

---

## The installer

- A **purple light** marks what you picked last time.
- Every line says if it **will be added** or **will be removed**.
- The **dots** on top are the pages. Point at **(module key)** to see what the colors mean.
- **Keys:** left and right turn the page, up and down go through the options, Space ticks, Shift with up or down ticks several boxes, Enter installs on the summary.
- **Use MO2's installer** hands the mod to MO2's own installer.
- **Coming from FOMOD Plus?** The choices it saved are read once on the first start. Use one installer or the other, not both.

**Installing a mod you already have**
- A FOMOD: **Swap** (only the files that differ), **Merge** or **Rename**.
- Any other mod: it asks if you only want what changed, and can put your own settings into the new version.
- With **Make a backup** ticked, you can undo it.

---

## Config files

- **Which file is used** (left): files that more than one mod has. Click a mod to use its copy. The copies that would win over it get `.mohidden` behind their name, the same as MO2's own *Hide*. **Right-click > Go by the mod order again** takes it back.
- **Blue lines** in the editor differ from the original.
- Every save keeps the version before it.
- If a mod update replaces a file you changed, **Put my copy back** restores yours.
- **+ New label** makes your own label.

---

## Load order

- **Drag** a plugin to move it. Into **Turned off** and out of it turns it off and on.
- **The padlock:** LOOT can't move a locked plugin. It stays behind the plugin that matters to it.
- **Sort with LOOT** needs LOOT. Your order is saved before each sort.

---

## Settings

They're on the **Settings** and **Paths** pages. The same ones are in MO2 under Settings > Plugins.

| Setting | Default | What it does |
|---|---|---|
| `data_folder` | auto | Where the plugin keeps its files. Auto: `<project>\tools\Fomod and Config Manager` if the instance is in an `Instances` folder, else `<instance>\Fomod and Config Manager`. |
| `history_file` | auto | Where the history is written. |
| `popup_on_change` | on | Open the window when a new patch or problem turns up. |
| `check_installs` | on | Mod checks after each install. |
| `find_edits` | on | Find settings files you changed in another program. |
| `check_self` | on | Look once a day if there's a newer version of this plugin. |
| `make_backups` | on | Start with "Make a backup" ticked. |
| `language` | MO2's | The name of a file in `lang`, such as `ru`, or `en`. |
| `game_version` | auto | Used for the DLL check. |
| `sevenzip_path`, `loot_exe`, `bodyslide_exe`, `external_editor` | auto | Other programs it can use. |
| `content_icon`, `edited_icon` | on | The green F and the blue pencil in MO2's mod list. |
| `icons_in_flags` | off | Show those two in the Flags column instead of Content. |
| `toolbar_button` | on | The F on MO2's top bar. |
| `crash_catcher` | on | Tell you at the next start if this plugin crashed MO2. |

The installer has one of its own: `enabled`. Turn it off, and MO2's own FOMOD installer is used again.

---

## Limits

- **Choices worked out from files** (for mods from before you had this plugin) are usually right. If two options install the same files, it asks: **Which one?**
- **Very large downloads** (over 1.2 GB, not `.zip`) are skipped by scans. Their choices are saved the next time you reinstall them.
- **To reinstall a mod, its download has to be there still.**
- **Patches that are a separate download** can't be found. It only knows installers you downloaded.
- Files inside a `.bsa` aren't compared, only loose files.
- A settings file that's hidden on the Config files page isn't in the mod, as far as an installer can tell.

---

## Files

Everything of yours is outside the plugin's folder, so it survives an update.

| Where | What |
|---|---|
| each mod's `meta.ini` | the choices you made |
| `<data>\Config Changes\` | your settings files, with every version |
| `<data>\patch backups\` | what was there before a change |
| `<data>\cache.json`, `results - …json` | what it read. Safe to delete, it's made again |
| `<data>\…json` with other names | your tags, labels, picks, locks and saved orders |
| `Fomod and Config Manager History - <instance>.md` | the history |

The **Storage** page shows all of them, with an Open button.

---

## Found a bug, or a wrong tag?

**Report an issue…** opens a filled-in page on GitHub: https://github.com/williamperry9694-cyber/Fomod-Config-Manager/issues

A wrong tag: right-click it, pick the right one, and report it from **Tags you set**.

## Credits

Thanks to [FOMOD Plus](https://github.com/aglowinthefield/mo2-fomod-plus) by aglowinthefield for inspiring the idea, and to subirs for the Russian translation.

MIT licence.
