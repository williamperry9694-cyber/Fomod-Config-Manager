# How it was made: Tags

<!-- navigator -->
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

There's no box with a legend any more. Point at a tag, and it says what it means and what a click does.

## Glow and pulse

If everything stands out, nothing does. So only tags that need you glow, and only three move: **Needs patch** and **Missing master**, because the game can crash, and **Please Define**, because the plugin needs your help.

The movement is slow, and only tags you can see are drawn again. It stops when the window isn't in front, and when animations are turned off in Windows.

## On and off

**ON** and **OFF** aren't tags. It's one button that sits in front of them, and a click changes one into the other. Mod Organizer does the switching itself.

Turning a mod off can break another one. If one of its plugins is needed, the plugin says by which mods first, and you decide.

## Please Define

This tag used to say "Unclear". That told you the plugin wasn't sure, but not that you could do something about it.

A click now asks what the option really is. Your answer counts from then on, and you can send it as a report, so the rule gets better for everyone. Few people report wrong tags, so this one asks for it.

## Labels

Labels are only for config files: "My settings", "Testing", "Don't touch", or your own. A label can't have the name of a standard tag, or of another label. They're saved by the plugin. Nothing is written into the config file.

## What isn't certain

- A tag is as good as the check behind it. An option can still get the wrong one, and that's what Please Define and **Change the tag** are for.
- The warning before turning a mod off knows about plugins that need each other. It can't see a mod that needs another one's textures or scripts.
- The glow and the colors were checked on a dark theme. On a light one they may look too strong.
