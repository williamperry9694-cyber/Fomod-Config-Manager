# How it was made: Mod checks

<!-- navigator -->

| ← [Paths: every folder in one place](paths.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Load order](load-order.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [The four checks](#the-four-checks) · [Details](#details) · [Limits](#limits) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs tab and All patch options](fomods-tab.md) · [Patch-only changes, with undo](patch-only-changes.md) · [Make a FOMOD (experimental)](make-a-fomod.md)
- **Settings and files:** [Preferences](preferences.md) · [Config files and Current projects](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** **Mod checks** (you are here) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** four checks right after each install, for mistakes that otherwise show up as a crash, or as a mod that does nothing.

## The idea

You install ten mods, start the game, and it crashes. Which one was it? The answer is usually in the files already, so it can be checked while you still remember what you installed.

Each check had to be something the files can **prove**. "This might be a problem" would only teach people to ignore the list.

![The Mod checks tab, with no problems found](../images/mod-checks.png)

## The four checks

**Missing masters.** Every plugin starts with a list of the files it needs. That list is read and compared with your plugins. One missing file can crash the game at launch.

**SKSE DLLs for another game version.** A DLL for SKSE can say which game versions it's for. That's stored in a small block of data inside the file. The plugin finds the block and reads it, **without running the DLL**:

- works with any version (Address Library): fine
- made for a list of versions: is yours on it?
- no such block: an old-style DLL that newer versions may refuse

![Three DLLs: any version, made for another version, and old-style](../images/making/check-dll.png)

*Mock-up. The three DLLs are made up. The real block is raw data, written out here so you can read it.*

**KID files in the wrong folder.** KID 5 only reads files in the `KeywordItemDistributor` folder. Anywhere else, the file does nothing, and nothing tells you. The **Fix** button moves it. If a different file with that name is already there, that one is kept under another name.

![The KID file moves from the mod's main folder into KeywordItemDistributor](../images/making/check-kid.png)

*Mock-up. The mod is made up. The folder name is the real one.*

**Installers that can't be read.** Then that mod's patches can't be checked, and you should know that.

## Details

- **Reading and judging are separate.** Reading a mod's files is the slow part, so that's remembered. Judging runs again whenever your plugin list changes.
- **Passed checks are shown too,** so you can see that a mod was checked, and not skipped.
- **A missing master is given a name:** the check uses [the same lookup](missing-mod.md) as the installer.

## Limits

It can't find a mod that's broken in itself, or two mods that don't get along. For load order, use LOOT.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [The four checks](#the-four-checks) | [`plugin_masters`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L1256-L1261)<br><sub>engine.py</sub> | Every plugin starts with a list of the files it needs. This reads just that part. |
|  | [`skse_plugin_info`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L1284-L1329)<br><sub>engine.py</sub> | A DLL says which game versions it's for in a small block of data. It's read as a file, the DLL never runs. |
|  | [`dll_verdict`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L1334-L1343)<br><sub>engine.py</sub> | Compares that block with your game version: fine, made for another one, or too old to say. |
|  | [`move_kid_file`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L1961-L1990)<br><sub>engine.py</sub> | KID only reads its own folder. This moves the file there, and keeps one that's in the way under another name. |
| [Details](#details) | [`PatchWatchDialog._find_missing`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L4059-L4062)<br><sub>\_\_init\_\_.py</sub> | Gives a missing file a name: which mod it's from, and where to get it. |
|  | [`check_mod_facts`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L1859-L1880)<br><sub>engine.py</sub> | The slow half of a check: read the files. The result is remembered. |
|  | [`check_rows_from_facts`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L1885-L1923)<br><sub>engine.py</sub> | The quick half: judge what was read. It runs again whenever your plugin list changes. |

<!-- /code -->

<!-- timeline -->

## Timeline

2 changes, oldest first. A time with a link opens the code of that build on GitHub.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| Dec&nbsp;22,&nbsp;14:25 | 🟢&nbsp;New | [1.1](TIMELINE.md#11-more-than-patches) | Missing masters, DLL version, KID folder, and installers that can't be read | These mistakes only show up when the game crashes, or not at all |
| [Dec&nbsp;23,&nbsp;10:35](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/b7945cf?short_path=b335630#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) | 🟠&nbsp;Fix | [2.2](TIMELINE.md#22-your-edits-and-mod-organizers-own-window) | A KID file you fixed no longer comes back as a problem. The Fix button says what it changed | The check used what it remembered from before the fix |

<!-- /timeline -->

## What isn't certain

- Passing all four checks doesn't mean a mod works. They only cover these four mistakes.
- The DLL check reads what the DLL *says* about itself. An author can have filled that in wrong.
- It was made for Skyrim Special Edition. Other games are untested.

**What it's meant to do:** Catch a few common mistakes while you still remember what you installed.

**What to expect:** A problem it reports is worth fixing before you play. "No problems found" means none of these four were found, not that nothing is wrong.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>__init__.py</code> (1 part)</summary>

**`PatchWatchDialog._find_missing`**: Gives a missing file a name: which mod it's from, and where to get it. [Lines 4059 to 4062](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py#L4059-L4062)

```python
def _find_missing(self):
    from .installer import open_find
    for d in (self._kr() or {}).get('miss', [])[:3]:
        open_find(d)
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/__init__.py)

</details>

<details><summary><code>engine.py</code> (6 parts)</summary>

**`plugin_masters`**: Every plugin starts with a list of the files it needs. This reads just that part. [Lines 1256 to 1261](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L1256-L1261)

```python
def plugin_masters(path):
    try:
        with open(path, 'rb') as f:
            return masters_from_bytes(f.read(24 + 65536))
    except Exception:
        return []
```

**`skse_plugin_info`**: A DLL says which game versions it's for in a small block of data. It's read as a file, the DLL never runs. [Lines 1284 to 1329](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L1284-L1329)

```python
def skse_plugin_info(path):
    """Read the SKSEPlugin_Version export of a DLL. Returns dict or None (not an SKSE plugin)."""
    try:
        with open(path, 'rb') as f:
            d = f.read()
        pe = struct.unpack_from('<I', d, 0x3C)[0]
        if d[pe:pe + 4] != b'PE\0\0':
            return None
        nsec = struct.unpack_from('<H', d, pe + 6)[0]
        optsize = struct.unpack_from('<H', d, pe + 20)[0]
        opt = pe + 24
        if struct.unpack_from('<H', d, opt)[0] != 0x20B:
            return None
        exp_rva = struct.unpack_from('<I', d, opt + 112)[0]
        secs = []
        for i in range(nsec):
            s = opt + optsize + i * 40
            vsize, va, rsize, rptr = struct.unpack_from('<IIII', d, s + 8)
            secs.append((va, max(vsize, rsize), rptr))

        def off(rva):
            for va, sz, rp in secs:
                if va <= rva < va + sz:
                    return rva - va + rp
            raise ValueError('rva')
        if not exp_rva:
            return {'legacy': True}
        e = off(exp_rva)
        nfun, nnames, afun, anames, aord = struct.unpack_from('<IIIII', d, e + 20)
        names = {}
        for i in range(nnames):
            nrva = struct.unpack_from('<I', d, off(anames) + 4 * i)[0]
            n = d[off(nrva):off(nrva) + 64].split(b'\0')[0].decode('ascii', 'replace')
            ordi = struct.unpack_from('<H', d, off(aord) + 2 * i)[0]
            names[n] = struct.unpack_from('<I', d, off(afun) + 4 * ordi)[0]
        if 'SKSEPlugin_Version' not in names:
            return {'legacy': 'SKSEPlugin_Query' in names} if 'SKSEPlugin_Load' in names else None
        b = off(names['SKSEPlugin_Version'])
        name = d[b + 8:b + 264].split(b'\0')[0].decode('utf-8', 'replace')
        vie, vi = struct.unpack_from('<II', d, b + 8 + 256 + 256 + 252)
        comp = [c for c in struct.unpack_from('<16I', d, b + 8 + 256 + 256 + 252 + 8) if c]
        rv = lambda v: f'{v >> 24 & 0xff}.{v >> 16 & 0xff}.{v >> 4 & 0xfff}'
        return {'legacy': False, 'name': name, 'indep': vi, 'indep_ex': vie,
                'compat': [rv(c) for c in comp]}
    except Exception:
        return None
```

**`dll_verdict`**: Compares that block with your game version: fine, made for another one, or too old to say. [Lines 1334 to 1343](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L1334-L1343)

```python
def dll_verdict(info, game_version):
    """'ok' / 'bad' / 'legacy' for a DLL against e.g. '1.6.1170'."""
    if info is None:
        return None
    if info.get('legacy'):
        return 'legacy'
    if info['indep'] & 0x3:          # Address Library (0x1) or signature scanning (0x2): any runtime
        return 'ok'
    gv = '.'.join(game_version.split('.')[:3])
    return 'ok' if gv in info['compat'] else 'bad'
```

**`check_mod_facts`**: The slow half of a check: read the files. The result is remembered. [Lines 1859 to 1880](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L1859-L1880)

```python
def check_mod_facts(ctx, mod):
    """(slow part) Read what the checks need from one mod's folder: plugins + masters, DLL verdicts, KID files."""
    base = os.path.join(ctx.mods_path, mod)
    facts = {'plugins': {}, 'kid_bad': [], 'kid_ok': 0, 'dll': []}
    for r, ds, fs in os.walk(base):
        rel = norm(os.path.relpath(r, base))
        for f in fs:
            fl = f.lower()
            full = os.path.join(r, f)
            if fl.endswith('_kid.ini'):
                if 'keyworditemdistributor' not in rel.split('/'):
                    facts['kid_bad'].append(full)
                else:
                    facts['kid_ok'] += 1
            elif fl.endswith(PLUGIN_EXTS) and rel in ('', '.'):
                facts['plugins'][f] = [full, plugin_masters(full)]
            elif fl.endswith('.dll') and 'skse/plugins' in rel:
                info = skse_plugin_info(full)
                v = dll_verdict(info, ctx.game_version)
                any_ver = bool(info and info.get('indep', 0) & 0x3)
                facts['dll'].append([f, full, v, any_ver])
    return facts
```

**`check_rows_from_facts`**: The quick half: judge what was read. It runs again whenever your plugin list changes. [Lines 1885 to 1923](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L1885-L1923)

```python
def check_rows_from_facts(ctx, mod, facts, problems=()):
    """(fast part) Turn facts into check rows against the current plugin list."""
    rows = []
    known = ctx.plugins | {p.lower() for p in BASE_PLUGINS}
    mine = {f.lower() for f in facts['plugins']}
    for full in facts['kid_bad']:
        f = os.path.basename(full)
        rows.append(dict(mod=mod, kind='kid', ok=False, data=full, detail=tr('{f} is in the wrong folder', f=f),
                         todo=tr('Move it into KeywordItemDistributor\\ (Fix button)')))
    for f, (full, masters) in facts['plugins'].items():
        miss = [m for m in masters if m.lower() not in known and m.lower() not in mine and m.lower() not in BASE_PLUGINS]
        if miss:
            rows.append(dict(mod=mod, kind='master', ok=False, data=full, miss=miss, detail=tr('{f} needs {miss}', f=f, miss=", ".join(miss)),
                             todo=tr('Install the mod that provides {miss}, or disable {f}', miss=", ".join(miss), f=f)))
    dll_ok = []
    for f, full, v, any_ver in facts['dll']:
        if v == 'bad':
            rows.append(dict(mod=mod, kind='dll', ok=False, data=full, detail=tr('{f} is built for another game version', f=f),
                             todo=tr('Download the file for {game_version} from the mod page', game_version=ctx.game_version)))
        elif v == 'legacy':
            rows.append(dict(mod=mod, kind='dll', ok=False, data=full, detail=tr('{f} is an old-style SKSE plugin', f=f),
                             todo=tr('Look for a newer version of this mod')))
        else:
            dll_ok.append(f'{f}: {tr("any version (Address Library)") if any_ver else ctx.game_version}')
    kinds = {r['kind'] for r in rows}
    n_plug, n_kid = len(facts['plugins']), facts['kid_ok']
    if n_plug and 'master' not in kinds:
        rows.append(dict(mod=mod, kind='master', ok=True, data=None, todo='',
                         detail=tr('{n_plug} plugin{s}, all masters present', n_plug=n_plug, s="s" * (n_plug != 1))))
    if dll_ok and 'dll' not in kinds:
        rows.append(dict(mod=mod, kind='dll', ok=True, data=None, todo='', detail='; '.join(dll_ok)))
    if n_kid and 'kid' not in kinds:
        rows.append(dict(mod=mod, kind='kid', ok=True, data=None, todo='',
                         detail=tr('{n_kid} KID file{s} in the right folder', n_kid=n_kid, s="s" * (n_kid != 1))))
    for m, arch, err in problems:
        if m == mod:
            rows.append(dict(mod=mod, kind='installer', ok=False, data=None, detail=f'{arch}: {err}',
                             todo=tr('Install 7-Zip, then Rescan (or download the file again)')))
    return rows
```

**`move_kid_file`**: KID only reads its own folder. This moves the file there, and keeps one that's in the way under another name. [Lines 1961 to 1990](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py#L1961-L1990)

```python
def move_kid_file(path):
    """Move a misplaced _KID.ini into its mod's KeywordItemDistributor folder. Returns what was done:
    {'file', 'from', 'to', 'note'} with folders relative to the mod (from '' = the mod's main folder)."""
    root = folder = os.path.dirname(path)
    while not os.path.exists(os.path.join(root, 'meta.ini')):       # up to the mod's own folder
        parent = os.path.dirname(root)
        if parent == root:
            root = folder
            break
        root = parent
    name, dest, note = os.path.basename(path), os.path.join(root, 'KeywordItemDistributor'), ''
    target = os.path.join(dest, name)
    os.makedirs(dest, exist_ok=True)
    if os.path.exists(target):
        with open(path, 'rb') as f1, open(target, 'rb') as f2:
            same = f1.read() == f2.read()
        if same:
            os.remove(path)
            note = tr('the same file was already there, so the extra copy was removed')
        else:
            n = 1
            while os.path.exists(f'{target}.old{n}'):
                n += 1
            os.rename(target, f'{target}.old{n}')
            note = tr('the file already there was kept as {name}.old{n}', name=name, n=n)
    if os.path.exists(path):
        shutil.move(path, target)
    act('move', path, f'Moved into {dest} (KID 5 only reads that folder)' + (f'; {note}' if note else ''))
    rel = os.path.relpath(folder, root).replace('/', '\\')
    return {'file': name, 'from': '' if rel == '.' else rel, 'to': 'KeywordItemDistributor', 'note': note}
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/engine.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
