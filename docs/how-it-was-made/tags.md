# How it was made: Tags

<!-- navigator -->

| ← [Managing mods](managing-mods.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Categories](categories.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [The sets](#the-sets) · [Glow and pulse](#glow-and-pulse) · [On and off](#on-and-off) · [Please Define](#please-define) · [Labels](#labels) · [Tags you set](#tags-you-set) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · **Tags** (you are here) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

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

It also shows tags for mods you don't have installed right now. They're kept, because the mod can come back. MO2's categories aren't in the list: they have [a page of their own](categories.md), right below this one.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [The sets](#the-sets) | [`SETS`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/tags.py#L38-L38)<br><sub>tags.py</sub> | The sets. Red and pulsing: do this now. Yellow: check it. Filled in: worth a look. Dark with an edge: just so you know. |
| [Glow and pulse](#glow-and-pulse) | [`GLOW`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/tags.py#L63-L63)<br><sub>tags.py</sub> | Only what's really important pulses, and "Please Define", so that more people tell the plugin what's right. |
| [On and off](#on-and-off) | [`ModsPage.mod_switch`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/modspage.py#L472-L498)<br><sub>modspage.py</sub> | The ON/OFF button. Mod Organizer does the switching, so its own list shows the same. Other mods that need this one are named first. |
| [Please Define](#please-define) | [`FomodsPage.define`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/fomodpage.py#L417-L426)<br><sub>fomodpage.py</sub> | You say what an unclear option is. It's remembered right away, and then you can report it with one click, so the plugin gets it right for everyone. In the panel, "Change the tag" only sets it, and "Report it" does both. Only this option is reported then. |
| [Labels](#labels) | [`Labels`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/configpage.py#L29-L78)<br><sub>configpage.py</sub> | Labels are yours: any name, any color, and only for config files. They look like paper labels, so they're never mixed up with the plugin's own tags or MO2's categories. |
| [Tags you set](#tags-you-set) | [`YourTagsPage._y_rows`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/yourtags.py#L74-L100)<br><sub>yourtags.py</sub> | Three places know about tags of yours: the tag you picked for an option, the options you ignore, and the labels on config files. They're read again each time you open the page. Taking one off changes only that place. |

<!-- /code -->

<!-- timeline -->

## Timeline

7 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;25,&nbsp;07:31](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/dbaa337) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | One list of tags for every page, in sets with their own color. Each one explains itself when you point at it | Every page had its own colors, and a box had to explain them |
| [Dec&nbsp;25,&nbsp;07:31](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/dbaa337) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Needs patch and Missing master pulse red. Unclear is now Please Define, and asks what the option is | Only what matters should move, and few people report wrong tags |
| [Dec&nbsp;25,&nbsp;07:57](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c9906c3?short_path=a7a9c37#diff-a7a9c37fb8570b6a5fe508a3b0c7de1116b963649c6f7dd376f88ee0797206b5) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Smaller tooltips on tags, with only the meaning | They covered the text behind them |
| [Dec&nbsp;25,&nbsp;14:32](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2d18d48) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Tags you set: a page with every tag, label and ignored option of yours, and a way to take them off | They were spread over three pages, and hard to find again |
| [Dec&nbsp;25,&nbsp;14:58](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/65a042c) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Please Define: pick an answer, then Set, or Set and report | One click saved it right away, and a window came up every time |
| [Dec&nbsp;25,&nbsp;15:36](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/ed4143c) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Please Define on the Mods page asks in a panel next to the list | A click took you to another page, and you had to find your way back for the next mod |
| [Dec&nbsp;25,&nbsp;17:33](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/8a37762) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Please Define: Change the tag and Report it are right below the question | The answers with Set and Set and report did the same a second time |

<!-- /timeline -->

## What isn't certain

- A tag is as good as the check behind it. An option can still get the wrong one, and that's what Please Define and **Change the tag** are for.
- The warning before turning a mod off knows about plugins that need each other. It can't see a mod that needs another one's textures or scripts.
- The glow and the colors were checked on a dark theme. On a light one they may look too strong.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>configpage.py</code> (1 part)</summary>

**`Labels`**: Labels are yours: any name, any color, and only for config files. They look like paper labels, so they're never mixed up with the plugin's own tags or MO2's categories. [Lines 29 to 78](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/configpage.py#L29-L78)

```python
class Labels:
    """<data>/config labels - <instance>.json: {'labels': [{'name', 'color'}], 'files': {'mod|file': [names]}}"""

    def __init__(self, data, inst):
        self.path = os.path.join(data, f'config labels - {inst}.json')
        self.list, self.files = [], {}
        try:
            with open(self.path, encoding='utf-8') as f:
                d = json.load(f)
            self.list = [{'name': str(x['name']), 'color': str(x['color'])} for x in d.get('labels', []) if x.get('name')]
            self.files = {str(k): [str(n) for n in v] for k, v in d.get('files', {}).items()}
        except FileNotFoundError:                               # three to start with
            self.list = [{'name': n, 'color': c} for n, c in ((tr('My settings'), COLORS[0]), (tr('Testing'), COLORS[1]), (tr('Don\'t touch'), COLORS[2]))]
        except (OSError, ValueError, AttributeError, TypeError, KeyError):
            pass

    @staticmethod
    def key(r):
        return f'{r["mod"]}|{r["rel"]}'.lower()

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path + '.tmp', 'w', encoding='utf-8') as f:
            json.dump({'labels': self.list, 'files': {k: v for k, v in self.files.items() if v}}, f, ensure_ascii=False, indent=1)
        os.replace(self.path + '.tmp', self.path)
        engine.act('write', self.path, 'Your labels for config files')

    def get(self, name):
        return next((x for x in self.list if x['name'].lower() == name.strip().lower()), None)

    def of(self, r):
        have = self.files.get(self.key(r), ())
        return [x for x in self.list if x['name'] in have]

    def put(self, rows, name, on):
        for r in rows:
            k = self.key(r)
            left = [n for n in self.files.get(k, []) if n != name]
            self.files[k] = left + [name] if on else left

    def change(self, old, name, color):
        x = self.get(old)
        x.update(name=name, color=color)
        for k, v in self.files.items():
            self.files[k] = [name if n == old else n for n in v]

    def remove(self, name):
        self.list = [x for x in self.list if x['name'] != name]
        for k, v in self.files.items():
            self.files[k] = [n for n in v if n != name]
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/configpage.py)

</details>

<details><summary><code>fomodpage.py</code> (1 part)</summary>

**`FomodsPage.define`**: You say what an unclear option is. It's remembered right away, and then you can report it with one click, so the plugin gets it right for everyone. In the panel, "Change the tag" only sets it, and "Report it" does both. Only this option is reported then. [Lines 417 to 426](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/fomodpage.py#L417-L426)

```python
def define(self, r, what):
    self.give_tag(r, what)
    box = QMessageBox(QMessageBox.Icon.Question, tr('Please Define'), tr('Saved. It won\'t ask about this one again.\n\nReport it too? Then the plugin gets it right for everyone. '
                      'It opens a page on GitHub with everything filled in, and you decide if you send it.'), parent=self)
    yes = box.addButton(tr('Report it'), QMessageBox.ButtonRole.AcceptRole)
    box.addButton(tr('Not now'), QMessageBox.ButtonRole.RejectRole)
    box.exec()
    if box.clickedButton() is yes:
        from .installer import report_tags
        report_tags(self)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/fomodpage.py)

</details>

<details><summary><code>modspage.py</code> (1 part)</summary>

**`ModsPage.mod_switch`**: The ON/OFF button. Mod Organizer does the switching, so its own list shows the same. Other mods that need this one are named first. [Lines 472 to 498](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/modspage.py#L472-L498)

```python
def mod_switch(self, mod, on, ask=True):
    rows = getattr(self, '_load_rows', None) or []
    if not on and ask:
        mine = [r['name'] for r in rows if r['mod'] == mod and r['state'] != 'off']
        need = {}
        for n in loadorder.needed_by(rows, mine) if mine else ():
            r = next(r for r in rows if r['name'] == n)
            if r['mod'] != mod:
                need.setdefault(r['mod'], []).append(n)
        if need:
            names = '\n'.join(f'  • {x}' for x in list(need)[:12]) + (tr('\n  … and {n} more', n=len(need) - 12) if len(need) > 12 else '')
            if QMessageBox.warning(self, tr('Turn off'), tr('{mod} is needed by:\n{list}\n\nThey stay on, and the game can crash when it starts. Turn {mod} off anyway?', mod=mod, list=names),
                                   QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No) != QMessageBox.StandardButton.Yes:
                return False
    try:
        done = self.p._org.modList().setActive(mod, on)
    except Exception as e:
        done, why = False, str(e)
    else:
        why = tr('it can\'t be switched')
    if done is False:
        QMessageBox.warning(self, tr('Mods'), tr('MO2 didn\'t change {mod}: {e}', mod=mod, e=why))
        return False
    self.p._history.add(tr('Turned on {mod}', mod=mod) if on else tr('Turned off {mod}', mod=mod), [mod])
    self.status.setText(tr('Turned on {mod}. Click again to undo.', mod=mod) if on else tr('Turned off {mod}. Click again to undo.', mod=mod))
    self._fill_mods()
    return True
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/modspage.py)

</details>

<details><summary><code>tags.py</code> (2 parts)</summary>

**`SETS`**: The sets. Red and pulsing: do this now. Yellow: check it. Filled in: worth a look. Dark with an edge: just so you know. [Lines 38 to 38](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/tags.py#L38-L38)

```python
SETS = (('important', tr('Important')), ('caution', tr('Caution')), ('info', tr('Informative')), ('configs', tr('Configs')), ('state', tr('State')))
```

**`GLOW`**: Only what's really important pulses, and "Please Define", so that more people tell the plugin what's right. [Lines 63 to 63](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/tags.py#L63-L63)

```python
GLOW = {_T[k][2][0]: None for k in ('update', 'load', 'replaced', 'check', 'unneeded', 'used')}
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/tags.py)

</details>

<details><summary><code>yourtags.py</code> (1 part)</summary>

**`YourTagsPage._y_rows`**: Three places know about tags of yours: the tag you picked for an option, the options you ignore, and the labels on config files. They're read again each time you open the page. Taking one off changes only that place. [Lines 74 to 100](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/yourtags.py#L74-L100)

```python
def _y_rows(self):
    store, out = self.p._store, []
    by = {engine.override_key(r['installer'], r['group'], r['option']): r for r in self.p._rows}
    for k, v in store.overrides().items():
        r = by.get(k)
        mod, group, option = (r['installer'], r['group'], r['option']) if r else (k.split('|', 2) + ['', ''])[:3]
        out.append({'kind': 'tag', 'key': k, 'name': option, 'mod': mod, 'group': group, 'tag': v, 'row': r})
    rows = {(r['installer'].lower(), r['option'].lower()): r for r in self.p._rows}
    for mod, option, why in store.ignores():
        r = rows.get((mod, option))
        out.append({'kind': 'ignored', 'key': (mod, option), 'name': tr('every option') if option == '*' else r['option'] if r else option,
                    'mod': r['installer'] if r else mod, 'group': r['group'] if r else '', 'tag': 'skip', 'row': r, 'why': why})
    L = self._labels()
    files = {L.key(r): r for r in self.p._config_rows}
    for k, names in L.files.items():
        r = files.get(k)
        mod, _s, rel = k.partition('|')
        for n in names:
            if L.get(n):
                out.append({'kind': 'label', 'key': k, 'name': r['rel'] if r else rel, 'mod': r['mod'] if r else mod, 'tag': n, 'row': r, 'color': L.get(n)['color']})
    try:                                                    # they're saved in lower case
        real = {n.lower(): n for n in self.p._org.modList().allModsByProfilePriority()}
    except Exception:
        real = {}
    for x in out:
        x['mod'] = real.get(x['mod'].lower(), x['mod'])
    return out
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/yourtags.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
