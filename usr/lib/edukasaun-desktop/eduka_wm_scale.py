#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""The window buttons of Openbox at every display scale (1.2.10).

Openbox draws the title bar buttons (minimize, maximize, close) from small
bit masks of the theme, the same at every scale; the Eduka themes had none,
so Openbox used its own of 6 x 6 pixels: tiny at 100 % and lost in the
bigger title bar of a bigger scale. Now:

* every Eduka theme ships clear masks for 100 % (tools/gen-wm-themes.py
  writes them with masks() of this module);
* at another scale a copy of each Eduka theme with masks, padding and
  borders of that scale is written to ~/.local/share/themes (Openbox reads
  a theme there before the one of the system) and removed again at 100 %;
  written again at every login, so a new version of a theme is followed;
* the title of a window follows the scale through Xft.dpi (eduka_device),
  and its stock font (sans 8, of LXQt) becomes the Edukasaun title font
  (10, bold) once, so the buttons are of a normal size at 100 % too.

Only the standard library is used.
"""
import json, os, re, shutil, subprocess
from pathlib import Path

SYSTEM_THEMES = Path('/usr/share/themes')
MARK = '.eduka-scaled'          # in the folders this module writes (only these are removed)
BASE_GLYPH = 8                  # pixels of a button picture at 100 %


def glyph_size(scale):
    """The size of a button picture at `scale` (even: the X stays round)."""
    try:
        scale = float(scale)
    except (TypeError, ValueError):
        scale = 1.0
    return max(6, 2 * round(BASE_GLYPH / 2 * max(1.0, min(2.0, scale))))


# ---------------------------------------------------------------- masks
def _xbm(name, rows):
    """XBM text of a picture given as rows of 0/1 values."""
    h = len(rows); w = len(rows[0]) if rows else 0
    data = []
    for row in rows:
        for start in range(0, w, 8):
            byte = 0
            for bit, on in enumerate(row[start:start + 8]):
                if on:
                    byte |= 1 << bit
            data.append(byte)
    body = ', '.join(f'0x{b:02x}' for b in data)
    return (f'#define {name}_width {w}\n#define {name}_height {h}\n'
            f'static unsigned char {name}_bits[] = {{\n   {body} }};\n')


def _blank(n):
    return [[0] * n for _ in range(n)]


def _rect(img, x0, y0, x1, y1):
    for y in range(max(0, y0), min(len(img), y1)):
        for x in range(max(0, x0), min(len(img), x1)):
            img[y][x] = 1


def _frame(img, x0, y0, x1, y1, side, top):
    _rect(img, x0, y0, x1, y0 + top)               # the top is thicker (a title bar)
    _rect(img, x0, y1 - side, x1, y1)
    _rect(img, x0, y0, x0 + side, y1)
    _rect(img, x1 - side, y0, x1, y1)


def masks(n):
    """{file name: XBM text} of the button pictures of size n x n."""
    n = max(6, int(n))
    line = max(1, round(n / 8))                    # 1 px at 8, 2 px at 16
    out = {}
    # close: an X, three pixels wide (as Openbox's own, but bigger)
    img = _blank(n); t = 1 if n < 20 else 2
    for y in range(n):
        for x in range(n):
            if abs(x - y) <= t or abs(x + y - (n - 1)) <= t:
                img[y][x] = 1
    out['close.xbm'] = _xbm('close', img)
    # maximize: a window
    img = _blank(n); _frame(img, 0, 0, n, n, line, line * 2); out['max.xbm'] = _xbm('max', img)
    # restore (maximized): a window in front of another one
    img = _blank(n); d = max(2, n // 4); s = n - d
    _frame(img, d, 0, n, s, line, line * 2)               # the window behind
    for y in range(d, n):
        for x in range(0, s):
            img[y][x] = 0                                 # hidden by the front one
    _frame(img, 0, d, s, n, line, line * 2)               # the window in front
    out['max_toggled.xbm'] = _xbm('max_toggled', img)
    # minimize: a bar at the bottom
    img = _blank(n); _rect(img, 0, n - max(2, line * 2), n, n); out['iconify.xbm'] = _xbm('iconify', img)
    # all desktops: four squares; on all desktops: one big square
    img = _blank(n); h = n // 2 - max(1, n // 8)
    for x0, y0 in ((0, 0), (n - h, 0), (0, n - h), (n - h, n - h)):
        _rect(img, x0, y0, x0 + h, y0 + h)
    out['desk.xbm'] = _xbm('desk', img)
    img = _blank(n); _rect(img, 0, 0, n, n)
    for y in range(n // 4, n - n // 4):
        for x in range(n // 4, n - n // 4):
            img[y][x] = 0
    out['desk_toggled.xbm'] = _xbm('desk_toggled', img)
    # shade: a bar at the top; shaded: the bar and a line
    img = _blank(n); _rect(img, 0, 0, n, max(2, line * 2)); out['shade.xbm'] = _xbm('shade', img)
    img = _blank(n); _rect(img, 0, 0, n, max(2, line * 2)); _rect(img, 0, n - line, n, n)
    out['shade_toggled.xbm'] = _xbm('shade_toggled', img)
    # bullet of a menu (a submenu): a triangle to the right
    img = _blank(n)
    for y in range(n):
        reach = (y + 1) if y < n // 2 else (n - y)
        _rect(img, n // 4, y, min(n, n // 4 + reach), y + 1)
    out['bullet.xbm'] = _xbm('bullet', img)
    return out


def write_masks(folder, n):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for name, text in masks(n).items():
        (folder/name).write_text(text, encoding='ascii')


# ---------------------------------------------------------------- the themes of this account
def data_home():
    return Path(os.environ.get('XDG_DATA_HOME') or Path.home()/'.local'/'share')


def eduka_themes(system=SYSTEM_THEMES):
    """The Eduka window themes for Openbox of the system: [name]."""
    found = []
    try:
        for d in sorted(Path(system).iterdir()):
            rc = d/'openbox-3'/'themerc'
            if d.name.startswith(('Eduka', 'Edukasaun')) and rc.is_file():
                found.append(d.name)
    except OSError:
        pass
    return found


def _scaled_themerc(text, scale, n):
    def times(m):
        old = int(m.group(2))
        return f'{m.group(1)}{max(1, round(old * scale)) if old else 0}'
    text = re.sub(r'^((?:padding\.width|padding\.height|window\.client\.padding\.width|'
                  r'window\.client\.padding\.height|menu\.overlap\.x|menu\.overlap\.y)\s*:\s*)(\d+)', times, text, flags=re.M)
    text = re.sub(r'^((?:border\.width|menu\.border\.width|osd\.border\.width)\s*:\s*)(\d+)', times, text, flags=re.M)
    return f'# Eduka-Settings: this theme at {round(scale * 100)} % (buttons of {n} pixels); written again at every login.\n' + text


def apply_themes(scale, system=SYSTEM_THEMES, home=None):
    """The copies of the Eduka themes for `scale` in ~/.local/share/themes
    (removed at 100 %). Folders that are not this module's stay."""
    home = Path(home or data_home())/'themes'
    try:
        scale = float(scale)
    except (TypeError, ValueError):
        scale = 1.0
    n = glyph_size(scale)
    changed = False
    for name in eduka_themes(system):
        mine = home/name
        if mine.exists() and not (mine/MARK).exists():
            continue                                   # the person's own theme of this name
        if n == BASE_GLYPH and abs(scale - 1.0) < 0.001:
            if mine.exists():
                shutil.rmtree(mine, ignore_errors=True); changed = True
            continue
        try:
            text = (Path(system)/name/'openbox-3'/'themerc').read_text(encoding='utf-8', errors='ignore')
            folder = mine/'openbox-3'
            folder.mkdir(parents=True, exist_ok=True)
            new = _scaled_themerc(text, scale, n)
            rc = folder/'themerc'
            if not rc.exists() or rc.read_text(encoding='utf-8', errors='ignore') != new:
                rc.write_text(new, encoding='utf-8'); changed = True
                write_masks(folder, n)
            (mine/MARK).write_text(json.dumps({'scale': scale, 'glyph': n}) + '\n', encoding='utf-8')
        except OSError:
            continue
    return changed


