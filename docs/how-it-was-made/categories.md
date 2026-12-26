# How it was made: Categories

<!-- navigator -->
<!-- /navigator -->

> **Coming with the next update.**

**In short:** the Mod Organizer category of every mod on one page, with what you changed yourself on top, and a report that only has those changes in it.

## The idea

The [Mods page](mods-page.md#categories) already shows the categories, and there you can change them too. But it's a list of everything. If you want to go through the mods without a category, or see what you changed yourself, it's the wrong place. So this is a page of its own, right below [Tags you set](tags.md#tags-you-set), and it works the same way.

The first sketch had three columns, with the categories on the left and the mods to drag onto them. The user wanted it like Tags you set instead. That's one less way of working to learn.

## The page

| Group | What's in it |
|---|---|
| **Categories you changed** | The mods you gave another category, here or on the Mods page |
| **No category** | The mods that don't have one |
| **All the others** | The rest |

**On Nexus** is the category the mod has there, as far as Mod Organizer saved it. If a mod has none in Mod Organizer, one button takes over the one from Nexus. **Change the category** also works for several mods at once.

They stay Mod Organizer's own categories. The plugin only asks it to change them, so both always show the same.

## What you changed

Mod Organizer doesn't keep track of who gave a mod its category. So the plugin writes down what a mod had before you changed it. That's what **Put it back** uses. If you change it back by hand, it's off the list again.

Categories that are [filled in](mods-page.md#filling-in-categories) from Nexus don't count as yours. And a change you make in Mod Organizer's own window isn't on the list either, because the plugin can't see who made it.

## The report

The button at the bottom reports your changes, and **only the categories**. For each mod it has the name, its number on Nexus, the category there, what the plugin would fill in, and what you made of it. Tags have their own report on the page Tags you set, so neither of them gets mixed up with the other.

With that, the list that turns a Nexus category into one of Mod Organizer's can get better. It opens a page on GitHub that's filled in, and nothing is sent until you submit it. See [how reports are sent](wrong-tags.md#how-reports-are-sent). A mod you already reported isn't sent twice, unless you change it again.

<!-- code -->
<!-- /code -->

<!-- timeline -->
<!-- /timeline -->

## What isn't certain

The number of a mod's Nexus category is only there if Mod Organizer asked Nexus about that mod. For the others the page says "not known".
