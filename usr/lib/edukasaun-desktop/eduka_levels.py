#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Class levels of the Edukasaun category (1.1.28).

Eduka-Desktop sorts the learning programs by the levels of the school system
of Timor-Leste (Lei de Bases da Educação, Lei n.º 14/2008, as used by the
Ministério da Educação): pre-school education, basic education in three
cycles (years 1–4, 5–6 and 7–9), secondary education (years 10–12) and
higher education, plus programs for every age (dictionaries, puzzles).

The levels of a program come from, in this order:
  1. the user's own choice (right-click -> Class level), kept in
     ~/.config/eduka-desktop/desktop/edu-levels.json;
  2. the school's choice, in /etc/edukasaun-desktop/edu-levels.json
     ({"org.kde.kbruch.desktop": ["eb1", "eb2"], ...});
  3. a list of well-known learning programs (Debian Edu, KDE Education,
     GCompris, Tux4Kids and others);
  4. the categories and the words of the program's .desktop file, so
     programs installed later are sorted as well.
A program can belong to several levels; it is then shown in each of them.
"""
import json, os, re
from pathlib import Path

# (key, short name, full name, icon) in school order.
LEVELS = (
    ('pre', 'Pre-school', 'Pre-school education (ages 3–5)', ('package_toys', 'applications-toys', 'applications-education')),
    ('eb1', '1st cycle', 'Basic education, 1st cycle (years 1–4)', ('applications-education-language', 'applications-education')),
    ('eb2', '2nd cycle', 'Basic education, 2nd cycle (years 5–6)', ('applications-education-mathematics', 'applications-education')),
    ('eb3', '3rd cycle', 'Basic education, 3rd cycle (years 7–9)', ('applications-science', 'applications-education')),
    ('sec', 'Secondary', 'Secondary education (years 10–12)', ('applications-engineering', 'applications-science', 'applications-education')),
    ('sup', 'Higher education', 'Higher education and teachers', ('x-office-presentation', 'applications-office', 'applications-education')),
    ('all', 'All ages', 'For all ages', ('applications-games', 'applications-education')),
)
LEVEL_KEYS = tuple(k for k, *_rest in LEVELS)
SYSTEM_FILE = Path('/etc/edukasaun-desktop/edu-levels.json')


def _user_file():
    cfg = os.environ.get('XDG_CONFIG_HOME') or str(Path.home()/'.config')
    return Path(cfg)/'eduka-desktop'/'desktop'/'edu-levels.json'


def short_name(key):
    for k, short, _full, _icon in LEVELS:
        if k == key:
            return short
    return key


def full_name(key):
    for k, _short, full, _icon in LEVELS:
        if k == key:
            return full
    return key


def icon_names(key):
    """(icon, [fallbacks]) for get_icon()."""
    for k, _short, _full, icons in LEVELS:
        if k == key:
            return icons[0], list(icons[1:])
    return 'applications-education', ['applications-other']


# Well-known learning programs. The key is the .desktop name without
# ".desktop" (also the last part of names like org.kde.kbruch) or the
# program's command.
KNOWN = {
    # Pre-school and the first years
    'gcompris': 'pre eb1 eb2', 'gcompris-qt': 'pre eb1 eb2', 'tuxpaint': 'pre eb1 eb2', 'tux paint': 'pre eb1 eb2',
    'childsplay': 'pre eb1', 'gamine': 'pre', 'ktuberling': 'pre eb1', 'klettres': 'pre eb1', 'blinken': 'pre eb1',
    'omnitux': 'pre eb1', 'eduactiv8': 'pre eb1 eb2', 'pysiogame': 'pre eb1 eb2', 'gtans': 'eb1 eb2',
    'tuxmath': 'eb1 eb2', 'tuxtype': 'eb1 eb2', 'khangman': 'eb1 eb2', 'kanagram': 'eb1 eb2 eb3',
    'kbruch': 'eb1 eb2 eb3', 'abacus': 'eb1 eb2', 'kturtle': 'eb2 eb3',
    # Languages, reading and typing
    'kwordquiz': 'eb2 eb3 sec', 'parley': 'eb3 sec sup', 'ktouch': 'eb2 eb3 sec', 'klavaro': 'eb2 eb3 sec',
    'anki': 'sec sup', 'mnemosyne': 'sec sup', 'duolingo': 'eb2 eb3 sec sup',
    # Programming
    'scratch': 'eb2 eb3 sec', 'scratch-desktop': 'eb2 eb3 sec', 'scratch3': 'eb2 eb3 sec', 'turbowarp': 'eb2 eb3 sec',
    'thonny': 'eb3 sec sup', 'mu-editor': 'eb3 sec', 'mu': 'eb3 sec', 'arduino': 'sec sup', 'fritzing': 'sec sup',
    'logisim': 'sec sup', 'ktechlab': 'sup', 'kicad': 'sup', 'freecad': 'sup', 'rocs': 'sup',
    # Geography, history and music
    'kgeography': 'eb2 eb3', 'marble': 'eb2 eb3 sec', 'qgis': 'sec sup', 'gbrainy': 'eb2 eb3 sec',
    'minuet': 'eb2 eb3 sec', 'solfege': 'eb3 sec', 'gnome-solfege': 'eb3 sec', 'musescore': 'eb3 sec sup',
    'mscore': 'eb3 sec sup', 'fretboard': 'eb3 sec', 'denemo': 'sec sup',
    # Mathematics
    'geogebra': 'eb2 eb3 sec sup', 'geogebra-classic': 'eb2 eb3 sec sup', 'kig': 'eb3 sec', 'drgeo': 'eb3 sec',
    'carmetal': 'eb3 sec', 'kmplot': 'eb3 sec', 'kalgebra': 'sec sup', 'cantor': 'sec sup', 'wxmaxima': 'sec sup',
    'xmaxima': 'sec sup', 'octave': 'sup', 'scilab': 'sup', 'labplot': 'sec sup', 'labplot2': 'sec sup',
    'pspp': 'sup', 'gretl': 'sup', 'rstudio': 'sup', 'jupyter': 'sup', 'jupyter-notebook': 'sup', 'sagemath': 'sup',
    # Science
    'kalzium': 'eb3 sec', 'gelemental': 'eb3 sec', 'step': 'eb3 sec', 'kstars': 'eb3 sec sup',
    'stellarium': 'eb3 sec sup', 'celestia': 'eb3 sec', 'avogadro': 'sec sup', 'avogadro2': 'sec sup',
    'gchempaint': 'sec sup', 'ghemical': 'sup', 'pymol': 'sup', 'jmol': 'sec sup',
    # For teachers
    'openboard': 'sup', 'veyon-master': 'sup', 'veyon': 'sup', 'epoptes': 'sup', 'italc': 'sup',
    # Every age
    'goldendict': 'all', 'artha': 'all', 'kiwix': 'all', 'kiwix-desktop': 'all', 'kolibri': 'all',
    '2048': 'all', 'bovo': 'all', 'kblocks': 'all', 'knetwalk': 'all', 'ri-li': 'all', 'pingus': 'all',
    'supertux': 'all', 'supertuxkart': 'all',
}

# Categories of the freedesktop.org menu specification.
CATEGORY_LEVELS = (
    ('kidsgame', 'pre eb1 eb2'), ('kids', 'pre eb1'),
    ('artificialintelligence', 'sup'), ('numericalanalysis', 'sup'), ('parallelcomputing', 'sup'),
    ('medicalsoftware', 'sup'), ('datavisualization', 'sec sup'), ('engineering', 'sec sup'),
    ('electronics', 'sec sup'), ('robotics', 'sec sup'), ('computerscience', 'eb3 sec sup'),
    ('chemistry', 'eb3 sec'), ('physics', 'eb3 sec'), ('biology', 'eb3 sec'), ('astronomy', 'eb3 sec'),
    ('geology', 'sec'), ('geoscience', 'sec'), ('geography', 'eb2 eb3 sec'), ('maps', 'eb2 eb3 sec'),
    ('history', 'eb2 eb3 sec'), ('literature', 'eb3 sec'), ('languages', 'eb1 eb2 eb3'),
    ('math', 'eb2 eb3 sec'), ('art', 'eb2 eb3 sec'), ('music', 'eb2 eb3 sec'),
)
# Words in the name, description or keywords.
WORD_LEVELS = (
    (('toddler', 'preschool', 'pre-school', 'kindergarten', 'alphabet', 'counting'), 'pre eb1'),
    (('children', 'kids', 'child'), 'pre eb1 eb2'),
    (('fraction', 'multiplication', 'arithmetic', 'times table'), 'eb1 eb2'),
    (('typing', 'keyboard tutor'), 'eb2 eb3 sec'),
    (('periodic table', 'molecule', 'chemical'), 'eb3 sec'),
    (('planetarium', 'telescope', 'star map'), 'eb3 sec'),
    (('geometry', 'function plot', 'algebra'), 'eb3 sec'),
    (('statistics', 'calculus', 'differential', 'numerical'), 'sec sup'),
    (('programming', 'coding', 'block-based'), 'eb2 eb3 sec'),
    (('vocabulary', 'flash card', 'flashcard', 'quiz'), 'eb2 eb3 sec'),
    (('classroom', 'teacher', 'whiteboard', 'lesson'), 'sup'),
    (('dictionary', 'encyclopedia', 'wikipedia', 'thesaurus'), 'all'),
)
GAME_CATEGORIES = ('game', 'actiongame', 'adventuregame', 'arcadegame', 'boardgame', 'blocksgame', 'cardgame',
                   'logicgame', 'simulation', 'sportsgame', 'strategygame', 'roleplaying', 'shooter')

_OVERRIDES = {'stamp': None, 'data': {}}


def _read(path):
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _clean(levels):
    if isinstance(levels, str):
        levels = levels.split()
    if not isinstance(levels, (list, tuple)):
        return []
    keys = {str(k).strip().lower() for k in levels}
    return [k for k in LEVEL_KEYS if k in keys]


def overrides():
    """The levels chosen by the school (/etc) and by the user (theirs win),
    read again only when one of the two files changes."""
    stamp = []
    for path in (SYSTEM_FILE, _user_file()):
        try:
            st = path.stat(); stamp.append((st.st_mtime_ns, st.st_size))
        except OSError:
            stamp.append(None)
    if stamp != _OVERRIDES['stamp']:
        data = {}
        for path in (SYSTEM_FILE, _user_file()):
            for key, levels in _read(path).items():
                levels = _clean(levels)
                if levels:
                    data[str(key).lower()] = levels
        _OVERRIDES.update(stamp=stamp, data=data)
    return _OVERRIDES['data']


def _names(app):
    did = (app.get('desktop_id') or '').lower()
    base = did[:-8] if did.endswith('.desktop') else did
    names = [base]
    if '.' in base:
        names.append(base.rsplit('.', 1)[-1])          # org.kde.kbruch -> kbruch
    exe = os.path.basename((str(app.get('exec') or '').split() or [''])[0]).lower()
    if exe and exe not in ('env', 'flatpak', 'sh', 'bash', 'python3', 'java'):
        names.append(exe)
    elif exe == 'flatpak':
        m = re.search(r'\b([a-z0-9_-]+\.)+([a-z0-9_-]+)\b', str(app.get('exec') or '').lower())
        if m:
            names.append(m.group(2))
    return [n for n in names if n]


def _from_text(app):
    cats = [c.strip().lower() for c in str(app.get('categories') or '').split(';') if c.strip()]
    found = set()
    for cat, levels in CATEGORY_LEVELS:
        if cat in cats:
            found.update(levels.split())
    if found:
        return found
    text = ' '.join(str(app.get(k) or '') for k in ('name_en', 'name', 'generic', 'comment', 'keywords')).lower()
    for words, levels in WORD_LEVELS:
        if any(re.search(r'\b' + re.escape(w) + r'\b', text) for w in words):
            found.update(levels.split())
    return found


def levels_for(app):
    """The class levels of a program of the Edukasaun category, in school
    order; ['all'] when nothing says more."""
    if not isinstance(app, dict):
        return ['all']
    names = _names(app)
    chosen = overrides()
    did = (app.get('desktop_id') or '').lower()
    if did in chosen:
        return list(chosen[did])
    for n in names:
        if n in chosen:
            return list(chosen[n])
    for n in names:
        if n in KNOWN:
            return _clean(KNOWN[n])
    name = str(app.get('name_en') or app.get('name') or '').lower()
    if name in KNOWN:
        return _clean(KNOWN[name])
    found = _from_text(app)
    if found:
        return [k for k in LEVEL_KEYS if k in found]
    return ['all']


def group_by_level(apps, only=None):
    """[(level key, [apps])] in school order, only the levels with programs.
    only: one level key, or None for every level."""
    out = {k: [] for k in LEVEL_KEYS}
    for app in apps:
        for k in levels_for(app):
            out[k].append(app)
    return [(k, out[k]) for k in LEVEL_KEYS if out[k] and (only in (None, '', k))]


def set_levels(app, levels):
    """Keep the user's own levels for a program; [] or None forgets them."""
    did = (app or {}).get('desktop_id')
    if not did:
        return False
    path = _user_file()
    data = _read(path)
    levels = _clean(levels or [])
    if levels:
        data[did] = levels
    else:
        data.pop(did, None)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + '.tmp')
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        os.replace(tmp, path)
    except OSError:
        return False
    _OVERRIDES['stamp'] = None
    return True


def has_own_levels(app):
    did = ((app or {}).get('desktop_id') or '')
    return bool(did) and did in _read(_user_file())
