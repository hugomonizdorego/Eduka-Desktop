#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""The programs of Eduka-Norra (Edukasaun Desktop Suite 1.2.7).

Eduka-Norra (before 1.2.7: Eduka-Notch) has an Apps tab with the programs a
person adds to it: with "Add app to Eduka-Norra" in the right-click menu of
Eduka-Desktop and of the file manager (a .desktop file), or with the +
button of the tab. They are kept as the names of their .desktop files in
~/.config/eduka-norra/apps.json. 1.2.10: they are the person's own choice;
the favorites of Eduka-Desktop are on the Dashboard of Eduka-Norra.

Only the standard library is used (the file manager starts this module as a
command: eduka-norra-add FILE.desktop).
"""
import json
import os
import re
import sys
from pathlib import Path

NORRA_DIR = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'eduka-norra'
APPS_FILE = NORRA_DIR/'apps.json'
MAX_APPS = 48
APP_DIRS = [Path(os.environ.get('XDG_DATA_HOME') or Path.home()/'.local/share')/'applications'] + \
    [Path(d)/'applications' for d in (os.environ.get('XDG_DATA_DIRS') or '/usr/local/share:/usr/share').split(':') if d]
_KEY = re.compile(r'^[A-Za-z0-9_.+@-]{1,200}\.desktop$')


def read_apps():
    """The desktop ids added to Eduka-Norra, in their order."""
    try:
        data = json.loads(APPS_FILE.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return []
    items = data.get('apps') if isinstance(data, dict) else None
    return [str(k) for k in items if isinstance(k, str) and _KEY.match(k)][:MAX_APPS] if isinstance(items, list) else []


def save_apps(keys):
    clean = []
    for k in keys:
        k = str(k or '')
        if _KEY.match(k) and k not in clean:
            clean.append(k)
    try:
        NORRA_DIR.mkdir(parents=True, exist_ok=True)
        tmp = APPS_FILE.with_name(APPS_FILE.name + f'.{os.getpid()}.tmp')
        tmp.write_text(json.dumps({'apps': clean[:MAX_APPS]}, indent=1) + '\n', encoding='utf-8')
        os.replace(tmp, APPS_FILE)
        return True
    except OSError:
        return False


def desktop_id(path_or_id):
    """The desktop id of a .desktop file (its name), or '' when it is not
    a program of an applications folder (or a valid id already)."""
    text = str(path_or_id or '').strip()
    if text.startswith('file://'):
        from urllib.parse import unquote, urlparse
        text = unquote(urlparse(text).path)
    if _KEY.match(text) and '/' not in text:
        return text
    path = Path(text)
    if path.suffix != '.desktop' or not path.is_file():
        return ''
    try:
        body = path.read_text(encoding='utf-8', errors='replace')
    except OSError:
        return ''
    if '[Desktop Entry]' not in body or not re.search(r'^Type\s*=\s*Application\s*$', body, re.M):
        return ''
    name = path.name
    # A copy on the desktop or elsewhere: the program of the same name in an
    # applications folder is the one that is kept.
    for d in APP_DIRS:
        if (d/name).is_file():
            return name if _KEY.match(name) else ''
    return name if _KEY.match(name) and any(str(path).startswith(str(d)) for d in APP_DIRS) else ''


def add_app(path_or_id):
    key = desktop_id(path_or_id)
    if not key:
        return ''
    keys = read_apps()
    if key not in keys:
        keys.append(key)
        if not save_apps(keys):
            return ''
    return key


def remove_app(key):
    return save_apps([k for k in read_apps() if k != str(key)])


def has_app(key):
    return str(key or '') in read_apps()


def main(argv):
    if len(argv) >= 2 and argv[0] in ('add', 'remove'):
        done = [add_app(a) if argv[0] == 'add' else (remove_app(desktop_id(a) or a) and a) for a in argv[1:]]
        ok = all(done)
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import eduka_ipc
            from eduka_common import _
            if argv[0] == 'add':
                eduka_ipc.notify(_('Added to Eduka-Norra') if ok else _('This file is not a program'),
                                 _('Open Eduka-Norra → Apps.') if ok else '', 'eduka-norra', 'Eduka-Norra')
        except Exception:
            pass
        return 0 if ok else 1
    print('usage: eduka-norra-add FILE.desktop … | eduka_norra_apps.py add|remove FILE.desktop …', file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
