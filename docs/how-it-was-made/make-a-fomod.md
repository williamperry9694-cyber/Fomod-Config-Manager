# How it was made: Make a FOMOD (experimental)

<!-- navigator -->

| ← [Patch-only changes, with undo](patch-only-changes.md) | [All features](README.md) · [Main timeline](TIMELINE.md) | [Preferences](preferences.md) → |
|:---|:---:|---:|

**On this page:** [The idea](#the-idea) · [Its own page](#its-own-page) · [From mod to installer](#from-mod-to-installer) · [What the zip looks like](#what-the-zip-looks-like) · [Mistakes it catches](#mistakes-it-catches) · [Being careful with other people's work](#being-careful-with-other-peoples-work) · [Why it's experimental](#why-its-experimental) · [In the code](#in-the-code) · [Timeline](#timeline) · [What isn't certain](#what-isnt-certain)

<details><summary>Go to another feature</summary>

- **Installing mods:** [The installer](installer.md) · [Missing a mod? It tells you which one](missing-mod.md) · [FOMODs](fomods-tab.md) · [Unavailable](unavailable.md) · [Patch-only changes, with undo](patch-only-changes.md) · **Make a FOMOD (experimental)** (you are here)
- **Settings and files:** [Preferences](preferences.md) · [Config files](config-files.md) · [Built-in config editor](config-editor.md) · [Paths: every folder in one place](paths.md)
- **Checking and fixing:** [Mod checks](mod-checks.md) · [Load order](load-order.md) · [Updates](updates.md) · [Only what changed](updating.md) · [Wrong tags and reports](wrong-tags.md) · [Storage: nothing hidden](storage.md) · [Form converter (experimental)](../form-converter.md)
- **The window and MO2:** [Mods: your whole list](mods-page.md) · [Managing mods](managing-mods.md) · [Tags](tags.md) · [Categories](categories.md) · [Badges, filter and the F button](badges.md) · [The window: columns, tooltips and settings](window.md) · [Doesn't slow MO2 down](speed.md)

</details>

<!-- /navigator -->

**In short:** the installer, turned into an editor, that writes a standard FOMOD anyone can open.

## The idea

IAmJustANeromalHuman asked for a way to make your own FOMODs. Normally that means writing XML, or using a tool with forms that look nothing like the result. The installer window was already there, so the editor uses the same layout: pages with dots, groups, options, pictures. What you see is what players get.

## Its own page

It started as two lines in the right-click menu of a mod. The second one, "from another mod", had nothing to do with the mod you clicked, and opened a small box with every mod in one long list.

Now the FOMOD maker is a page. The projects you're working on are on top, with the date you last saved them, and all your mods are below. **Make a FOMOD from this mod** is still in the right-click menu, because there it does fit.

## From mod to installer

1. **Start with everything in "Always installed".** An empty project is already a working installer, and you take out what should be optional.
2. **Drag files onto options.** Each option remembers a list of files.
3. **Needs** makes an option a patch: it's recommended if the player has that plugin.
4. **Preview installer** opens the project in the real installer. It isn't an imitation: the project is turned into a real installer script first, and that's what's opened.
5. **Pack into downloads** writes the zip.

![The editor, the script it writes, and the zip](../images/making/fomod-to-zip.png)

*Mock-up. A made-up mod, with the script shortened.*

## What the zip looks like

```
fomod\ModuleConfig.xml              the pages, groups and options
fomod\info.xml                      name, author, version
fomod\images\                       your pictures
00 Always installed\                files everyone gets
01 Options\01 Choose\01 Red\        files of one option
```

Every option gets its own numbered folder, so you can still read the zip by hand. Only standard FOMOD features are used, so it also works in Mod Organizer's own installer and in Vortex.

## Mistakes it catches

- options that install nothing
- two options with the same name in one group
- two plugins that would end up as the same file. Skyrim only loads plugins from the top of the Data folder, so a plugin from a subfolder is put there

The [step-by-step picture guide](../images/make-a-fomod.png) shows the real editor, from start to finished zip.

## Being careful with other people's work

Your installed mod is never changed, because the zip is made from copies. If the mod came from Nexus, you're reminded to share only your own work, or with permission.

## Why it's experimental

It writes simple installers well. It doesn't write everything the format can do, like pages that only show after a certain choice.

<!-- code -->

## In the code

The parts that do the work. The links open the exact lines on GitHub. The same notes are in the code, above each part.

| Section | Code | What happens there |
|---|---|---|
| [From mod to installer](#from-mod-to-installer) | [`module_xml`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/creator.py#L76-L127)<br><sub>creator.py</sub> | Turns your project into a standard installer script, the same kind other mods have. |
|  | [`pack`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/creator.py#L168-L188)<br><sub>creator.py</sub> | Writes the zip from copies. Your installed mod isn't changed. |
|  | [`CreatorDialog.preview`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/creator.py#L1009-L1033)<br><sub>creator.py</sub> | Opens your project in the real installer, so you see exactly what players get. |
| [What the zip looks like](#what-the-zip-looks-like) | [`layout`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/creator.py#L55-L67)<br><sub>creator.py</sub> | Gives every option its own numbered folder in the zip. |
| [Mistakes it catches](#mistakes-it-catches) | [`problems`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/creator.py#L139-L163)<br><sub>creator.py</sub> | Looks for mistakes before packing, like an option that installs nothing. |
| [Being careful with other people's work](#being-careful-with-other-peoples-work) | [`CreatorDialog.nexus_info`](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/creator.py#L276-L282)<br><sub>creator.py</sub> | Where the mod came from. If that's Nexus, the editor reminds you about permission. |

<!-- /code -->

<!-- timeline -->

## Timeline

2 changes, oldest first. A time with a link opens the code of that build on GitHub. Builds marked "not out yet" come with the next update.

| When | | Version | What changed | Why |
|---|---|---|---|---|
| [Dec&nbsp;22,&nbsp;21:06](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/commit/0fc27d5?short_path=b601db9#diff-b601db9fd772907de3bd96ab8257b53fc5b6f8a9a33d146097122a718c17c9c7) | 🟢&nbsp;New | [2.1](TIMELINE.md#21-getting-the-tags-right) | An editor laid out like the installer, with preview and packing | Asked for by IAmJustANeromalHuman |
| Dec&nbsp;25,&nbsp;14:25 <sub>not&nbsp;out&nbsp;yet</sub> | 🔵&nbsp;Better | [next](TIMELINE.md#next-version) | The FOMOD maker has its own page, with your saved projects on top | It was in the right-click menu of a mod it had nothing to do with |

<!-- /timeline -->

## What isn't certain

- It has been tried with a small number of made-up and real mods, not with every kind.
- The zip follows the standard format, but it wasn't tested in every version of every mod manager.
- It can't judge whether you may share someone's files.

**What it's meant to do:** Let anyone build a normal installer without writing XML.

**What to expect:** Simple installers with pages, options and plugin conditions should work. Install your own zip once to check it before you share it.

---

<!-- code parts -->

**Code:** click a file to see the parts of it that make this work. This is the real code of the version that's out now.

<details><summary><code>creator.py</code> (6 parts)</summary>

**`layout`**: Gives every option its own numbered folder in the zip. [Lines 55 to 67](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/creator.py#L55-L67)

```python
def layout(proj):
    """Where every file goes inside the archive: [(archive path, mod-relative file)], plus folder of each option."""
    out, folders = [], {}
    for rel in proj['required']:
        out.append((f'00 Always installed/{_dest(rel)}', rel))
    for pi, pg in enumerate(proj['pages']):
        for gi, g in enumerate(pg['groups']):
            for oi, o in enumerate(g['options']):
                folder = f'{pi + 1:02d} {safe(pg["name"], 30)}/{gi + 1:02d} {safe(g["name"], 30)}/{oi + 1:02d} {safe(o["name"], 40)}'
                folders[(pi, gi, oi)] = folder
                for rel in o['files']:
                    out.append((f'{folder}/{_dest(rel)}', rel))
    return out, folders
```

**`module_xml`**: Turns your project into a standard installer script, the same kind other mods have. [Lines 76 to 127](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/creator.py#L76-L127)

```python
def module_xml(proj):
    _, folders = layout(proj)
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:noNamespaceSchemaLocation="http://qconsulting.ca/fo3/ModConfig5.0.xsd">',
         f'  <moduleName>{_x(proj["name"])}</moduleName>']
    if proj.get('image'):
        L.append(f'  <moduleImage path={_qa(image_name(proj["image"]).replace("/", chr(92)))} />')
    if proj['required']:
        L += ['  <requiredInstallFiles>', '    <folder source="00 Always installed" destination="" />',
              '  </requiredInstallFiles>']
    pages = [pg for pg in proj['pages'] if any(g['options'] for g in pg['groups'])]
    if pages:
        L.append('  <installSteps order="Explicit">')
        for pi, pg in enumerate(proj['pages']):
            if pg not in pages:
                continue
            L.append(f'    <installStep name={_qa(pg["name"])}>')
            L.append('      <optionalFileGroups order="Explicit">')
            for gi, g in enumerate(pg['groups']):
                if not g['options']:
                    continue
                L.append(f'        <group name={_qa(g["name"])} type={_qa(g["type"])}>')
                L.append('          <plugins order="Explicit">')
                for oi, o in enumerate(g['options']):
                    L.append(f'            <plugin name={_qa(o["name"])}>')
                    L.append(f'              <description>{_x(o.get("desc", ""))}</description>')
                    if o.get('image'):
                        L.append(f'              <image path={_qa(image_name(o["image"]).replace("/", chr(92)))} />')
                    if o['files']:
                        src = folders[(pi, gi, oi)].replace('/', '\\')
                        L += ['              <files>', f'                <folder source={_qa(src)} destination="" priority="0" />',
                              '              </files>']
                    L.append('              <typeDescriptor>')
                    needs = o.get('needs') or []
                    if needs:
                        L += ['                <dependencyType>',
                              f'                  <defaultType name="{"NotUsable" if o.get("strict", True) else "Optional"}" />',
                              '                  <patterns>', '                    <pattern>',
                              '                      <dependencies operator="And">']
                        L += [f'                        <fileDependency file={_qa(n)} state="Active" />' for n in needs]
                        L += ['                      </dependencies>',
                              f'                      <type name="{o.get("default", "Optional") if o.get("default") != "Optional" else "Recommended"}" />',
                              '                    </pattern>', '                  </patterns>', '                </dependencyType>']
                    else:
                        L.append(f'                <type name="{o.get("default", "Optional")}" />')
                    L += ['              </typeDescriptor>', '            </plugin>']
                L += ['          </plugins>', '        </group>']
            L += ['      </optionalFileGroups>', '    </installStep>']
        L.append('  </installSteps>')
    L.append('</config>')
    return '\n'.join(L) + '\n'
```

**`problems`**: Looks for mistakes before packing, like an option that installs nothing. [Lines 139 to 163](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/creator.py#L139-L163)

```python
def problems(proj):
    out = []
    for pg in proj['pages']:
        for g in pg['groups']:
            if g['type'] in ('SelectExactlyOne', 'SelectAtLeastOne') and g['options'] and \
                    not any(o.get('default') in ('Recommended', 'Required') for o in g['options']) and \
                    not any(o.get('needs') for o in g['options']):
                pass                                        # fine: the installer ticks the first one
            for o in g['options']:
                if not o['files'] and g['type'] != 'SelectAll':
                    out.append(tr('"{name} → {name2} → {name3}" installs no files', name=pg["name"], name2=g["name"], name3=o["name"]))
            names = [o['name'].lower() for o in g['options']]
            if len(names) != len(set(names)):
                out.append(tr('"{name} → {name2}" has two options with the same name', name=pg["name"], name2=g["name"]))
    boxes = [proj['required']] + [o['files'] for pg in proj['pages'] for g in pg['groups'] for o in g['options']]
    for box in boxes:
        tops = {}
        for f in box:
            tops.setdefault(_dest(f).lower(), []).append(f)
        for k, fs in tops.items():
            if len(fs) > 1 and k.endswith(('.esp', '.esm', '.esl')):
                out.append(tr('{fs} would all install as {dest} at the top of the mod', fs=", ".join(fs), dest=_dest(fs[0])))
    if not proj['required'] and not any(o['files'] for pg in proj['pages'] for g in pg['groups'] for o in g['options']):
        out.append(tr('Nothing is installed: add files to "Always installed" or to an option'))
    return out
```

**`pack`**: Writes the zip from copies. Your installed mod isn't changed. [Lines 168 to 188](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/creator.py#L168-L188)

```python
def pack(proj, mod_dir, out_path):
    """Write the archive. Returns the number of files."""
    files, _ = layout(proj)
    tmp = out_path + '.part'
    n = 0
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        z.writestr('fomod/ModuleConfig.xml', module_xml(proj))
        z.writestr('fomod/info.xml', info_xml(proj))
        imgs = {proj.get('image')} | {o.get('image') for pg in proj['pages'] for g in pg['groups'] for o in g['options']}
        for img in sorted(i for i in imgs if i):
            src = img if os.path.isabs(img) else os.path.join(mod_dir, *img.split('/'))
            if os.path.isfile(src):
                z.write(src, image_name(img))
        for arc, rel in files:
            src = os.path.join(mod_dir, *rel.split('/'))
            if os.path.isfile(src):
                z.write(src, arc)
                n += 1
    os.replace(tmp, out_path)
    engine.act('write', out_path, f'Packed a FOMOD ({n} files)')
    return n
```

**`CreatorDialog.nexus_info`**: Where the mod came from. If that's Nexus, the editor reminds you about permission. [Lines 276 to 282](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/creator.py#L276-L282)

```python
def nexus_info(self):
    g = engine.read_meta(self.mod_dir).get('general', {})
    try:
        mid = int(str(g.get('modid', '0')).strip().strip('"') or 0)
    except ValueError:
        mid = 0
    return mid, (g.get('url') or '').strip().strip('"')
```

**`CreatorDialog.preview`**: Opens your project in the real installer, so you see exactly what players get. [Lines 1009 to 1033](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/creator.py#L1009-L1033)

```python
def preview(self):
    from .installer import InstallerDialog, make_env
    try:
        module = fm.parse(module_xml(self.proj).encode('utf-8'))
    except ValueError as e:
        self._failed = (tr('Preview failed'), str(e))
        QMessageBox.warning(self, tr('Preview'), str(e))
        return
    self._failed = None
    names, imgs = self._archive_names()
    session = fm.Session(module, make_env(self.org))
    pl = self.org.pluginList()

    def origin(d):
        try:
            return pl.origin(d.strip())
        except Exception:
            return ''
    ctx = {'origin': origin, 'name': self.proj['name'], 'names': names, 'prefix': '', 'images': imgs,
           'baseline': {}, 'ignored': lambda o, g: False, 'conflicts': lambda targets: [], 'reinstall': False,
           'prev_source': '', 'auto': [], 'known_deps': {}, 'preview': True}
    dlg = InstallerDialog(self, module, session, {'version': self.proj.get('version'),
                                                  'author': self.proj.get('author')}, ctx)
    dlg.setWindowTitle(tr('Preview — ') + dlg.windowTitle())
    dlg.exec()
```

[Open the whole file on GitHub](https://github.com/williamperry9694-cyber/Fomod-Config-Manager/blob/1aa8af9db9ef0b2b8cbb453df6b1a85dc03da165/fomod_config_manager/creator.py)

</details>

<!-- /code parts -->

[← All features](README.md) · [Main page](../../README.md)
