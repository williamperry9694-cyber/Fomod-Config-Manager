# How it was made: Missing a mod? It tells you which one

<!-- navigator -->

| ← [The installer](installer.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [FOMODs tab and All patch options](fomods-tab.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Where the answer was](#where-the-answer-was) · [The search, in order](#the-search-in-order) · [Details that needed care](#details-that-needed-care) · [The result](#the-result) · [Limits](#limits) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · **Missing a mod? It tells you which one** (you are here) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** a missing file is looked up in things already on your PC, and you get the mod's name and its page.

## The idea

Installers and error messages talk about files: "needs Cloaks.esp". That doesn't tell you what to install. Somebody already knows which mod that file belongs to, so the question was where to find that without a list of our own that someone has to keep up to date.

## Where the answer was

LOOT, the load order tool, keeps a **masterlist** on your PC. It's kept by its community, and many of its entries include the mod's name and page. Mod Organizer's **Sort** button uses LOOT as well, so the list may be there even if you never installed LOOT yourself.

So the plugin only reads what's there. Nothing is downloaded, and LOOT doesn't have to be running.

![From Cloaks.esp, through the masterlist, to the name of the mod](../images/making/missing-lookup.png)

*Mock-up. The masterlist entry is shortened to the parts that are read.*

## The search, in order

```mermaid
flowchart TD
    A[Missing: Cloaks.esp] --> B{In one of your mods?}
    B -->|yes| B1[You have it, but it's turned off]
    B -->|no| C{In a download?}
    C -->|yes| C1[Downloaded, not installed]
    C -->|no| D{In LOOT's masterlist?}
    D -->|yes| D1[Mod name and link to its page]
    D -->|no| E{Named by another installer?}
    E -->|yes| E1[The name used there]
    E -->|no| F[Web search for the file name]
```

**The fourth step is a small trick.** If another FOMOD has an option called "Cloaks of Skyrim" that needs only `Cloaks.esp`, that option's name is most likely the mod's name. It counts for more when several installers agree, and when the name looks like the file name (initials count too).

## Details that needed care

- **You have the mod, but another version of it.** Then "install this mod" would be bad advice. It says that the file is in another version or option of a mod you have.
- **How sure is it?** A guess from another installer's option name can be shown with "Probably" in front of it.
- **Creation Club files** have a recognizable name, so they're sent to the in-game Creations menu instead of Nexus.
- **Reading the masterlist.** It's written in YAML, and Mod Organizer's Python has no reader for that. A small one was made that reads only the names and links.

## The result

![The Needs list in the installer names the mod and links to its page](../images/installer.png)

*Bottom right: the missing file, the mod it comes from, and a link to its page. The third line is the "another version of it" case.*

The [step-by-step picture guide](../images/find-missing-mod.png) shows the whole way, from missing file to installed mod.

## Limits

It knows what LOOT and your own downloads know. For a rare mod you get a web search with the exact file name.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. From the next update on, the same notes are in the code too, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Where the answer was](#where-the-answer-was) | [`masterlists`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/finder.py#L54-L71)<br><sub>finder.py</sub> | Looks for LOOT's list on this PC. Nothing is downloaded. |
|  | [`read_masterlist`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/finder.py#L83-L112)<br><sub>finder.py</sub> | Reads names and links from LOOT's list. It's written in YAML, which MO2's Python can't read, so this small reader does it. |
| [The search, in order](#the-search-in-order) | [`like`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/finder.py#L40-L50)<br><sub>finder.py</sub> | How much a name looks like the file name. Initials count too. |
|  | [`Finder._from_names`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/finder.py#L164-L170)<br><sub>finder.py</sub> | If an option called "Cloaks of Skyrim" needs only Cloaks.esp, that's most likely the mod's name. |
|  | [`Finder._find`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/finder.py#L186-L210)<br><sub>finder.py</sub> | The search itself: your mods, your downloads, LOOT's list, then names used in other installers. |
| [Details that needed care](#details-that-needed-care) | [`Finder._sibling`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/57ba6b08fff94ebe7b193ac432b1176f3b8a7630/fomod_config_manager/finder.py#L212-L220)<br><sub>finder.py</sub> | You may have the mod already, just another version of it. Then "install it" would be bad advice. |

<!-- /code -->

<!-- timeline -->

## Timeline

2 changes, oldest first. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;23,&nbsp;12:15](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c5bfae1?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | A missing plugin gets a mod name and a link | "Needs Cloaks.esp" doesn't tell you what to install |
| Dec&nbsp;23,&nbsp;23:01 <sub>not&nbsp;out&nbsp;yet</sub> | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Names in LOOT's list with a # in them, or on several lines, are read right | Found while comparing the small reader with a full one |

<!-- /timeline -->

## What isn't certain

- LOOT's list is kept by people, so an entry can be missing or out of date.
- A name taken from another installer is a guess. It says "Probably" when it isn't sure.
- Two mods can use the same file name. Then it may name the wrong one.

**What it's meant to do:** Turn a file name into something you can search for or download.

**What to expect:** Well-known mods get a name and a link. Rare ones get a web search. Check that the page is the mod you need before you download it.

---

Code: [`finder.py`](../../fomod_config_manager/finder.py)

[← All features](README.md) · [Main page](../../README.md)
