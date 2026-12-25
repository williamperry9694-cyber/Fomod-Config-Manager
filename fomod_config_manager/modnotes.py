"""MO2's notes about a mod (its meta.ini): which version it is, and which file from Nexus it came from.

MO2 lets a plugin change the version, but not the file. So those lines are written here, the way MO2 writes them.
"""
import os

import mobase
from PyQt6.QtCore import QSettings

from . import crashlog, engine

KEYS = ('version', 'newestVersion', 'nexusFileStatus', 'installationFile', 'lastNexusQuery')
FLUSH = 'fcm_flush'


def _open(path):
    return QSettings(path, QSettings.Format.IniFormat)


def _files(q):
    """[[mod number, file number], ...] of the installed files"""
    n = q.beginReadArray('installedFiles')
    out = []
    for i in range(n):
        q.setArrayIndex(i)
        out.append([int(q.value('modid') or 0), int(q.value('fileid') or 0)])
    q.endArray()
    return out


def _number(v):
    return int(v) if str(v or '').strip().isdigit() else 0


# NOTE: MO2 keeps these notes in memory, and writes all of them when one changes. So it saves first, then the file is
# changed, and the refresh right after makes MO2 read it again.
# More: docs/how-it-was-made/updating.md#mod-organizers-own-notes
def _write(org, mod, version, change):
    """change(the open meta.ini) after MO2 has saved what it had. Returns True if it was written. Refresh MO2 afterwards."""
    path = os.path.join(org.modsPath(), mod, 'meta.ini')
    try:
        m = org.modList().getMod(mod)
        if m is not None:
            if version:
                m.setVersion(mobase.VersionInfo(version))
            m.setPluginSetting(FLUSH, 'x', 1)           # a plugin setting is the one thing MO2 saves right away
        q = _open(path)
        q.remove(f'Plugins/{FLUSH}')
        change(q)
        q.sync()
        if q.status() != QSettings.Status.NoError:
            raise OSError(f'{path}: {q.status()}')
        engine.act('write', path, 'Which file and version the mod is')
        return True
    except Exception as e:
        crashlog.log('Error saving which file a mod came from', repr(e))
        return False


def read(org, mod):
    """What set_file() changes, as it is now, for put_back()."""
    q = _open(os.path.join(org.modsPath(), mod, 'meta.ini'))
    return dict({k: str(q.value(k)) for k in KEYS if q.value(k) not in (None, '')}, files=_files(q))


def _put(q, files):
    q.remove('installedFiles')
    q.beginWriteArray('installedFiles')
    for i, (a, b) in enumerate(files):
        q.setArrayIndex(i)
        q.setValue('modid', a)
        q.setValue('fileid', b)
    q.endArray()


def set_file(org, mod, version, archive):
    """The mod is now this version, from this download."""
    from .updates import ini, newer
    down = org.downloadsPath()
    inside = os.path.normcase(os.path.abspath(os.path.dirname(archive) or down)) == os.path.normcase(os.path.abspath(down))
    path = os.path.join(down, os.path.basename(archive)) if inside else archive
    info = ini(path + '.meta').get('general', {})
    mid, fid = _number(info.get('modid')), _number(info.get('fileid'))

    def change(q):
        old = os.path.basename(str(q.value('installationFile') or '').replace('\\', '/'))
        q.setValue('installationFile', os.path.basename(archive) if inside else archive)
        now = str(q.value('version') or '')
        if q.value('newestVersion') and newer(now, str(q.value('newestVersion'))):
            q.setValue('newestVersion', now)            # what MO2 knew was about the old file
        q.setValue('lastNexusQuery', '')                # Nexus hasn't been asked about this file yet
        if not fid:
            return
        if _number(info.get('filecategory')):
            q.setValue('nexusFileStatus', _number(info['filecategory']))
        files = _files(q)
        was, same = _number(ini(os.path.join(down, old + '.meta')).get('general', {}).get('fileid')), [f for f in files if f[0] == mid]
        gone = [mid, was] if [mid, was] in files else same[0] if len(same) == 1 else None
        _put(q, [f for f in files if f not in (gone, [mid, fid])] + [[mid, fid]])
    return _write(org, mod, version, change)


def put_back(org, mod, was):
    """The notes as read() found them."""
    def change(q):
        for k in KEYS[1:]:
            q.setValue(k, was[k]) if k in was else q.remove(k)
        _put(q, was.get('files') or [])
    return _write(org, mod, was.get('version'), change)
