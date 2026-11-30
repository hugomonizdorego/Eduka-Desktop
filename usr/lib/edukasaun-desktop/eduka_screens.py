#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Screens, projectors and TVs (Edukasaun Desktop Suite 1.1.29).

Which screens are connected (the built-in screen of a laptop, HDMI, VGA,
DisplayPort, DVI), what they are called (from their EDID: "EPSON PJ",
"SAMSUNG", ...), and how the desktop is shown on them:

  internal  only the computer's own screen
  mirror    the same picture on every screen (a common resolution, or the
            second screen scaled to the first one when they share none)
  extend    one large desktop over the screens (right, left, above, below)
  external  only the second screen (the projector or TV)

xrandr is used in the X11 session, the session of the schools. The chosen
arrangement is remembered for each set of screens
(~/.config/eduka-desktop/desktop/screens.json), so the same projector gets
the same picture the next time it is connected. Only the standard library is
used: Eduka-Panel (which notices a cable being plugged in), Eduka-Settings
(Display page) and Super+P share this module.
"""
import json, os, re, shutil, subprocess
from pathlib import Path

MODES = ('internal', 'mirror', 'extend', 'external')
DIRECTIONS = ('right', 'left', 'above', 'below')
ROTATIONS = ('normal', 'left', 'right', 'inverted')
ON_CONNECT = ('ask', 'mirror', 'extend', 'nothing')
BUILT_IN_RE = re.compile(r'^(eDP|LVDS|DSI)', re.I)
ENV = dict(os.environ, LC_ALL='C')


def config_path():
    cfg = os.environ.get('XDG_CONFIG_HOME') or str(Path.home()/'.config')
    return Path(cfg)/'eduka-desktop'/'desktop'/'screens.json'


def available():
    """xrandr can arrange the screens (X11 with a display)."""
    return bool(shutil.which('xrandr') and os.environ.get('DISPLAY')
                and os.environ.get('XDG_SESSION_TYPE', 'x11') != 'wayland')


# ---------------------------------------------------------------- reading
def _edid_info(hexdata):
    """(maker, product name, serial id) from an EDID block."""
    try:
        raw = bytes.fromhex(hexdata)
    except ValueError:
        return '', '', ''
    if len(raw) < 128 or raw[:8] != bytes.fromhex('00ffffffffffff00'):
        return '', '', ''
    code = (raw[8] << 8) | raw[9]
    maker = ''.join(chr(((code >> s) & 31) + 64) for s in (10, 5, 0))
    if not maker.isalpha():
        maker = ''
    product = (raw[11] << 8) | raw[10]
    serial = int.from_bytes(raw[12:16], 'little')
    name = text_serial = ''
    for start in (54, 72, 90, 108):
        block = raw[start:start + 18]
        if len(block) == 18 and block[0] == 0 and block[1] == 0 and block[2] == 0:
            text = block[5:18].split(b'\n', 1)[0].decode('ascii', 'replace').strip()
            if block[3] == 0xFC and text:
                name = text
            elif block[3] == 0xFF and text:
                text_serial = text
    ident = f'{maker}{product:04x}-{text_serial or serial}'
    return maker, name, ident


def _rates(text):
    """[(rate, current, preferred)] of one mode line: '60.02*+  59.93  50.00 +'."""
    found = []
    for tok in text.split():
        m = re.match(r'^(\d+(?:\.\d+)?)([*+]*)$', tok)
        if m:
            found.append([m.group(1), '*' in m.group(2), '+' in m.group(2)])
        elif tok in ('*', '+', '*+', '+*') and found:
            found[-1][1] = found[-1][1] or '*' in tok
            found[-1][2] = found[-1][2] or '+' in tok
    return [tuple(r) for r in found]


def parse(text):
    """The outputs in `xrandr --props` (or --query) output."""
    outputs = []
    cur = None
    edid_lines = None
    header = re.compile(r'^(\S+) (connected|disconnected|unknown connection)( primary)?'
                        r'(?: (\d+)x(\d+)\+(-?\d+)\+(-?\d+))?(?: \(0x[0-9a-f]+\))?'
                        r'(?: (normal|left|inverted|right))?(?: (?:X axis|Y axis|X and Y axis))?'
                        r'(?: \([^)]*\))?(?: (\d+)mm x (\d+)mm)?')
    for line in text.splitlines():
        if line.startswith('Screen '):
            continue
        m = header.match(line)
        if m and not line.startswith((' ', '\t')):
            if cur is not None and edid_lines is not None:
                cur['edid'] = ''.join(edid_lines)
            edid_lines = None
            name = m.group(1)
            cur = {'name': name, 'connected': m.group(2) != 'disconnected', 'primary': bool(m.group(3)),
                   'active': m.group(4) is not None,
                   'geometry': tuple(int(m.group(i)) for i in range(4, 8)) if m.group(4) else None,
                   'rotation': m.group(8) or 'normal',
                   'mm': (int(m.group(9) or 0), int(m.group(10) or 0)),
                   'built_in': bool(BUILT_IN_RE.match(name)), 'modes': [], 'edid': '',
                   'unknown': m.group(2) == 'unknown connection'}
            outputs.append(cur)
            continue
        if cur is None:
            continue
        if line.startswith('\t'):
            stripped = line.strip()
            if stripped.startswith('EDID:'):
                edid_lines = []
                continue
            if edid_lines is not None and line.startswith('\t\t') and re.fullmatch(r'[0-9a-fA-F]+', stripped):
                edid_lines.append(stripped)
                continue
            if edid_lines is not None:
                cur['edid'] = ''.join(edid_lines)
                edid_lines = None
            continue
        mm = re.match(r'^\s{2,}(\d+)x(\d+)(i?)(\S*)\s*(.*)$', line)
        if mm:
            if edid_lines is not None:
                cur['edid'] = ''.join(edid_lines)
                edid_lines = None
            name = f'{mm.group(1)}x{mm.group(2)}{mm.group(3)}{mm.group(4)}'
            rates = _rates(mm.group(5))
            cur['modes'].append({'name': name, 'width': int(mm.group(1)), 'height': int(mm.group(2)),
                                 'interlaced': bool(mm.group(3)), 'rates': rates,
                                 'current': any(r[1] for r in rates), 'preferred': any(r[2] for r in rates)})
    if cur is not None and edid_lines is not None:
        cur['edid'] = ''.join(edid_lines)
    for o in outputs:
        maker, product, ident = _edid_info(o['edid']) if o['edid'] else ('', '', '')
        o['maker'], o['product'] = maker, product
        o['id'] = ident if maker else o['name']
        o['kind'] = kind(o)
        if o['unknown']:
            o['connected'] = bool(o['modes'])
    return outputs


def query(probe=False):
    """The outputs of the X server. probe=False reads what X already knows
    (updated by the server itself when a cable is plugged in); probe=True asks
    the hardware again, as "Detect screens" does (a short flicker on some
    computers)."""
    if not available():
        return []
    cmd = ['xrandr', '--props'] if probe else ['xrandr', '--current', '--props']
    try:
        out = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=8, env=ENV).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    return parse(out)


def connected(outputs):
    return [o for o in outputs if o['connected'] and o['modes']]


def kind(o):
    """The kind of connection, in words (translated by the caller)."""
    n = o['name'].upper()
    if o.get('built_in'):
        return 'Built-in screen'
    if n.startswith('HDMI'):
        return 'HDMI (TV, projector or monitor)'
    if n.startswith('VGA'):
        return 'VGA (projector or monitor)'
    if n.startswith(('DP', 'DISPLAYPORT')):
        return 'DisplayPort (monitor or adapter)'
    if n.startswith('DVI'):
        return 'DVI (monitor)'
    if n.startswith(('VIRTUAL', 'SCREEN')):
        return 'Virtual screen'
    return 'Screen'


def title(o, translate=lambda s: s):
    """'EPSON PJ' for a projector, TV or monitor; 'Built-in screen' for the
    computer's own (its EDID name is a panel code such as B140XTN02)."""
    if o.get('built_in') or not o.get('product'):
        return translate(kind(o))
    return o['product']


