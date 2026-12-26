# How it was made: Categories

<!-- navigator -->

| ← [Tags](tags.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Badges, filter and the F button](badges.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [The page](#the-page) · [Up to three](#up-to-three) · [What you changed](#what-you-changed) · [The report](#the-report) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · **Categories** (you are here) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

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

## Up to three

A mod can be more than one thing, like armor and textures. So it can have up to **three** categories. With more than that, they don't say much about the mod any more, and they don't fit next to its name.

Once it has three, the others are grey in the menu, and a line on top says why. If you give a category to several mods at once, the ones that are full stay as they are, and it says which. A mod that already had more in Mod Organizer keeps them.

## What you changed

Mod Organizer doesn't keep track of who gave a mod its category. So the plugin writes down what a mod had before you changed it. That's what **Put it back** uses. If you change it back by hand, it's off the list again.

Categories that are [filled in](mods-page.md#filling-in-categories) from Nexus don't count as yours. And a change you make in Mod Organizer's own window isn't on the list either, because the plugin can't see who made it.

## The report

The button at the bottom reports your changes, and **only the categories**. For each mod it has the name, its number on Nexus, the category there, what the plugin would fill in, and what you made of it. Tags have their own report on the page Tags you set, so neither of them gets mixed up with the other.

With that, the list that turns a Nexus category into one of Mod Organizer's can get better. It opens a page on GitHub that's filled in, and nothing is sent until you submit it. See [how reports are sent](wrong-tags.md#how-reports-are-sent). A mod you already reported isn't sent twice, unless you change it again.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Up to three](#up-to-three) | [`ModsPage._cat_set`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modspage.py#L816-L840)<br><sub>modspage.py</sub> | A mod can have up to three categories. With more, they don't say anything about it any more, and they don't fit next to its name. A mod that already had more in MO2 keeps them. |
| [What you changed](#what-you-changed) | [`Changes`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/catpage.py#L21-L44)<br><sub>catpage.py</sub> | MO2 doesn't say who gave a mod its category. So the plugin writes down what a mod had before you changed it here. That's what "Put it back" and the report need. What you change in MO2's own window isn't in here. |
| [The report](#the-report) | [`CategoryPage._c_reports`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/catpage.py#L235-L241)<br><sub>catpage.py</sub> | The report has only categories in it: the mod, what Nexus says, what the plugin would fill in, and what you made of it. Tags have a report of their own on "Tags you set". Nothing is sent until you submit it on GitHub. |

<!-- /code -->

<!-- timeline -->

## Timeline

2 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;25,&nbsp;17:55](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/0c2788f) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A page for categories, like Tags you set, with a report for only those | The Mods page has everything in it, so going through just the categories was slow |
| [Dec&nbsp;25,&nbsp;18:00](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/a96f876) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A mod can have up to three categories | With more, they say little about the mod and do not fit next to its name |

<!-- /timeline -->

## What isn't certain

The number of a mod's Nexus category is only there if Mod Organizer asked Nexus about that mod. For the others the page says "not known".

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>catpage.py</code> (2 parts)</summary>

**`Changes`**: MO2 doesn't say who gave a mod its category. So the plugin writes down what a mod had before you changed it here. That's what "Put it back" and the report need. What you change in MO2's own window isn't in here. [Lines 21 to 44](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/catpage.py#L21-L44)

```python
class Changes:
    """<data>/category changes - <instance>.json: {mod (lower): {'mod', 'was': [names], 'time', 'sent': [names] or None}}"""

    def __init__(self, data, inst):
        self.path, self.items = os.path.join(data, f'category changes - {inst}.json'), {}
        try:
            with open(self.path, encoding='utf-8') as f:
                self.items = {str(k): {'mod': str(v['mod']), 'was': [str(x) for x in v['was']], 'time': str(v.get('time', '')), 'sent': v.get('sent')} for k, v in json.load(f).items()}
        except (OSError, ValueError, AttributeError, TypeError, KeyError):
            pass

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path + '.tmp', 'w', encoding='utf-8') as f:
            json.dump(self.items, f, ensure_ascii=False, indent=1)
        os.replace(self.path + '.tmp', self.path)
        engine.act('write', self.path, 'The categories you changed')

    def note(self, mod, was, now):
        """You changed it from was to now"""
        x = self.items.setdefault(mod.lower(), {'mod': mod, 'was': sorted(was), 'time': '', 'sent': None})
        x['time'] = time.strftime('%Y-%m-%d %H:%M')
        if sorted(now) == sorted(x['was']):             # back to how it was
            self.items.pop(mod.lower())
```

**`CategoryPage._c_reports`**: The report has only categories in it: the mod, what Nexus says, what the plugin would fill in, and what you made of it. Tags have a report of their own on "Tags you set". Nothing is sent until you submit it on GitHub. [Lines 235 to 241](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/catpage.py#L235-L241)

```python
def _c_reports(self):
    """(waiting, sent before): what you changed, if the plugin would have filled in something else"""
    new, sent = [], []
    for x in getattr(self, '_c_list', None) or []:
        if x['change'] and x['now'] and x['now'] != [x['says']]:
            (sent if x['change']['sent'] is not None and sorted(x['change']['sent']) == sorted(x['now']) else new).append(x)
    return new, sent
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/catpage.py)

</details>

<details><summary><code>modspage.py</code> (1 part)</summary>

**`ModsPage._cat_set`**: A mod can have up to three categories. With more, they don't say anything about it any more, and they don't fit next to its name. A mod that already had more in MO2 keeps them. [Lines 816 to 840](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modspage.py#L816-L840)

```python
def _cat_set(self, mods, name, on):
    ml, done, bad, before, full = self.p._org.modList(), [], '', {}, []
    for n in mods:
        was = self._mod_cats.get(n, [])
        if (name in was) == on:
            continue
        if on and len(was) >= MOST:
            full.append(n)
            continue
        try:
            mod = ml.getMod(n)
            mod.addCategory(name) if on else mod.removeCategory(name)
            done.append(n)
            before[n] = was
        except Exception as e:
            bad = str(e)
    if done:
        self.p._history.add(tr('Gave {n} mod{s} the category {name}', n=len(done), s='s' * (len(done) != 1), name=name) if on else
                            tr('Took the category {name} from {n} mod{s}', n=len(done), s='s' * (len(done) != 1), name=name), done)
    if bad:
        QMessageBox.warning(self, tr('Categories'), tr('MO2 didn\'t change it: {e}', e=html.escape(bad)))
    self._c_noted(before)
    self._cats_changed()
    if full:
        self.status.setText(tr('Not changed, they already have {most} categories: {mods}', most=MOST, mods=', '.join(full[:3]) + (' …' if len(full) > 3 else '')))
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/21527a463ed660efcb0c856783fe9c8d8fdbfead/fomod_config_manager/modspage.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
