# How it was made: Tags

<!-- navigator -->

| ← [Mods: your whole list](mods-page.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Badges, filter and the F button](badges.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [The sets](#the-sets) · [Glow and pulse](#glow-and-pulse) · [On and off](#on-and-off) · [Please Define](#please-define) · [Labels](#labels) · [Tags you set](#tags-you-set) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · **Tags** (you are here) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

> **Coming with the next update.**

**In short:** every tag says one thing, looks the same on every page, explains itself when you point at it, and takes you to the fix when you click it.

## The idea

Each page used to have its own tags and colors. The same thing could be gold on one page and orange on the next, and a box at the side had to explain them.

Now there's one list of tags for the whole plugin. The user made the list: which tags there are, what they say, and which ones stand out.

## The sets

The color says what kind of tag it is:

- **State** (green): what's going on with a mod or an option, like Installed
- **Configs** (gold): about a config file, like Edited or Rules
- **Informative** (purple): good to know
- **Important** (red) and **Caution** (yellow): these need you, or a look
- **Labels:** the ones you make yourself, only for config files. They look like paper labels, so you can't mix them up with the plugin's own
- **MO2's categories:** round and grey

Two tags were removed. **Setting** wasn't needed next to Edited, and the padlock already says that a plugin is locked.

There's no box with a legend any more. Point at a tag, and a small note says what it means. If the mouse turns into a hand, you can click it.

## Glow and pulse

If everything stands out, nothing does. So only tags that need you glow, and only three move: **Needs patch** and **Missing master**, because the game can crash, and **Please Define**, because the plugin needs your help.

The movement is slow, and only tags you can see are drawn again. It stops when the window isn't in front, and when animations are turned off in Windows.

## On and off

**ON** and **OFF** aren't tags. It's one button that sits in front of them, and a click changes one into the other. Mod Organizer does the switching itself.

Turning a mod off can break another one. If one of its plugins is needed, the plugin says by which mods first, and you decide.

## Please Define

This tag used to say "Unclear". That told you the plugin wasn't sure, but not that you could do something about it.

A click now asks what the option really is. Your answer counts from then on, and you can send it as a report, so the rule gets better for everyone. Few people report wrong tags, so this one asks for it.

In the panel there's one line right below the question. **Change the tag** opens a small menu with the likely answers on top. **Report it** opens the same menu, and then a page on GitHub that's filled in with your answer. In between, the panel had three answers and the buttons **Set** and **Set and report**. That was a second way to do the same, and it pushed everything else down.

**On the Mods page the same panel opens next to the list.** A click used to take you to the FOMODs page, and then you had to find your way back for the next mod. Now you stay in the list. If a mod has more than one, they come one after the other, and after the last one there's a link to the next mod that's still waiting.

## Labels

Labels are only for config files: "My settings", "Testing", "Don't touch", or your own. A label can't have the name of a standard tag, or of another label. They're saved by the plugin. Nothing is written into the config file.

## Tags you set

A tag of your own always wins, so it has to be easy to find it again. The page **Tags you set** has all of them in one list: the options you gave a tag, the options you ignore, and your labels on config files.

Select one to see what the plugin would say without it. **Show it** goes to the page it's on, and the button below takes it off. With several lines selected, a right-click takes them all off.

It also shows tags for mods you don't have installed right now. They're kept, because the mod can come back. MO2's categories aren't in the list: they belong to MO2, and the plugin can't know who set them.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [The sets](#the-sets) | `SETS` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>tags.py</sub> | The sets. Red and pulsing: do this now. Yellow: check it. Filled in: worth a look. Dark with an edge: just so you know. |
| [Glow and pulse](#glow-and-pulse) | `GLOW` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>tags.py</sub> | Only what's really important pulses, and "Please Define", so that more people tell the plugin what's right. |
| [On and off](#on-and-off) | `ModsPage.mod_switch` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>modspage.py</sub> | The ON/OFF button. Mod Organizer does the switching, so its own list shows the same. Other mods that need this one are named first. |
| [Please Define](#please-define) | `AskPanel` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>askpage.py</sub> | It shows the same text and the same answers as the panel on the FOMODs page. A mod can have several of them: then you get them one after the other. When a mod is done, it offers the next mod that's still waiting. |
|  | `FomodsPage.define` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>fomodpage.py</sub> | You say what an unclear option is. It's remembered right away, and then you can report it with one click, so the plugin gets it right for everyone. In the panel, "Change the tag" only sets it, and "Report it" does both. Only this option is reported then. |
| [Labels](#labels) | `Labels` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>configpage.py</sub> | Labels are yours: any name, any color, and only for config files. They look like paper labels, so they're never mixed up with the plugin's own tags or MO2's categories. |
| [Tags you set](#tags-you-set) | `YourTagsPage._y_rows` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>yourtags.py</sub> | Three places know about tags of yours: the tag you picked for an option, the options you ignore, and the labels on config files. They're read again each time you open the page. Taking one off changes only that place. |

<!-- /code -->

<!-- timeline -->

## Timeline

7 changes, oldest first. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;25,&nbsp;07:31 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | One list of tags for every page, in sets with their own color. Each one explains itself when you point at it | Every page had its own colors, and a box had to explain them |
| Dec&nbsp;25,&nbsp;07:31 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Needs patch and Missing master pulse red. Unclear is now Please Define, and asks what the option is | Only what matters should move, and few people report wrong tags |
| Dec&nbsp;25,&nbsp;07:57 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Smaller tooltips on tags, with only the meaning | They covered the text behind them |
| Dec&nbsp;25,&nbsp;14:32 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Tags you set: a page with every tag, label and ignored option of yours, and a way to take them off | They were spread over three pages, and hard to find again |
| Dec&nbsp;25,&nbsp;14:58 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Please Define: pick an answer, then Set, or Set and report | One click saved it right away, and a window came up every time |
| Dec&nbsp;25,&nbsp;15:36 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Please Define on the Mods page asks in a panel next to the list | A click took you to another page, and you had to find your way back for the next mod |
| Dec&nbsp;25,&nbsp;17:33 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Please Define: Change the tag and Report it are right below the question | The answers with Set and Set and report did the same a second time |

<!-- /timeline -->

## What isn't certain

- A tag is as good as the check behind it. An option can still get the wrong one, and that's what Please Define and **Change the tag** are for.
- The warning before turning a mod off knows about plugins that need each other. It can't see a mod that needs another one's textures or scripts.
- The glow and the colors were checked on a dark theme. On a light one they may look too strong.

---

<!-- code parts -->

**Code:** the parts in `askpage.py` and `configpage.py` and `fomodpage.py` and `modspage.py` and `tags.py` and `yourtags.py` aren't out yet. They show up here with the next update.

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
