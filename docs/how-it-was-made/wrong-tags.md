# How it was made: Wrong tags and reports

<!-- navigator -->

| ← [Only what changed](updating.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Storage: nothing hidden](storage.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Your tag wins](#your-tag-wins) · [One report for all of them](#one-report-for-all-of-them) · [Asking for it](#asking-for-it) · [How reports are sent](#how-reports-are-sent) · [What a report turns into](#what-a-report-turns-into) · [Tags from the community](#tags-from-the-community) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · **Wrong tags and reports** (you are here) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** you fix a tag for yourself first, and one click tells me, with everything needed to fix it for everyone.

## The idea

The tags are worked out by rules, and rules get some installers wrong (see [what counts as a patch](fomods-tab.md#what-counts-as-a-patch)). Waiting for an update to fix one tag isn't fair to you. And "a tag is wrong somewhere" isn't enough to fix it.

## Your tag wins

Right-click a tag and pick the right one. It's saved for that option in that mod, and it goes before every rule, also in later scans and in the other tabs.

In the plugin's own window, a right-click on a tag starts with what the tag asks for. **The tag is wrong** has the most likely answers for that tag, and **All tags** has the rest. If you change your mind, **Let the plugin decide again** is there too. In the installer, a right-click still opens the whole list.

![Right-click a tag, pick the right one, and report them all](../images/report-steps.png)

*From wrong tag to report, in the real installer.*

## One report for all of them

Each change is noted with what the rule said, what you said, and what the option needs. Before you install, the summary page offers to send them together. If you change your mind about a tag, only the last one counts, and tags you already reported aren't sent twice.

## Asking for it

Few people report a wrong tag, because changing it already solves it for them. So the page **Tags you set** says what a report does: your tag fixes it for you, a report can fix it for everyone. The button next to it takes all the tags you haven't reported yet.

Options you ignore and labels on config files aren't part of it. Those are about your own setup, not about the rules. The page says so above the button. **Report an issue** normally adds the line you selected, but not if that's a label.

## How reports are sent

There's no server, and the plugin sends nothing by itself. The button opens a **new GitHub issue in your browser with the text already filled in**. You see all of it, you can change it, and it's only sent when you submit it.

![A GitHub issue with everything filled in except what happened](../images/making/report-text.png)

*Mock-up. The installer is made up. The fields are the ones the plugin fills in.*

- The text is also copied, in case the browser cuts it off. If it's too long for a link, you're asked to paste it.
- Your Windows user name is taken out of paths.
- From the config editor, the report has the file's name and the line you're on, never what's in the file.

**The kind of problem is filled in from what you were doing.** Reporting from the installer with an option selected adds that option and its tag. If the plugin just ran into an error, that's added too, from its [crash log](storage.md#crash-log).

## What a report turns into

**The more reports people send, the better the rules get.** Each one shows a case the rules haven't met yet, and a fix for one installer often helps with others that are written the same way.

The rule gets fixed, and the case is added to the tests so it stays fixed. Sometimes a case shows that a tag was missing. That's how "Other one picked", "Covered", "Add-on" and "Read first" came to be while this was built: "Needs patch" was wrong there, and none of the other tags fit either.

## Tags from the community

A corrected tag only helped the person who corrected it, until the rules were changed. Now there's a list in the plugin: tags that people reported, checked by hand, and shipped with the next version.

After an update you're asked once, and only if something changed for the mods you have:

- **Update all tags:** the community's tags count, also where you picked one yourself.
- **Save yours:** yours count, and the rest is updated.
- **No changes:** everything stays as it was before this version.

**Nothing is permanent.** Your own tags stay in their own file, and that file isn't touched by any of the three. The plugin only remembers which tag counts, so in the Settings tab you can switch back and forth. If you pick a tag yourself later, that one counts, whatever you chose.

Your own tags go by the name of the mod's folder, but other people may have named it differently. So the list goes by the mod's number on Nexus, and reports have that number in them now.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Your tag wins](#your-tag-wins) | [`Store.set_override`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/engine.py#L451-L462)<br><sub>engine.py</sub> | Saves the tag you picked, for that option in that mod. |
|  | [`InstallerDialog._opt_menu`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/installer.py#L1405-L1459)<br><sub>installer.py</sub> | Right-click on a tag: pick the right one. It's saved and goes before every rule. |
|  | [`InstallerDialog._chip_key`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/installer.py#L1492-L1499)<br><sub>installer.py</sub> | The tag you see: yours if you set one, otherwise the one the rules picked. |
| [One report for all of them](#one-report-for-all-of-them) | [`Store.queue_report`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/engine.py#L497-L510)<br><sub>engine.py</sub> | Keeps a changed tag for the next report. If you change your mind, only the last one counts. |
|  | [`report_tags`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/installer.py#L652-L679)<br><sub>installer.py</sub> | Puts all the tags you changed in one report, so ten fixes don't become ten reports. |
| [Asking for it](#asking-for-it) | [`YourTagsPage._y_asks`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/yourtags.py#L155-L168)<br><sub>yourtags.py</sub> | Asks to report the tags you changed, and says what that does. Only those: what you ignore, and your labels, say nothing about the rules. It opens a page on GitHub that's filled in, and nothing is sent until you submit it there. |
| [How reports are sent](#how-reports-are-sent) | [`clean_paths`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/crashlog.py#L26-L27)<br><sub>crashlog.py</sub> | Takes your Windows user name out, so you can share the text. |
|  | [`open_issue`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/report.py#L33-L69)<br><sub>report.py</sub> | Opens a GitHub page in your browser with the report filled in. Nothing is sent until you submit it there. |
| [Tags from the community](#tags-from-the-community) | [`PatchWatch._ask_tags`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L1205-L1218)<br><sub>\_\_init\_\_.py</sub> | Once after each update of the plugin, and only if something changed for the mods you have. |
|  | [`Tags`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/community.py#L50-L145)<br><sub>community.py</sub> | What you chose, and the list you use now. Your own tags stay in their own file: this only says which one counts. |

<!-- /code -->

<!-- timeline -->

## Timeline

6 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;22,&nbsp;22:21](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/fcc7db2?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | Right-click to say whether something is a patch, and report it on GitHub | Rules will always get some installers wrong |
| [Dec&nbsp;22,&nbsp;22:38](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2ef7960?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.1](TIMELINE.md#21-getting-the-tags-right) | You can pick any tag, and report all your changes at once from the summary page | One report for ten tags is better than ten reports |
| [Dec&nbsp;23,&nbsp;13:24](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/bc6dbaf?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | A report button in every main window, with the kind of problem filled in | The plugin already knows what you were looking at |
| [Dec&nbsp;24,&nbsp;22:46](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/5d90282?short_path=ca90859#diff-ca9085945ecb9daeabd90dec879fcb7d2be12cb0b2f7d19e21d7d56a0156ea38) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Tags from the community, with a choice after an update: all, keep yours, or none | A corrected tag only helped the person who corrected it |
| [Dec&nbsp;25,&nbsp;14:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/f76559e) | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | Report your set tags: a button on the page with your tags, and what a report does for others | Few people report a wrong tag, because changing it already solves it for them |
| [Dec&nbsp;25,&nbsp;17:33](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/8a37762) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | A label you selected is never in a report | Report an issue adds the selected line, and that could be a label |

<!-- /timeline -->

## What isn't certain

- A tag you set is only right for your setup. It isn't checked.
- A report doesn't promise a fix: some installers don't give enough to go on.
- The page needs a GitHub account to send a report.

**What it's meant to do:** Let you fix a tag for yourself right away, and make it easy to fix for everyone.

**What to expect:** Your tag stays until you change it. A clear report can lead to a better rule in a later version.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>__init__.py</code> (1 part)</summary>

**`PatchWatch._ask_tags`**: Once after each update of the plugin, and only if something changed for the mods you have. [Lines 1205 to 1218](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py#L1205-L1218)

```python
def _ask_tags(self):
    tags, now = self._store.community, '.'.join(map(str, VERSION))
    if not tags.due(now):
        return
    if self._busy or QApplication.activeModalWidget() is not None:      # not on top of an installer
        return QTimer.singleShot(5000, self._ask_tags)

    def show(news):
        tags.seen(now)
        if not news:
            tags.quietly()
            return tags.save()
        self.show_tag_question(news, entry._state['window'])
    self.tag_news(show)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/__init__.py)

</details>

<details><summary><code>community.py</code> (1 part)</summary>

**`Tags`**: What you chose, and the list you use now. Your own tags stay in their own file: this only says which one counts. [Lines 50 to 145](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/community.py#L50-L145)

<details><summary>Show all 96 lines</summary>

```python
class Tags:
    def __init__(self, store):
        self.store, self.path = store, os.path.join(store.data_dir, 'community tags.json')
        fresh = not store.cache                         # never used before: nothing to ask, just use the list
        try:
            with open(self.path, encoding='utf-8') as f:
                d = json.load(f)
        except Exception:
            d = {'asked': None, 'choice': MINE, 'use': MINE, 'list': shipped() if fresh else [], 'hidden': [], 'before': None, 'fresh': fresh}
        self.d = d
        self._read()

    def _read(self):
        self.by = {(_low(t['page']), _low(t.get('group')), _low(t['option'])): t['tag'] for t in self.d['list']}

    def save(self):
        with open(self.path, 'w', encoding='utf-8') as f:
            json.dump(self.d, f, indent=1, ensure_ascii=False)
        engine.act('write', self.path, 'Saved your choice about community tags')

    # ---- which tag counts
    def community(self, page, group, option):
        return self.by.get((_low(page), _low(group), _low(option))) if page else None

    def get(self, mod, group, option, page):
        """(tag, 'you' or 'community'), or (None, None) if the plugin's own rules decide"""
        k = engine.override_key(mod, group, option)
        own, com = self.store.overrides().get(k), self.community(page, group, option)
        if own and not (com and self.d['use'] == ALL and k in self.d['hidden']):
            return own, 'you'
        return (com, 'community') if com else (None, None)

    def touched(self, mod, group, option):
        """You just picked a tag yourself: from now on that one counts, whatever you chose before."""
        k = engine.override_key(mod, group, option)
        if k in self.d['hidden']:
            self.d['hidden'].remove(k)
            self.save()

    # ---- what's new
    def news(self, mods, rows=(), again=False):
        """The tags in this version's list that would change something. mods: {folder: its number on Nexus}.
        [{mod, group, option, now (a tag or None), yours, new}]. again: what it changed, after you've already chosen."""
        base = self.by
        if again and self.d['before'] and self.d['list'] == shipped():
            base = {(_low(t['page']), _low(t.get('group')), _low(t['option'])): t['tag'] for t in self.d['before']['list']}
        elif again and self.d['list'] == shipped():
            base = {}
        auto = {engine.override_key(r['installer'], r['group'], r['option']): r.get('auto_tag') for r in rows}
        on = {}
        for m, p in mods.items():
            if p:
                on.setdefault(_low(p), []).append(m)
        out = []
        for t in shipped():
            for m in on.get(_low(t['page']), ()):
                k = engine.override_key(m, t.get('group'), t['option'])
                own, old = self.store.overrides().get(k), base.get((_low(t['page']), _low(t.get('group')), _low(t['option'])))
                if old == t['tag'] or own == t['tag']:
                    continue
                now = own or old or auto.get(k)
                if now != t['tag']:
                    out.append({'mod': m, 'group': t.get('group') or '', 'option': t['option'], 'now': now, 'yours': bool(own), 'new': t['tag']})
        return sorted(out, key=lambda x: (not x['yours'], x['mod'].lower(), x['option'].lower()))

    def due(self, version):
        return self.d['asked'] != version

    def seen(self, version):
        """Once for each version, whatever the answer was."""
        self.d['asked'] = version
        self.save()

    # ---- your choice
    def choose(self, what):
        d = self.d
        if what == NONE:
            if d['choice'] != NONE and d['before']:
                d.update(use=d['before']['use'], list=d['before']['list'], hidden=d['before']['hidden'])
            elif d['choice'] != NONE and not d['before'] and d.get('fresh'):
                d.update(use=MINE, list=[], hidden=[])
            d['choice'] = NONE
        else:
            new = shipped()
            if d['list'] != new:
                d['before'] = {'use': d['use'], 'list': d['list'], 'hidden': list(d['hidden'])}
            d.update(choice=what, use=what, list=new, hidden=sorted(self.store.overrides()) if what == ALL else [])
        self._read()
        self.save()

    def quietly(self):
        """The new list changes nothing for the mods you have: take it along, for the ones you install later."""
        if self.d['choice'] != NONE and self.d['list'] != shipped():
            self.d['before'] = {'use': self.d['use'], 'list': self.d['list'], 'hidden': list(self.d['hidden'])}
            self.d['list'] = shipped()
            self._read()
```

</details>

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/community.py)

</details>

<details><summary><code>crashlog.py</code> (1 part)</summary>

**`clean_paths`**: Takes your Windows user name out, so you can share the text. [Lines 26 to 27](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/crashlog.py#L26-L27)

```python
def clean_paths(text):
    return re.sub(r'(?i)([a-z]:[\\/]+users[\\/]+)[^\\/\n"\']+', r'\1(you)', str(text))
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/crashlog.py)

</details>

<details><summary><code>engine.py</code> (2 parts)</summary>

**`Store.set_override`**: Saves the tag you picked, for that option in that mod. [Lines 451 to 462](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/engine.py#L451-L462)

```python
def set_override(self, mod, group, option, value):
    ov = self.overrides()
    k = override_key(mod, group, option)
    if value:
        ov[k] = value
    else:
        ov.pop(k, None)
    with open(self.overrides_path, 'w', encoding='utf-8') as f:
        json.dump(ov, f, indent=1, ensure_ascii=False)
    act('write', self.overrides_path, f'{"Set" if value else "Cleared"}: {mod} | {group} | {option}'
                                     + (f' = {value}' if value else ''))
    self.community.touched(mod, group, option)
```

**`Store.queue_report`**: Keeps a changed tag for the next report. If you change your mind, only the last one counts. [Lines 497 to 510](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/engine.py#L497-L510)

```python
def queue_report(self, entry):
    """entry: mod, step, group, option, auto, yours, needs, desc. A later change to the same option replaces
    it; going back to automatic drops it."""
    try:
        with open(self.reports_path, encoding='utf-8') as f:
            items = json.load(f)
    except Exception:
        items = []
    k = override_key(entry['mod'], entry['group'], entry['option'])
    items = [r for r in items if r.get('reported') or override_key(r['mod'], r['group'], r['option']) != k]
    if entry.get('yours') and entry['yours'] != entry.get('auto'):
        items.append(dict(entry, time=time.strftime('%Y-%m-%d %H:%M')))
    self._save_reports(items)
    act('write', self.reports_path, f'Tag change waiting to be reported: {entry["mod"]} | {entry["option"]}')
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/engine.py)

</details>

<details><summary><code>installer.py</code> (3 parts)</summary>

**`report_tags`**: Puts all the tags you changed in one report, so ten fixes don't become ten reports. [Lines 652 to 679](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/installer.py#L652-L679)

```python
def report_tags(parent=None, items=None):
    """One GitHub issue with every tag change you haven't reported yet, or with these."""
    store = getattr(SHARED.get('tool'), '_store', None)
    items = items or (store.pending_reports() if store else [])
    if not items:
        return False
    def cell(x):
        return str(x).replace('|', '/').replace('\n', ' ')
    tool = SHARED.get('tool')
    try:
        import sys
        ver = '.'.join(map(str, sys.modules[type(tool).__module__].VERSION))
    except Exception:
        ver = ''
    lines = [f'Tag changes from Fomod & Config Manager {ver}'.strip(), '',
             '| Installer | Nexus | Page → group | Option | Plugin said | Should be | Needs |', '|---|---|---|---|---|---|---|']
    for r in items:
        lines.append(f'| {cell(r["mod"])} | {cell(r.get("page") or "—")} | {cell(r.get("step", ""))} → {cell(r["group"])} | {cell(r["option"])} | '
                     f'{cell(lang.english(engine.TAG_NAMES.get(r["auto"], r["auto"])))} | '
                     f'{cell(lang.english(engine.TAG_NAMES.get(r["yours"], r["yours"])))} | {cell(", ".join(r.get("needs") or []) or "—")} |')
    lines += ['', '<details><summary>Option descriptions</summary>', '']
    lines += [f'- **{cell(r["option"])}** ({cell(r["mod"])}): {cell(r.get("desc") or "—")}' for r in items]
    lines += ['', '</details>', '', '**Anything to add (why the tag was wrong):** ', '']
    body = '\n'.join(lines)
    open_report((f'Tag changes: {items[0]["mod"]} → {items[0]["option"]}' if len(items) == 1
             else f'Tag changes: {len(items)} options ({", ".join(sorted({r["mod"] for r in items}))[:80]})'), body, 'wrong tag')
    store.mark_reported(items)
    return True
```

**`InstallerDialog._opt_menu`**: Right-click on a tag: pick the right one. It's saved and goes before every rule. [Lines 1405 to 1459](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/installer.py#L1405-L1459)

```python
def _opt_menu(self, w, pos, i, gi, p):
    """Right-click an option or its tag: pick the tag it should have. Remembered, and listed on the summary
    page so you can report all your changes in one GitHub issue before installing."""
    if self.ctx.get('preview'):
        return
    from PyQt6.QtWidgets import QMenu
    store = getattr(SHARED.get('tool'), '_store', None)
    if store is None:
        return
    cur = self._chip_key(i, gi, p)
    got, by = self._override(i, gi, p, True)
    mine = got if by == 'you' else None
    auto = store.community.community(self.ctx.get('page', ''), self.m.steps[i].groups[gi].name, p.name) or self._auto_tag(i, gi, p)
    m, acts = QMenu(self), {}
    for v, text in LIKELY.get(cur, ()):              # the answers that fit this tag, the full list is one step further
        if v != cur:
            acts[m.addAction(text)] = v
    m.addSeparator()
    finds = add_find_actions(m, self._missing(i, gi, p))
    sub = m.addMenu(tr('The tag is wrong'))
    acts.update(fill_tag_menu(sub, cur, auto, bool(mine)))
    a_auto = None
    if mine:
        sub.addSeparator()
        a_auto = sub.addAction(tr('Let the plugin decide again'))
    a_how = m.addAction(tr('How tags are picked'))
    a = m.exec(w.mapToGlobal(pos))
    if a in finds:
        open_find(finds[a])
        return
    if a is a_how and a is not None:
        from .fomodpage import HOW
        self._open(HOW)
        return
    if a is None or (a in acts and acts[a] == cur and not (mine and acts[a] == auto)):
        return
    g = self.m.steps[i].groups[gi]
    val = None if a is a_auto else acts[a]
    if val == auto:
        val = None                                   # same as the plugin's own pick: nothing to remember
    store.set_override(self.ctx['name'], g.name, p.name, val)
    store.queue_report({'mod': self.ctx['name'], 'step': self.m.steps[i].name, 'group': g.name, 'option': p.name,
                        'auto': auto, 'yours': val, 'page': self.ctx.get('page', ''), 'needs': self._deps(i, gi, p),
                        'desc': ' '.join((p.desc or '').split())[:500]})
    tool = SHARED.get('tool')
    if tool is not None:
        tool._history.add(tr('You changed a tag'), [f'{self.ctx["name"]} → {g.name} → {p.name}: '
                                                + (f'{TAGS[auto][0]} → {TAGS[val][0]}' if val else
                                                   tr('back to the plugin\'s pick'))])
    self._dep_cache.pop((i, gi, p.name), None)
    self._update_chips(i)
    self._last_action = (tr('Tag changed. You can report your tag changes on the summary page before you install.')
                         if val else tr('Back to the plugin\'s own tag.'))
    self._update_note()
    self._dot_timer.start(20)
```

**`InstallerDialog._chip_key`**: The tag you see: yours if you set one, otherwise the one the rules picked. [Lines 1492 to 1499](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/installer.py#L1492-L1499)

```python
def _chip_key(self, i, gi, p, sel=None):
    ovr = self._override(i, gi, p)
    if ovr:
        if ovr in engine.PATCH_TAGS:
            sel = self.s.sel if sel is None else sel
            return 'patch' if p.name in sel.get((i, gi), []) and self._installed_before(i, gi, p) else 'need'
        return ovr if ovr in TAGS else 'notpatch'
    return self._auto_tag(i, gi, p, sel)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/installer.py)

</details>

<details><summary><code>report.py</code> (1 part)</summary>

**`open_issue`**: Opens a GitHub page in your browser with the report filled in. Nothing is sent until you submit it there. [Lines 33 to 69](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/report.py#L33-L69)

````python
def open_issue(org, window, kind, subject='', details=(), code='', ask='', error=True):
    """kind = what the problem is about, in a few words. details = (label, text) pairs. code = text
    to show as it is. ask = the questions at the end, instead of the usual ones. error=False:
    don't add the plugin's last error. Returns the kind used."""
    window, kind, code = lang.english(window), lang.english(kind), lang.english(code)       # reports are always in English
    details = [(label, [lang.english(x) for x in t] if isinstance(t, (list, tuple)) else lang.english(t)) for label, t in details]
    err = recent_error() if error else None
    if err:
        kind = 'Plugin error'
    ver = '.'.join(map(str, getattr(sys.modules.get(__package__), 'VERSION', ('?',))))
    try:
        mo2 = org.appVersion().canonicalString()
    except Exception:
        mo2 = '?'
    lines = [f'**Kind of problem:** {clean(kind)} _(filled in automatically: change it if it\'s something else)_',
             f'**Window:** {window}', f'**Plugin:** Fomod & Config Manager {ver}', f'**MO2:** {mo2}'] + ([f'**Language:** {lang.CODE[0]}'] if lang.CODE[0] != lang.ENGLISH else [])
    for label, text in details:
        if isinstance(text, (list, tuple)):
            if text:
                lines += [f'**{label}:**'] + [f'- {clean(x)}' for x in text[:5]]
        elif text not in (None, ''):
            lines.append(f'**{label}:** {clean(text)}')
    if err:
        lines += [f'**Error:** {clean(err["what"])}', '```']
        lines += [err['text'][-1500:].strip(), '```', '_(from the plugin\'s crash log)_']
    if code:
        lines += ['', '```', code, '```']
    body = '\n'.join(lines) + (ask or '\n\n**What happened:** \n\n**What you expected:** \n\n'
                               '**Screenshot (if you can):** \n')
    title = f'[{window}] {clean(kind, 80)}' + (f': {clean(subject, 80)}' if subject else '')
    QGuiApplication.clipboard().setText(body)
    url = NEW + urllib.parse.urlencode({'title': title, 'body': body})
    if len(url) > 7500:
        url = NEW + urllib.parse.urlencode({'title': title, 'body': 'The details are on your clipboard: paste them '
                                                                    'here (Ctrl+V) in place of this line.'})
    QDesktopServices.openUrl(QUrl(url))
    return kind
````

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/report.py)

</details>

<details><summary><code>yourtags.py</code> (1 part)</summary>

**`YourTagsPage._y_asks`**: Asks to report the tags you changed, and says what that does. Only those: what you ignore, and your labels, say nothing about the rules. It opens a page on GitHub that's filled in, and nothing is sent until you submit it there. [Lines 155 to 168](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/yourtags.py#L155-L168)

```python
def _y_asks(self):
    new, sent = self.p._store.tag_reports()
    self.y_report.setEnabled(bool(new))
    self.y_report.setText(tr('Report your set tags ({n})', n=len(new)) if new else tr('Report your set tags'))
    why = tr('<p><b>Help make the tags better</b></p><p>Your tag only fixes it for <b>you</b>. When you report it, the rule behind it can be fixed for <b>everyone</b>, '
             'and other mods that are written the same way get the right tag too.</p>')
    if new:
        text = why + tr('<p>It opens a page on GitHub that\'s already filled in: the mod, the option, what the plugin said and what you said. You can read and change '
                        'all of it. <b>Nothing is sent until you submit it there.</b> You need a free GitHub account. Your labels and what you ignore are <b>never</b> in it.</p>')
    elif sent:
        text = why + tr('<p><b style="color:#5fd47a">✓ You reported all of yours. Thank you!</b><br>Didn\'t submit the page? <a style="color:#e8a04a" href="again">Open it again</a></p>')
    else:
        text = why + tr('<p>Change a tag that\'s wrong, and you can report it here.</p>')
    self.y_ask.setText(text)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/72df1bc2d75e63cdb5c635257b96b0e110ddfaac/fomod_config_manager/yourtags.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
