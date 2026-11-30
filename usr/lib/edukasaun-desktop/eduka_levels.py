#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Class levels of the Edukasaun category (1.1.28; one level each since 1.1.29).

Eduka-Desktop sorts the learning programs by the levels of the school system
of Timor-Leste (Lei de Bases da Educação, Lei n.º 14/2008, as used by the
Ministério da Educação): pre-school education, basic education in three
cycles (years 1–4, 5–6 and 7–9), secondary education (years 10–12) and
higher education, plus programs for every age (dictionaries, puzzles).

Every program belongs to exactly one level, so each class sees at once the
programs made for it and no program is shown twice. The level comes from,
in this order:
  1. the user's own choice (right-click -> Class level), kept in
     ~/.config/eduka-desktop/desktop/edu-levels.json;
  2. the school's choice, in /etc/edukasaun-desktop/edu-levels.json
     ({"org.kde.kbruch.desktop": "eb2", ...}; with a list, the first level);
  3. a list of well-known learning programs (Debian Edu, KDE Education,
     GCompris, Tux4Kids and others);
  4. the categories and the words of the program's .desktop file, so
     programs installed later are sorted as well (the first match wins).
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


# Well-known learning programs and their one level. The key is the .desktop
# name without ".desktop" (also the last part of names like org.kde.kbruch)
# or the program's command.
KNOWN = {
    # Pre-school (ages 3–5)
    'gcompris': 'pre', 'gcompris-qt': 'pre', 'childsplay': 'pre', 'gamine': 'pre', 'ktuberling': 'pre',
    'omnitux': 'pre', 'blinken': 'pre',
    # 1st cycle (years 1–4): reading, writing, counting, drawing
    'tuxpaint': 'eb1', 'tux paint': 'eb1', 'klettres': 'eb1', 'eduactiv8': 'eb1', 'pysiogame': 'eb1',
    'tuxmath': 'eb1', 'tuxtype': 'eb1', 'khangman': 'eb1', 'abacus': 'eb1', 'gtans': 'eb1', 'mathwar': 'eb1',
    # 2nd cycle (years 5–6): fractions, typing, first programming, countries
    'kbruch': 'eb2', 'kanagram': 'eb2', 'kturtle': 'eb2', 'scratch': 'eb2', 'scratch-desktop': 'eb2',
    'scratch3': 'eb2', 'turbowarp': 'eb2', 'laby': 'eb2', 'kgeography': 'eb2', 'ktouch': 'eb2', 'klavaro': 'eb2',
    'gtypist': 'eb2', 'tipp10': 'eb2', 'kwordquiz': 'eb2', 'gbrainy': 'eb2',
    # 3rd cycle (years 7–9): geometry, science, music, maps
    'kig': 'eb3', 'drgeo': 'eb3', 'carmetal': 'eb3', 'kalzium': 'eb3', 'gelemental': 'eb3', 'gperiodic': 'eb3',
    'step': 'eb3', 'celestia': 'eb3', 'marble': 'eb3', 'mu-editor': 'eb3', 'mu': 'eb3', 'snap': 'eb3',
    'minuet': 'eb3', 'solfege': 'eb3', 'gnome-solfege': 'eb3', 'fretboard': 'eb3', 'tuxguitar': 'eb3',
    'artikulate': 'eb3',
    # Secondary (years 10–12)
    'geogebra': 'sec', 'geogebra-classic': 'sec', 'kmplot': 'sec', 'lybniz': 'sec', 'kalgebra': 'sec',
    'cantor': 'sec', 'wxmaxima': 'sec', 'xmaxima': 'sec', 'xcas': 'sec', 'giac': 'sec', 'algobox': 'sec',
    'qalculate-gtk': 'sec', 'qalculate-qt': 'sec', 'speedcrunch': 'sec', 'labplot': 'sec', 'labplot2': 'sec',
    'avogadro': 'sec', 'avogadro2': 'sec', 'gchempaint': 'sec', 'chemtool': 'sec', 'xdrawchem': 'sec',
    'jmol': 'sec', 'stellarium': 'sec', 'kstars': 'sec', 'thonny': 'sec', 'arduino': 'sec', 'fritzing': 'sec',
    'logisim': 'sec', 'qgis': 'sec', 'anki': 'sec', 'mnemosyne': 'sec', 'parley': 'sec', 'kiten': 'sec',
    'musescore': 'sec', 'mscore': 'sec', 'denemo': 'sec', 'lmms': 'sec',
    # Higher education and teachers
    'octave': 'sup', 'scilab': 'sup', 'pspp': 'sup', 'gretl': 'sup', 'rstudio': 'sup', 'jupyter': 'sup',
    'jupyter-notebook': 'sup', 'sagemath': 'sup', 'scidavis': 'sup', 'qtiplot': 'sup', 'kicad': 'sup',
    'freecad': 'sup', 'ktechlab': 'sup', 'rocs': 'sup', 'ghemical': 'sup', 'pymol': 'sup', 'openboard': 'sup',
    'veyon-master': 'sup', 'veyon': 'sup', 'epoptes': 'sup', 'italc': 'sup', 'fet': 'sup',
    # Every age
    'goldendict': 'all', 'artha': 'all', 'kiwix': 'all', 'kiwix-desktop': 'all', 'kolibri': 'all', 'duolingo': 'all',
    '2048': 'all', 'bovo': 'all', 'kblocks': 'all', 'knetwalk': 'all', 'ri-li': 'all', 'pingus': 'all',
    'supertux': 'all', 'supertuxkart': 'all', 'einstein': 'all', 'atomix': 'all',
}