# ---------------------------------------------------------------- Openbox
def openbox_running():
    uid = os.getuid()
    try:
        for d in Path('/proc').iterdir():
            if d.name.isdigit():
                try:
                    if d.stat().st_uid == uid and (d/'comm').read_text().strip() == 'openbox':
                        return True
                except OSError:
                    continue
    except OSError:
        pass
    return False


def restart_openbox():
    """Openbox reads the theme and the text size (Xft.dpi) again; the
    windows stay where they are."""
    if not os.environ.get('DISPLAY') or not shutil.which('openbox') or not openbox_running():
        return False
    try:
        subprocess.Popen(['openbox', '--restart'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
        return True
    except OSError:
        return False


def stock_title_font(cfg=None):
    """True while the window titles still have LXQt's stock font (sans 8)
    and the person chose none in Eduka-Settings → Appearance → Fonts."""
    cfg = Path(cfg or Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config'))
    try:
        saved = json.loads((cfg/'eduka-desktop'/'desktop'/'fonts.json').read_text(encoding='utf-8'))
        if isinstance(saved, dict) and (saved.get('fonts') or {}).get('title'):
            return False
    except (OSError, ValueError):
        pass
    for rc in (cfg/'openbox'/'rc.xml', cfg/'openbox'/'lxqt-rc.xml'):
        try:
            text = rc.read_text(encoding='utf-8', errors='ignore')
        except OSError:
            continue
        m = re.search(r'<font\s+place="ActiveWindow"\s*>(.*?)</font>', text, re.S)
        if not m:
            return False
        name = re.search(r'<name>\s*([^<]*?)\s*</name>', m.group(1))
        size = re.search(r'<size>\s*([^<]*?)\s*</size>', m.group(1))
        return bool(name and size) and name.group(1).lower() == 'sans' and size.group(1) == '8'
    return False


def apply(scale, restart=True):
    """Everything this module does for `scale`; Openbox starts again when
    something changed (restart False: at login, before Openbox runs)."""
    changed = apply_themes(scale)
    if stock_title_font():
        try:
            import eduka_fonts
            eduka_fonts.apply_font('title', eduka_fonts.default_fonts()['title'])
            changed = True
        except Exception:
            pass
    if restart:
        restart_openbox()
    return changed


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == '--masks':
        for name, text in masks(int(sys.argv[2])).items():
            print(name); print(text)
    else:
        print(eduka_themes(), glyph_size(float(sys.argv[1]) if len(sys.argv) > 1 else 1.0))
