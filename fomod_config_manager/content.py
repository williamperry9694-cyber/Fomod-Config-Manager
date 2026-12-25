"""'FOMOD' in MO2's mod list (a green F in a red frame) and a 'Contains FOMOD' filter in the mod list, and the same
for mods with config files you edited ('File Edited', a blue pencil).

MO2 lets plugins add content types (game feature: ModDataContent). Each mod MO2 asks about is matched to
its folder, and it counts as a FOMOD when Fomod & Config Manager has its choices on record (installer,
worked out from files, or imported from FOMOD Plus) or the scan found it came from a FOMOD download."""
import os

import mobase

from . import engine

ICON = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fomod_badge.png')
EDITED_ICON = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'edited_badge.png')
CONTENT_ID, EDITED_ID = 0, 1
KEYS = ('fomod and config manager\\choices', 'fomod manager\\choices', 'patch watch\\choices', 'fomod plus\\fomod')


def _has_record(mod_dir):
    try:
        with open(os.path.join(mod_dir, 'meta.ini'), encoding='utf-8', errors='ignore') as f:
            for line in f:
                k = line.split('=', 1)[0].replace('%20', ' ').strip().lower()
                if k in KEYS:
                    return True
    except OSError:
        pass
    return False


class FomodContent(mobase.ModDataContent):
    def __init__(self, tool):
        super().__init__()
        self._tool = tool
        self._fomod = None        # mod folder name (lower) -> True
        self._names = set()       # every mod folder name (lower)
        self._edited = set()      # mod folder names (lower) with config files you edited
        self._sig = None          # top-level listing signature -> mod folder name (only when unique)

    # ------------------------------------------------------------------ what counts
    def reset(self):
        self._fomod = None
        self._sig = None

    def _mods_path(self):
        return self._tool._org.modsPath()

    def _load(self):
        mp = self._mods_path()
        fom, sigs = set(), {}
        try:
            names = os.listdir(mp)
        except OSError:
            names = []
        scanned = set(m.lower() for m in (getattr(self._tool._scanner, 'fomods', None) or {}))
        try:
            from .installer import SHARED
            scanned |= {m.lower() for m in SHARED.get('records', {})}
        except Exception:
            pass
        for m in names:
            d = os.path.join(mp, m)
            if not os.path.isdir(d):
                continue
            if m.lower() in scanned or _has_record(d):
                fom.add(m.lower())
            try:
                top = frozenset(x.lower() for x in os.listdir(d) if x.lower() != 'meta.ini')
            except OSError:
                continue
            sigs.setdefault(top, []).append(m.lower())
        edited = self._tool.edited_mods()
        self._edited = {m.lower() for m in names if m.lower() in edited}
        self._names = {m.lower() for m in names}
        self._fomod = fom
        self._sig = {k: v[0] for k, v in sigs.items() if len(v) == 1}

    # NOTE: MO2 doesn't say which mod it's asking about, so it's worked out from the names at the top of the file
    # list.
    # More: docs/how-it-was-made/badges.md#the-badge-and-the-filter
    def _mod_of(self, tree):
        """Which mod folder this file tree is."""
        for getter in ('name', 'path'):
            try:
                n = str(getattr(tree, getter)() or '').replace('\\', '/').rstrip('/').split('/')[-1].lower()
            except Exception:
                n = ''
            if n and (n in self._names or os.path.isdir(os.path.join(self._mods_path(), n))):
                return n
        try:
            top = frozenset(e.name().lower() for e in tree if e.name().lower() != 'meta.ini')
        except Exception:
            return None
        return self._sig.get(top)

    # ------------------------------------------------------------------ MO2 API
    # NOTE: With the icons in the Flags column (entry.FlagIcons), these are for the Filter panel only.
    # More: docs/how-it-was-made/badges.md#in-the-flags-column
    def getAllContents(self):
        hide = self._tool._on('icons_in_flags')
        return [mobase.ModDataContent.Content(CONTENT_ID, 'FOMOD', ICON, hide),
                mobase.ModDataContent.Content(EDITED_ID, 'File Edited', EDITED_ICON, hide)]

    def getContentsFor(self, tree):
        try:
            fomod, edited = self._tool._on('content_icon'), self._tool._on('edited_icon')
            if not fomod and not edited:
                return []
            if self._fomod is None:
                self._load()
            m = self._mod_of(tree)
            return ([CONTENT_ID] if fomod and m and m in self._fomod else []) \
                + ([EDITED_ID] if edited and m and m in self._edited else [])
        except Exception:
            return []


# NOTE: Adds the F and the pencil to MO2's Content column. The filters come with them.
# More: docs/how-it-was-made/badges.md#the-badge-and-the-filter
def register(tool):
    """Add the content type to MO2 (2.5+). Returns the feature, or None if this MO2 can't."""
    try:
        feat = FomodContent(tool)
        gf = tool._org.gameFeatures()
        try:
            gf.registerFeature(feat, 0, False)
        except TypeError:
            gf.registerFeature([tool._org.managedGame().gameName()], feat, 0, False)
        engine.act('read', tool._org.modsPath(), 'Added "FOMOD" to MO2\'s filters' + ('' if tool._on('icons_in_flags') else ' and Content column'))
        return feat
    except Exception as e:
        try:
            tool._history.add('FOMOD content icon unavailable', [f'This MO2 doesn\'t accept it: {e}'])
        except Exception:
            pass
        return None