def label(o, translate=lambda s: s):
    """'EPSON PJ · HDMI-1' or 'Built-in screen · eDP-1'."""
    return f"{title(o, translate)} · {o['name']}"


def main_output(outputs):
    """The computer's own screen: the built-in one, else the primary, else
    the first connected."""
    con = connected(outputs)
    for pick in (lambda o: o['built_in'], lambda o: o['primary'], lambda o: True):
        for o in con:
            if pick(o):
                return o
    return None


def set_key(outputs):
    return '+'.join(sorted(o['id'] for o in connected(outputs)))


# ---------------------------------------------------------------- modes
def preferred_mode(o):
    for test in (lambda m: m['preferred'], lambda m: m['current'], lambda m: not m['interlaced'], lambda m: True):
        for m in o['modes']:
            if test(m):
                return m
    return None


def current_mode(o):
    for m in o['modes']:
        if m['current']:
            return m
    return None


def best_rate(mode, wanted=None):
    rates = mode['rates']
    if wanted:
        for r in rates:
            if r[0] == wanted:
                return r[0]
    for test in (lambda r: r[2], lambda r: float(r[0]) <= 60.5):
        for r in rates:
            if test(r):
                return r[0]
    return rates[0][0] if rates else None


def find_mode(o, name):
    for m in o['modes']:
        if m['name'] == name:
            return m
    return None


