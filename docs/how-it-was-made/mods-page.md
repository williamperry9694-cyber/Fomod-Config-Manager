# How it was made: Mods: your whole list

<!-- navigator -->

| ← [Form converter (experimental)](../form-converter.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Managing mods](managing-mods.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [The list](#the-list) · [Categories](#categories) · [Filling in categories](#filling-in-categories) · [The panel](#the-panel) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** **Mods: your whole list** (you are here) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** your whole mod list on one page, with the plugin's tags and Mod Organizer's categories next to each mod.

## The idea

Every other page shows a part of your mods: the ones with a FOMOD, the ones with config files, the ones with an update. No page showed all of them.

So this page has the whole list, under your own separators, with labels next to each mod. It does nothing else on purpose. The first drawing also had a panel with everything about a mod, a place for notes, and tags you make yourself. That was too much for a page that's only about labels.

## The list

The order and the separators are the ones from Mod Organizer. You can turn a mod [on and off](tags.md#on-and-off), and [move it](managing-mods.md).

**[+]** opens a mod and shows its plugins and config files. They're only looked up at that moment, so a long list stays quick. A double-click goes on to the plugin on the Load order page, or opens the config file in the editor.

What the mod's tags are about is on top, each with its own tag. A click on one opens it in [the panel](#the-panel). Without that, you saw the tag, opened the mod to see what it was about, and only found its plugins and texts.

Two mods can bring the same plugin. Mod Organizer then lists it once, under the mod whose copy is used. Here, the other mod shows it too, with a line that says whose copy the game uses. Otherwise that mod would seem to have no plugin at all.

## Categories

Mod Organizer already has categories, but they sit in a column most people never open. So there was no need for new tags: the page shows those. A right-click on a mod gives it one, or many mods at once. A right-click on the category itself takes it away, or changes it. Mod Organizer does the change itself, so both always show the same.

They're round, and the plugin's own [tags](tags.md) are square. Those come and go by themselves.

A click on one of the plugin's tags opens [the panel](#the-panel) where you can fix it. A click on a category shows only the mods that have it.

In the list this was made with, 245 of 254 mods had no category. So there's a **Fill them in** link under the list.

## Filling in categories

At first the page only told you how to do it in Mod Organizer: refresh from Nexus, import, auto assign. Somebody followed that step by step, and nothing happened. The list that Mod Organizer had imported was empty, and it didn't say so.

But Mod Organizer saves the number of a mod's Nexus category with every mod. So the plugin uses that number, and nothing has to be asked online. It shows what it's going to do first. Mods that have a category already stay as they are, and **Undo** takes it all away again until you close Mod Organizer.

It only knows the numbers that were checked with real mods. A mod with another one is left alone.

## The panel

A click on a tag opens what it's about in a panel next to the list. It used to take you to another page, and then you had to find your way back for the next mod. That's how Please Define already worked here. Now all of them do.

| Tag | What you get |
|---|---|
| Needs patch, Not needed | The patch, why, and the button to install or remove it |
| Missing master, Load order | What it needs, and **Turn this plugin off** or **Sort with LOOT** |
| Mod check | What's wrong and how to fix it, with **Fix**, **Find the mod** or **Edit file** if that helps |
| Update | Everything from the Updates page, with its buttons |
| Replaced, Edited | The file itself, in the same editor as on the Config files page |

**Updates and Config files aren't made a second time.** Their panel moves over here, and goes back when you open its page. So it always does the same in both places, and text you haven't saved stays in it.

If a mod has several things with the same tag, **‹** and **›** go through them. The orange link on top still takes you to the page.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [The list](#the-list) | [`plugins_in`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/modspage.py#L76-L87)<br><sub>modspage.py</sub> | MO2 lists a plugin once, under the mod whose copy is used. This finds the other copies, so that a mod doesn't seem empty. |
|  | [`ModsPage._mod_opened`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/modspage.py#L513-L551)<br><sub>modspage.py</sub> | A mod's plugins and config files are only looked up when you open it, so a long list stays quick. |
|  | [`ModsPage._mod_tagged`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/modspage.py#L556-L593)<br><sub>modspage.py</sub> | What a mod's tags are about is on top when you open it: the option, the plugin or the file itself, with the tag. A click opens it in the panel next to the list. The rest of its files come after that. |
| [Categories](#categories) | [`Categories`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/modspage.py#L36-L71)<br><sub>modspage.py</sub> | MO2 has categories, but hides them in a column. Here they work like tags. They stay MO2's: this reads its list, and asks MO2 to give them to a mod or take them away, so both always show the same. |
| [Filling in categories](#filling-in-categories) | [`ModsPage._cat_says`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/modspage.py#L845-L848)<br><sub>modspage.py</sub> | MO2 saves the number of a mod's Nexus category with every mod, but doesn't use it by itself. Its own way to do that can end with an empty list, without saying so. This goes by the saved numbers: nothing is asked online. |
| [The panel](#the-panel) | [`UI_STATE`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/askpage.py#L20-L20)<br><sub>askpage.py</sub> | One panel for every tag. A mod can have several things with the same tag: then you get them one after the other. The text and the answers are the same as on the page the tag comes from. |
|  | [`AskPanel.borrow`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/askpage.py#L173-L181)<br><sub>askpage.py</sub> | Updates and Config files have a whole panel of their own, with an editor or a list of versions in it. It isn't made a second time: the panel itself comes over here, and goes back when you open its page or close this one. |

<!-- /code -->

<!-- timeline -->

## Timeline

8 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;25,&nbsp;04:37](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/eca05f4?short_path=abc6a00#diff-abc6a000f4f6093e61292b01392262cbceccc2286e1e3ec2e2e853015610e37f) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | The Mods page: the whole mod list with the standard tags and MO2 categories. [+] shows plugins and config files | Every page showed a part of the mods, none showed all of them |
| [Dec&nbsp;25,&nbsp;07:31](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/dbaa337) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | ON and OFF: one button in front of the tags. It warns if other mods need the one you turn off | You had to go back to the mod list for it |
| [Dec&nbsp;25,&nbsp;15:47](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/65c3bb7) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Fill them in: gives mods the category they have on Nexus | The steps for doing it in Mod Organizer were followed, and nothing happened |
| [Dec&nbsp;25,&nbsp;15:59](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/780fd57) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A mod with Please Define shows the options it is about when you open it | You saw the tag, but not what it was for |
| [Dec&nbsp;25,&nbsp;17:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/dd3b36d) | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Every tag opens a panel next to the list | It took you to another page, and then you had to find your way back |
| [Dec&nbsp;25,&nbsp;17:49](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/dd3b36d) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Open a mod, and the files its tags are about are on top | Only Please Define did that |
| [Dec&nbsp;25,&nbsp;18:31](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/232c083) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Filling the list again could leave two mods selected | The line you are on was selected too, next to the one you picked |
| [Dec&nbsp;25,&nbsp;18:48](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/9e59bdc) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | The panel opens as wide as you made it | It went back to its own width every time |

<!-- /timeline -->

## What isn't certain

- Mod Organizer's first category list has the same number for two categories, "Voice" and "Tattoos". It only uses the last one, so the page does too.
- The plugin's tags are as good as the pages they come from. An update only shows after Nexus was asked on the Updates page.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>askpage.py</code> (2 parts)</summary>

**`UI_STATE`**: One panel for every tag. A mod can have several things with the same tag: then you get them one after the other. The text and the answers are the same as on the page the tag comes from. [Lines 20 to 20](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/askpage.py#L20-L20)

```python
UI_STATE = lambda: ui().UI_STATE
```

**`AskPanel.borrow`**: Updates and Config files have a whole panel of their own, with an editor or a list of versions in it. It isn't made a second time: the panel itself comes over here, and goes back when you open its page or close this one. [Lines 173 to 181](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/askpage.py#L173-L181)

```python
def borrow(self, w):
    if self.loan is w:
        return
    self.give_back()
    sp = w.parentWidget()
    self._home, self.loan = (sp, sp.indexOf(w), sp.sizes()), w
    self.text.hide()
    self.lay.addWidget(w, 1)
    w.show()
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/askpage.py)

</details>

<details><summary><code>modspage.py</code> (5 parts)</summary>

**`Categories`**: MO2 has categories, but hides them in a column. Here they work like tags. They stay MO2's: this reads its list, and asks MO2 to give them to a mod or take them away, so both always show the same. [Lines 36 to 71](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/modspage.py#L36-L71)

```python
class Categories:
    """MO2's own list, from categories.dat: [(id, name, parent id)]"""

    def __init__(self):
        self.list, self.at = [], None

    def read(self, base):
        path = os.path.join(base, 'categories.dat')
        try:
            at = path, os.path.getmtime(path)
        except OSError:
            self.list, self.at = [], None
            return self.list
        if at != self.at:
            got = {}
            with open(path, encoding='utf-8', errors='replace') as f:
                for line in f:
                    c = line.rstrip('\r\n').split('|')
                    try:                                # id|name|parent, or id|name|nexus ids|parent
                        if len(c) in (3, 4) and c[1].strip():
                            got.pop(int(c[0]), None)    # MO2 has a few numbers twice: it uses the last one
                            got[int(c[0])] = (c[1].strip(), int(c[-1]))
                    except ValueError:
                        continue
            self.list, self.at = [(i, n, up if up in got and up != i else 0) for i, (n, up) in got.items()], at
        return self.list

    def tree(self):
        """[(name, [names under it, at any depth])], by name"""
        kids = {}
        for i, n, up in self.list:
            kids.setdefault(up, []).append((i, n))

        def under(i, seen):
            return [x for k, n in sorted(kids.get(i, []), key=lambda x: x[1].lower()) if k not in seen for x in [n] + under(k, seen | {k})]
        return [(n, under(i, {i})) for i, n in sorted(kids.get(0, []), key=lambda x: x[1].lower())]
```

**`plugins_in`**: MO2 lists a plugin once, under the mod whose copy is used. This finds the other copies, so that a mod doesn't seem empty. [Lines 76 to 87](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/modspage.py#L76-L87)

```python
def plugins_in(base, mods):
    """{mod: [plugin files in its folder]} (background thread)"""
    out = {}
    for n in mods:
        try:
            with os.scandir(os.path.join(base, n)) as d:
                got = sorted(e.name for e in d if e.name.lower().endswith(engine.PLUGIN_EXTS))
        except OSError:
            continue
        if got:
            out[n] = got
    return out
```

**`ModsPage._mod_opened`**: A mod's plugins and config files are only looked up when you open it, so a long list stays quick. [Lines 513 to 551](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/modspage.py#L513-L551)

```python
def _mod_opened(self, it):
    m = ui()
    self._mod_section(it, True)
    n = it.data(0, m.MOD_ROLE)
    if not isinstance(n, str) or it.childCount():
        return
    rows = []
    plugins, configs = self._mod_plugins.get(n, []), self._mod_configs.get(n)
    off = n in {x for _s, mods in self._mod_groups for x, on in mods if not on}
    if off:                                                 # MO2 doesn't know its files, so look in its folder
        plugins, configs = self._mod_files(n)
    else:
        have = {r['name'].lower() for r in plugins}
        plugins = plugins + [{'name': x, 'used': used} for x in getattr(self, '_mod_tops', {}).get(n, []) if x.lower() not in have
                             for used in [next((r['mod'] for r in getattr(self, '_load_rows', None) or [] if r['name'].lower() == x.lower()), '')]]
    said = {'ok': tr('OK'), 'off': tr('turned off'), 'missing': tr('needs something you don\'t have'), 'early': tr('loads too early'),
            'loot': tr('against LOOT\'s list')}
    for r in sorted(plugins or [], key=lambda r: r.get('at', 0)):
        rows.append((r['name'], tr('Plugin') + (tr(' · place {n} · {state}', n=r['at'], state=said.get(r['state'], '')) if 'at' in r else
                                                tr(' · the game uses the one from {mod}', mod=r['used']) if r.get('used') else ''), ('plugin', r['name']) if 'at' in r or r.get('used') else None,
                     tr('Double-click to see it on the Load order page') if 'at' in r or r.get('used') else ''))
    for r in sorted(configs or [], key=lambda r: r['rel'].lower()):
        rows.append((r['name'], tr('Config file') + (' · ' + r['location'] if r.get('location') else ''), ('config', n, r['rel'], r['path'], [a_ for a_, _w in r.get('affects', [])]) if 'path' in r else None,
                     r['rel'] + ('\n' + tr('Double-click to open it in the editor. It\'s backed up before any change') if 'path' in r else '')))
    out, shown = self._mod_tagged(n, off)
    rows = [x for x in rows if not (x[2] and (x[2][1] if x[2][0] == 'plugin' else os.path.normcase(x[2][3])) in shown)]
    if off and shown:
        rows = [x for x in rows if x[3].split('\n')[0] not in shown]
    if not rows and not out:
        rows = [(tr('No plugins or config files'), '', None, '')]
    for a, b, go, tip in rows:
        x = QTreeWidgetItem([a, b])
        x.setFlags(Qt.ItemFlag.ItemIsEnabled)
        for c in (0, 1):
            x.setForeground(c, QBrush(QColor('#b9b9bd' if c == 0 else '#8f8f94')))
            x.setToolTip(c, tip)
        x.setData(0, GO_ROLE, go)
        out.append(x)
    it.addChildren(out)
```

**`ModsPage._mod_tagged`**: What a mod's tags are about is on top when you open it: the option, the plugin or the file itself, with the tag. A click opens it in the panel next to the list. The rest of its files come after that. [Lines 556 to 593](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/modspage.py#L556-L593)

```python
def _mod_tagged(self, mod, off):
    """([lines], {what they're about, so it isn't listed a second time})"""
    m, w, out, shown = ui(), self.asker, [], set()

    def line(k, r, text, about, tip, under=None, also=()):
        x = QTreeWidgetItem([text + (' · ' + about if about else ''), ''])
        x.setFlags(Qt.ItemFlag.ItemIsEnabled)
        x.setData(0, m.MOD_ROLE, ('ask', w.key(r)))
        x.setData(1, TAGS_ROLE, [tags.tag(k)] + [tags.tag(a) for a in also])
        x.setToolTip(0, '\n'.join(tip))
        x.setData(0, GO_ROLE, ('ask', w.key(r), k, mod, under))
        out.append(x)
    for k in ('update',) if off else ('todo', 'master', 'update', 'load', 'check', 'info', 'unneeded'):
        for r in w.waiting(mod, k):
            if k in askpage.STATUS:
                files = [f for f in r.get('dests', []) if os.path.splitext(f)[1]]          # some installers only name a folder
                line(k, r, r['option'], (os.path.basename(files[0]) if len(files) == 1 else tr('{n} files', n=len(files))) if files else '',
                     [r['option']] + files[:12] + ([tr('… and {n} more', n=len(files) - 12)] if len(files) > 12 else []) + [tr('Click to say what it is') if k == 'info' else tr('Click to see it')])
            elif k == 'update':
                line(k, r, r.get('name') or mod, self._update_change(r) if r.get('fid') else '', [tr('Click to see it')])
            elif 'state' in r:
                shown.add(r['name'])
                line(k, r, r['name'], self._load_short(r), [r['name'], tr('Click to see it')], ('plugin', r['name']))
            else:
                f = os.path.basename(str(r.get('data') or ''))
                plugin = f.lower().endswith(engine.PLUGIN_EXTS)
                if f:
                    shown.add(f if plugin else os.path.normcase(str(r['data'])))
                line(k, r, f or engine.CHECK_INFO[r['kind']][0], '' if f and f in r['detail'] and k == 'master' else r['detail'].replace(f, '', 1).strip() if f else r['detail'], [r['detail'], tr('Click to see it')],
                     ('plugin', f) if plugin else None)
    edited = {w.key(r): r for r in w.waiting(mod, 'edited')}
    replaced = {} if off else {w.key(r): r for r in w.waiting(mod, 'replaced')}
    for key, r in {**replaced, **edited}.items():
        k = 'replaced' if key in replaced else 'edited'
        shown |= {key[1], r['rel']}
        line(k, r, r.get('name') or r['rel'], tr('the game uses the one from {mod}', mod=r['conflict']['to'][0]) if k == 'replaced' else '', [r['rel'], tr('Click to see it')],
             ('config', mod, r['rel'], r['path'], [a for a, _w in r.get('affects', [])]), ('edited',) if k == 'replaced' and key in edited else ())
    return out, shown
```

**`ModsPage._cat_says`**: MO2 saves the number of a mod's Nexus category with every mod, but doesn't use it by itself. Its own way to do that can end with an empty list, without saying so. This goes by the saved numbers: nothing is asked online. [Lines 845 to 848](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/modspage.py#L845-L848)

```python
@staticmethod
def _cat_says(g):
    """g: what meta.ini says about the mod. Its category on Nexus, by the name MO2 has for it, or ''"""
    return FROM_NEXUS.get(g.get('nexuscategory'), '') if (g.get('gamename') or '').lower() in ('skyrimse', 'enderalse', 'skyrimvr') else ''
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/modspage.py)

</details>

<!-- /code parts -->
