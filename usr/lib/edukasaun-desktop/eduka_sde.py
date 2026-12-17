#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""The SDE applications in Edukasaun Desktop Suite (1.2.20).

Merkadu (the software center), Gallery, Photo, Xanara and Taca come from
SDE, the Selviana Desktop Environment, built for Debian 13
(packaging/sde-apps). They read their look from ~/.config/sde/sde.conf;
Eduka writes the light or dark mode and the accent color of the Eduka theme
there, so they look like the rest of the desktop (their other settings
stay as the user made them). The first time an account logs in with them
installed, Photo opens pictures, Xanara PDF documents and Taca archives,
unless a program was already chosen for them.
"""
import os
import shutil
from pathlib import Path

# (command, launcher, package, name)
APPS = (
    ('merkadu', 'merkadu.desktop', 'merkadu', 'Merkadu'),
    ('sde-gallery', 'sde-gallery.desktop', 'sde-gallery', 'Gallery'),
    ('sde-view', 'sde-view.desktop', 'sde-photo', 'Photo'),
    ('xanara', 'xanara.desktop', 'xanara', 'Xanara'),
    ('taca', 'taca.desktop', 'taca', 'Taca'),
)
IMAGE_TYPES = ('image/png', 'image/jpeg', 'image/gif', 'image/webp', 'image/bmp', 'image/tiff', 'image/svg+xml',
               'image/avif', 'image/heic', 'image/x-icon')
PDF_TYPES = ('application/pdf',)
ARCHIVE_TYPES = ('application/zip', 'application/x-7z-compressed', 'application/vnd.rar', 'application/x-rar',
                 'application/x-tar', 'application/x-compressed-tar', 'application/x-bzip2-compressed-tar',
                 'application/x-xz-compressed-tar', 'application/x-zstd-compressed-tar', 'application/gzip',
                 'application/x-bzip2', 'application/x-xz', 'application/x-iso9660-image')
# launcher: the MIME types it opens when nothing else was chosen
DEFAULTS = (('sde-view.desktop', IMAGE_TYPES), ('xanara.desktop', PDF_TYPES), ('taca.desktop', ARCHIVE_TYPES))
DEFAULTS_MARK = 'sde-defaults-1.2.20'


def config_home():
    return Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')


def installed(command):
    return shutil.which(command) is not None


def any_installed():
    return any(installed(c) for c, *_ in APPS)


def merkadu_installed():
    return installed('merkadu')


def appearance(theme):
    """{key: value} of [appearance] in sde.conf for an Eduka theme."""
    import eduka_common as ec
    theme = ec.normalize_theme_style(theme)
    dark = bool(ec.SYSTEM_THEMES.get(theme, (None, False))[1])
    accent = ec.custom_accent() if theme != ec.THEME_MULTI else ''
    accent = accent or ec.THEME_ACCENTS.get(theme, '#3b87d4')
    return {'theme': 'dark' if dark else 'light', 'accent': accent.upper(),
            'low_resource': 'true' if theme == ec.THEME_LOW else 'false'}


def follow_theme(theme=None):
    """Write the light or dark mode, the accent and the low-resource switch
    of the Eduka theme into ~/.config/sde/sde.conf; only changed values are
    written, and nothing at all while no SDE application is installed."""
    import eduka_common as ec
    if not any_installed():
        return False
    if theme is None:
        theme = ec.read_desktop_config().get('theme_style')
    path = config_home()/'sde'/'sde.conf'
    changed = False
    for key, value in appearance(theme).items():
        if ec._get_ini_value(path, 'appearance', key) != value:
            ec._set_ini_value(path, 'appearance', key, value)
            changed = True
    # A named accent of SDE would win over the color.
    if ec._get_ini_value(path, 'appearance', 'accent_name') is not None:
        ec._remove_ini_value(path, 'appearance', 'accent_name')
        changed = True
    return changed


def first_defaults(cfg=None):
    """Once per account: Photo, Xanara and Taca open what no program was
    chosen for yet (a choice made before stays)."""
    import eduka_common as ec
    cfg = Path(cfg) if cfg else config_home()
    mark = cfg/'eduka-desktop'/'desktop'/DEFAULTS_MARK
    if mark.exists():
        return []
    made = []
    for desktop_id, types in DEFAULTS:
        if not Path('/usr/share/applications', desktop_id).is_file():
            continue
        free = [m for m in types if ec.mime_default_desktop(m, any_program=False) is None]
        if free and ec.set_mime_default(desktop_id, free):
            made.append((desktop_id, len(free)))
    if any(Path('/usr/share/applications', d).is_file() for d, _t in DEFAULTS):
        mark.parent.mkdir(parents=True, exist_ok=True)
        mark.write_text('Photo, Xanara and Taca were made the programs for what had none (Eduka-Desktop 1.2.20)\n',
                        encoding='utf-8')
    return made


if __name__ == '__main__':
    import sys
    sys.path.insert(0, '/usr/lib/edukasaun-desktop')
    print('installed:', [n for c, _d, _p, n in APPS if installed(c)])
    print('follow_theme:', follow_theme())
