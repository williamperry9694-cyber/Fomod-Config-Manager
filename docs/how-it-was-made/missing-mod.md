# How it was made: Missing a mod? It tells you which one

**In short:** a missing file is looked up in things already on your PC, and you get the mod's name and its page.

## The idea

Installers and error messages talk about files: "needs Cloaks.esp". That doesn't tell you what to install. Somebody already knows which mod that file belongs to, so the question was where to find that without a list of our own that someone has to keep up to date.

## Where the answer was

LOOT, the load order tool, keeps a **masterlist** on your PC. It's kept by its community, and many of its entries include the mod's name and page. Mod Organizer's **Sort** button uses LOOT as well, so the list may be there even if you never installed LOOT yourself.

So the plugin only reads what's there. Nothing is downloaded, and LOOT doesn't have to be running.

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

## Limits

It knows what LOOT and your own downloads know. For a rare mod you get a web search with the exact file name.

---

Code: [`finder.py`](../../fomod_config_manager/finder.py)

[← All features](README.md) · [Main page](../../README.md)
