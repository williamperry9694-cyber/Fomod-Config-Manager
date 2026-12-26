#!/usr/bin/env python3
"""Makes the zip for Nexus:   python3 tools/make_release.py <folder>

Only files that are in git go in. The part for a personal Nexus key stays out: Nexus allows such a key for your own use, not in a
plugin for everybody. An empty stand-in takes its place, so nothing else has to know about it."""
import os
import re
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = 'fomod_config_manager'
STAND_IN = '''"""Stands in for the part that uses a personal Nexus key. That part isn't in the public plugin."""
PER_PRESS, KEYS_PAGE = 0, ''


def offered():
    return False


def load():
    return ''


def save(_key):
    return False


def clean(text):
    return text


class Client:
    def __init__(self, *_a):
        pass


class Lists(Client):
    pass
'''


def main(folder):
    os.chdir(ROOT)
    if subprocess.run(['git', 'status', '--porcelain', PKG], capture_output=True, text=True).stdout.strip():
        sys.exit('Commit the plugin first: the zip is made from what is in git.')
    version = '.'.join(re.search(r'^VERSION = \((\d+), (\d+), (\d+)\)', open(f'{PKG}/__init__.py', encoding='utf-8').read(), re.M).groups())
    version = re.sub(r'^(\d+\.\d+)\.0$', r'\1', version)
    out = os.path.join(folder, f'Fomod and Config Manager {version}.zip')
    names = subprocess.run(['git', 'ls-files', PKG], capture_output=True, text=True, check=True).stdout.split('\n')
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for n in filter(None, names):
            if n.endswith('/personal_use.txt') or n.endswith('/test.json'):
                sys.exit(f'{n} must not be in git')
            if n.endswith('/nexuskey.py'):
                z.writestr(f'plugins/{n}', STAND_IN)
            else:
                z.write(n, f'plugins/{n}')
    print(out, len([n for n in names if n]), 'files')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
