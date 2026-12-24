# How it was made: FOMODs tab and All patch options

<!-- navigator -->

| ← [Missing a mod? It tells you which one](missing-mod.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Patch-only changes, with undo](patch-only-changes.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [How a scan works](#how-a-scan-works) · [What counts as a patch](#what-counts-as-a-patch) · ["Not needed"](#not-needed) · [All patch options](#all-patch-options) · [How it was checked](#how-it-was-checked) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · **FOMODs tab and All patch options** (you are here) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** after every change to your list, each installer you own is asked again: is there a patch in here that you need now?

## The idea

A patch hub is only checked once, on the day you install it. Install one of its mods later, and nothing tells you that a patch was waiting. The installers are still in your downloads folder, so the plugin can keep asking.

![Day 1: the hub is installed. Day 40: Old Keep is installed. Then the hub is asked again](../images/making/fomods-timeline.png)

*Mock-up. The mods and days are made up.*

## How a scan works

1. For each enabled mod, `meta.ini` says which download it came from.
2. The installer script is read from that download, without installing anything.
3. For every option: which plugins does it need, and are they active?
4. That's compared with what you picked, or with the files in the mod.
5. You get a list, with the mods that need something at the top.

What was read is remembered, so the next scan only reads what's new (see [Speed](speed.md)).

![The FOMODs tab, with one needed patch at the top](../images/fomods-tab.png)

*The result of a scan: one mod needs a patch, so it goes to the top.*

## What counts as a patch

This was the hardest part. An option that needs a plugin isn't always a patch. It only counts if:

- **the plugin comes from another mod.** Plugins the installer brings itself, or from the same family (all the Lux files, for example), don't count
- **it isn't what nearly every option needs.** If most options need `Lux.esp`, then that's what the installer is *for*, not what a patch is for
- **it isn't the base game or Creation Club alone** in a pick-one group
- **it isn't a look,** like armor in another mod's style

![Five options that need a plugin, and only one is a real patch](../images/making/fomods-filter.png)

*Mock-up. The five options are made up. The rules are the real ones, simplified.*

**Many authors don't write down what a patch needs.** Then the plugin file itself is read, inside the download. Every plugin lists the files it depends on (its masters). But a master alone isn't proof, so the option must also be called a patch, or be named after the other mod.

## "Not needed"

A patch you installed, for a mod that's gone, can go too. The first version was too eager. Installers often list extra conditions, so one missing name said very little.

Now a patch is only "Not needed" if its own plugin needs the missing file, or if none of the mods it's for are active.

## All patch options

It's the same scan, turned around. Instead of "what's in this installer?", you can ask "who has a patch for this mod?". It lists every patch option from every installer you have, grouped by the mod it's for or by installer.

![All patch options, grouped by the mod they are for](../images/all-patch-options.png)

## How it was checked

While the rules were being worked out, they were run against 62 real installers from a real mod list. Small made-up installers test them one at a time, so a fix for one case doesn't break another.

It can still be wrong: FOMODs have no "this is a patch" field. That's why you can [change any tag](wrong-tags.md). And if you report it, the rule can be fixed for everyone: the more reports, the better the rules.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. From the next update on, the same notes are in the code too, above each part.

| Section | Code | What happens there |
|---|---|---|
| [How a scan works](#how-a-scan-works) | [`Scanner.scan`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L1444-L1630)<br><sub>engine.py</sub> | Asks every installer you own again: with the mods you have now, is there a patch in here you need? |
| [What counts as a patch](#what-counts-as-a-patch) | [`same_family`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L48-L54)<br><sub>engine.py</sub> | All the Lux files belong together, so one Lux file needing another isn't a patch for a different mod. |
|  | [`is_look_choice`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L60-L73)<br><sub>engine.py</sub> | Armor in another mod's style needs that mod too, but it's a choice about looks, not a patch. |
|  | [`read_archive_masters`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L534-L580)<br><sub>engine.py</sub> | Many authors don't say what a patch needs. The plugin file does, so it's read inside the download. |
|  | [`parse_moduleconfig`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L671-L778)<br><sub>engine.py</sub> | Needing a plugin isn't enough to be a patch. What the installer brings itself, or nearly every option needs, doesn't count. |
| ["Not needed"](#not-needed) | [`STATUS_UNNEEDED`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/engine.py#L28-L28)<br><sub>engine.py</sub> | A patch you installed, for a mod that's gone. Scanner.scan decides when that's really the case. |
| [All patch options](#all-patch-options) | [`PatchWatchDialog._fill_all`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/__init__.py#L3525-L3561)<br><sub>__init__.py</sub> | The same scan results, turned around: who has a patch for this mod? |

<!-- /code -->

<!-- timeline -->

## Timeline

16 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Before | 🟢&nbsp;New | – | A script lists every patch option in every download | To never lose track of a patch that's waiting for another mod |
| Dec&nbsp;22,&nbsp;13:40 | 🟢&nbsp;New | [1.0](TIMELINE.md#10-patch-watch) | Patch Watch 1.0: the script becomes a plugin that watches your mod list | A list you have to run yourself is a list you forget |
| Dec&nbsp;22,&nbsp;14:25 | 🟢&nbsp;New | [1.1](TIMELINE.md#11-more-than-patches) | FOMODs tab, and All patch options with a search and a "Why" column | You should see the reason, not just the result |
| [Dec&nbsp;22,&nbsp;18:31](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/3998803?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | A mod's own extras, and outfit choices, no longer count as patches | They need a plugin too, but not another mod's |
| [Dec&nbsp;22,&nbsp;18:37](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/86b057c) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | The installer and the scan agree again. Creation Club only counts if you have it | One installer had an invisible space in a file name |
| [Dec&nbsp;22,&nbsp;21:19](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/62d8f13) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | A plugin that the installer brings itself never counts as another mod | Big installers often have one main plugin that every option needs |
| [Dec&nbsp;22,&nbsp;21:27](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/92bf2ec) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | If the author didn't write a condition, the option must be named after the other mod, or be called a patch | Depending on a plugin isn't proof. First checked against 62 real installers here |
| [Dec&nbsp;22,&nbsp;22:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/27e4fc7) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | The word "patch" must be in the option's own name, not just in its group's | A group called "Icon Color Patch" was full of colours |
| [Dec&nbsp;22,&nbsp;22:38](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2ef7960?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | "Not needed": a patch you have, for a mod that's gone | A patch can be left over just like it can be missing |
| [Dec&nbsp;22,&nbsp;22:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/f1045aa) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | What you picked counts for more than which files are there | Two options can share a file, so one looked installed when it wasn't |
| [Dec&nbsp;22,&nbsp;23:19](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/9bacd4d?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | Standalone versions aren't patches | They're made for another mod's style, but don't need fixing |
| [Dec&nbsp;23,&nbsp;08:50](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/edaf735) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | "Not needed" was too quick. It now needs proof from the patch's own plugin | Installers often list extra conditions that don't matter |
| [Dec&nbsp;23,&nbsp;08:53](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/0de6c99) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | The same for patches that are for several mods | Having one of them is enough |
| [Dec&nbsp;23,&nbsp;10:16](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7fc8be2?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | "Patched" instead of "Up to date" | "Up to date" sounded like the mod's version |
| [Dec&nbsp;23,&nbsp;17:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/27182d8?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟠&nbsp;Fix | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | "Install Everything" no longer leaves its patches marked as missing | It installs them without ticking them. Reported by darkphoenixff4 |
| [Dec&nbsp;23,&nbsp;17:58](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b458468?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟠&nbsp;Fix | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | The main window calls them "Covered" too | It said "Other option picked", which was confusing |

<!-- /timeline -->

## What isn't certain

- Whether an option is a patch is worked out by rules, not read from the installer.
- If a mod has no plugin, the plugin often can't tell that you have it.
- A download that was deleted or can't be read isn't checked.

**What it's meant to do:** Tell you when a patch you skipped earlier is needed now.

**What to expect:** Patches with a clear condition show up after the next scan. A short list of false alarms or missed patches is possible, so read the "Why" column before you install one.

---

Code: [`engine.py`](../../fomod_config_manager/engine.py)

[← All features](README.md) · [Main page](../../README.md)
