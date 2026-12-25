"""FOMOD creator: build a standard FOMOD installer from a mod you have installed.

Works like the installer, in edit mode: pages with dots, groups, options, pictures and descriptions.
Writes only the standard FOMOD format (fomod/ModuleConfig.xml + fomod/info.xml), so the archive opens in
any FOMOD installer (MO2's own, Vortex, or ours). The installed mod is never changed: packing builds a
new archive in your downloads folder.
"""
import html
import json
import os
import re
import zipfile
from xml.sax.saxutils import escape as _x, quoteattr as _qa

from PyQt6.QtCore import QEvent, QObject, Qt, QTimer
from PyQt6.QtGui import QBrush, QColor, QFont, QPixmap
from PyQt6.QtWidgets import (QAbstractItemView, QComboBox, QDialog, QFileDialog, QFormLayout, QFrame, QGridLayout,
                             QHBoxLayout, QInputDialog, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMessageBox,
                             QPushButton, QSplitter, QStackedWidget, QTextEdit, QTreeWidget, QTreeWidgetItem,
                             QVBoxLayout, QWidget)

from . import crashcatch, engine, sweep
from . import fomod as fm
from .lang import tr

GROUP_TYPES = [('SelectExactlyOne', tr('Pick one')), ('SelectAtMostOne', tr('Pick one or none')),
               ('SelectAtLeastOne', tr('Pick at least one')), ('SelectAny', tr('Pick any')),
               ('SelectAll', tr('All (always installed)'))]
GROUP_LABEL = dict(GROUP_TYPES)
DEFAULTS = [('Optional', tr('Not ticked')), ('Recommended', tr('Ticked (recommended)')), ('Required', tr('Always ticked'))]
IMG_EXTS = ('.png', '.jpg', '.jpeg', '.bmp', '.gif')
ROLE = Qt.ItemDataRole.UserRole
SKIP = ('meta.ini',)


def safe(s, n=60):
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '', str(s)).strip().rstrip('.')
    return (s or 'x')[:n]


def new_project(mod, files):
    return {'v': 1, 'mod': mod, 'name': mod, 'author': '', 'version': '1.0', 'website': '', 'description': '',
            'image': '', 'required': sorted(files), 'own_files': False,
            'pages': [{'name': 'Options', 'groups': [{'name': 'Choose', 'type': 'SelectExactlyOne', 'options': []}]}]}


# --------------------------------------------------------------------------- output
def _dest(rel):
    """Plugins only load at the top of Data, so a plugin from a subfolder is installed at the top."""
    return rel.split('/')[-1] if rel.lower().endswith(('.esp', '.esm', '.esl')) else rel


# NOTE: Gives every option its own numbered folder in the zip.
# More: docs/how-it-was-made/make-a-fomod.md#what-the-zip-looks-like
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


def image_name(path):
    return 'fomod/images/' + safe(os.path.basename(path), 80) if path else ''


# NOTE: Turns your project into a standard installer script, the same kind other mods have.
# More: docs/how-it-was-made/make-a-fomod.md#from-mod-to-installer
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


def info_xml(proj):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<fomod>\n'
            f'  <Name>{_x(proj["name"])}</Name>\n  <Author>{_x(proj.get("author", ""))}</Author>\n'
            f'  <Version>{_x(proj.get("version", ""))}</Version>\n  <Website>{_x(proj.get("website", ""))}</Website>\n'
            f'  <Description>{_x(proj.get("description", ""))}</Description>\n</fomod>\n')


# NOTE: Looks for mistakes before packing, like an option that installs nothing.
# More: docs/how-it-was-made/make-a-fomod.md#mistakes-it-catches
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


# NOTE: Writes the zip from copies. Your installed mod isn't changed.
# More: docs/how-it-was-made/make-a-fomod.md#from-mod-to-installer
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


# --------------------------------------------------------------------------- editor
class _DropTree(QTreeWidget):
    """The page tree: drop files from the file list onto an option (or a group: new option)."""

    def __init__(self, owner):
        super().__init__()
        self.owner = owner
        self.setAcceptDrops(True)
        self.setDragDropMode(QAbstractItemView.DragDropMode.DropOnly)

    def dragEnterEvent(self, e):
        e.acceptProposedAction() if e.source() is self.owner.files else e.ignore()

    def dragMoveEvent(self, e):
        e.acceptProposedAction() if e.source() is self.owner.files else e.ignore()

    def dropEvent(self, e):
        it = self.itemAt(e.position().toPoint())
        self.owner.drop_files(it)
        e.acceptProposedAction()


def project_path(tool, mod):
    """Where the project of a mod is saved"""
    return os.path.join(tool._data_dir, 'fomod projects', safe(mod, 120) + '.json')


