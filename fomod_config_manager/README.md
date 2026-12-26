# Fomod & Config Manager — MO2 plugin

**Version 2.2.0** (formerly *Fomod & Config Manager* and *Patch Watch*) · for Mod Organizer 2.5.x (Skyrim SE / AE, tested layout: 1.6.1170)

Fomod & Config Manager is a **FOMOD installer and patch manager** for MO2:

- It **installs FOMOD mods itself**, remembers every choice you make, and brings
  those choices back when you reinstall.
- It shows, right inside the installer, which options are **patches for mods you
  have** and lets you select them all with one button.
- It keeps track of patch options across all your installers. Add a mod that some
  *other* installer has a patch for, and it tells you which installer to rerun,
  and reruns it in one click.
- It lists your **preference choices** (armor replacers, body, textures) and
  warns when another mod overrides them.
- It **checks mods** for missing masters, wrong-version SKSE DLLs and misplaced KID files.
- It keeps a **readable history** of everything.

Written from scratch from the public FOMOD format.

---

## What it does

| Feature | What you see |
|---|---|
| **Fomod & Config Manager Installer** | Opens for every FOMOD mod. Pages with images and descriptions, a preview of what each option needs / installs / conflicts with, your previous picks highlighted in purple (↺ last time), gold **Needs patch** blocks, **Select needed patches**, and a summary page before Install. |
| **Remembers choices** | Saved in each mod's `meta.ini` (`[Plugins] Fomod and Config Manager\choices`). Restored automatically on reinstall. Mods installed before Fomod & Config Manager get their choices **worked out from their installed files** on first start. |
| **FOMODs tab** | Every FOMOD mod, one row each, with **[Reinstall mod]**. Mods needing a patch sit in **Mods to patch**; the rest in **Everything else (A–Z)**. Click ▶ to see each option. |
| **All patch options** | Every patch option across all installers: search, status filters, a plain-English **Why** column, a details panel, **Group by** List / Installer / **Patch for**. |
| **Preferences** | Every non-patch choice: what you picked, the alternatives, and whether a later mod **overrides** your pick. **Change choices** reopens the installer. |
| **Config files** | Every settings file in your mods and Overwrite, with **which mods it affects** (and why). Double-click to edit. |
| **Config editor** | Line numbers, find, JSON/TOML check, **Save** with an automatic backup first, full **version history** with differences and **Restore**. |
| **Mod checks** | Missing masters, SKSE DLL version, KID file folder, installer read. After each install, or every mod with **Check all mods now**. |
| **Storage** | Every file and folder Fomod & Config Manager reads or writes: location, purpose, last read/write, size, and a full **activity log**. |
| **Paths** | Every folder the plugin uses in one place: the folders MO2 reports (instance, mods, downloads, overwrite, profile, game, game Data) with **Open** buttons, plus where the plugin keeps its own files and which 7-Zip / BodySlide it uses, changeable right there. |
| **Automatic triggers** | Runs after every install and whenever plugins (`.esp` / `.esm` / `.esl`) are enabled or disabled. |
| **History** | A Markdown file: installs, choices (and what changed), patches found, reinstalls, checks, ignores. |
| **Ignore list** | Hide options you never want (VR files, alternatives you chose not to use). |

### Status meanings

Each status is a coloured block. Hover it for the explanation; a **legend** sits
above the tables (click a chip to show only that status).

| Colour | Status | Meaning |
|---|---|---|
| 🟨 Gold | **Needs patch** | Mods detected, but the patch isn't installed. Reinstall and select this option. |
| ⬜ Grey | Not needed yet | The mod this patch is for isn't installed or enabled. Nothing to do. |
| 🟩 Green | Installed | Patch is installed (saved choice, or its files are in the mod folder). |
| 🟩 Olive | Covered | Another option you installed already brings this patch: a merged one, or "Install Everything". |
| 🟦 Teal | Other option picked | Pick-one choice; you selected a different option. Fine as is. |
| 🔷 Blue | Skipped | On your ignore list (your reason shown on hover). |
| 🟪 Purple | Unclear | Looks like a patch, but it only needs the mod's own plugins (an optional extra, e.g. *Lux SPO* needing only `Lux.esp`), or the mod it's for has no plugin so it can't be detected. The **Why** column says which. Check yourself. |

How Fomod & Config Manager knows what a patch is for: the installer's own conditions, plus
the **masters of the patch plugins inside the download** (it reads them without
installing anything).

---

## Installation

