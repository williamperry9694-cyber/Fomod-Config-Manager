# How it was made: Make a FOMOD (experimental)

<!-- navigator -->

| ← [Patch-only changes, with undo](patch-only-changes.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Preferences](preferences.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [From mod to installer](#from-mod-to-installer) · [What the zip looks like](#what-the-zip-looks-like) · [Mistakes it catches](#mistakes-it-catches) · [Being careful with other people's work](#being-careful-with-other-peoples-work) · [Why it's experimental](#why-its-experimental) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · **Make a FOMOD (experimental)** (you are here)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** the installer, turned into an editor, that writes a standard FOMOD anyone can open.

## The idea

IAmJustANeromalHuman asked for a way to make your own FOMODs. Normally that means writing XML, or using a tool with forms that look nothing like the result. The installer window was already there, so the editor uses the same layout: pages with dots, groups, options, pictures. What you see is what players get.

## From mod to installer

1. **Start with everything in "Always installed".** An empty project is already a working installer, and you take out what should be optional.
2. **Drag files onto options.** Each option remembers a list of files.
3. **Needs** makes an option a patch: it's recommended if the player has that plugin.
4. **Preview installer** opens the project in the real installer. It isn't an imitation: the project is turned into a real installer script first, and that's what's opened.
5. **Pack into downloads** writes the zip.

![The editor, the script it writes, and the zip](../images/making/fomod-to-zip.png)

*Mock-up. A made-up mod, with the script shortened.*

## What the zip looks like

```
fomod\ModuleConfig.xml              the pages, groups and options
fomod\info.xml                      name, author, version
fomod\images\                       your pictures
00 Always installed\                files everyone gets
01 Options\01 Choose\01 Red\        files of one option
```

Every option gets its own numbered folder, so you can still read the zip by hand. Only standard FOMOD features are used, so it also works in Mod Organizer's own installer and in Vortex.

## Mistakes it catches

- options that install nothing
- two options with the same name in one group
- two plugins that would end up as the same file. Skyrim only loads plugins from the top of the Data folder, so a plugin from a subfolder is put there

The [step-by-step picture guide](../images/make-a-fomod.png) shows the real editor, from start to finished zip.

## Being careful with other people's work

Your installed mod is never changed, because the zip is made from copies. If the mod came from Nexus, you're reminded to share only your own work, or with permission.

## Why it's experimental

It writes simple installers well. It doesn't write everything the format can do, like pages that only show after a certain choice.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. From the next update on, the same notes are in the code too, above each part.

| Section | Code | What happens there |
|---|---|---|
| [From mod to installer](#from-mod-to-installer) | [`module_xml`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/creator.py#L71-L122)<br><sub>creator.py</sub> | Turns your project into a standard installer script, the same kind other mods have. |
|  | [`pack`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/creator.py#L159-L179)<br><sub>creator.py</sub> | Writes the zip from copies. Your installed mod isn't changed. |
|  | [`CreatorDialog.preview`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/creator.py#L996-L1020)<br><sub>creator.py</sub> | Opens your project in the real installer, so you see exactly what players get. |
| [What the zip looks like](#what-the-zip-looks-like) | [`layout`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/creator.py#L52-L64)<br><sub>creator.py</sub> | Gives every option its own numbered folder in the zip. |
| [Mistakes it catches](#mistakes-it-catches) | [`problems`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/creator.py#L132-L156)<br><sub>creator.py</sub> | Looks for mistakes before packing, like an option that installs nothing. |
| [Being careful with other people's work](#being-careful-with-other-peoples-work) | [`CreatorDialog.nexus_info`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/creator.py#L264-L270)<br><sub>creator.py</sub> | Where the mod came from. If that's Nexus, the editor reminds you about permission. |

<!-- /code -->

<!-- timeline -->

## Timeline

One change so far. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;22,&nbsp;21:06](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/0fc27d5?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | An editor laid out like the installer, with preview and packing | Asked for by IAmJustANeromalHuman |

<!-- /timeline -->

## What isn't certain

- It has been tried with a small number of made-up and real mods, not with every kind.
- The zip follows the standard format, but it wasn't tested in every version of every mod manager.
- It can't judge whether you may share someone's files.

**What it's meant to do:** Let anyone build a normal installer without writing XML.

**What to expect:** Simple installers with pages, options and plugin conditions should work. Install your own zip once to check it before you share it.

---

Code: [`creator.py`](../../fomod_config_manager/creator.py)

[← All features](README.md) · [Main page](../../README.md)