class CreatorDialog(QDialog):
    def __init__(self, tool, mod, parent=None):
        super().__init__(parent)
        self.tool, self.mod = tool, mod
        self.org = tool._org
        self.mod_dir = os.path.join(self.org.modsPath(), mod)
        self.proj_path = project_path(tool, mod)
        self.all_files = self._scan_files()
        self.proj = self._load()
        self.page = 0
        self.dirty = False
        self._failed = None         # (kind, message) of the last thing that failed here, for a report
        self.setWindowTitle(tr('Make a FOMOD — {mod}', mod=mod))
        self.resize(1350, 820)
        self._build()
        self._fill_all()
        crashcatch.watch(self, tr('Make a FOMOD'))
        from .installer import wrap_tips
        wrap_tips(self)
        sweep.everywhere(self)

    # ---- data
    def _scan_files(self):
        out = []
        for r, ds, fs in os.walk(self.mod_dir):
            for f in fs:
                rel = os.path.relpath(os.path.join(r, f), self.mod_dir).replace('\\', '/')
                if rel.lower() in SKIP or rel.lower().startswith('fomod/') or rel.endswith('.mohidden'):
                    continue
                out.append(rel)
        return sorted(out, key=str.lower)

    def _load(self):
        try:
            with open(self.proj_path, encoding='utf-8') as f:
                p = json.load(f)
            have = set(self.all_files)
            p['required'] = [x for x in p['required'] if x in have]
            for pg in p['pages']:
                for g in pg['groups']:
                    for o in g['options']:
                        o['files'] = [x for x in o['files'] if x in have]
            engine.act('read', self.proj_path, 'Loaded FOMOD project')
            return p
        except Exception:
            p = new_project(self.mod, self.all_files)
            meta = engine.read_meta(self.mod_dir).get('general', {})
            v = (meta.get('version') or '').strip().strip('"')
            if v and v not in ('d', '0'):
                p['version'] = v[1:] if v[:1] == 'd' else v
            return p

    def save(self, quiet=False):
        os.makedirs(os.path.dirname(self.proj_path), exist_ok=True)
        with open(self.proj_path, 'w', encoding='utf-8') as f:
            json.dump(self.proj, f, indent=1, ensure_ascii=False)
        engine.act('write', self.proj_path, 'Saved FOMOD project')
        self.dirty = False
        if not quiet:
            self.status.setText(tr('Project saved. Close and come back any time: it picks up where you left off.'))

    def touch(self):
        self.dirty = True

    # NOTE: Where the mod came from. If that's Nexus, the editor reminds you about permission.
    # More: docs/how-it-was-made/make-a-fomod.md#being-careful-with-other-peoples-work
    def nexus_info(self):
        g = engine.read_meta(self.mod_dir).get('general', {})
        try:
            mid = int(str(g.get('modid', '0')).strip().strip('"') or 0)
        except ValueError:
            mid = 0
        return mid, (g.get('url') or '').strip().strip('"')

    # ---- UI
    def _build(self):
        L = QVBoxLayout(self)
        top = QGridLayout()
        self.e_name = QLineEdit(self.proj['name'])
        self.e_ver = QLineEdit(self.proj.get('version', ''))
        self.e_author = QLineEdit(self.proj.get('author', ''))
        self.e_web = QLineEdit(self.proj.get('website', ''))
        for e, key, tip in ((self.e_name, 'name', tr('The installer\'s title (moduleName) and the archive name')),
                            (self.e_ver, 'version', tr('Version shown in the installer and added to the archive name')),
                            (self.e_author, 'author', tr('Your name, shown in the installer')),
                            (self.e_web, 'website', tr('Your mod page, for example on Nexus (optional)'))):
            e.setToolTip(tip)
            e.textEdited.connect(lambda v, k=key: (self.proj.__setitem__(k, v.strip()), self.touch()))
        top.addWidget(QLabel(tr('Name')), 0, 0)
        top.addWidget(self.e_name, 0, 1)
        top.addWidget(QLabel(tr('Version')), 0, 2)
        top.addWidget(self.e_ver, 0, 3)
        top.addWidget(QLabel(tr('Author')), 0, 4)
        top.addWidget(self.e_author, 0, 5)
        top.addWidget(QLabel(tr('Website')), 0, 6)
        top.addWidget(self.e_web, 0, 7)
        self.head_img = QLabel()
        self.head_img.setFixedSize(96, 48)
        self.head_img.setFrameShape(QFrame.Shape.StyledPanel)
        self.head_img.setToolTip(tr('Header picture shown at the top of the installer'))
        top.addWidget(self.head_img, 0, 8)
        b = self._btn(tr('Header picture…'), tr('Pick the picture shown at the top of the installer'),
                      lambda: self._pick_image(None))
        top.addWidget(b, 0, 9)
        top.setColumnStretch(1, 3)
        top.setColumnStretch(7, 2)
        L.addLayout(top)

        # page dots + page controls
        pr = QHBoxLayout()
        pr.addWidget(QLabel(tr('<b>Pages:</b>')))
        dw = QWidget()
        self.dots = QHBoxLayout(dw)
        self.dots.setContentsMargins(0, 0, 0, 0)
        self.dots.setSpacing(3)
        self._dotw = dw
        pr.addWidget(dw)
        self.page_label = QLabel()
        pr.addWidget(self.page_label, 1)
        for text, tip, fn in ((tr('+ Page'), tr('Add a new installer page after this one'), self.add_page),
                              (tr('Rename page'), tr('Rename this page'), self.rename_page),
                              ('◀', tr('Move this page earlier'), lambda: self.move_page(-1)),
                              ('▶', tr('Move this page later'), lambda: self.move_page(1)),
                              (tr('Delete page'), tr('Delete this page (its files go back to "not shipped")'), self.del_page)):
            pr.addWidget(self._btn(text, tip, fn))
        L.addLayout(pr)

        sp = QSplitter(Qt.Orientation.Horizontal)
        # left: mod files
        lw = QWidget()
        ll = QVBoxLayout(lw)
        ll.setContentsMargins(0, 0, 0, 0)
        ll.addWidget(QLabel(tr('<b>Files in {mod}</b> — drag onto an option, or use the buttons', mod=html.escape(self.mod))))
        self.fsearch = QLineEdit()
        self.fsearch.setPlaceholderText(tr('Filter files…'))
        self.fsearch.setClearButtonEnabled(True)
        self.fsearch.textChanged.connect(lambda _: self._fill_files())
        ll.addWidget(self.fsearch)
        self.files = QTreeWidget()
        self.files.setHeaderLabels([tr('File'), tr('Goes to')])
        self.files.headerItem().setToolTip(0, tr('A file of the mod'))
        self.files.headerItem().setToolTip(1, tr('Always installed, the option(s) that install it, or not shipped'))
        self.files.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.files.setDragEnabled(True)
        self.files.setDragDropMode(QAbstractItemView.DragDropMode.DragOnly)
        self.files.setColumnWidth(0, 300)
        ll.addWidget(self.files, 1)
        fb = QHBoxLayout()
        fb.addWidget(self._btn(tr('→ Selected option'), tr('Add the selected files to the option selected in the page'),
                               lambda: self.drop_files(self.tree.currentItem())))
        fb.addWidget(self._btn(tr('Always install'), tr('Install the selected files whatever is picked'), self.to_required))
        fb.addWidget(self._btn(tr('Leave out'), tr('Don\'t ship the selected files at all'), self.leave_out))
        ll.addLayout(fb)
        sp.addWidget(lw)

        # middle: the page
        mw = QWidget()
        ml = QVBoxLayout(mw)
        ml.setContentsMargins(0, 0, 0, 0)
        ml.addWidget(QLabel(tr('<b>This page</b> — groups and their options, as players will see them')))
        self.tree = _DropTree(self)
        self.tree.setHeaderLabels([tr('Group / option'), tr('Kind'), tr('Files')])
        for i, tip in enumerate([tr('A group of choices, then its options'), tr('Group: how many can be picked · '
                                    'option: ticked or not at the start'), tr('How many files the option installs')]):
            self.tree.headerItem().setToolTip(i, tip)
        self.tree.setColumnWidth(0, 260)
        self.tree.currentItemChanged.connect(lambda c, p: self._fill_detail())
        ml.addWidget(self.tree, 1)
        gb = QHBoxLayout()
        for text, tip, fn in ((tr('+ Group'), tr('Add a group of choices to this page'), self.add_group),
                              (tr('+ Option'), tr('Add an option to the selected group'), self.add_option),
                              ('▲', tr('Move up'), lambda: self.move_item(-1)), ('▼', tr('Move down'), lambda: self.move_item(1)),
                              (tr('Remove'), tr('Remove the selected group or option (its files become "not shipped")'),
                               self.remove_item)):
            gb.addWidget(self._btn(text, tip, fn))
        ml.addLayout(gb)
        sp.addWidget(mw)

        # right: details
        self.detail = QStackedWidget()
        self.detail.addWidget(QLabel(tr('Select a group or an option to edit it.')))
        gw = QWidget()
        gf = QFormLayout(gw)
        self.g_name = QLineEdit()
        self.g_name.setToolTip(tr('Group name, shown above its options'))
        self.g_name.textEdited.connect(self._g_changed)
        self.g_type = QComboBox()
        self.g_type.setToolTip(tr('How many options players can pick in this group'))
        for k, v in GROUP_TYPES:
            self.g_type.addItem(v, k)
        self.g_type.activated.connect(self._g_changed)
        gf.addRow(tr('Group name'), self.g_name)
        gf.addRow(tr('Players can'), self.g_type)
        self.detail.addWidget(gw)
        ow = QWidget()
        of = QVBoxLayout(ow)
        f2 = QFormLayout()
        self.o_name = QLineEdit()
        self.o_name.setToolTip(tr('Option name, shown next to its tick box'))
        self.o_name.textEdited.connect(self._o_changed)
        self.o_def = QComboBox()
        self.o_def.setToolTip(tr('Whether the option starts ticked'))
        for k, v in DEFAULTS:
            self.o_def.addItem(v, k)
        self.o_def.activated.connect(self._o_changed)
        f2.addRow(tr('Option name'), self.o_name)
        f2.addRow(tr('At the start'), self.o_def)
        of.addLayout(f2)
        of.addWidget(QLabel(tr('Description')))
        self.o_desc = QTextEdit()
        self.o_desc.setAcceptRichText(False)
        self.o_desc.setToolTip(tr('Shown on the right of the installer when players hover or pick it'))
        self.o_desc.textChanged.connect(self._o_changed)
        of.addWidget(self.o_desc, 1)
        ir = QHBoxLayout()
        self.o_img = QLabel()
        self.o_img.setFixedSize(160, 90)
        self.o_img.setFrameShape(QFrame.Shape.StyledPanel)
        self.o_img.setToolTip(tr('Picture shown when players hover this option'))
        ir.addWidget(self.o_img)
        ib = QVBoxLayout()
        ib.addWidget(self._btn(tr('Picture…'), tr('Pick a picture for this option (from the mod or anywhere)'),
                               lambda: self._pick_image('option')))
        ib.addWidget(self._btn(tr('No picture'), tr('Remove the picture'), lambda: self._set_image('option', '')))
        ib.addStretch(1)
        ir.addLayout(ib)
        ir.addStretch(1)
        of.addLayout(ir)
        of.addWidget(QLabel(tr('Needs (plugins that must be active — for patches)')))
        self.o_needs = QListWidget()
        self.o_needs.setToolTip(tr('If all of these are active the option is ticked and can be picked; if not, '
                                   'it is greyed out. Use this for patches instead of shipping other mods\' files.'))
        self.o_needs.setMaximumHeight(80)
        of.addWidget(self.o_needs)
        nb = QHBoxLayout()
        nb.addWidget(self._btn(tr('Add plugin…'), tr('Pick a plugin from your load order that this option needs'),
                               self.add_need))
        nb.addWidget(self._btn(tr('Remove'), tr('Remove the selected plugin from the needs'), self.del_need))
        nb.addStretch(1)
        of.addLayout(nb)
        of.addWidget(QLabel(tr('Files this option installs')))
        self.o_files = QListWidget()
        self.o_files.setToolTip(tr('Files installed when this option is picked'))
        self.o_files.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        of.addWidget(self.o_files, 1)
        of.addWidget(self._btn(tr('Remove from option'), tr('Take the selected files out of this option'),
                               self.del_option_files))
        self.detail.addWidget(ow)
        sp.addWidget(self.detail)
        sp.setSizes([430, 430, 470])
        L.addWidget(sp, 1)

        self.warn = QLabel()
        self.warn.setWordWrap(True)
        self.warn.setStyleSheet('QLabel { background: #5a3a10; color: #ffd9a0; padding: 6px; border-radius: 3px; }')
        L.addWidget(self.warn)
        self.status = QLabel()
        self.status.setWordWrap(True)
        L.addWidget(self.status)
        bb = QHBoxLayout()
        bb.addWidget(self._btn(tr('Preview installer'), tr('Open the installer exactly as players will see it '
                                  '(nothing is installed)'), self.preview))
        bb.addWidget(self._btn(tr('Save project'), tr('Save your work so you can come back to it later'), self.save))
        bb.addWidget(self._btn(tr('Show XML'), tr('The ModuleConfig.xml this writes (standard FOMOD)'), self.show_xml))
        bb.addWidget(self._btn(tr('Report an issue…'), tr('Open a GitHub issue with the mod, page and option you\'re on '
                                  'filled in (you need a free GitHub account).\nNothing is sent until you submit it there.'),
                               self.report))
        bb.addStretch(1)
        bb.addWidget(self._btn(tr('Pack into downloads…'), tr('Build the installable archive (.zip) in your downloads '
                                  'folder. The installed mod is not changed.'), self.do_pack))
        bb.addWidget(self._btn(tr('Close'), tr('Close the editor'), self.close))
        L.addLayout(bb)
        mid, url = self.nexus_info()
        if mid > 0 and not self.proj.get('own_files'):
            self.warn.setText(tr('⚠ "{mod}" came from Nexus (mod {mid}). Packing it for your own use is fine, but only share an archive '
                                 "with its files if you're the author or have the author's permission. For a patch, ship only your own "
                                 'files and add the other mod\'s plugin under <b>Needs</b> instead. <a href="own" '
                                 'style="color:#ffffff"><b>These are my own files</b></a>', mod=html.escape(self.mod), mid=mid))
            self.warn.linkActivated.connect(self._own_files)
        else:
            self.warn.hide()

    def _btn(self, text, tip, fn):
        b = QPushButton(text)
        b.setToolTip(tip)
        b.clicked.connect(fn)
        return b

    def _own_files(self, _=None):
        self.proj['own_files'] = True
        self.touch()
        self.warn.hide()

    # ---- fill
    def _fill_all(self):
        self._fill_dots()
        self._fill_page()
        self._fill_files()
        self._set_pix(self.head_img, self.proj.get('image'), 96, 48)

    def _where(self):
        w = {}
        for rel in self.proj['required']:
            w.setdefault(rel, []).append(tr('Always installed'))
        for pg in self.proj['pages']:
            for g in pg['groups']:
                for o in g['options']:
                    for rel in o['files']:
                        w.setdefault(rel, []).append(f'{pg["name"]} → {o["name"]}')
        return w

    def _fill_files(self):
        q = self.fsearch.text().strip().lower()
        where = self._where()
        t = self.files
        t.setUpdatesEnabled(False)
        t.clear()
        folders = {}
        for rel in self.all_files:
            if q and q not in rel.lower():
                continue
            parent = None
            parts = rel.split('/')
            for k in range(1, len(parts)):
                key = '/'.join(parts[:k])
                if key not in folders:
                    it = QTreeWidgetItem([parts[k - 1] + '/'])
                    (parent.addChild(it) if parent else t.addTopLevelItem(it))
                    it.setData(0, ROLE, ('dir', key))
                    folders[key] = it
                parent = folders[key]
            w = where.get(rel, [])
            it = QTreeWidgetItem([parts[-1], '; '.join(w) if w else tr('— not shipped')])
            it.setData(0, ROLE, ('file', rel))
            it.setToolTip(0, rel)
            it.setToolTip(1, '\n'.join(w) or tr('Not in the archive'))
            it.setForeground(1, QBrush(QColor('#888888' if not w else '#3c9a4a' if w == [tr('Always installed')]
                                              else '#3d7bd9')))
            (parent.addChild(it) if parent else t.addTopLevelItem(it))
        if q or len(self.all_files) < 300:
            t.expandAll()
        else:
            for i in range(t.topLevelItemCount()):
                t.topLevelItem(i).setExpanded(True)
        t.setUpdatesEnabled(True)
        n_out = sum(1 for r in self.all_files if r not in where)
        self.status.setText(tr('{n} files · {n2} always installed · {n_out} not shipped', n=len(self.all_files), n2=len(self.proj["required"]), n_out=n_out))

    def _sel_files(self):
        out = []
        for it in self.files.selectedItems():
            kind, key = it.data(0, ROLE)
            if kind == 'file':
                out.append(key)
            else:
                out += [r for r in self.all_files if r.startswith(key + '/')]
        return list(dict.fromkeys(out))

    def _fill_dots(self):
        while self.dots.count():
            w = self.dots.takeAt(0).widget()
            if w:
                w.hide()
                w.setParent(None)
                w.deleteLater()
        for i, pg in enumerate(self.proj['pages']):
            d = QLabel('●' if i == self.page else '○', self._dotw)
            d.setToolTip(pg['name'])
            d.setStyleSheet('QLabel { color: %s; font-size: 14pt; padding: 0 2px; }'
                            % ('#e07b1a' if i == self.page else '#3d7bd9'))
            d.setCursor(Qt.CursorShape.PointingHandCursor)
            d.mousePressEvent = (lambda e, i=i: self.goto(i))
            self.dots.addWidget(d)
        n = len(self.proj['pages'])
        self.page_label.setText(tr('  Page {page} of {n}: <b>{name}</b>', page=self.page + 1, n=n, name=html.escape(self.proj["pages"][self.page]["name"]))
                                if n else tr('  No pages: everything is installed as is'))

    def goto(self, i):
        self.page = max(0, min(i, len(self.proj['pages']) - 1))
        self._fill_dots()
        self._fill_page()

    def _pg(self):
        return self.proj['pages'][self.page] if self.proj['pages'] else None

    def _fill_page(self, keep=None):
        t = self.tree
        t.clear()
        pg = self._pg()
        sel = None
        if pg:
            for gi, g in enumerate(pg['groups']):
                gi_ = QTreeWidgetItem([g['name'], GROUP_LABEL.get(g['type'], g['type']), ''])
                f = QFont(gi_.font(0))
                f.setBold(True)
                gi_.setFont(0, f)
                gi_.setData(0, ROLE, ('g', gi, None))
                t.addTopLevelItem(gi_)
                single = g['type'] in ('SelectExactlyOne', 'SelectAtMostOne')
                for oi, o in enumerate(g['options']):
                    mark = ('◉ ' if single else '☑ ') if o.get('default') in ('Recommended', 'Required') else \
                           ('○ ' if single else '☐ ')
                    kind = dict(DEFAULTS).get(o.get('default', 'Optional'))
                    if o.get('needs'):
                        kind = tr('patch: needs ') + ', '.join(o['needs'])
                    oi_ = QTreeWidgetItem([mark + o['name'], kind, str(len(o['files']))])
                    oi_.setData(0, ROLE, ('o', gi, oi))
                    oi_.setToolTip(0, o.get('desc') or o['name'])
                    if not o['files']:
                        oi_.setForeground(2, QBrush(QColor('#e07b1a')))
                        oi_.setToolTip(2, tr('This option installs nothing yet: drop files on it'))
                    gi_.addChild(oi_)
                    if keep == ('o', gi, oi):
                        sel = oi_
                gi_.setExpanded(True)
                if keep == ('g', gi, None):
                    sel = gi_
        if sel is None and t.topLevelItemCount():
            g0 = t.topLevelItem(0)
            sel = g0.child(0) if g0.childCount() else g0
        if sel is not None:
            t.setCurrentItem(sel)
        self._fill_detail()

    def _cur(self):
        it = self.tree.currentItem()
        return it.data(0, ROLE) if it is not None else None

    def _obj(self, ref=None):
        ref = ref or self._cur()
        pg = self._pg()
        if not ref or not pg:
            return None, None
        g = pg['groups'][ref[1]]
        return g, (g['options'][ref[2]] if ref[0] == 'o' else None)

    def _fill_detail(self):
        self._filling = True
        try:
            ref = self._cur()
            g, o = self._obj(ref)
            if g is None:
                self.detail.setCurrentIndex(0)
            elif o is None:
                self.detail.setCurrentIndex(1)
                self.g_name.setText(g['name'])
                self.g_type.setCurrentIndex(max(0, self.g_type.findData(g['type'])))
            else:
                self.detail.setCurrentIndex(2)
                self.o_name.setText(o['name'])
                self.o_def.setCurrentIndex(max(0, self.o_def.findData(o.get('default', 'Optional'))))
                self.o_desc.setPlainText(o.get('desc', ''))
                self._set_pix(self.o_img, o.get('image'), 160, 90)
                self.o_needs.clear()
                for n in o.get('needs', []):
                    self.o_needs.addItem(n)
                self.o_files.clear()
                for f in o['files']:
                    self.o_files.addItem(f)
        finally:
            self._filling = False

    def _set_pix(self, label, path, w, h):
        src = ''
        if path:
            src = path if os.path.isabs(path) else os.path.join(self.mod_dir, *path.split('/'))
        px = QPixmap(src) if src and os.path.isfile(src) else QPixmap()
        if px.isNull():
            label.clear()
            label.setText(tr('no picture'))
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        else:
            label.setPixmap(px.scaled(w, h, Qt.AspectRatioMode.KeepAspectRatio,
                                      Qt.TransformationMode.SmoothTransformation))

    # ---- edits
    def _g_changed(self, *_):
        if getattr(self, '_filling', False):
            return
        g, _o = self._obj()
        if g is None:
            return
        g['name'] = self.g_name.text().strip() or g['name']
        g['type'] = self.g_type.currentData()
        self.touch()
        it = self.tree.currentItem()
        it.setText(0, g['name'])
        it.setText(1, GROUP_LABEL.get(g['type']))
        if self.sender() is self.g_type:
            self._fill_page(keep=self._cur())

    def _o_changed(self, *_):
        if getattr(self, '_filling', False):
            return
        g, o = self._obj()
        if o is None:
            return
        o['name'] = self.o_name.text().strip() or o['name']
        o['default'] = self.o_def.currentData()
        o['desc'] = self.o_desc.toPlainText()
        self.touch()
        if self.sender() is not self.o_desc:
            self._fill_page(keep=self._cur())
            if self.sender() is self.o_name:
                self.o_name.setFocus()
                self.o_name.end(False)

    def _unique(self, names, base):
        n, k = base, 2
        low = {x.lower() for x in names}
        while n.lower() in low:
            n, k = f'{base} {k}', k + 1
        return n

    def add_page(self):
        name, ok = QInputDialog.getText(self, tr('New page'), tr('Page name:'),
                                        text=self._unique([p['name'] for p in self.proj['pages']], 'Options'))
        if not ok or not name.strip():
            return
        at = self.page + 1 if self.proj['pages'] else 0
        self.proj['pages'].insert(at, {'name': name.strip(), 'groups': [
            {'name': 'Choose', 'type': 'SelectExactlyOne', 'options': []}]})
        self.touch()
        self.goto(at)

    def rename_page(self):
        pg = self._pg()
        if not pg:
            return
        name, ok = QInputDialog.getText(self, tr('Rename page'), tr('Page name:'), text=pg['name'])
        if ok and name.strip():
            pg['name'] = name.strip()
            self.touch()
            self._fill_dots()
            self._fill_files()

    def move_page(self, d):
        i, j = self.page, self.page + d
        P = self.proj['pages']
        if 0 <= j < len(P):
            P[i], P[j] = P[j], P[i]
            self.touch()
            self.goto(j)

    def del_page(self):
        pg = self._pg()
        if not pg:
            return
        if QMessageBox.question(self, tr('Delete page'), tr('Delete the page "{name}" and its options?', name=pg["name"])) != \
                QMessageBox.StandardButton.Yes:
            return
        del self.proj['pages'][self.page]
        self.touch()
        self.goto(self.page)
        self._fill_files()

    def add_group(self):
        pg = self._pg()
        if not pg:
            self.add_page()
            return
        name, ok = QInputDialog.getText(self, tr('New group'), tr('Group name (for example "Texture size"):'),
                                        text=self._unique([g['name'] for g in pg['groups']], 'Choose'))
        if not ok or not name.strip():
            return
        pg['groups'].append({'name': name.strip(), 'type': 'SelectExactlyOne', 'options': []})
        self.touch()
        self._fill_page(keep=('g', len(pg['groups']) - 1, None))

    def add_option(self, files=None, gi=None):
        pg = self._pg()
        if not pg:
            return None
        if gi is None:
            ref = self._cur()
            gi = ref[1] if ref else (0 if pg['groups'] else None)
        if gi is None:
            pg['groups'].append({'name': 'Choose', 'type': 'SelectExactlyOne', 'options': []})
            gi = 0
        g = pg['groups'][gi]
        if files:
            base = os.path.splitext(files[0].split('/')[-1])[0] if len(files) == 1 else \
                os.path.commonprefix([f.split('/')[0] for f in files]) or tr('New option')
        else:
            base = tr('New option')
        name = self._unique([o['name'] for o in g['options']], base or tr('New option'))
        if not files:
            name, ok = QInputDialog.getText(self, tr('New option'), tr('Option name:'), text=name)
            if not ok or not name.strip():
                return None
            name = self._unique([o['name'] for o in g['options']], name.strip())
        if files:
            self.proj['required'] = [r for r in self.proj['required'] if r not in files]
        g['options'].append({'name': name, 'desc': '', 'image': '', 'default': 'Optional', 'needs': [],
                             'files': list(files or [])})
        self.touch()
        ref = ('o', gi, len(g['options']) - 1)
        self._fill_page(keep=ref)
        self._fill_files()
        return ref

    def drop_files(self, item):
        files = self._sel_files()
        if not files:
            QMessageBox.information(self, tr('Add files'), tr('Select files (or folders) in the file list first.'))
            return
        ref = item.data(0, ROLE) if item is not None else None
        if not ref or ref[0] == 'g':
            gi = ref[1] if ref else None
            self.add_option(files, gi)
            return
        g, o = self._obj(ref)
        for f in files:
            if f not in o['files']:
                o['files'].append(f)
        self.proj['required'] = [r for r in self.proj['required'] if r not in files]
        self.touch()
        self._fill_page(keep=ref)
        self._fill_files()

    def to_required(self):
        files = self._sel_files()
        for f in files:
            if f not in self.proj['required']:
                self.proj['required'].append(f)
        self._remove_from_options(files)
        self.proj['required'].sort(key=str.lower)
        self.touch()
        self._fill_page(keep=self._cur())
        self._fill_files()

    def leave_out(self):
        files = set(self._sel_files())
        self.proj['required'] = [r for r in self.proj['required'] if r not in files]
        self._remove_from_options(files)
        self.touch()
        self._fill_page(keep=self._cur())
        self._fill_files()

    def _remove_from_options(self, files):
        files = set(files)
        for pg in self.proj['pages']:
            for g in pg['groups']:
                for o in g['options']:
                    o['files'] = [f for f in o['files'] if f not in files]

    def move_item(self, d):
        ref = self._cur()
        pg = self._pg()
        if not ref or not pg:
            return
        if ref[0] == 'g':
            L, i = pg['groups'], ref[1]
            j = i + d
            if 0 <= j < len(L):
                L[i], L[j] = L[j], L[i]
                self._fill_page(keep=('g', j, None))
        else:
            L, i = pg['groups'][ref[1]]['options'], ref[2]
            j = i + d
            if 0 <= j < len(L):
                L[i], L[j] = L[j], L[i]
                self._fill_page(keep=('o', ref[1], j))
        self.touch()

    def remove_item(self):
        ref = self._cur()
        pg = self._pg()
        if not ref or not pg:
            return
        if ref[0] == 'g':
            del pg['groups'][ref[1]]
        else:
            del pg['groups'][ref[1]]['options'][ref[2]]
        self.touch()
        self._fill_page()
        self._fill_files()

    def del_option_files(self):
        g, o = self._obj()
        if o is None:
            return
        drop = {i.text() for i in self.o_files.selectedItems()}
        o['files'] = [f for f in o['files'] if f not in drop]
        self.touch()
        self._fill_page(keep=self._cur())
        self._fill_files()

    def add_need(self):
        g, o = self._obj()
        if o is None:
            return
        try:
            names = sorted(self.org.pluginList().pluginNames(), key=str.lower)
        except Exception:
            names = []
        own = {f.split('/')[-1].lower() for f in self.all_files}
        names = [n for n in names if n.lower() not in own]
        if not names:
            QMessageBox.information(self, tr('Needs'), tr('No plugins found in your load order.'))
            return
        n, ok = QInputDialog.getItem(self, tr('Needs'), tr('This option needs (start typing to search):'), names, 0, True)
        if ok and n.strip():
            o.setdefault('needs', [])
            if n.strip() not in o['needs']:
                o['needs'].append(n.strip())
            self.touch()
            self._fill_page(keep=self._cur())

    def del_need(self):
        g, o = self._obj()
        if o is None:
            return
        drop = {i.text() for i in self.o_needs.selectedItems()}
        o['needs'] = [n for n in o.get('needs', []) if n not in drop]
        self.touch()
        self._fill_page(keep=self._cur())

    def _pick_image(self, which):
        imgs = [f for f in self.all_files if f.lower().endswith(IMG_EXTS)]
        choice = None
        if imgs:
            items = imgs + [tr('Browse for a picture…')]
            v, ok = QInputDialog.getItem(self, tr('Picture'), tr('Pick a picture from the mod, or browse:'), items, 0, False)
            if not ok:
                return
            choice = None if v == items[-1] else v
        if choice is None:
            v, _ = QFileDialog.getOpenFileName(self, tr('Picture'), '', tr('Pictures (*.png *.jpg *.jpeg *.bmp *.gif)'))
            if not v:
                return
            choice = os.path.normpath(v)
        self._set_image(which, choice)

    def _set_image(self, which, path):
        if which is None:
            self.proj['image'] = path
            self._set_pix(self.head_img, path, 96, 48)
        else:
            g, o = self._obj()
            if o is None:
                return
            o['image'] = path
            self._set_pix(self.o_img, path, 160, 90)
        self.touch()

    # ---- output
    def show_xml(self):
        d = QDialog(self)
        d.setWindowTitle('ModuleConfig.xml')
        d.resize(800, 650)
        l = QVBoxLayout(d)
        t = QTextEdit()
        t.setReadOnly(True)
        t.setFontFamily('Consolas')
        t.setPlainText(module_xml(self.proj))
        l.addWidget(t)
        l.addWidget(self._btn(tr('Close'), tr('Close'), d.accept))
        d.exec()

    def report(self, _=False):
        """A GitHub issue about this window: the kind of problem comes from what you were doing in it."""
        from . import report
        pg = self._pg() if self.proj['pages'] else None
        g, o = self._obj() if pg else (None, None)
        probs = problems(self.proj)
        if self._failed:
            kind = self._failed[0]
        elif probs:
            kind = tr('Check before packing')
        elif o:
            kind = tr('Editing an option')
        elif g:
            kind = tr('Editing a group')
        else:
            kind = tr('Pages and files')
        where = [x['name'] for x in (pg, g, o) if x]
        groups = [g for p in self.proj['pages'] for g in p['groups']]
        kind = report.open_issue(self.org, 'Make a FOMOD', kind, self.mod, [
            ('Mod', self.mod), ('Selected', ' → '.join(where) or '(nothing)'),
            ('Project', f'{len(self.proj["pages"])} pages, {len(groups)} groups, '
                        f'{sum(len(g["options"]) for g in groups)} options, {len(self.all_files)} files'),
            ('Message shown', self._failed[1] if self._failed else ''), ('Checks before packing', probs)])
        self.status.setText(report.done_text(kind))

    def _archive_names(self):
        files, _ = layout(self.proj)
        names = ['fomod/ModuleConfig.xml', 'fomod/info.xml'] + [a for a, r in files]
        imgs = {}
        for img in {self.proj.get('image')} | {o.get('image') for pg in self.proj['pages'] for g in pg['groups']
                                               for o in g['options']}:
            if img:
                src = img if os.path.isabs(img) else os.path.join(self.mod_dir, *img.split('/'))
                imgs[image_name(img).lower()] = src
                names.append(image_name(img))
        return names, imgs

    # NOTE: Opens your project in the real installer, so you see exactly what players get.
    # More: docs/how-it-was-made/make-a-fomod.md#from-mod-to-installer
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

    def do_pack(self):
        probs = problems(self.proj)
        if probs:
            r = QMessageBox.question(self, tr('Pack'), tr('Check these first:\n\n• ') + '\n• '.join(probs)
                                     + tr('\n\nPack anyway?'))
            if r != QMessageBox.StandardButton.Yes:
                return
        mid, url = self.nexus_info()
        if mid > 0 and not self.proj.get('own_files'):
            r = QMessageBox.question(
                self, tr('Pack'), tr('"{mod}" came from Nexus (mod {mid}).\n\nThe archive will contain its files. That\'s fine for your own use, '
                                 "but don't share it unless you're the author or have permission.\n\nPack it?", mod=self.mod, mid=mid))
            if r != QMessageBox.StandardButton.Yes:
                return
        dl = self.org.downloadsPath()
        fname = safe(f'{self.proj["name"]} {self.proj.get("version", "")}'.strip(), 120) + '.zip'
        out, _ = QFileDialog.getSaveFileName(self, tr('Pack into…'), os.path.join(dl, fname), tr('Zip archive (*.zip)'))
        if not out:
            return
        self.save(quiet=True)
        try:
            n = pack(self.proj, self.mod_dir, out)
        except Exception as e:
            self._failed = (tr('Packing failed'), str(e))
            QMessageBox.warning(self, tr('Pack'), tr("Couldn't write the archive:\n{e}", e=e))
            return
        self._failed = None
        size = os.path.getsize(out)
        self.tool._history.add(tr('Made a FOMOD'), [tr('From {mod}: {out} ({n} files, {size:.1f} MB)', mod=self.mod, out=os.path.basename(out), n=n, size=size / 1048576), tr('Saved to {out}', out=out),
                                                tr('The installed mod was not changed')])
        try:
            self.org.refresh(True)
        except Exception:
            pass
        QMessageBox.information(self, tr('Pack'), tr("Done: {out}\n{n} files, {size:.1f} MB\n\nIt's in your downloads, so it shows in MO2's Downloads tab. "
                                                 'Install it from there to try the installer for real.', out=os.path.basename(out), n=n, size=size / 1048576))

    def closeEvent(self, e):
        if self.dirty:
            r = QMessageBox.question(self, tr('Make a FOMOD'), tr('Save your changes to the project?'),
                                     QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard |
                                     QMessageBox.StandardButton.Cancel)
            if r == QMessageBox.StandardButton.Cancel:
                e.ignore()
                return
            if r == QMessageBox.StandardButton.Save:
                self.save(quiet=True)
        e.accept()
