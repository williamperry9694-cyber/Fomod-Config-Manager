# How it was made: FOMODs tab and All patch options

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

## What isn't certain

- Whether an option is a patch is worked out by rules, not read from the installer.
- If a mod has no plugin, the plugin often can't tell that you have it.
- A download that was deleted or can't be read isn't checked.

**What it's meant to do:** Tell you when a patch you skipped earlier is needed now.

**What to expect:** Patches with a clear condition show up after the next scan. A short list of false alarms or missed patches is possible, so read the "Why" column before you install one.

---

Code: [`engine.py`](../../fomod_config_manager/engine.py)

[← All features](README.md) · [Main page](../../README.md)