# Categories of the freedesktop.org menu specification; the first one a
# program has decides.
CATEGORY_LEVELS = (
    ('kidsgame', 'pre'), ('kids', 'pre'),
    ('artificialintelligence', 'sup'), ('numericalanalysis', 'sup'), ('parallelcomputing', 'sup'),
    ('medicalsoftware', 'sup'), ('datavisualization', 'sup'), ('engineering', 'sup'),
    ('electronics', 'sec'), ('robotics', 'sec'), ('computerscience', 'sec'), ('geology', 'sec'),
    ('geoscience', 'sec'), ('chemistry', 'eb3'), ('physics', 'eb3'), ('biology', 'eb3'), ('astronomy', 'eb3'),
    ('literature', 'eb3'), ('math', 'eb3'), ('music', 'eb3'), ('geography', 'eb2'), ('maps', 'eb2'),
    ('history', 'eb2'), ('art', 'eb2'), ('languages', 'eb1'), ('dictionary', 'all'),
)
# Words in the name, description or keywords; the first match decides.
WORD_LEVELS = (
    (('toddler', 'preschool', 'pre-school', 'kindergarten', 'alphabet', 'counting'), 'pre'),
    (('multiplication', 'arithmetic', 'times table', 'addition', 'subtraction'), 'eb1'),
    (('fraction', 'fractions', 'decimal'), 'eb2'),
    (('typing', 'keyboard tutor'), 'eb2'),
    (('block-based', 'visual programming'), 'eb2'),
    (('periodic table', 'molecule', 'chemical'), 'eb3'),
    (('planetarium', 'telescope', 'star map'), 'eb3'),
    (('geometry', 'function plot', 'algebra'), 'eb3'),
    (('programming', 'coding'), 'eb3'),
    (('vocabulary', 'flash card', 'flashcard', 'quiz'), 'eb3'),
    (('statistics', 'calculus', 'differential', 'numerical'), 'sec'),
    (('classroom', 'teacher', 'whiteboard', 'lesson'), 'sup'),
    (('dictionary', 'encyclopedia', 'wikipedia', 'thesaurus'), 'all'),
    (('children', 'kids', 'child'), 'eb1'),
)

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
                    data[str(key).lower()] = levels[:1]     # one level per program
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
    """The level that the categories, else the words, of a program say."""
    cats = {c.strip().lower() for c in str(app.get('categories') or '').split(';') if c.strip()}
    for cat, level in CATEGORY_LEVELS:
        if cat in cats:
            return level
    text = ' '.join(str(app.get(k) or '') for k in ('name_en', 'name', 'generic', 'comment', 'keywords')).lower()
    for words, level in WORD_LEVELS:
        if any(re.search(r'\b' + re.escape(w) + r'\b', text) for w in words):
            return level
    return ''


def level_for(app):
    """The one class level of a program of the Edukasaun category; 'all'
    when nothing says more."""
    if not isinstance(app, dict):
        return 'all'
    names = _names(app)
    chosen = overrides()
    did = (app.get('desktop_id') or '').lower()
    for n in [did] + names:
        if n in chosen:
            return chosen[n][0]
    name = str(app.get('name_en') or app.get('name') or '').lower()
    for n in names + [name]:
        if n in KNOWN:
            return KNOWN[n]
    return _from_text(app) or 'all'


def levels_for(app):
    """[level_for(app)], for callers of 1.1.28."""
    return [level_for(app)]


def group_by_level(apps, only=None):
    """[(level key, [apps])] in school order, only the levels with programs.
    Every program is in one level only, and a program installed twice (two
    menu entries with the same name) is shown once.
    only: one level key, or None for every level."""
    out = {k: [] for k in LEVEL_KEYS}
    seen = set()
    for app in apps:
        name = str(app.get('name') or app.get('name_en') or app.get('desktop_id') or '').strip().casefold()
        if name and name in seen:
            continue
        seen.add(name)
        out[level_for(app)].append(app)
    return [(k, out[k]) for k in LEVEL_KEYS if out[k] and (only in (None, '', k))]


def set_level(app, level):
    """Keep the user's own level for a program; '' or None forgets it."""
    return set_levels(app, [level] if level else None)


def set_levels(app, levels):
    """Keep the user's own level (the first of `levels`) for a program;
    [] or None forgets it."""
    did = (app or {}).get('desktop_id')
    if not did:
        return False
    path = _user_file()
    data = _read(path)
    levels = _clean(levels or [])[:1]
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
