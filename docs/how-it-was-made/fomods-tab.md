# How it was made: FOMODs

<!-- navigator -->

| ← [Missing a mod? It tells you which one](missing-mod.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Unavailable](unavailable.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [How a scan works](#how-a-scan-works) · [What counts as a patch](#what-counts-as-a-patch) · [An extra, or a patch?](#an-extra-or-a-patch) · ["Not needed"](#not-needed) · [The page](#the-page) · [The tags](#the-tags) · [How it was checked](#how-it-was-checked) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · **FOMODs** (you are here) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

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

**Some options are only named after a mod.** They don't say which plugin they need at all. If the whole name is a mod you have, that's the one, and the patch is needed. Only the whole name counts. A word that also happens to be in a mod's name proves nothing.

**How a person looks isn't a patch either,** even if that person comes from the Creation Club. The same goes for "None" and "No", and for patches the author says aren't needed or supported any more.

**Many authors don't write down what a patch needs.** Then the plugin file itself is read, inside the download. Every plugin lists the files it depends on (its masters). But a master alone isn't proof, so the option must also be called a patch, or be named after the other mod.

## An extra, or a patch?

Some options only need the plugin of their own mod, like extra combat music for the mod you're installing. The plugin already wrote "an optional extra, not a patch for another mod" next to them, and then still asked what they were. Now it decides that itself, and they count as your own choice.

But three of the eight in a real list were patches after all. Their author only checks for his own plugin, and names the other mod in the text: "Generic patch for Flat Map Framework". So the text counts too: if it says that it's a patch or support for something, the plugin still asks. It now also says why.

## "Not needed"

A patch you installed, for a mod that's gone, can go too. The first version was too eager. Installers often list extra conditions, so one missing name said very little.

Now a patch is only "Not needed" if its own plugin needs the missing file, or if none of the mods it's for are active.

## The page

The first page showed everything at once. A patch hub like Lux has over 700 patches for mods most people don't have, and they were mixed with the 30 that were installed. Half of the mods on the left had a grey label saying there was nothing to patch.

Now both lists have groups, with what needs you on top. The long ones that need nothing start closed. The panel on the right says why a patch has its tag, where it is in the installer, and what it adds. The changes to a mod are there too, each with its own Undo. They used to have a table that was empty most of the time.

A double-click on a mod opens its installer, with your earlier choices filled in. It's the same as **Reinstall…**, and nothing changes until you finish it.

## The tags

For a few hours this page had a box that explained the tags, always in view. Now every tag explains itself when you point at it, so the box is gone and the lists have the space.

A click on a tag does what it says: **Needs patch** installs the patch, **Not needed** takes it out, and **Please Define** asks what the option is. The first two ask before they change anything. With a right-click you can also ignore a patch, and stop ignoring it. More about that is on the [Tags](tags.md) page.

The rules get better without reports too. On December 25, the 2,120 options of one real mod list were searched for tags that looked wrong. That found a patch that had been missed, 123 character looks that were counted as patches, and the game's own files listed as a mod. Then every tag was compared before and after the new rules, so that nothing else changed.

## How it was checked

While the rules were being worked out, they were run against 62 real installers from a real mod list. Small made-up installers test them one at a time, so a fix for one case doesn't break another.

It can still be wrong: FOMODs have no "this is a patch" field. That's why you can [change any tag](wrong-tags.md). And if you report it, the rule can be fixed for everyone: the more reports, the better the rules.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [How a scan works](#how-a-scan-works) | [`Scanner.scan`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L1492-L1676)<br><sub>engine.py</sub> | Asks every installer you own again: with the mods you have now, is there a patch in here you need? |
| [What counts as a patch](#what-counts-as-a-patch) | [`same_family`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L55-L61)<br><sub>engine.py</sub> | All the Lux files belong together, so one Lux file needing another isn't a patch for a different mod. |
|  | [`is_look_choice`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L69-L82)<br><sub>engine.py</sub> | Armor in another mod's style needs that mod too, but it's a choice about looks, not a patch. |
|  | `named_mod` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>engine.py</sub> | Some options are for another mod but never say which plugin they need. If the whole name is a mod you have, that's the one. Only the whole name counts: a word that also happens to be in a mod's name proves nothing. |
|  | [`read_archive_masters`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L557-L603)<br><sub>engine.py</sub> | Many authors don't say what a patch needs. The plugin file does, so it's read inside the download. |
|  | [`parse_moduleconfig`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L699-L806)<br><sub>engine.py</sub> | Needing a plugin isn't enough to be a patch. What the installer brings itself, or nearly every option needs, doesn't count. |
| [An extra, or a patch?](#an-extra-or-a-patch) | `FOR_ANOTHER` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>engine.py</sub> | An option that only needs its own mod is an extra, so nobody has to say what it is. But some authors only check for their own plugin, and write the other mod in the text: "Generic patch for X". Those are still asked about. |
| ["Not needed"](#not-needed) | [`STATUS_UNNEEDED`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L33-L33)<br><sub>engine.py</sub> | A patch you installed, for a mod that's gone. Scanner.scan decides when that's really the case. |
| [The page](#the-page) | `FomodsPage._fill_fom_opts` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>fomodpage.py</sub> | The options in groups, by tag, with what needs you on top. A patch hub can have hundreds of patches for mods you don't have. Those are in a closed group at the bottom, so you see the ones that matter. |
|  | `FomodsPage._fom_changes_html` <sub>not&nbsp;out&nbsp;yet</sub><br><sub>fomodpage.py</sub> | The changes to this mod, newest first, each with its own Undo. They had a table of their own that was empty for most mods. The files are still there, one click away. |

<!-- /code -->

<!-- timeline -->

## Timeline

21 changes, oldest first. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Before | 🟢&nbsp;New | – | A script lists every patch option in every download | To never lose track of a patch that's waiting for another mod |
| Dec&nbsp;22,&nbsp;13:40 | 🟢&nbsp;New | [1.0](TIMELINE.md#10-patch-watch) | Patch Watch 1.0: the script becomes a plugin that watches your mod list | A list you have to run yourself is a list you forget |
| Dec&nbsp;22,&nbsp;14:25 | 🟢&nbsp;New | [1.1](TIMELINE.md#11-more-than-patches) | FOMODs tab, and All patch options with a search and a "Why" column | You should see the reason, not just the result |
| [Dec&nbsp;22,&nbsp;18:31](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/3998803?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | A mod's own extras, and outfit choices, no longer count as patches | They need a plugin too, but not another mod's |
| [Dec&nbsp;22,&nbsp;18:37](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/86b057c) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | The installer and the scan agree again. Creation Club only counts if you have it | One installer had an invisible space in a file name |
| [Dec&nbsp;22,&nbsp;21:19](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/62d8f13) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | A plugin that the installer brings itself never counts as another mod | Big installers often have one main plugin that every option needs |
| [Dec&nbsp;22,&nbsp;21:27](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/92bf2ec) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | If the author didn't write a condition, the option must be named after the other mod, or be called a patch | Depending on a plugin isn't proof. First checked against 62 real installers here |
| [Dec&nbsp;22,&nbsp;22:01](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/27e4fc7) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | The word "patch" must be in the option's own name, not just in its group's | A group called "Icon Color Patch" was full of colours |
| [Dec&nbsp;22,&nbsp;22:38](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/2ef7960?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | "Not needed": a patch you have, for a mod that's gone | A patch can be left over just like it can be missing |
| [Dec&nbsp;22,&nbsp;22:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/f1045aa) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | What you picked counts for more than which files are there | Two options can share a file, so one looked installed when it wasn't |
| [Dec&nbsp;22,&nbsp;23:19](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/9bacd4d?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | Standalone versions aren't patches | They're made for another mod's style, but don't need fixing |
| [Dec&nbsp;23,&nbsp;08:50](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/edaf735) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | "Not needed" was too quick. It now needs proof from the patch's own plugin | Installers often list extra conditions that don't matter |
| [Dec&nbsp;23,&nbsp;08:53](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/0de6c99) | 🟠&nbsp;Fix | [2.1](TIMELINE.md#21-getting-the-tags-right) | The same for patches that are for several mods | Having one of them is enough |
| [Dec&nbsp;23,&nbsp;10:16](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/7fc8be2?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🔵&nbsp;Better | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | "Patched" instead of "Up to date" | "Up to date" sounded like the mod's version |
| [Dec&nbsp;23,&nbsp;17:54](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/27182d8?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟠&nbsp;Fix | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | "Install Everything" no longer leaves its patches marked as missing | It installs them without ticking them. Reported by darkphoenixff4 |
| [Dec&nbsp;23,&nbsp;17:58](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b458468?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟠&nbsp;Fix | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | The main window calls them "Covered" too | It said "Other option picked", which was confusing |
| Dec&nbsp;25,&nbsp;04:00 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Tighter rules: patches named after a mod you have are found, and character looks don't count as patches | Few people report wrong tags, so a real list was searched for them |
| Dec&nbsp;25,&nbsp;04:08 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | New FOMODs page: groups, one panel that explains the patch, and the tags always in view | A hub showed 709 patches you can't use between the 30 you have |
| Dec&nbsp;25,&nbsp;07:31 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | A click on a tag does what it says, and the box with the tags is gone | The tags explain themselves now |
| Dec&nbsp;25,&nbsp;15:54 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | Extras of the mod itself get their tag by themselves, unless the text says it is a patch for something | The plugin wrote that it was not a patch, and then still asked |
| Dec&nbsp;25,&nbsp;16:05 <sub>not&nbsp;out&nbsp;yet</sub> | 🟢&nbsp;New | [next](TIMELINE.md#next-version) | A double click on a mod opens its installer | It did nothing, and the button for it is on the other side of the window |

<!-- /timeline -->

## What isn't certain

- Whether an option is a patch is worked out by rules, not read from the installer.
- If a mod has no plugin, the plugin often can't tell that you have it.
- A download that was deleted or can't be read isn't checked.

**What it's meant to do:** Tell you when a patch you skipped earlier is needed now.

**What to expect:** Patches with a clear condition show up after the next scan. A short list of false alarms or missed patches is possible, so read the "Why" column before you install one.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>engine.py</code> (6 parts)</summary>

**`STATUS_UNNEEDED`**: A patch you installed, for a mod that's gone. Scanner.scan decides when that's really the case. [Lines 33 to 33](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L33-L33)

```python
STATUS_UNNEEDED = 'unneeded'     # installed, but the mod it patches isn't active
```

**`same_family`**: All the Lux files belong together, so one Lux file needing another isn't a patch for a different mod. [Lines 55 to 61](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L55-L61)

```python
def same_family(installer, plugin, origin):
    """True when a required plugin belongs to the installer's own mod family (Lux.esp for the Lux
    patch hub): needing it doesn't make an option a patch *for another mod*."""
    base = family_base(installer)
    if not base:
        return False
    return base in (family_base(origin or ''), family_base(plugin))
```

**`is_look_choice`**: Armor in another mod's style needs that mod too, but it's a choice about looks, not a patch. [Lines 69 to 82](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L69-L82)

```python
def is_look_choice(gtype, name, files, siblings, where=''):
    """An option that swaps a look (an outfit from another mod) rather than patching: no plugin of
    its own and not called a patch, and either on an outfit/appearance page or in a pick-one group
    whose other option needs nothing."""
    if PATCHY.search(name or ''):
        return False
    if any(str(f).lower().endswith(PLUGIN_EXTS) for f in files or ()):
        return False
    if LOOKS.search(where or ''):
        return True
    if gtype not in SINGLE:
        return False
    return any(not c.get('deps') and (c.get('files') or c.get('dests')) for c in siblings
               if c.get('option') != name)
```

**`read_archive_masters`**: Many authors don't say what a patch needs. The plugin file does, so it's read inside the download. [Lines 557 to 603](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L557-L603)

```python
def read_archive_masters(path, members, extractors, sizes=None):
    """Masters of plugin files inside an archive, without installing it. -> {member (as listed): [masters]}"""
    out = {}
    members = list(members)[:600]
    if not members:
        return out
    if path.lower().endswith('.zip'):
        try:
            z = zipfile.ZipFile(path)
            for n in members:
                try:
                    if z.getinfo(n).file_size <= MAX_PLUGIN_READ:
                        with z.open(n) as f:
                            out[n] = masters_from_bytes(f.read(24 + 65536))
                except KeyError:
                    pass
        except Exception:
            pass
        return out
    if sizes:
        members = [m for m in members if sizes.get(m, 0) <= MAX_PLUGIN_READ]
    for kind, exe in extractors:
        tmp = tempfile.mkdtemp(prefix='pw_')
        try:
            lst = os.path.join(tmp, '_list.txt')
            with open(lst, 'w', encoding='utf-8') as f:
                f.write('\n'.join(members))
            dest = os.path.join(tmp, 'x')
            os.makedirs(dest)
            act('write', tmp, f'Temporary: unpacking {len(members)} plugin files from {os.path.basename(path)} '
                              'to read their masters (deleted right after)')
            if kind == '7z':
                r = _run([exe, 'x', path, f'-o{dest}', '-y', '-scsUTF-8', f'@{lst}'])
            else:
                r = _run([exe, '-xf', path, '-C', dest, '-T', lst])
            for m in members:
                fp = os.path.join(dest, *m.replace('\\', '/').split('/'))
                if os.path.exists(fp):
                    out[m] = plugin_masters(fp)
            if out or r.returncode == 0:
                return out
        except Exception:
            continue
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
            io_seen('delete', tmp)
    return out
```

**`parse_moduleconfig`**: Needing a plugin isn't enough to be a patch. What the installer brings itself, or nearly every option needs, doesn't count. [Lines 699 to 806](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L699-L806)

<details><summary>Show all 108 lines</summary>

```python
def parse_moduleconfig(raw, names=None, masters=None, sizes=None):
    """masters: {archive member (normalized): [master names]} read from the plugins inside.
    sizes: {archive member: bytes} - lets us tell same-named options apart by file size."""
    masters = masters or {}
    nsizes = {norm(k): v for k, v in (sizes or {}).items()}
    names = [norm(n) for n in (names or [])]
    prefix = ''
    for n in names:   # archives sometimes wrap everything in one top folder
        if n.endswith('fomod/moduleconfig.xml'):
            prefix = n[:-len('fomod/moduleconfig.xml')]
            break
    x = _decode(raw)
    if x is None:
        return {'error': tr('unreadable installer text')}
    x = re.sub(r'\s(xmlns(:\w+)?|\w+:\w+)="[^"]*"', '', x)
    try:
        root = ET.fromstring(x)
    except Exception as e:
        return {'error': tr('xml: {e}', e=e)}
    module = (root.findtext('moduleName') or '').strip()
    shipped = {n.split('/')[-1] for n in names if n.endswith(PLUGIN_EXTS)}   # plugins in this archive
    options, groups = [], []
    want = set()
    for st in root.iter('installStep'):
        hidden = st.find('visible') is not None
        for g in st.iter('group'):
            gname, gtype = g.get('name') or '', g.get('type') or ''
            gentry = {'step': st.get('name') or '', 'group': gname, 'gtype': gtype,
                      'hidden_step': hidden, 'choices': []}
            groups.append(gentry)
            for p in g.iter('plugin'):
                pname = (p.get('name') or '').strip()
                sample = []
                fsz = {}
                deps = sorted({f.get('file') for f in p.iter('fileDependency')
                               if f.get('file') and f.get('state') in ('Active', None)})
                dests = []
                fl = p.find('files')
                pmembers = []
                if fl is not None:
                    for fe in fl:
                        src = norm(fe.get('source'))
                        if fe.tag in ('file', 'folder') and names:
                            pmembers += _plugin_members(src, fe.tag, names, prefix)
                        d = fe.get('destination')
                        if fe.tag == 'file':
                            # missing destination = same path as source; empty = data root
                            d = src if d is None else (norm(d) or src.split('/')[-1])
                            if len(sample) < 40:
                                sample.append(norm(d))
                                sz = nsizes.get(norm(prefix + src))
                                if sz is not None:
                                    fsz[norm(d)] = sz
                        else:
                            d = src if d is None else norm(d)
                            if names and len(sample) < 40:
                                got = _expand_folder(src, d, names, prefix, None, 40 - len(sample))
                                sample.extend(got)
                                if nsizes:
                                    base = norm(prefix + src).rstrip('/') + '/'
                                    for tgt in got:
                                        rel = tgt[len(norm(d)) + 1:] if d and tgt.startswith(norm(d) + '/') else tgt
                                        sz = nsizes.get(base + rel)
                                        if sz is not None:
                                            fsz[tgt] = sz
                            files = _expand_folder(src, d, names, prefix) if names else []
                            if files:
                                dests.extend(files)
                                continue
                            if not d:
                                continue   # folder copied to the data root: can't check by name
                        dests.append(norm(d))
                from_masters = False
                if not deps and pmembers:
                    want.update(pmembers)
                    own = {m.split('/')[-1] for m in pmembers}
                    deps = sorted({x for m in pmembers for x in masters.get(m, [])
                                   if x.lower() not in BASE_PLUGINS and x.lower() not in own})
                    from_masters = bool(deps)
                if from_masters:
                    # The installer declares no condition: the requirements are just the masters of the
                    # option's plugin. That makes it a patch only when it looks like one: called a patch,
                    # or named after the other mod (Lux - Clockwork.esp needs Clockwork.esp). A master
                    # from the mod's own family or shipped in this archive never counts.
                    names_here = ' '.join([st.get('name') or '', gname, pname] + [m.split('/')[-1] for m in pmembers])
                    outside = [d for d in deps if d.lower() not in shipped and not same_family(module, d, '')]
                    here = re.sub(r'[^a-z0-9]', '', names_here.lower())
                    words_here = set(_words(names_here))
                    named = any((len(family_base(d)) >= 4 and family_base(d) in here) or _named_after(d, words_here)
                                for d in outside)
                    # "patch" in the option's or its plugin's own name; a group called "Icon Color Patch"
                    # full of UI themes with no plugin of their own doesn't count
                    patchy = bool(PATCHY.search(' '.join([pname] + [m.split('/')[-1] for m in pmembers])))
                    # no outside master but called a patch: kept as a row (shown as unclear / own extra,
                    # never "Needs patch"), e.g. a patch for a mod with no plugin of its own
                    patch = bool(named or patchy) if outside else patchy
                else:
                    patch = bool(deps or PATCHY.search(gname) or PATCHY.search(pname))
                desc = ' '.join((p.findtext('description') or '').split())[:600]
                img = p.find('image')
                gentry['choices'].append({'option': pname, 'desc': desc,
                                          'image': norm(img.get('path')) if img is not None else '',
                                          'files': sample, 'sizes': fsz, 'deps': deps, 'patch': patch})
                if patch:
                    options.append({'step': st.get('name') or '', 'group': gname, 'gtype': gtype,
                                    'option': pname, 'deps': deps, 'dests': dests,
                                    'hidden_step': hidden, 'desc': desc})
    return {'module': module, 'options': options, 'groups': groups, 'want_masters': sorted(want)}
```

</details>

**`Scanner.scan`**: Asks every installer you own again: with the mods you have now, is there a patch in here you need? [Lines 1492 to 1676](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L1492-L1676)

<details><summary>Show all 185 lines</summary>

```python
def scan(self, ctx):
    ign = self.store.ignores()
    rows, problems = [], []
    walked0, n_meta = self.walked, 0
    self.fomods = {}          # every enabled mod installed through a FOMOD: mod -> archive
    self.prefs = {}           # mod -> list of preference groups
    self._ctx = ctx
    todo_mods = [m for m in ctx.mods if m in ctx.enabled_mods and not m.endswith('_separator')]
    self.progress = (0, len(todo_mods), tr('Reading mods'), '')
    for k, mod in enumerate(todo_mods):
        self.progress = (k, len(todo_mods), tr('Reading mods'), mod)
        mdir = os.path.join(ctx.mods_path, mod)
        meta = read_meta(mdir)
        n_meta += 1
        arch = self._archive_for(ctx, meta)
        options = []
        res = {}
        if arch:
            res = self.index_archive(arch)
            if res.get('error'):
                problems.append((mod, os.path.basename(arch), res['error']))
            else:
                options = list(res.get('options', []))
                if res.get('fomod', bool(res.get('module') or res.get('options'))):
                    self.fomods[mod] = arch
        if meta['choices'] or mod in self.records:
            self.fomods.setdefault(mod, arch)
        ch = meta['choices']
        if mod in self.records:               # saved this session, meta.ini may not be written yet
            ch = parse_record(self.records[mod])
        fp = ch if ch and ch.get('source') in TRUSTED_SOURCES else None   # trusted record
        if res.get('groups'):
            self.prefs[mod] = self._prefs_for(ctx, mod, res['groups'], fp)
        if not options:
            continue
        files = None
        installed = {}
        for o in options:
            k = (o['group'].lower(), o['option'].lower())
            if fp and k in fp['selected']:
                installed[k] = True
                continue
            if fp and k[0] in fp.get('groups', ()) and k[0] not in fp.get('unsure', ()):
                installed[k] = False   # the record says what you picked in this group: trust it, not
                continue               # files another option happens to share
            if files is None:
                files = self._files(ctx.mods_path, mod)
            d = [x for x in o.get('dests', []) if x]
            installed[k] = bool(d) and all(
                x in files or 'keyworditemdistributor/' + x.split('/')[-1] in files for x in d)
        groups_done = {k[0] for k, v in installed.items() if v}
        if fp:      # options that aren't patches (Core Files…) aren't in `options`: the record knows them
            groups_done |= {g for g, _o in fp['selected']}
        # plugins that nearly every option needs (e.g. Lux.esp for the Lux patch hub) are the
        # installer's own requirements, not the mod a patch is *for*
        from collections import Counter
        gmap = ({(g.get('step', '').lower(), g['group'].lower()): g for g in (res.get('groups') or [])}
                if arch and isinstance(res, dict) else {})
        freq = Counter(d.strip().lower() for o in options for d in set(o['deps']))
        baseline = {d for d, c in freq.items() if len(options) >= 4 and c >= 0.6 * len(options)}
        # plugins this installer ships itself (any option): needing one never makes a patch
        shipped = {x.split('/')[-1].lower() for oo in options for x in oo.get('dests', [])
                   if x and x.lower().endswith(PLUGIN_EXTS) and '/' not in x.strip('/')}
        depcount = Counter(d.strip().lower() for oo in options for d in set(oo['deps']))
        shippers = {}
        for oo in options:
            for x in oo.get('dests', []):
                if x and x.lower().endswith(PLUGIN_EXTS) and '/' not in x.strip('/'):
                    shippers.setdefault(x.split('/')[-1].lower(), set()).update(
                        d.strip().lower() for d in oo['deps'])
        mine = []
        for o in options:
            o['deps'] = [d.strip() for d in o['deps'] if d.strip()]   # some installers add stray spaces
            k = (o['group'].lower(), o['option'].lower())
            row = {'installer': mod, 'archive': arch, 'step': o['step'], 'group': o['group'],
                   'option': o['option'], 'deps': o['deps'], 'hidden_step': o.get('hidden_step', False),
                   'triggers': [], 'reason': '', 'gtype': o.get('gtype', ''),
                   'dests': o.get('dests', []), 'desc': o.get('desc', ''),
                   'picked': [oo['option'] for oo in options
                              if oo['group'].lower() == k[0] and oo is not o
                              and installed.get((oo['group'].lower(), oo['option'].lower()))]}
            igm = next((r for m, opt, r in ign if m == mod.lower() and opt in (k[1], '*', k[0])), None)
            own = {p for p, m in ctx.origin.items() if m == mod} | shipped
            outside = [d for d in o['deps'] if d.lower() not in own and d.lower() not in baseline
                       and not same_family(mod, d, ctx.origin.get(d.lower()))]
            g = gmap.get(((o.get('step') or '').lower(), k[0]))
            look = is_look_choice(o.get('gtype'), o['option'], o.get('dests', []),
                                  g['choices'] if g else [], f"{o.get('step', '')} {o['group']}")
            row['triggers'] = sorted({ctx.origin.get(d.lower()) or
                                      (tr('Base game / Creation Club') if is_always_active(d) or d.lower()
                                       in ctx.game_data else d)
                                      for d in outside}) if outside else []
            if igm is not None:
                row['status'], row['reason'] = STATUS_IGNORED, igm
            elif installed[k]:
                row['status'] = STATUS_DONE
                miss = [d for d in outside if not ctx.is_active(d) and not is_always_active(d)]
                # Installers often list "use the other patch if you have X" conditions next to the real
                # target, so one missing name isn't proof. Count it only when the patch's own plugin needs it
                # as a master (that one really breaks), or when none of its targets are active.
                if miss and any(ctx.is_active(d) for d in outside):      # some of its mods are here
                    need_m = set()
                    for dst in o.get('dests', []):
                        if dst.lower().endswith(PLUGIN_EXTS):
                            fp = os.path.join(mdir, *dst.split('/'))
                            try:
                                need_m |= {m_.lower() for m_ in plugin_masters(fp)} if os.path.isfile(fp) else set()
                            except Exception:
                                pass
                    miss = [d for d in miss if d.lower() in need_m]
                if miss and not look:
                    row['status'] = STATUS_UNNEEDED  # ticked, but the mod it patches is gone or disabled
                    row['missing'] = miss
                    row['reason'] = (tr("Installed, but you don't have {miss} active, so you can untick it (reinstall).", miss=", ".join(miss)))
            elif look:
                row['status'] = STATUS_CHOICE        # swaps a look (e.g. an outfit from another mod)
            elif outside and STANDALONE.search(o.get('desc', '')):
                row['status'] = STATUS_CHOICE        # a standalone variant made for another mod, not a patch
                row['reason'] = (tr('A standalone version made for ') + ', '.join(row['triggers'] or outside)
                                 + tr(', not a patch. Tick it if you want it.'))
            elif addon_to(o, shipped, depcount, shippers):
                row['status'] = STATUS_CHOICE        # a tweak on top of another patch from this installer
                row['reason'] = (tr('An optional add-on to {addon_to} (another patch from this installer). Tick it only if you want what it '
                                    'describes.', addon_to=", ".join(addon_to(o, shipped, depcount, shippers))))
            elif not o['deps'] and is_setting(o['option'], o.get('desc', ''), o.get('dests', [])):
                row['status'] = STATUS_SETTING
                row['reason'] = tr('Changes how the mod itself works, not a patch for another mod. Your choice.')
            elif not o['deps'] or not outside:
                row['status'] = STATUS_INFO          # no condition, or only the mod's own plugins
                if o['deps'] and MANUAL.search(o.get('desc', '')):
                    row['reason'] = (tr('Can\'t be detected: the mod it\'s for has no plugin. '
                                        'Tick it yourself if you have that mod.'))
                elif o['deps']:
                    row['reason'] = (tr("Only needs {mod}'s own plugins ({deps}): an optional extra, not a patch for another mod.", mod=mod, deps=", ".join(o["deps"])))
            elif all(ctx.is_active(d) for d in o['deps']):
                single = o.get('gtype') in ('SelectExactlyOne', 'SelectAtMostOne')
                only_base = all(is_always_active(d) for d in outside)
                if single and k[0] in groups_done:
                    row['status'] = STATUS_ALT
                elif single and only_base:
                    row['status'] = STATUS_CHOICE    # a pick-one style choice, not a patch
                elif caution(o.get('desc', '')):
                    row['status'] = STATUS_INFO      # the author says it's old / only for some setups
                    row['reason'] = tr('The installer says: "{caution}" Tick it only if that fits you.', caution=caution(o.get("desc", "")))
                else:
                    row['status'] = STATUS_TODO
            else:
                row['status'] = STATUS_WAIT
                row['missing'] = [d for d in o['deps'] if not ctx.is_active(d)]
            row['_outside'] = sorted({d.lower() for d in outside})
            row['auto_status'] = row['status']
            ovr = self.store.overrides().get(override_key(mod, o['group'], o['option']))
            if ovr:
                row['override'] = ovr
                name = TAG_NAMES.get(ovr, ovr)
                if ovr in PATCH_TAGS:
                    if row['status'] in (STATUS_INFO, STATUS_CHOICE, STATUS_SETTING, STATUS_ALT):
                        row['status'], row['reason'] = STATUS_TODO, tr('You marked this as a patch you need.')
                elif row['status'] not in (STATUS_IGNORED,):
                    if row['status'] == STATUS_DONE and ovr == 'unneeded':
                        row['status'] = STATUS_UNNEEDED
                    elif row['status'] != STATUS_DONE:
                        row['status'] = tag_status(ovr)
                    row['reason'] = tr('You tagged this "{name}".', name=name)
            rows.append(row)
            mine.append(row)
        covered_by(mine)
        covered_by_everything(mine, ch, res.get('xml'), res.get('groups'), self._files(ctx.mods_path, mod), mdir,
                              lambda p: 'Active' if ctx.is_active(p) else
                              'Inactive' if p.strip().lower() in ctx.plugins else 'Missing')
        for r in mine:
            if r.get('covered_how'):
                r['auto_status'] = r['status']
    self.save_if_dirty()
    act('read', ctx.mods_path, f'Scan: read {n_meta} meta.ini files; file lists of {self.walked - walked0} '
                               f'mods re-read (others remembered); {len(self.fomods)} FOMOD mods')
    io_seen('read', ctx.downloads_path)
    # same option name repeated in several groups (e.g. per-NPC pages): keep one row
    seen, out = set(), []
    for r in rows:
        k = (r['installer'], r['option'].lower(), r['status'])
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out, problems
```

</details>

Not out yet: `named_mod`, `FOR_ANOTHER`. The code shows up here with the next update.

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py)

</details>

The parts in `fomodpage.py` aren't out yet. They show up here with the next update.

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
