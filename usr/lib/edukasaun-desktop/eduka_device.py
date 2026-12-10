#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""What kind of computer Eduka-Desktop runs on (0.11 RC3).

Eduka-Desktop sets itself up a little differently on a laptop, a desktop
computer, a tablet or a virtual machine:

* the kind of computer: the DMI chassis type of the firmware, else a
  battery or a lid switch (laptop); a touch screen with a tablet-mode switch
  makes a convertible; systemd-detect-virt finds virtual machines;
* the keyboards: built in (i8042, I2C), USB or Bluetooth, from
  /proc/bus/input/devices. Num Lock is on at login on desktop computers and
  off on laptops (many laptops type numbers instead of letters with it), on
  again when a USB or Bluetooth keyboard is plugged in;
* the screens: size and sharpness (xrandr), for the display scale
  Eduka-Settings → Display recommends (100 to 200 %).

Only files of /sys and /proc are read and xrandr is asked; nothing here
needs administrator rights.
"""
import json, math, os, re, shutil, subprocess
from pathlib import Path

SYS = Path('/sys')
PROC = Path('/proc')

# DMI chassis types (SMBIOS 3.x, section 7.4.1).
CHASSIS = {3: 'desktop', 4: 'desktop', 5: 'desktop', 6: 'desktop', 7: 'desktop', 15: 'desktop', 16: 'desktop',
           24: 'desktop', 34: 'desktop', 35: 'desktop', 36: 'desktop', 13: 'all-in-one',
           8: 'laptop', 9: 'laptop', 10: 'laptop', 14: 'laptop', 11: 'tablet', 30: 'tablet',
           31: 'convertible', 32: 'detachable', 17: 'server', 23: 'server', 25: 'server', 28: 'server', 29: 'server'}
KIND_NAMES = {'desktop': 'Desktop computer', 'laptop': 'Laptop', 'tablet': 'Tablet',
              'convertible': 'Convertible laptop (turns into a tablet)', 'detachable': 'Tablet with a detachable keyboard',
              'all-in-one': 'All-in-one computer', 'server': 'Server', 'vm': 'Virtual machine'}
KIND_ICONS = {'desktop': 'computer', 'laptop': 'computer-laptop', 'tablet': 'tablet', 'convertible': 'computer-laptop',
              'detachable': 'tablet', 'all-in-one': 'video-display', 'server': 'network-server', 'vm': 'computer'}
PORTABLE = ('laptop', 'tablet', 'convertible', 'detachable')

BUS = {0x03: 'usb', 0x05: 'bluetooth', 0x11: 'built-in', 0x18: 'built-in', 0x19: 'built-in', 0x1c: 'built-in'}
NOT_KEYBOARD = re.compile(r'power button|sleep button|lid switch|video bus|consumer control|system control|'
                          r'wmi hotkeys|hid events|extra buttons|pc speaker|hdmi|headphone|mic|virtual|uinput|'
                          r'xtest|ydotool|xdotool|webcam|camera|tablet mode|accel|intel hid|asus wmi|dell wmi|'
                          r'hp wmi|ideapad|thinkpad extra', re.I)
VM_NAMES = re.compile(r'qemu|kvm|virtualbox|vmware|bochs|hyper-v|virtual machine|xen|parallels|bhyve', re.I)

# Ready-made sizes of Eduka-Settings → Display → Scale; any size from 100 to
# 200 % in steps of 5 % can be set by hand. 1.2.3: never below 100 % again
# (75, 85 and 95 % were offered before): Qt 5 makes the windows of a smaller
# scale smaller but still draws their content at full size, so Eduka-Desktop
# lost its bottom row and favorites, the panel its clock and tray, the
# Action Center its right edge (with black blocks) and the desktop picture
# a strip at the right. Smaller text: Eduka-Settings → Appearance → Fonts.
SCALES = (1.0, 1.1, 1.25, 1.5, 1.75, 2.0)
SCALE_MIN, SCALE_MAX, SCALE_STEP = 1.0, 2.0, 0.05


def valid_scale(value):
    """The scale rounded to steps of 5 %, or None outside 100-200 %."""
    try:
        value = round(round(float(value) / SCALE_STEP) * SCALE_STEP, 2)
    except (TypeError, ValueError, OverflowError):
        return None
    return value if SCALE_MIN - 1e-9 <= value <= SCALE_MAX + 1e-9 else None


def _read(path):
    try:
        return Path(path).read_text(encoding='utf-8', errors='ignore').strip()
    except OSError:
        return ''


def dmi(key):
    return _read(SYS/'class'/'dmi'/'id'/key)


def chassis_type():
    value = dmi('chassis_type')
    return int(value) if value.isdigit() else 0


def virtual_machine():
    """The name of the virtual machine ('' on real hardware)."""
    if shutil.which('systemd-detect-virt'):
        try:
            out = subprocess.run(['systemd-detect-virt', '--vm'], capture_output=True, text=True, timeout=2).stdout.strip()
            if out and out != 'none':
                return out
            if out == 'none':
                return ''
        except (OSError, subprocess.SubprocessError):
            pass
    text = ' '.join((dmi('sys_vendor'), dmi('product_name'), dmi('board_vendor')))
    m = VM_NAMES.search(text)
    return m.group(0) if m else ''


def batteries():
    """Batteries that power the computer (not those of a mouse or game pad)."""
    out = []
    for b in sorted((SYS/'class'/'power_supply').glob('*')):
        if _read(b/'type') == 'Battery' and _read(b/'scope').lower() != 'device':
            out.append(b.name)
    return out


def _bits(hexwords):
    """Bitmap of /proc/bus/input/devices (hex words, highest first) → int."""
    value = 0
    for word in hexwords.split():
        value = (value << 64) | int(word, 16)
    return value


def input_devices():
    """[{name, bus, phys, handlers, ev, key, abs, prop, sw}] from the kernel."""
    devices, cur = [], {}
    try:
        text = (PROC/'bus'/'input'/'devices').read_text(encoding='utf-8', errors='ignore')
    except OSError:
        return []
    for line in text.splitlines() + ['']:
        if not line.strip():
            if cur:
                devices.append(cur)
            cur = {}
            continue
        kind, _sep, rest = line.partition(': ')
        if kind == 'I':
            m = re.search(r'Bus=([0-9a-fA-F]+)', rest)
            cur['bus'] = int(m.group(1), 16) if m else 0
        elif kind == 'N':
            cur['name'] = rest.split('=', 1)[1].strip().strip('"') if '=' in rest else rest
        elif kind == 'P':
            cur['phys'] = rest.split('=', 1)[1].strip() if '=' in rest else ''
        elif kind == 'H':
            cur['handlers'] = rest.split('=', 1)[1].split() if '=' in rest else []
        elif kind == 'B' and '=' in rest:
            name, value = rest.split('=', 1)
            try:
                cur[name.strip().lower()] = _bits(value)
            except ValueError:
                pass
    return devices


KEY_Q, KEY_A, KEY_Z, KEY_SPACE = 16, 30, 44, 57
BTN_TOOL_FINGER, BTN_TOUCH = 0x145, 0x14a
ABS_MT_POSITION_X = 0x35
INPUT_PROP_POINTER, INPUT_PROP_DIRECT, INPUT_PROP_BUTTONPAD = 0, 1, 2
SW_LID, SW_TABLET_MODE = 0, 1


def keyboards(devices=None):
    """[{name, connection}] of the real keyboards (with letter keys)."""
    out = []
    for d in devices if devices is not None else input_devices():
        key = d.get('key', 0); name = d.get('name', '')
        if 'kbd' not in d.get('handlers', []) or NOT_KEYBOARD.search(name):
            continue
        if not all(key >> k & 1 for k in (KEY_Q, KEY_A, KEY_Z, KEY_SPACE)):
            continue
        out.append({'name': name, 'connection': BUS.get(d.get('bus', 0), 'other')})
    return out


def _has_prop(d, bit):
    return bool(d.get('prop', 0) >> bit & 1)


def touchscreens(devices=None):
    return [d.get('name', '') for d in (devices if devices is not None else input_devices())
            if _has_prop(d, INPUT_PROP_DIRECT) and d.get('abs', 0) and not re.search(r'pen|stylus', d.get('name', ''), re.I)]


def touchpads(devices=None):
    out = []
    for d in devices if devices is not None else input_devices():
        name = d.get('name', '')
        pad = (_has_prop(d, INPUT_PROP_POINTER) or _has_prop(d, INPUT_PROP_BUTTONPAD)) and d.get('key', 0) >> BTN_TOOL_FINGER & 1
        if pad or re.search(r'touch\s*pad|trackpad|glidepoint', name, re.I):
            out.append(name)
    return out


def switches(devices=None):
    sw = 0
    for d in devices if devices is not None else input_devices():
        sw |= d.get('sw', 0)
    return {'lid': bool(sw >> SW_LID & 1), 'tablet': bool(sw >> SW_TABLET_MODE & 1)}


def kind(devices=None):
    """desktop, laptop, tablet, convertible, detachable, all-in-one, server or vm."""
    if virtual_machine():
        return 'vm'
    devices = devices if devices is not None else input_devices()
    k = CHASSIS.get(chassis_type(), '')
    sw = switches(devices)
    if not k:
        k = 'laptop' if batteries() or sw['lid'] else 'desktop'
    if k == 'laptop' and sw['tablet'] and touchscreens(devices):
        k = 'convertible'
    return k


def is_portable():
    return kind() in PORTABLE


# ---------------------------------------------------------------- screens
def screens():
    """[{name, width, height, mm_width, mm_height, primary, built_in}] of the
    connected screens (xrandr; [] without X)."""
    if not shutil.which('xrandr') or not os.environ.get('DISPLAY'):
        return []
    try:
        out = subprocess.run(['xrandr', '--query'], capture_output=True, text=True, timeout=3).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    found = []
    for line in out.splitlines():
        m = re.match(r'^(\S+)\s+connected(\s+primary)?\s+(\d+)x(\d+)\+\d+\+\d+.*?(?:(\d+)mm x (\d+)mm)?\s*$', line)
        if m:
            found.append({'name': m.group(1), 'primary': bool(m.group(2)), 'width': int(m.group(3)), 'height': int(m.group(4)),
                          'mm_width': int(m.group(5) or 0), 'mm_height': int(m.group(6) or 0),
                          'built_in': bool(re.match(r'^(eDP|LVDS|DSI)', m.group(1), re.I))})
    return found


def screen_facts(s):
    """(inches, dpi) of a screen, or (0, 0) when its size is not believable
    (virtual machines and many projectors report none or a made-up one)."""
    mw, mh = s.get('mm_width', 0), s.get('mm_height', 0)
    if mw < 120 or mh < 70:
        return 0.0, 0.0
    inches = math.hypot(mw, mh) / 25.4
    px_ratio = s['width'] / max(1, s['height']); mm_ratio = mw / max(1, mh)
    if not 7 <= inches <= 60 or abs(px_ratio - mm_ratio) / px_ratio > 0.12:
        return 0.0, 0.0
    return round(inches, 1), round(s['width'] / (mw / 25.4))


def main_screen(found=None):
    found = screens() if found is None else found
    for pick in (lambda s: s['built_in'], lambda s: s['primary'], lambda s: True):
        for s in found:
            if pick(s):
                return s
    return None


def recommended_scale(found=None):
    """The scale that makes things as big as on a 96 DPI screen, never
    leaving less than 1280 x 720 pixels of room (small school laptops with
    1366 x 768 stay at 100 %)."""
    s = main_screen(found)
    if not s:
        return 1.0
    _inches, dpi = screen_facts(s)
    if not dpi:
        return 1.0
    scale = 1.0 if dpi < 120 else 1.25 if dpi < 144 else 1.5 if dpi < 168 else 1.75 if dpi < 192 else 2.0
    while scale > 1.0 and (s['width'] / scale < 1280 or s['height'] / scale < 720):
        scale -= 0.25
    return scale


# ---------------------------------------------------------------- the whole picture
def profile():
    devices = input_devices()
    k = kind(devices)
    found = screens()
    return {
        'kind': k, 'kind_name': KIND_NAMES.get(k, k), 'icon': KIND_ICONS.get(k, 'computer'),
        'vendor': dmi('sys_vendor'), 'model': dmi('product_name') or dmi('board_name'),
        'vm': virtual_machine(), 'batteries': batteries(), 'keyboards': keyboards(devices),
        'touchpads': touchpads(devices), 'touchscreens': touchscreens(devices), 'switches': switches(devices),
        'screens': found, 'recommended_scale': recommended_scale(found),
    }


def numlock_default(p=None):
    """Num Lock at login when the user left it on Automatic: on for desktop
    computers; on a laptop or tablet only while a USB or Bluetooth keyboard
    is connected; off in a virtual machine (the host keeps it)."""
    p = p or profile()
    if p['kind'] == 'vm':
        return False
    if p['kind'] in PORTABLE:
        return any(kb['connection'] in ('usb', 'bluetooth') for kb in p['keyboards'])
    return True


def keyboard_text(p):
    names = {'built-in': 'Built-in keyboard', 'usb': 'USB keyboard', 'bluetooth': 'Bluetooth keyboard', 'other': 'Keyboard'}
    return [f"{names.get(kb['connection'], 'Keyboard')}: {kb['name']}" for kb in p['keyboards']]


# ---------------------------------------------------------------- display scale
def config_home():
    return Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')


def display_file(cfg=None):
    return Path(cfg or config_home())/'eduka-desktop'/'desktop'/'display.json'


def read_display(cfg=None):
    try:
        data = json.loads(display_file(cfg).read_text(encoding='utf-8'))
        if isinstance(data, dict):
            scale = valid_scale(data.get('scale', 1.0))
            return {'scale': scale or 1.0, 'auto': bool(data.get('auto', False))}
    except (OSError, ValueError, TypeError):
        pass
    return None


def text_scale(cfg=None):
    """The text size of Eduka-Settings → Appearance → Fonts (1.0: normal)."""
    try:
        data = json.loads((Path(cfg or config_home())/'eduka-desktop'/'desktop'/'fonts.json').read_text(encoding='utf-8'))
        return min(2.0, max(0.8, float(((data or {}).get('render') or {}).get('scale', 1.0))))
    except (OSError, ValueError, TypeError, AttributeError):
        return 1.0


def gdk_scale(scale):
    """GTK draws whole pixels only: twice the size from 175 % (1.2.10;
    from 200 % before: at 175 % GTK programs looked far too small)."""
    return 2 if scale >= 1.75 - 1e-9 else 1


def dpi(scale=None, cfg=None):
    """Xft.dpi of this account (1.2.10): 96 x the text size x the display
    scale. GTK, Chromium and Electron programs, older X programs and the
    titles of the windows read it."""
    if scale is None:
        data = read_display(cfg)
        # A scale set later with LXQt's own settings: not ours to carry.
        scale = data['scale'] if data and _saved_scale({}, cfg) else 1.0
    return int(round(96 * text_scale(cfg) * float(scale)))


def wayland_session():
    return os.environ.get('EDUKA_DESKTOP_SESSION') == 'wayland' or os.environ.get('XDG_SESSION_TYPE') == 'wayland'


def scale_environment(scale, cfg=None):
    """Qt programs (Eduka, LXQt) scale everything (QT_SCALE_FACTOR); 1.2.10:
    their text keeps the text size (QT_FONT_DPI), as Xft.dpi now carries the
    scale for the other programs. GTK programs scale whole pixels
    (GDK_SCALE) and read the rest from Xft.dpi (GDK_DPI_SCALE takes back
    what GDK_SCALE gives twice). A Wayland session has no Xft.dpi: GTK's
    text follows GDK_DPI_SCALE there (as before 1.2.10). A value None means
    "not set"."""
    gdk = gdk_scale(scale)
    if wayland_session():
        return {'QT_SCALE_FACTOR': f'{scale:g}', 'QT_FONT_DPI': None, 'GDK_SCALE': str(gdk),
                'GDK_DPI_SCALE': f'{scale / gdk:g}'}
    return {'QT_SCALE_FACTOR': f'{scale:g}', 'QT_FONT_DPI': str(int(round(96 * text_scale(cfg)))),
            'GDK_SCALE': str(gdk), 'GDK_DPI_SCALE': f'{1 / gdk:g}'}


def write_dpi(value, home=None, merge=True):
    """Xft.dpi in ~/.Xresources (read at every login) and, with `merge`, in
    the X server at once (programs that start now)."""
    home = Path(home or Path.home())
    path = home/'.Xresources'
    try:
        old = path.read_text(encoding='utf-8', errors='ignore') if path.exists() else ''
        lines = [line for line in old.splitlines() if not line.replace(' ', '').startswith('Xft.dpi:')]
        lines.append(f'Xft.dpi: {int(value)}')
        text = '\n'.join(lines) + '\n'
        if text != old:
            path.write_text(text, encoding='utf-8')
    except OSError:
        return False
    if merge and os.environ.get('DISPLAY') and shutil.which('xrdb'):
        try:
            subprocess.run(['xrdb', '-merge', str(path)], timeout=3, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except (OSError, subprocess.SubprocessError):
            return False
    return True


def _follow_scale(scale, cfg=None, restart=True):
    """1.2.10: Xft.dpi and the window buttons and titles of Openbox for
    `scale` (eduka_wm_scale); Openbox starts again when it runs. Not in a
    Wayland session (no Xft.dpi, no Openbox): the next X11 login does it."""
    if wayland_session():
        return
    cfg = Path(cfg or config_home())
    home = cfg.parent
    try:
        mine = home.resolve() == Path.home().resolve()
    except OSError:
        mine = False
    write_dpi(dpi(scale, cfg), home, merge=mine)
    if mine:
        try:
            import eduka_wm_scale
            eduka_wm_scale.apply(scale, restart=restart)
        except Exception:
            pass


def follow_saved_scale(cfg=None, restart=False):
    """At every login (eduka-session-prepare) and after a new text size:
    the environment of the session, Xft.dpi and the window buttons for the
    saved scale. 1.2.10: GDK_DPI_SCALE and QT_FONT_DPI follow Xft.dpi (the
    values of older versions are replaced). A scale set later with LXQt's
    own settings stays as it is."""
    cfg = Path(cfg or config_home())
    data = read_display(cfg)
    if data is None or not _saved_scale({}, cfg):
        return False
    scale = data['scale']
    conf = cfg/'lxqt'/'session.conf'
    want = scale_environment(scale, cfg) if scale != 1.0 else {k: None for k in SCALE_KEYS}
    try:
        text = conf.read_text(encoding='utf-8', errors='ignore')
    except OSError:
        text = ''
    have = {k: (m.group(1).strip() if m else None)
            for k in SCALE_KEYS for m in [re.search(r'^\s*%s\s*=\s*(.*)$' % k, text, re.M)]}
    if any(have.get(k) != v for k, v in want.items()):
        _set_environment(conf, want)
    _follow_scale(scale, cfg, restart=restart)
    return True


def _set_environment(conf, values):
    """Set keys of the [Environment] section of LXQt's session.conf (a key
    with the value None is removed); every other line stays."""
    try:
        lines = conf.read_text(encoding='utf-8', errors='ignore').splitlines()
    except OSError:
        lines = ['[General]']
    out, inside, done = [], False, set()
    for line in lines:
        st = line.strip()
        if st.startswith('[') and st.endswith(']'):
            if inside:
                # New keys go before the blank line that ends the section.
                blanks = 0
                while out and not out[-1].strip():
                    out.pop(); blanks += 1
                out += [f'{k}={v}' for k, v in values.items() if k not in done and v is not None]
                out += [''] * max(1, blanks)
                done.update(values)
            inside = st == '[Environment]'
            out.append(line); continue
        if inside and '=' in st:
            key = st.split('=', 1)[0].strip()
            if key in values:
                done.add(key)
                if values[key] is not None:
                    out.append(f'{key}={values[key]}')
                continue
        out.append(line)
    if inside:
        out += [f'{k}={v}' for k, v in values.items() if k not in done and v is not None]
        done.update(values)
    missing = {k: v for k, v in values.items() if k not in done and v is not None}
    if missing:
        if out and out[-1].strip():
            out.append('')
        out.append('[Environment]')
        out += [f'{k}={v}' for k, v in missing.items()]
    conf.parent.mkdir(parents=True, exist_ok=True)
    tmp = conf.with_name(conf.name + '.eduka-tmp')
    tmp.write_text('\n'.join(out) + '\n', encoding='utf-8')
    os.replace(tmp, conf)


def apply_scale(scale, auto=False, cfg=None):
    """Save the display scale for the next login of Eduka-Desktop (and LXQt):
    the [Environment] of ~/.config/lxqt/session.conf, which lxqt-session
    gives to every program of the session."""
    value = valid_scale(scale)
    if value is None or abs(value - float(scale)) > 0.001:
        raise ValueError('the scale must be 100 to 200 % in steps of 5 %')
    scale = value
    cfg = Path(cfg or config_home())
    env = scale_environment(scale, cfg) if scale != 1.0 else {k: None for k in SCALE_KEYS}
    _set_environment(cfg/'lxqt'/'session.conf', env)
    path = display_file(cfg)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({'scale': scale, 'auto': bool(auto)}) + '\n', encoding='utf-8')
    _follow_scale(scale, cfg)               # 1.2.10: Xft.dpi, the window buttons and titles
    return True


SCALE_KEYS = ('QT_SCALE_FACTOR', 'QT_FONT_DPI', 'GDK_SCALE', 'GDK_DPI_SCALE')


def too_small(value):
    """True for a scale below 100 % (1.2.3: Qt 5 cannot draw it)."""
    try:
        return float(value) < 1 - 1e-6
    except (TypeError, ValueError):
        return False


def use_saved_scale(env=None, cfg=None):
    """1.2.2: the scale saved in Eduka-Settings → Display for every program
    that starts now, without logging out first. lxqt-session keeps the scale
    of the login in its environment; Eduka-Panel, Eduka-Desktop,
    Eduka-Settings, the shortcut keys and the programs they start read the
    saved one instead (before Qt starts). A scale set later with LXQt's own
    session settings wins. 1.2.3: a scale below 100 % is never used (see
    SCALES): the session that still has one starts its programs at 100 %.
    Changes `env` (os.environ by default); True when the saved scale is
    used."""
    global LOW_SCALE_FOUND
    own = env is None
    env = os.environ if env is None else env
    low = too_small(env.get('QT_SCALE_FACTOR'))     # the scale this program got
    used = _saved_scale(env, cfg)
    if too_small(env.get('QT_SCALE_FACTOR')):
        low = True
        for key in SCALE_KEYS:
            env.pop(key, None)
    if own and low:
        LOW_SCALE_FOUND = True
    return used


# True when this program was started with a scale below 100 % (1.2.3):
# Eduka-Panel then repairs the setting and starts the desktop icons again.
LOW_SCALE_FOUND = False


def _saved_scale(env, cfg=None):
    cfg = Path(cfg or config_home())
    path = display_file(cfg)
    try:
        saved = path.stat().st_mtime
    except OSError:
        return False
    data = read_display(cfg)
    if data is None:
        return False
    scale = data['scale']
    conf = cfg/'lxqt'/'session.conf'
    try:
        if conf.stat().st_mtime > saved + 2:
            m = re.search(r'^\s*QT_SCALE_FACTOR\s*=\s*([0-9.]+)', conf.read_text(encoding='utf-8', errors='ignore'), re.M)
            if abs(float(m.group(1) if m else 1.0) - scale) > 0.001:
                return False
    except (OSError, ValueError):
        pass
    if scale == 1.0:
        for key in SCALE_KEYS:
            env.pop(key, None)
    else:
        for key, value in scale_environment(scale, cfg).items():
            if value is None:
                env.pop(key, None)
            else:
                env[key] = value
    return True


def repair_scale(cfg=None):
    """1.2.3, at every login before LXQt starts: a scale below 100 % saved
    by an older Eduka-Settings (or written into LXQt's session settings) is
    set back to 100 %, so the session starts whole. True when repaired."""
    cfg = Path(cfg or config_home())
    low = False
    try:
        data = json.loads(display_file(cfg).read_text(encoding='utf-8'))
        low = isinstance(data, dict) and too_small(data.get('scale', 1.0))
    except (OSError, ValueError):
        pass
    try:
        m = re.search(r'^\s*QT_SCALE_FACTOR\s*=\s*([0-9.]+)\s*$',
                      (cfg/'lxqt'/'session.conf').read_text(encoding='utf-8', errors='ignore'), re.M)
        low = low or bool(m and too_small(m.group(1)))
    except OSError:
        pass
    if low:
        apply_scale(1.0, cfg=cfg)
    return low


def _desktop_processes():
    """The desktop icons (pcmanfm-qt --desktop) of this user: [(pid, profile)]."""
    found, uid = [], os.getuid()
    for d in Path('/proc').iterdir():
        if not d.name.isdigit():
            continue
        try:
            if d.stat().st_uid != uid:
                continue
            args = [a.decode('utf-8', 'replace') for a in (d/'cmdline').read_bytes().split(b'\0') if a]
        except OSError:
            continue
        if not args or os.path.basename(args[0]) != 'pcmanfm-qt' or '--desktop' not in args:
            continue
        profile = 'default'
        for i, a in enumerate(args):
            if a.startswith('--profile='):
                profile = a.split('=', 1)[1]
            elif a in ('--profile', '-p') and i + 1 < len(args):
                profile = args[i + 1]
        found.append((int(d.name), profile if re.match(r'^[A-Za-z0-9_.-]{1,64}$', profile) else 'lxqt'))
    return found


def _open_windows(pid):
    """Windows of a process other than the desktop itself (file manager
    windows, a copy in progress); None when this cannot be found out."""
    if not os.environ.get('DISPLAY') or not shutil.which('xprop'):
        return None
    try:
        if shutil.which('wmctrl'):
            out = subprocess.run(['wmctrl', '-lp'], capture_output=True, text=True, timeout=3).stdout
            ids = [f[0] for f in (line.split() for line in out.splitlines()) if len(f) > 2 and f[2] == str(pid)]
        else:
            out = subprocess.run(['xprop', '-root', '_NET_CLIENT_LIST'], capture_output=True, text=True, timeout=3).stdout
            ids = re.findall(r'0x[0-9a-fA-F]+', out)
        count = 0
        for wid in ids[:64]:
            info = subprocess.run(['xprop', '-id', wid, '_NET_WM_PID', '_NET_WM_WINDOW_TYPE'],
                                  capture_output=True, text=True, timeout=3).stdout
            m = re.search(r'_NET_WM_PID\(CARDINAL\) = (\d+)', info)
            if m and int(m.group(1)) == pid and '_NET_WM_WINDOW_TYPE_DESKTOP' not in info:
                count += 1
        return count
    except (OSError, subprocess.SubprocessError):
        return None


def restart_desktop_icons(wait=1800):
    """1.2.2: the desktop icons in the new scale. pcmanfm-qt also shows the
    file manager windows, so it is started again only when none is open (a
    copy in progress must not stop): the function waits for that up to
    `wait` seconds. Only one of these waits at a time. True when done."""
    import fcntl, signal, time
    try:
        import eduka_ipc
        lock_path = eduka_ipc.RUNTIME_DIR/'desktop-scale.lock'
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        lock = open(lock_path, 'w')
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except (ImportError, OSError):
        return False          # another one waits already (it uses the newest scale)
    end = time.monotonic() + max(0, wait)
    while True:
        procs = _desktop_processes()
        if not procs:
            return False
        if all(_open_windows(pid) == 0 for pid, _profile in procs):
            break
        if time.monotonic() > end:
            return False
        time.sleep(3)
    for pid, _profile in procs:
        try:
            os.kill(pid, signal.SIGTERM)       # pcmanfm-qt ends normally on SIGTERM
        except OSError:
            pass
    stop = time.monotonic() + 6
    while time.monotonic() < stop and any(Path(f'/proc/{pid}').exists() for pid, _p in procs):
        time.sleep(0.1)
    env = os.environ.copy()
    use_saved_scale(env)
    for profile in sorted({p for _pid, p in procs}):
        try:
            subprocess.Popen(['pcmanfm-qt', '--desktop', f'--profile={profile}'], env=env, cwd=str(Path.home()),
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True)
        except OSError:
            return False
    return True


def first_login_scale(cfg=None):
    """At the first login of an account on a sharp screen: the recommended
    scale, once (the user's choice is never changed afterwards)."""
    if read_display(cfg) is not None:
        return None
    cfg = Path(cfg or config_home())
    # A scale set before with LXQt's own settings stays.
    try:
        text = (cfg/'lxqt'/'session.conf').read_text(encoding='utf-8', errors='ignore')
        m = re.search(r'^\s*QT_SCALE_FACTOR\s*=\s*([0-9.]+)', text, re.M)
    except OSError:
        m = None
    if m:
        have = valid_scale(m.group(1))
        if have is None:
            try:
                have = SCALE_MIN if float(m.group(1)) < SCALE_MIN else SCALE_MAX
            except ValueError:
                have = 1.0
        path = display_file(cfg); path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({'scale': have, 'auto': False}) + '\n', encoding='utf-8')
        return None
    rec = recommended_scale()
    apply_scale(rec, auto=True, cfg=cfg)
    return rec


if __name__ == '__main__':
    import sys
    if sys.argv[1:] == ['--restart-desktop']:
        sys.exit(0 if restart_desktop_icons() else 1)
    print(json.dumps(profile(), indent=1, default=str))