def choice(o, choices=None):
    """(mode, rate, rotation) for an output: the user's choice or the best."""
    c = (choices or {}).get(o['id'], {})
    mode = find_mode(o, c.get('mode', '')) or preferred_mode(o)
    rotation = c.get('rotate') if c.get('rotate') in ROTATIONS else 'normal'
    return mode, best_rate(mode, c.get('rate')) if mode else None, rotation


def size_of(mode, rotation):
    w, h = mode['width'], mode['height']
    return (h, w) if rotation in ('left', 'right') else (w, h)


def best_common_mode(outputs):
    """The largest resolution every connected screen can show (progressive)."""
    con = connected(outputs)
    if not con:
        return None
    sets = [{(m['width'], m['height']) for m in o['modes'] if not m['interlaced']} for o in con]
    common = set.intersection(*sets) if sets else set()
    if not common:
        return None
    return max(common, key=lambda wh: (wh[0] * wh[1], wh[0]))


def _mode_named(o, wh):
    for m in o['modes']:
        if (m['width'], m['height']) == wh and not m['interlaced'] and m['preferred']:
            return m
    for m in o['modes']:
        if (m['width'], m['height']) == wh and not m['interlaced']:
            return m
    return None


def _out(o, mode, rate, rotation, pos, primary):
    args = ['--output', o['name'], '--mode', mode['name']]
    if rate:
        args += ['--rate', rate]
    args += ['--pos', f'{pos[0]}x{pos[1]}', '--rotate', rotation, '--scale', '1x1']
    if primary:
        args.append('--primary')
    return args


def plan(outputs, mode, direction='right', choices=None, primary_id=None):
    """The xrandr arguments for one of MODES. Disconnected outputs that still
    show a picture are switched off too."""
    con = connected(outputs)
    main = main_output(outputs)
    args = []
    if main is None:
        return args
    others = [o for o in con if o is not main]
    stale = [o for o in outputs if not o['connected'] and o['active']]
    if mode == 'internal' or not others:
        m, r, rot = choice(main, choices)
        args += _out(main, m, r, rot, (0, 0), True)
        for o in others:
            args += ['--output', o['name'], '--off']
    elif mode == 'external':
        args += ['--output', main['name'], '--off']
        x = 0
        prim = next((o for o in others if o['id'] == primary_id), others[0])
        for o in others:
            m, r, rot = choice(o, choices)
            args += _out(o, m, r, rot, (x, 0), o is prim)
            x += size_of(m, rot)[0]
    elif mode == 'mirror':
        common = best_common_mode(outputs)
        if common:
            for o in con:
                m = _mode_named(o, common)
                args += _out(o, m, best_rate(m), 'normal', (0, 0), o is main)
        else:
            m = preferred_mode(main)
            args += _out(main, m, best_rate(m), 'normal', (0, 0), True)
            for o in others:
                om = preferred_mode(o)
                args += ['--output', o['name'], '--mode', om['name'], '--rate', best_rate(om) or '60',
                         '--pos', '0x0', '--rotate', 'normal', '--scale-from', f"{m['width']}x{m['height']}"]
    else:   # extend
        placed = []
        for o in [main] + others:
            m, r, rot = choice(o, choices)
            placed.append((o, m, r, rot, size_of(m, rot)))
        if direction in ('left', 'above'):
            placed = placed[1:] + placed[:1]
        x = y = 0
        prim = primary_id or main['id']
        for o, m, r, rot, (w, h) in placed:
            args += _out(o, m, r, rot, (x, y), o['id'] == prim)
            if direction in ('right', 'left'):
                x += w
            else:
                y += h
    for o in stale:
        if o not in con:
            args += ['--output', o['name'], '--off']
    return args


