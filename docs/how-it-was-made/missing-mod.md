# How it was made: Missing a mod? It tells you which one

<!-- navigator -->

| ← [The installer](installer.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [FOMODs](fomods-tab.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Where the answer was](#where-the-answer-was) · [The search, in order](#the-search-in-order) · [Details that needed care](#details-that-needed-care) · [The result](#the-result) · [Limits](#limits) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · **Missing a mod? It tells you which one** (you are here) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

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

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [Where the answer was](#where-the-answer-was) | [`masterlists`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/finder.py#L59-L76)<br><sub>finder.py</sub> | Looks for LOOT's list on this PC. Nothing is downloaded. |
|  | [`read_masterlist`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/finder.py#L101-L129)<br><sub>finder.py</sub> | Reads names and links from LOOT's list. It's written in YAML, which MO2's Python can't read, so this small reader does it. |
| [The search, in order](#the-search-in-order) | [`like`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/finder.py#L43-L53)<br><sub>finder.py</sub> | How much a name looks like the file name. Initials count too. |
|  | [`Finder._from_names`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/finder.py#L183-L189)<br><sub>finder.py</sub> | If an option called "Cloaks of Skyrim" needs only Cloaks.esp, that's most likely the mod's name. |
|  | [`Finder._find`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/finder.py#L207-L231)<br><sub>finder.py</sub> | The search itself: your mods, your downloads, LOOT's list, then names used in other installers. |
|  | [`UnavailablePage._un_find`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/unavailpage.py#L354-L392)<br><sub>unavailpage.py</sub> | The same search the installer uses: your mods, your downloads, LOOT's list, names in other installers, and then the web. |
| [Details that needed care](#details-that-needed-care) | [`Finder._sibling`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/finder.py#L235-L243)<br><sub>finder.py</sub> | You may have the mod already, just another version of it. Then "install it" would be bad advice. |

<!-- /code -->

<!-- timeline -->

## Timeline

2 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;23,&nbsp;12:15](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/c5bfae1?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | A missing plugin gets a mod name and a link | "Needs Cloaks.esp" doesn't tell you what to install |
| [Dec&nbsp;23,&nbsp;23:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/e888112?short_path=8e1c6a5#diff-8e1c6a54b6d785425ef775838e9290d560c5b1e39d8e8468c303506cdcdbc4f5) | 🟠&nbsp;Fix | [next](TIMELINE.md#next-version) | Names in LOOT's list with a # in them, or on several lines, are read right | Found while comparing the small reader with a full one |

<!-- /timeline -->

## What isn't certain

- LOOT's list is kept by people, so an entry can be missing or out of date.
- A name taken from another installer is a guess. It says "Probably" when it isn't sure.
- Two mods can use the same file name. Then it may name the wrong one.

**What it's meant to do:** Turn a file name into something you can search for or download.

**What to expect:** Well-known mods get a name and a link. Rare ones get a web search. Check that the page is the mod you need before you download it.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>finder.py</code> (6 parts)</summary>

**`like`**: How much a name looks like the file name. Initials count too. [Lines 43 to 53](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/finder.py#L43-L53)

```python
def like(name, plugin):
    """0-1: how much the option's name looks like the plugin's file name (initials count too)."""
    a, b = _key(name), _key(_stem(plugin))
    if not a or not b:
        return 0
    if a in b or b in a:
        return 1 if min(len(a), len(b)) >= 4 else .5
    ini = ''.join(w[0] for w in re.findall(r'[A-Za-z0-9]+', name)).lower()
    if len(ini) >= 3 and ini in b:
        return .7
    return difflib.SequenceMatcher(None, a, b).ratio()
```

**`masterlists`**: Looks for LOOT's list on this PC. Nothing is downloaded. [Lines 59 to 76](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/finder.py#L59-L76)

```python
def masterlists(base='', game='Skyrim Special Edition'):
    """LOOT's masterlist.yaml files on this PC for this game, newest first."""
    roots = [os.path.join(os.environ.get('LOCALAPPDATA', ''), 'LOOT')] if os.environ.get('LOCALAPPDATA') else []
    try:
        with open(os.path.join(base, 'ModOrganizer.ini'), encoding='utf-8', errors='replace') as f:
            ini = f.read().replace('\\\\', '\\')
        roots += [m.strip() for m in re.findall(r'--loot-data-path=\\?"?([^"\r\n]+?)\\?"', ini)]
        for exe in re.findall(r'(?im)^\d+\\binary=(.*loot\.exe)\s*$', ini):
            d = os.path.dirname(exe.strip())
            roots += [d, os.path.join(d, 'data')]
    except OSError:
        pass
    out = []
    for r in dict.fromkeys(os.path.normpath(x) for x in roots if x):
        for pat in (os.path.join('games', '*', 'masterlist.yaml'), os.path.join('*', 'masterlist.yaml')):
            out += [p for p in glob.glob(os.path.join(glob.escape(r), pat))
                    if os.path.basename(os.path.dirname(p)).lower() == game.lower()]
    return sorted(set(out), key=lambda p: -os.path.getmtime(p))
```

**`read_masterlist`**: Reads names and links from LOOT's list. It's written in YAML, which MO2's Python can't read, so this small reader does it. [Lines 101 to 129](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/finder.py#L101-L129)

```python
def read_masterlist(path):
    """({plugin: (name, url)}, [(regex, (name, url))]). A small reader for just the parts needed (MO2's Python has
    no YAML library)."""
    with open(path, encoding='utf-8', errors='replace') as f:
        text = f.read()
    m = re.search(r'(?m)^plugins:', text)
    exact, rx = {}, []
    for b in re.split(r'(?m)^  - (?=name:)', text[m.end():] if m else '')[1:]:
        plug, body = _name(b)
        u = re.search(r'(?m)^    url:(.*(?:\n(?:      .*|[ \t]*))*)', body)
        if not u:
            continue
        found = []
        for part in re.split(r'(?m)(?:^\s*-\s+|[\[,]\s*(?=[\'"{h]))', u.group(1)):
            link = re.search(r'https?://[^\s\'",\]}]+', part)
            if link:
                n = re.search(r'\bname:\s*(\'(?:[^\']|\'\')*\'|"[^"]*"|[^\n,}]+)', part)
                found.append((_unquote(n.group(1)) if n else '', link.group(0)))
        if not found:
            continue
        best = next((x for x in found if 'nexusmods.com' in x[1]), found[0])
        if re.search(r'[\\*?|+(\[]', plug):
            try:
                rx.append((re.compile(plug + r'\Z', re.I), best))
            except re.error:
                pass
        else:
            exact[plug.lower()] = best
    return exact, rx
```

**`Finder._from_names`**: If an option called "Cloaks of Skyrim" needs only Cloaks.esp, that's most likely the mod's name. [Lines 183 to 189](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/finder.py#L183-L189)

```python
def _from_names(self, k):
    best = None
    for name, mods in self.named.get(k, {}).items():
        score = like(name, k) * 2 + len(mods)
        if best is None or score > best[0]:
            best = (score, name, mods)
    return best
```

**`Finder._find`**: The search itself: your mods, your downloads, LOOT's list, then names used in other installers. [Lines 207 to 231](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/finder.py#L207-L231)

```python
def _find(self, k, plugin):
    if k in self.mine:
        m = self.mine[k][0]
        on = m in self.enabled
        return dict(name=m, url='', kind='off', sure=True,
                    text=tr('you have it, but ') + (tr('this plugin is turned off') if on else tr('the mod is turned off')))
    cc = re.match(r'cc[a-z]{3}sse\d{3}-', k)
    loot = self.exact.get(k) or next((v for r, v in self.rx if r.match(k)), None)
    named = self._from_names(k)
    if cc:
        return dict(name=named[1] if named and named[0] >= 1.6 else _stem(plugin), url='', kind='cc', sure=bool(named),
                    text=tr('a Creation Club creation (in-game Creations menu)'))
    if k in self.archives:
        mod, opt = self.archives[k]
        return dict(name=mod, url='', kind='download', sure=True,
                    text=tr('already in your downloads') + (tr(', option "{opt}"', opt=opt) if opt else ''))
    if loot:
        name = _title(loot[0]) or (named[1] if named and named[0] >= 1.8 else '') or _stem(plugin)
        return dict(name=name, url=loot[1], kind='loot', sure=True, text='')
    sib = self._sibling(k)
    if named and (named[0] >= 1.6 or not sib):
        where = sorted(named[2])
        return dict(name=named[1], url='', kind='named', sure=named[0] >= 1.8,
                    text=tr("that's what the {where} installer calls it", where=where[0]))
    return sib
```

**`Finder._sibling`**: You may have the mod already, just another version of it. Then "install it" would be bad advice. [Lines 235 to 243](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/finder.py#L235-L243)

```python
def _sibling(self, k):
    """Another edition of a mod you have ("1nivWICCloaksCRAFT.esp" next to your "1nivWICCloaks.esp")."""
    s, best = _stem(k), None
    for other, mods in self.mine.items():
        o = _stem(other)
        if len(o) >= 5 and s != o and s.startswith(o) and (len(o) >= 10 or not s[len(o)].isalnum()) \
                and len(s) - len(o) <= 20 and (best is None or len(o) > len(best[0])):
            best = (o, mods[0])
    return best and dict(name=best[1], url='', kind='sibling', sure=False, text=tr('probably another version of a mod you have'))
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/finder.py)

</details>

<details><summary><code>unavailpage.py</code> (1 part)</summary>

**`UnavailablePage._un_find`**: The same search the installer uses: your mods, your downloads, LOOT's list, names in other installers, and then the web. [Lines 354 to 392](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/unavailpage.py#L354-L392)

```python
def _un_find(self):
    what, e = self.n_what.text().strip(), html.escape
    self.n_web.setVisible(bool(what))
    self.n_go.setVisible(False)
    if not what:
        self.n_text.setHtml(tr('Type the name of a file, or click something on the left.'))
        return
    f = self.p.finder()
    r = f.find(what) if f is not None else None
    out = []
    if r is None:
        out.append(tr('No idea which mod this is from. A web search for the file name may help.'))
    else:
        said = r['text'] or (tr('not in your mods, not in your downloads') if r['kind'] == 'loot' else '')
        if r['kind'] == 'loot':
            said += tr(' · named by LOOT\'s list')
        out.append(f'<b style="font-size:large">{"" if r["sure"] else e(tr("Probably "))}{e(r["name"])}</b>' + (f'<br><span style="color:#a9a9ad">{e(said)}</span>' if said else ''))
        if r['url']:
            self.n_go.setText(tr('Open its page'))
            self.n_go.setVisible(True)
        elif r['kind'] == 'off' and self._mod_is_off(r['name']):
            self.n_go.setText(tr('Turn it on'))
            self.n_go.setVisible(True)
    need = self._un_files.get(os.path.basename(what.replace('\\', '/')).lower(), [])
    if need:
        o, p = sum(not x for _r, x in need), sum(x for _r, x in need)
        parts = ([tr('{n} options', n=o) if o != 1 else tr('1 option')] if o else []) + ([tr('{n} patches', n=p) if p != 1 else tr('1 patch')] if p else [])
        mods = list(dict.fromkeys(r['installer'] for r, _p in need))
        out.append(tr('Needed by <b>{what}</b> in {n} of your FOMODs:', what=tr(' and ').join(parts), n=len(mods)))
        for x in mods[:12]:
            names = [r['option'] for r, _p in need if r['installer'] == x]
            out.append(f'<b>{e(x)}</b><br><span style="color:#a9a9ad">' + '<br>'.join('&nbsp;&nbsp;' + e(n) for n in names[:8])
                       + (f'<br>&nbsp;&nbsp;{tr("and {n} more", n=len(names) - 8)}' if len(names) > 8 else '') + '</span>')
        if len(mods) > 12:
            out.append(tr('and {n} more', n=len(mods) - 12))
        more = sum(len(missing_of(r)) > 1 for r, _p in need)
        if more:
            out.append('<span style="color:#a9a9ad">' + (tr('{n} of them also need something else.', n=more) if more != 1 else tr('One of them also needs something else.')) + '</span>')
    self.n_text.setHtml(''.join(f'<p>{x}</p>' for x in out))
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/db14aab6ff0f5eb4e2ad1bbb689ea61ed1425d74/fomod_config_manager/unavailpage.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