1. **Close Mod Organizer 2.**
2. Copy the **`fomod_config_manager`** folder into the instance's **`plugins`** folder:
   ```
   <MO2 instance>\plugins\fomod_config_manager\__init__.py
   <MO2 instance>\plugins\fomod_config_manager\engine.py
   <MO2 instance>\plugins\fomod_config_manager\fomod.py
   <MO2 instance>\plugins\fomod_config_manager\installer.py
   <MO2 instance>\plugins\fomod_config_manager\editor.py
   <MO2 instance>\plugins\fomod_config_manager\README.md
   ```
   Repeat for every instance you use. Each instance loads its own plugins.
   (Or unzip **Fomod and Config Manager 2.2.zip** into the instance folder: it contains
   `plugins\fomod_config_manager\`.)
3. Start MO2. You get two things:
   - **Tools menu → Fomod & Config Manager**: the window with the tabs.
     The **green F button on MO2's top bar** opens the same window (Settings tab: turn it off).
   - **Click the F badge** of a mod in MO2's Content column: the window opens at that mod.
   - **Click the blue pencil** (*File Edited*, on mods with config files you edited): the file you edited last opens in the
     editor, with its place in Config files behind it. Both badges say what they do when you hover them, and both can be
     turned off in the Settings tab. The Filter panel gets *Contains FOMOD* and *Contains File Edited*.
   - **Fomod & Config Manager Installer**: opens by itself whenever you install a FOMOD mod.
4. **First start takes longer** (up to a minute or two on a big list). Fomod & Config Manager
   reads every FOMOD download once and works out the choices of the mods you
   already have. The **History** tab then shows *"Saved FOMOD choices for
   existing mods"*. After that, starts are quick (everything is cached).

**Requirements:** MO2 2.5.x with its built-in Python support (standard).
`.zip` needs nothing. For `.7z` / `.rar` Fomod & Config Manager uses Windows' built-in `tar.exe`, or
**7-Zip** if installed (`C:\Program Files\7-Zip`). **Installing 7-Zip is
recommended**: it reads big solid `.7z` files much faster.

---

## The installer

```
┌ Fomod & Config Manager Installer — Lux (patch hub) 7.2 ───────────────────────────────┐
│ Install as: [Lux (patch hub)        ]     ↺ Restored your previous choices │
│ Step 2 of 4: Quest & expansion patches  ● ● ○ ○ ○                          │
│ ┌ Quest mods (pick any) ─────────────┐  ┌ preview ───────────────────────┐ │
│ │ ☑ Clockwork        Patch ✓  ↺      │  │ [option image]                 │ │
│ │ ☐ Aethernautics    Not needed yet  │  │ Lux - Clockwork                │ │
│ │ ☐ Myrwatch         Needs patch     │  │ Needs: ✔ Clockwork.esp         │ │
│ └────────────────────────────────────┘  │ Installs: 4 files: …           │ │
│                                          │ Conflicts: none                │ │
│ [Select needed patches] [Restore previous] [Installer defaults]            │
│ [Use MO2's normal installer]                       [Back] [Next] [Cancel]  │
└────────────────────────────────────────────────────────────────────────────┘
```

- **Hover an option** to preview it: image, description, what it **needs**
  (✔ / ✘ for each plugin), what it **installs**, and **conflicts** with your other
  mods (and which one wins).
- **What counts as a patch:** an option is only a patch (*Needs patch* / *Patch ✓*) when it needs an active
  plugin from a *different* mod you have. Plugins the installer ships itself (on any page), plugins from the
  mod being installed or its own family, and base game / Creation Club plugins never count. Spotted a false
  *Needs patch*? Report it with a screenshot of the installer page and the mod's name.
- **Blocks next to options:** 🟨 **Needs patch** (you have the mod, not selected) ·
  🟩 **Patch ✓** (selected) · ⬜ **Not needed yet** · 🔷 **Skipped** (ignore list) ·
  ⬜ **Other one picked** (a pick-one group where another option is already picked, so this patch isn't needed) ·
  ⬜ **Covered** (a merged / all-in-one patch you ticked, from the same installer, needs every mod this one needs and
  more, so this one isn't needed; combo patches not called merged/all-in-one don't count, since patch hubs usually
  want those as well as the single patches). An *Install Everything* option you picked covers every patch whose files it
  puts in, or whose page it hides.
  Notes like *(recommended)*, *(required by the installer)*, *(not usable)* come from the installer; a required option is always picked and greyed out.
- **Page dots** next to the step name: click one to jump to that page (the last one, after the bar,
  is the summary). A legend next to the dots says what each colour means:
  🟡 **patch needed** (with a **!**: a patch for a mod you have isn't ticked) · 🟢 **patches ticked** ·
  🔵 **looks** (textures, outfits, body, colours…) · **teal = options** (settings, versions, features) ·
  grey = **nothing to choose**.
  Filled = pages you've seen. Jumping ahead fills in each page on the way and stops at one that
  still needs a pick. Hover a dot for what's on that page.
- **Purple** text with a **↺ last time** tag marks what you picked last time. On a reinstall your previous choices are
  already selected. The header says whether they were saved by the installer
  or worked out from your files.
- **Select needed patches**: selects every gold option on the page and says what
  it did. It skips locked options, and "pick one" groups with more than one
  needed patch (you choose those).
- **Restore previous** / **Installer defaults**: reset the current page.
- **Pages that only appear for certain choices** appear/disappear as you choose.
- **Summary page** before Install: file count, **what changed since last time**,
  files also provided by other mods (who wins), and every choice.
- **Use MO2's normal installer**: hands this mod to MO2's built-in FOMOD
  installer instead. If Fomod & Config Manager ever hits an error, it offers this too.
- **Install as:** rename the mod before installing. MO2 then asks
  Merge / Replace / Rename as usual if it already exists (choose **Replace**).

Everything you chose is logged in the history, e.g.
`🎨 Steel Plate: Vanilla version → Amidianborn version` and
`Selected by "Select needed patches": "Clockwork"`.

---

### Tags and page dots

Every option has a tag, and every tag shares a colour with the page dots, so a dot tells you what its page holds:

| Colour | Meaning | Tags |
|---|---|---|
| Purple | not needed | ○ Not needed (ticked, but its mod isn't active, so you can untick it) |
| Gold | needs you | ! Needs patch · ⚠ Conflicts · ⚠ Read first · ⚠ Wrong version |
| Green | patches sorted | Patch ✓ · Covered · Required |
| Blue | looks | Look |
| Teal | your choice | Setting · Version · Extra · Language · Add-on · Recommended · Can't detect |
| Grey | nothing to do | Not needed yet · Other one picked · Skipped · Not a patch |

A dot is gold (!) if anything on its page needs you, purple if a ticked patch there isn't needed; otherwise it takes blue or teal (whichever the page has more of), green when its patches are all ticked, grey when there's nothing to choose. Hover a colour in the legend to see its tags.

**Remove unneeded patches** (FOMODs tab, next to Install needed patches) takes out just the files of patches tagged *Not needed*. Removed files are backed up; **Revert change** puts them back. Patches in a pick-one group can't be taken out this way: use the installer.

**Changes:** a ticked patch stays *Needs patch* until it's actually installed. **✚ adding** (ticked, not installed yet) and **− removing** (installed, now unticked) show what changes when you press Install.

**Wrong tag?** Right-click the option or its tag and pick what it should be. It changes straight away (marked *· you*) and is remembered. All your tag changes are listed on the summary page before Install, with **Report these on GitHub**: one issue with all of them. Reporting is optional. The FOMODs and All patch options tables have the same right-click list.

- **Report an issue…** (main window, installer, Make a FOMOD and config editor) opens a GitHub issue with your
  version, what you were looking at and the kind of problem filled in (for example *Packing failed* or *Patch status
  "Needs patch"*). If the plugin just ran into an error, the crash log entry goes in too. Nothing is sent until you
  submit it on GitHub, and the contents of your config files are never included.
- **Effect** (installer, bottom right) says what each kind of file in an option does, and if it only does something in a tool
  such as DynDOLOD or BodySlide.
- **Crash log:** errors in this plugin go into `crash log.txt` in its data folder, newest first (the last 40), with what
  it was doing just before. Your Windows user name is left out. Open it with **Open crash log**.
- **If this plugin crashes MO2**, a message says so at the next start, with your last click and, if known, the line of
  code. **Report it…** opens a GitHub issue with that filled in. Crashes that point at something else aren't mentioned.
  It works with one small file, `crash record - <instance>.txt`, that is started over every time MO2 starts. Turn it
  off in **Settings**.
- Please send all reports to [GitHub Issues](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/issues).

## Using it

### Layout (every tab)
Every tab works the same way: **a list on the left, the selected item's details on the
right, and action buttons in a bar underneath** (they light up when they apply).
- **★ Favourites:** click ☆ on any left-list row (or right-click → *Add to favourites*).
  Favourites are pinned in a **★ Favourites** section at the top of every tab's list.
- **Search** above each tab filters its lists. Drag the divider between the panes to resize.
- Right-click a mod in a left list: favourite, *Reinstall mod*, *Show config files*, *Open mod folder*.

| Tab | Left list | Right side | Buttons |
|---|---|---|---|
| FOMODs | Mods (*Mods to patch* / *Everything else*) with their status | That mod's patch options: page → group, patch for, status, why; below, **Changes to this mod** | Install needed patches · Revert change · Reinstall mod · Skip option… · Config files |
| All patch options | Groups: *Patch for* (which mod) or *Installer* | Options in the group + a details panel (page, requirements ✔/✘, files, description) | Reinstall mod · Skip option… |
| Preferences | Mods (or categories), with ⚠ overridden counts | Choices; below, the **files** of the selected choice: yours (loses) vs actual (loads) | View yours · Edit actual · Compare · Open folder · Open BodySlide · Edit config · Change choices |
| Config files | Mods with config files | Files: location, type, conflict, affects… | Edit · Compare · Open folder |
| Mod checks | Mods (*Problems* / *OK*) | Checks with results and what to do | Fix · Fix all KID files · Edit file · Check all mods now |
| Storage | Every place Fomod & Config Manager reads/writes (+ *All activity*) | Activity for that place | Open file · Open folder |


### After installing a mod
Fomod & Config Manager scans automatically. If the new mod unlocks patches in other
installers, the window opens on **FOMODs**:

```
Mod / option                        Patch for          Status
▼ Mods to patch (2)
    ▶ B.O.O.B.I.E.S.                Asuras Guard.esp   [Needs patch · 1]   [Reinstall mod]
    ▶ JK's Skyrim Patch Collection  Clockwork.esp      [Needs patch · 1]   [Reinstall mod]
▼ Everything else (A–Z) (4)
    ▶ AIT                                              [Patched]           [Reinstall mod]
      Community Shaders                                [No patch options]  [Reinstall mod]
    ▼ Lux                                              [Patched]           [Reinstall mod]
        Lux - Aethernautics         —                  [Not needed yet]
        Lux - Clockwork             Clockwork          [Installed]
```

Both section headers fold away with ▼ / ▶ and remember how you left them while
MO2 is running. Patched mods move from *Mods to patch* into their A–Z spot.

Mod-level status: **Needs patch · N** (gold), **Patched** (green — nothing
needed), **No patch options** (grey — only regular choices like textures or sizes).
To skip an option, expand the mod, select the option row, press **Ignore selected…**.

**To add a needed patch:**
1. Press **Reinstall mod**.
2. MO2 asks *Merge / Replace / Rename* → choose **Replace**.
3. The Fomod & Config Manager Installer opens with your previous choices already selected (↺).
4. On the page with the gold **Needs patch** option, press **Select needed patches**
   (or select it yourself), then **Next** through to the summary and **Install**.
5. Fomod & Config Manager rescans, checks the patch is now installed, and logs it
   (`✅ "Clockwork" installed`).

If one installer has several new patches, one reinstall covers all of them.

### Patch-only changes (no reinstall)
Adding a patch to a mod you already have doesn't need a full reinstall, so MO2 never asks
*Merge / Replace / Rename*.
- **FOMODs tab → Install needed patches**: adds just the needed patches to the selected mod.
  It lists what it will add and how many files first; **Open in installer** there opens the
  mod's installer on the page with that patch instead (finish with *Install → Swap*).
- **Installing a mod that's already installed** (a reinstall, *Change choices*, or a new version
  of the mod): instead of MO2's *Merge / Replace / Rename* question you get the plugin's own:
  - **Swap** *(recommended)*: writes only the files that really differ (compared by content, so
    an update's changed files are caught), deletes only files the old version or your old choices
    had and the new ones don't (it remembers the old download's file list even after you delete
    it), and leaves everything else in the folder alone, including your own files.
  - **Merge**: copies every file from your choices over the mod; deletes nothing.
  - **Rename**: installs as a separate mod under a free name you can edit; the existing mod
    isn't touched.
  - Closing the window (X) cancels.
  If an update changes a file you edited in the config editor, you're asked whether to keep
  yours or take the new one (the other copy is backed up). If the update makes a patch needed in
  another mod, the usual "new patches available" notice tells you.

Either way the plugin works out exactly which files change (using the installer's own rules,
so options that depend on choices on other pages come out right), copies only those from the
download, **backs up** anything it overwrites or removes, switches new patch plugins on, saves
your new choices and rescans. It falls back to a normal reinstall when it can't do this safely:
the download is missing, your earlier choices couldn't be told apart, or the change would
rewrite most of the mod.

**Changes to this mod** (FOMODs tab, under the patch options) lists every change: when, what,
files added (+), replaced (↺) and removed (−). Hover a row for the file list.
**Revert change** puts the mod back exactly as it was before the selected change (files and
choices); newer changes are reverted first, and you're asked before overwriting files you
edited since. Full reinstalls are listed too but can't be reverted (MO2 rewrites the whole
folder). Backups: `<data>\patch backups\<mod>\` (see the Storage tab).

### All patch options tab
Every patch option inside every FOMOD you've installed, across all mods.
- **Search** by mod, option or the mod a patch is for.
- **Counts** per status — click one to show only those (click again to clear).
- **Group by**:
  - **List** — one flat list, Needs patch first.
  - **Installer** — grouped by the mod whose FOMOD holds the option.
  - **Patch for** — grouped by the mod each patch is for (the MO2 origin of the
    plugins it needs). Answers *"I just added Clockwork — what patches exist for it?"*
    A patch needing two mods appears under both.
  Groups with a needed patch sort first; each group folds with ▼ / ▶.
- **Why** column — e.g. *"Needs Aethernautics.esp: not installed or not enabled"*,
  *"You picked "Lux Orbis - Full" in this group"*.
- **Details panel** (select a row): installer page and group (pick one / pick any…),
  each requirement ✔/✘, files it installs, the option's description, and
  **Reinstall mod** / **Skip this option…** buttons.

### Make a FOMOD (new)
Right-click a mod in any mod list → **Make a FOMOD from this mod…** (or *…from another mod…* to pick any
installed mod, FOMOD or not). It opens an editor laid out like the installer:

- **Files** on the left: every file of the mod, with where it goes (*Always installed*, an option, or
  *not shipped*). Drag files or folders onto an option, or use **→ Selected option**, **Always install**,
  **Leave out**.
- **Pages** with dots at the top (**+ Page**, rename, ◀ ▶, delete), and on each page **groups** (*Pick one*,
  *Pick one or none*, *Pick at least one*, *Pick any*, *All*) with their **options**.
- For each option: name, whether it starts ticked, a description, a picture (from the mod or anywhere) and
  **Needs**: plugins from your load order that must be active. An option with needs is ticked when they're
  active and greyed out when they're not, which is how patches work.
- **Preview installer** opens the real installer with your pages (nothing is installed).
- **Pack into downloads…** writes a normal `.zip` with `fomod/ModuleConfig.xml` and `fomod/info.xml` into
  your downloads folder, so it shows in MO2's Downloads tab. The installed mod is never changed.
  Plugins kept in a subfolder are installed at the top of the mod, where the game loads them.
- Only the standard FOMOD format is written, so the archive works in MO2's own installer and Vortex too.
- Your work is saved as a project (`fomod projects\<mod>.json` in the data folder) and reopens where you
  left off.
- If the mod came from Nexus, a banner reminds you to share it only if it's yours or you have the author's
  permission; for a patch, list the other mod's plugin under **Needs** instead of shipping its files.

### Coming from FOMOD Plus
On first start, choices that FOMOD Plus saved (its `fomod.db` in the instance folder, and the
`FOMOD Plus\fomod` entry in each mod's meta.ini) are imported for any mod that doesn't already have
choices saved by the installer. Only its saved data is read: none of its code is used and its files are
left as they are. The History tab lists the imported mods. Use one installer or the other: with both
installed, MO2 only opens one.

### Preferences tab
Options that swap a look using another mod (an outfit from Immersive Armors on an *Outfit* page, or a pick-one group whose other option needs nothing) are listed here as choices, not as patches.

The choices you made that **aren't patches**: armor replacers, body type,
texture size, colours, outfits, physics presets.

| Column | Meaning |
|---|---|
| Page / group | Where it is in the installer (hover: group type and category) |
| You picked | ● your choice. *Italic* = no saved choices for this mod: worked out from its files (or their **sizes**, when every option installs the same file names) |
| Other options | ○ the alternatives (hover: their descriptions) |
| Used by | The kind of file and **the mods in your load order that read it**: 🟦 **BodySlide · BodySlide** · 🟪 **CBPC physics · CBPC** · 🟪 **SMP physics · FSMP** · **Skeleton / Animations · Pandora / Nemesis / OAR**, plus any plugin the option needs. Hover for the full list. 🟥 **… · not installed!** when nothing in your list can read these files. |
| Status | see below |
| Actual file | What really loads, e.g. *"1 file from CBPC Configs"*. **Double-click** (or **Conflicts…**) opens the conflicts window. |

**Status:**
🟩 **Active** — your pick loads ·
🟧 **Overridden** — a mod later in your list replaces it ·
⬜ **Replaced (expected)** — a tool output (BodySlide Output, Pandora…) replaces it, which is its job ·
🩷 **Physics** — a physics preset (hover for what was picked) · 🟧 **Physics · overridden** ·
⬜ **Not chosen** — optional extra you skipped ·
🟦 **Either (identical)** — the options install byte-for-byte identical files, so it doesn't matter ·
🟪 **Can't tell** — not worked out yet.

**Can't tell is settled automatically.** When the file names don't show which option you
picked (XPMSSE's animation choices all install the same names), the plugin compares the
*contents* of your installed files with each option's files in the download, in the
background. The result is saved and only redone when the mod or its download changes. If
that still can't decide, you click the one you picked in the panel on the right: only the saved
record changes, no files are touched. Once settled, **Install needed patches** and **Swap**
work for the mod like for any other.

**Conflicts window** (double-click a row or **Conflicts…**): every file of the choice, every
mod's copy in priority order, and the one that loads.
- **Make mine win** moves your mod just after the winner (shows the move first; the old
  position is logged so you can move it back).
- **Hide this copy** hides another mod's copy the MO2 way (`.mohidden`); **Unhide** undoes it.
- **Expected: stop flagging** marks a file as meant to be replaced (saved; click again to undo).
- **Edit yours / Edit winner** (config editor, backed up first), **Compare**, **Open in
  external program** (the program set in the Paths tab, or the Windows default app; the file
  is backed up first), **Open folder**.
Every action is written to the history.

**Overridden rows expand (▶) into one line per replaced file:**
`yours: CBBE 3BA ✗ loses` → `actual: CBPC Configs ✓ wins`, with a **File** menu button:
*View your copy* (read-only) · *Edit the copy that loads* (backed up first) ·
*Compare* (red/green for text files, size and date for meshes/textures) ·
*Open folder* · *Open BodySlide*.

**Row buttons:** **Open BodySlide** (BodySlide rows) starts BodySlide through MO2 so it
sees your mods, and copies the preset/option name to the clipboard so you can find
it in BodySlide's list (BodySlide can't be told to open a specific preset). **Edit
config** (physics rows) opens the physics file the game actually uses.
**Change choices** (per mod) reopens the installer with your choices restored.

- **Show:** All / Overridden only. **Group by:** Mod / Category (BodySlide, CBPC
  physics, SMP physics, armor & outfits, texture size, …).
- The override check runs in the background when you open the tab.
- Limits: loose files only (files inside a `.bsa` aren't compared). Option images
  aren't shown here (the installer shows them).

### Keeping your place
- Lists never jump: after a rescan or reinstall, the scroll position, open/closed
  groups and selected row are kept.
- **Cancelling** a reinstall (or Change choices) changes nothing and doesn't rebuild anything.
- While a mod is reinstalling, its rows are highlighted **blue** (*⏳ Reinstalling now…*);
  afterwards they stay **green** (*✓ Just changed*) until the next reinstall.

### Columns (every table)
- **Resizing the window** stretches the wide text columns; narrow ones keep their width.
- **Dragging a column edge** pushes the columns on that side together, starting at the far end: the last one shrinks to its
  own name first, then the next one in.
- Widths are remembered (as proportions) in `ui - <instance>.json`.
  Right-click a header → **Fit columns to contents** to reset.
- **Hide columns:** right-click a column name → **Hide**, or tick the columns you want. A small yellow dot above the names
  marks where something is hidden; hover it to see what, click it to show every hidden column of that table again.
  Remembered per table. The name column always stays.

### Config files tab
**Pick a mod on the left; its settings files fill the table on the right.**

- **Two views**, above the lists: **All files** (listed by mod) and **Current projects**: only the files you've edited,
  from every mod together, the last one you worked on first. Files you edited are blue with a ✎ in both.
  In **All files** they're at the top of their mod, and mods with edited files come right below your favourites.
- **The File column has its own panel.** The mouse wheel over it goes sideways, to read long names; over the other columns
  it scrolls the files up and down.
- **Your copy:** the plugin always keeps its own copy of your version of every file you edit (in the editor, or with
  *Open in external program*: what you save there within a day counts as yours). The **Your copy** column says **In use**,
  **Replaced** (an update or another program changed the file) or **Missing** (the file is gone from the mod).
  - **Put my copy back** replaces the file with your version. The plugin keeps its copy and backs up the file it replaced.
    Works on several files at once.
  - **Make this my copy** keeps the file as it is now and makes that your copy. Your earlier one goes to the file's history.
  - **Compare with my copy** shows the differences.
  - Each MO2 instance has its own copies.
- **Edits made outside the plugin are found by the scan.** Each scan compares new and changed config files with the same
  file in the mod's own download. The ones you edited in another program join **Current projects**, marked **Edited
  outside**, with the download's version as their original (for *Show original* and *Restore*).
  - Not counted as edits: another installer option's version of the file, files written by Swap, Merge or a patch,
    different line endings, and files the download doesn't have (mods make those themselves).
  - Needs the mod's download. A mod with more than 20 different files isn't listed: it came from another version.
  - **Not my edit** takes a file off the list for good, e.g. when a mod rewrites its own settings. Undo it in
    Storage → What it remembers.
  - The first scan reads your downloads once, so it takes longer. Turn it off in Settings → Config files.
- **Left list:** every mod with config files and how many. Click **☆** (or right-click
  → *Add to favourites*) to pin a mod to the top as a **★ favourite**. Favourites are
  saved with the window layout.
- Every mod in the list shows its file count. An orange ⚠ means one of
  its files loses a conflict; a green ✓ means it only wins. **List mods by Affected
  mod** instead lists the mods that are *changed by* config files. Picking *TrueHUD*,
  for example, shows every file anywhere that changes it.
- **Right table:**

| Column | Meaning |
|---|---|
| File | File name (hover: full path) |
| Location | Folder inside the mod (`SKSE/Plugins/`, `MCM/Settings/`, `KeywordItemDistributor/`, *(mod root)*) |
| Type | SKSE plugin settings, MCM settings, CBPC physics, Community Shaders feature, Plugin INI, KID / SPID / FLM rules… |
| Conflict | **✓ wins over → *mod*** (row in **green**: this copy is the one the game uses) or **✗ loses to → *mod*** (row in **orange**: another copy replaces it). **Click it** to jump to the other half of the pair. |
| Affects | Which mods the file changes, and why (hover): the DLL it configures, the MCM it belongs to, the plugins a rule file names |
| In mod | Where the file lives |
| Last edited | When you last saved it in the editor |

- **Edit** (or double-click) opens the editor. **Compare** shows this copy against the
  other half of its conflict. **Open folder** opens the file's folder.
- **File types:** a tick per extension (`.ini`, `.toml`, `.yaml`, `.yml`, `.cfg`, `.json`,
  `.txt`, `.xml`, `.jslot`) with its count. Untick to hide that type; **All** / **None**
  set them all. Remembered between sessions.
- **Show:** ☑ Settings (`.ini`, `.toml`, `.yaml`, `.cfg`, CBPC physics) · ☑ Distributor
  rules (KID / SPID / FLM / `_DISTR`) · ☐ Other files (translations, JSON/XML data,
  presets, Nemesis lists: off by default).
- Right-click a mod in **FOMODs** or **Preferences** → *Show config files*.

### Load order tab
Checks your load order after every scan, and whenever you turn on or move a plugin. The number in the tab's name is how
many problems there are: **Missing a master** and **Loads too early** can crash the game, **Better lower** comes from
LOOT's list.

- **Sort with LOOT…** saves your order, starts LOOT through MO2 (it sorts and closes by itself), and lists the plugins
  that really moved. **Keep** it, or **Put my order back**.
- **Saved orders** (bottom right): one from before each sort, and one a day if it changed. **Go back to this one…** asks
  first. They're in `load orders - <instance>.json`.
- LOOT is found if it's set up in MO2 or in its usual folder. If not, you're asked where it is (`loot_exe`).

### Forms tab (experimental)
**Finds plugins made for the 2011 Skyrim ("form 43"), and converts the ones it safely can.**

- **What a form number is:** it says which game a plugin was written for. 43 is the 2011 game, 44 is Special Edition. Most old
  plugins work as they are. Weapons are the exception: the game misreads their old critical hit data and loses the effect.
- **Select a plugin** to read what's in it, exactly what converting would change, and what stays the same.
- **Convert…** shows all of it again and only works once you tick that you've read it. What it changes:
  - the form number in the file's header
  - weapons: critical hit data goes to the new layout, with the same values
  - ammo: gets the weight field Special Edition added (0.1, like nearly all of Bethesda's ammo; it weighs nothing in normal play)
  - every other entry stays byte for byte the same
- **What keeps it safe:** the original is copied first, the result is compared with it entry by entry, and nothing is written if a
  check fails.
- **Won't convert** means something in the file isn't laid out the way it knows. It says what, and leaves the file alone.
  **Report it…** opens a GitHub issue, filled in with what it didn't recognize, so a later version can learn that layout.
- **Converted plugins stay in the list**, with the full report. The status tells you if the mod got the original back
  (**Original is back**), if something else changed the file (**Changed since**) or if it's gone.
- **Put original back…** restores the exact file from before. **Open report** opens the written report.
- It converts the plugin file only. Old meshes, textures, animations and scripts aren't checked, and they cause more crashes than
  the form number does. A Special Edition version of the mod is always better.

### Storage tab: what it remembers
**Storage → What it remembers** lists everything the plugin has saved: your copies of config files, installer choices,
backups of changes, tags you set, ignored options, files marked as expected, tag reports, window layout and favourites,
the installer index, and the history and logs. Tick a line, or a group for everything in it: ticking only marks it, and
a box shows what you'd lose. **Clear ticked…** asks before it does anything. Your mods and downloads are never deleted.
Cleared files go to the Windows recycle bin; single entries (choices, tags, ignored options, favourites) are removed for good.

### Config editor
Double-click a file (Config files tab, or a file row in Mod checks).

- Line numbers, **Find** (Ctrl+F), **Save** (Ctrl+S), **Revert**.
- `.json` / `.toml` are checked as you type. Saving a broken file asks first.
- **Show original** (top right) widens the window and puts the original file to the left of yours, with the history on the right. As you type, changed lines
  light up in both, and the original shows your new value behind the old one. The two scroll together. The compare box
  under the history follows along as you type as well.
- **Before every save the current file is backed up** to
  `<data>\Config Changes\<mod>\<file>\`. The first one is the original. **Open Config Changes folder** opens it.
- **History:** every version with time and lines changed. Select one to see the
  differences (red/green). **Restore this version** backs up the current file first,
  so nothing is ever lost.
- **Delete a version:** click its trash can (or press Delete). The file goes to the recycle bin. The history is simply
  what's in the folder: delete a version there and it's gone here, put it back and it's listed again.
- If something else changed the file while it was open, you're asked before saving.
- Saves and restores go into the history and the activity log.

### Storage tab
Complete transparency: **every file and folder Fomod & Config Manager reads or writes**.

| Column | Meaning |
|---|---|
| What / Location | e.g. *Installer index (cache)* → `tools\Fomod and Config Manager\cache.json` |
| Access | read, write, read only… |
| Last read / Last write | this session |
| Size | file size, or item count for folders |

Hover **What** for what it's for. Double-click a row to open its folder.
**Activity** below lists every read / write / move / backup / restore with the exact
file and reason (*This session*, or *All* from the activity log file). Routine
scans are one summary line each (e.g. *"read 245 meta.ini files; file lists of
2 mods re-read"*), not thousands of lines.

### Paths tab
Every folder the plugin uses, in one place.
- **From MO2 (read only):** MO2 instance, Mods, Downloads, Overwrite, Profile, Game, Game Data,
  exactly as MO2 reports them. **Open** opens each one.
- **Plugin files:** the **Data folder** (installer index, ignore list, results, window layout,
  Config Changes) and the **History file** (the activity log sits next to it). Type a path or
  use **Change…**; **Default** goes back to the automatic location. On **Apply** you're asked
  whether to move your existing files to the new place.
- **Tools:** the **7-Zip** program used for `.7z` / `.rar` downloads (**Auto** finds it),
  the MO2 executable **Open BodySlide** starts, and the **External program** used by *Open in
  external program* (blank = the Windows default app).

Nothing is saved until you press **Apply**. **Revert** throws away unsaved changes. The
values are the same plugin settings MO2 shows under Settings → Plugins, so both always agree.

### Speed (caching)
- **Mod file lists are remembered.** A mod is re-read only when installed,
  reinstalled or removed through MO2. Ticking plugins just re-checks statuses.
- **Results are saved** to `results - <instance>.json`. The window opens instantly at
  MO2 start, then updates in the background. The status bar shows *"Updated 15:02"*.
- Tabs are built only when you open them. All scans, override checks, config
  indexing and *Check all mods* run in the background, so MO2 stays usable.
- **Full rescan** re-reads everything. Use it after changing mod files outside MO2.

### Ignoring
Select option rows (FOMODs or All patch options tab) → **Ignore selected…** → type a reason. Stored in `ignore.txt`
as `installer | option | reason`. In the option field you can also write a
**group name** (ignores the whole group) or `*` (ignores every option of that
installer). Delete a line to un-ignore.

### History
**History** tab, or **Open history file**. Default location:
`<project>\Fomod and Config Manager History - <instance>.md` (newest first).

---

## Settings (Paths tab, or Settings → Plugins)

**Fomod & Config Manager**

| Setting | Default | Notes |
|---|---|---|
| `data_folder` | auto | Holds `cache.json` (installer index) and `ignore.txt`. Auto = `<project>\tools\Fomod and Config Manager` when the instance lives in an `Instances` folder, else `<instance>\Fomod and Config Manager`. Instances pointing at the same folder share the index and ignore list. |
| `history_file` | auto | Auto = `<project>\Fomod and Config Manager History - <instance>.md` |
| `popup_on_change` | on | Open the window automatically when new patches appear. |
| `loot_exe` | (empty) | LOOT.exe for the Load order tab. Empty: find it. |
| `check_installs` | on | Mod checks after each install. |
| `game_version` | auto | Used for the DLL check. Auto asks MO2 (e.g. `1.6.1170.0`). |
| `sevenzip_path` | auto | 7z.exe for `.7z` / `.rar` downloads. Auto = Program Files or PATH, else Windows' `tar.exe`. |
| `bodyslide_exe` | auto | The MO2 executable **Open BodySlide** starts. Auto = the first one named BodySlide. |

**Fomod & Config Manager Installer**

| Setting | Default | Notes |
|---|---|---|
| `enabled` | on | Off = MO2's built-in FOMOD installer handles FOMOD mods again. |

---

## Limits

- **Worked-out choices** (mods installed before Fomod & Config Manager) come from the files
  in the mod folder. Usually exact. When two "pick one" options install the same
  files, Fomod & Config Manager can't tell them apart and uses the installer's defaults for
  that group (noted in the history). After one reinstall the choices are exact.
- **Huge downloads** (over 1.2 GB, not `.zip`) aren't re-read at startup (too slow).
  Their choices are recorded the first time you reinstall them.
- **Options on hidden pages** (pages that only show after certain choices) can only
  be selected after making that choice.
- **The original download must still be in your downloads folder** to reinstall.
- Patches that are **separate downloads** can't be found. The scan only knows
  installers you've downloaded.
- Overrides are compared as loose files (like MO2's conflict view). Files packed
  inside a `.bsa` aren't compared.

---

## Renamed (Patch Watch → FOMOD Manager → Fomod & Config Manager)
On first start, Fomod & Config Manager moves its data from the old `tools\FOMOD Manager\`
(or `tools\Patch Watch\`) folder to `tools\Fomod and Config Manager\`, renames the
history and activity files, copies each mod's saved choices to
`[Plugins] Fomod and Config Manager\choices` (the old entry stays, unused), and keeps
your settings. All of it is logged in the history and the activity log.

File and folder names spell out "and" because some tools mishandle `&` in paths.

## Uninstall
Close MO2, delete `plugins\fomod_config_manager\`. Optionally delete the data folder and
history file. Your mods keep working. MO2's built-in FOMOD installer takes over.
The saved choices stay in each `meta.ini` (harmless) and come back if you reinstall
Fomod & Config Manager.

## Files
| File | Purpose |
|---|---|
| `__init__.py` | MO2 tool plugin + window |
| `installer.py` | MO2 installer plugin + installer window |
| `editor.py` | Config editor (backups, history, diff, restore) |
| `fomod.py` | FOMOD format: parsing, conditions, what to install (no MO2 dependency) |
| `engine.py` | Scanning, checks, choice records, history (no MO2 dependency) |
| `<data>\cache.json` | Installer index (rebuilt automatically; safe to delete) |
| `<data>\ignore.txt` | Your ignore list |
| `<data>\results - <instance>.json` | Last results (window opens instantly at start) |
| `<data>\Config Changes\` | History of config files you edited (one folder per file, with `index.json`) |
| `Fomod and Config Manager Activity - <instance>.md` | Every read / write / move / backup Fomod & Config Manager did |
| `Fomod and Config Manager History - <instance>.md` | Readable history |

## Credits
Thanks to [FOMOD Plus](https://github.com/aglowinthefield/mo2-fomod-plus) by aglowinthefield for inspiring the idea.