def state_args(outputs):
    """Arguments that bring back the arrangement `outputs` was read in."""
    args = []
    for o in outputs:
        if o['active'] and o['connected']:
            m = current_mode(o)
            if not m or not o['geometry']:
                continue
            rate = next((r[0] for r in m['rates'] if r[1]), None)
            args += _out(o, m, rate, o['rotation'], (o['geometry'][2], o['geometry'][3]), o['primary'])
        elif o['connected']:
            args += ['--output', o['name'], '--off']
    return args


def current_mode_name(outputs):
    """Which of MODES the screens show now (None when it is something else)."""
    con = connected(outputs)
    act = [o for o in con if o['active']]
    main = main_output(outputs)
    if not con or not main:
        return None
    if len(con) == 1:
        return 'internal'
    if act == [main]:
        return 'internal'
    if main not in act and act:
        return 'external'
    if len(act) >= 2:
        geos = {o['geometry'][2:] for o in act if o['geometry']}
        return 'mirror' if len(geos) == 1 else 'extend'
    return None


def direction_of(outputs):
    main = main_output(outputs)
    act = [o for o in connected(outputs) if o['active'] and o is not main]
    if not main or not main['active'] or not act or not main['geometry'] or not act[0]['geometry']:
        return 'right'
    mx, my = main['geometry'][2:]
    ox, oy = act[0]['geometry'][2:]
    if (ox, oy) == (mx, my):        # duplicated: no side yet
        return 'right'
    if ox > mx:
        return 'right'
    if ox < mx:
        return 'left'
    return 'below' if oy > my else 'above'


def run(args, timeout=20):
    """Apply xrandr arguments; (ok, message)."""
    if not args:
        return False, 'nothing to do'
    try:
        res = subprocess.run(['xrandr'] + args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             timeout=timeout, env=ENV)
    except (OSError, subprocess.SubprocessError) as e:
        return False, str(e)
    return res.returncode == 0, (res.stdout or '').strip()


def fix_stale(outputs):
    """A screen was unplugged: switch it off and make sure one screen shows
    the desktop (the built-in one after "only the second screen")."""
    con = connected(outputs)
    stale = [o for o in outputs if not o['connected'] and o['active']]
    if not stale and any(o['active'] for o in con):
        return []
    if not con:
        return []
    return plan(outputs, 'internal' if len(con) == 1 else (current_mode_name(outputs) or 'internal'))


# ---------------------------------------------------------------- remembering
def read_config():
    try:
        data = json.loads(config_path().read_text(encoding='utf-8'))
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    data.setdefault('profiles', {})
    if data.get('on_connect') not in ON_CONNECT:
        data['on_connect'] = 'ask'
    return data


def save_config(data):
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding='utf-8')
    os.replace(tmp, path)


def remember(outputs, mode, direction='right', choices=None, primary_id=None):
    key = set_key(outputs)
    if '+' not in key:
        return
    data = read_config()
    data['profiles'][key] = {'mode': mode, 'direction': direction if direction in DIRECTIONS else 'right',
                             'choices': choices or {}, 'primary': primary_id or ''}
    # The newest arrangements are kept (a school has many projectors, not hundreds).
    if len(data['profiles']) > 40:
        for old in list(data['profiles'])[:-40]:
            data['profiles'].pop(old, None)
    save_config(data)


def remembered(outputs):
    return read_config()['profiles'].get(set_key(outputs))


def plan_remembered(outputs):
    prof = remembered(outputs)
    if not prof or prof.get('mode') not in MODES:
        return None
    return plan(outputs, prof['mode'], prof.get('direction', 'right'), prof.get('choices') or {}, prof.get('primary') or None)


if __name__ == '__main__':
    import sys
    outs = query(probe='--probe' in sys.argv)
    print(json.dumps([{k: v for k, v in o.items() if k != 'edid'} for o in outs], indent=1))
