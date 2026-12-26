# How it was made: Unavailable

<!-- navigator -->

| ← [FOMODs](fomods-tab.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Patch-only changes, with undo](patch-only-changes.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Option or patch?](#option-or-patch) · [By mod or by file](#by-mod-or-by-file) · [Separators](#separators) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · **Unavailable** (you are here) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** the options in your FOMODs that you can't use yet, and what's missing for each of them.

## The idea

This page used to be "All patch options": every patch in every installer, thousands of lines. The FOMODs page already shows the ones you can use. What was left is a different question: what am I missing out on, and which mod would I need?

So it only shows options that wait for a file you don't have. When you install that mod, they leave this page, and show up on the FOMODs page.

## Option or patch?

A patch only makes sense once you have the other mod. An option can be a reason to get one. So they have a list each.

Installers don't say which is which. An option counts as a patch if it's called one, or if it comes from a mod with at least 25 options that wait for other mods, because that's a patch collection.

Options are on top and patches are below. The first version had them next to each other, with the search squeezed in under both. Most FOMODs only have patches waiting, so an empty list folds down to its heading, and the other one gets the space.

## By mod or by file

**By your FOMODs** shows what each of your mods can't give you yet. **By missing file** turns it around: pick a file, and see everything it would open up. The panel on the right searches for the mod that file is from, the same way the installer does it, and lists what you'd get with it.

## Separators

You can make your own separators for your FOMODs, like in Mod Organizer, and drag mods into them. They're only for this page. Mod Organizer's list doesn't change.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Option or patch?](#option-or-patch) | [`is_patch`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/unavailpage.py#L34-L38)<br><sub>unavailpage.py</sub> | Installers don't say which options are patches, so this goes by their words. It can be wrong: right-click moves an option to the other side, and that's remembered. |
| [Separators](#separators) | [`Separators`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/unavailpage.py#L43-L90)<br><sub>unavailpage.py</sub> | Your own separators, like the ones in MO2, but only for this list. MO2's list and the order of your mods don't change. |

<!-- /code -->

<!-- timeline -->

## Timeline

2 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;25,&nbsp;07:31](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/dbaa337) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The Unavailable page replaces All patch options: options and patches apart, with your own separators | The FOMODs page already shows what you can use. This shows what you're missing |
| [Dec&nbsp;25,&nbsp;08:02](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/3f27317) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Options on top, patches below, and the mod search on the whole right side. An empty list folds down | The lists were narrow, and the search was squeezed in below them |

<!-- /timeline -->

## What isn't certain

- Option or patch is worked out from names and numbers, so an option can land in the wrong list.
- Only options that name the file they need can be listed.
- Finding the mod for a file is a search. It can find the wrong mod, or none.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>unavailpage.py</code> (2 parts)</summary>

**`is_patch`**: Installers don't say which options are patches, so this goes by their words. It can be wrong: right-click moves an option to the other side, and that's remembered. [Lines 34 to 38](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/unavailpage.py#L34-L38)

```python
def is_patch(r, many=False):
    if many:
        return True
    words = [r.get('step') or '', r.get('group') or '', r['option'], (r.get('desc') or '').split('.')[0]]
    return any(PATCH.search(x) for x in words) or any('patch' in d.lower() for d in r.get('dests') or () if d.lower().endswith(engine.PLUGIN_EXTS))
```

**`Separators`**: Your own separators, like the ones in MO2, but only for this list. MO2's list and the order of your mods don't change. [Lines 43 to 90](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/unavailpage.py#L43-L90)

```python
class Separators:
    """<data>/unavailable - <instance>.json: {'seps': [{'name', 'color', 'open', 'mods'}], 'side': {option key: 'option' | 'patch'}}"""

    def __init__(self, data, inst):
        self.path = os.path.join(data, f'unavailable - {inst}.json')
        self.seps, self.side = [], {}
        try:
            with open(self.path, encoding='utf-8') as f:
                d = json.load(f)
            self.seps = [{'name': str(s['name']), 'color': str(s.get('color') or COLORS[0]), 'open': bool(s.get('open', True)), 'mods': [str(m) for m in s.get('mods', [])]}
                         for s in d.get('seps', []) if s.get('name')]
            self.side = {str(k): str(v) for k, v in d.get('side', {}).items()}
        except (OSError, ValueError, AttributeError, TypeError, KeyError):
            pass

    def save(self, what='Your separators'):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path + '.tmp', 'w', encoding='utf-8') as f:
            json.dump({'seps': self.seps, 'side': self.side}, f, ensure_ascii=False, indent=1)
        os.replace(self.path + '.tmp', self.path)
        engine.act('write', self.path, what)

    def get(self, name):
        return next((s for s in self.seps if s['name'].lower() == (name or '').lower()), None)

    def add(self, name, at=None, mods=()):
        s = {'name': name, 'color': COLORS[len(self.seps) % len(COLORS)], 'open': True, 'mods': []}
        self.seps.insert(len(self.seps) if at is None else at, s)
        self.move(mods, name)
        return s

    def move(self, mods, name, before=None):
        """Puts mods under a separator ('' is none), in front of another mod or at the end."""
        for s in self.seps:
            s['mods'] = [m for m in s['mods'] if m not in mods]
        s = self.get(name)
        if s is not None:
            i = s['mods'].index(before) if before in s['mods'] else len(s['mods'])
            s['mods'][i:i] = list(mods)

    def shift(self, name, before):
        """Moves a separator in front of another one, or to the end."""
        s = self.get(name)
        if s is None or name == before:
            return
        self.seps.remove(s)
        b = self.get(before)
        self.seps.insert(self.seps.index(b) if b else len(self.seps), s)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/unavailpage.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
